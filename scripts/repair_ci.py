# SPDX-License-Identifier: Apache-2.0
"""Static-only candidate repair. Never execute code or commands supplied by a PR/log/model."""
from __future__ import annotations

import ast
import difflib
import re
import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

from local_llm_runner import LocalAIError, LocalModel

PATH = re.compile(r"(?:scripts|portfolio-scripts)/[A-Za-z0-9_/-]+\.py\Z")
DIAGNOSTIC = re.compile(r"((?:scripts|portfolio-scripts)/[A-Za-z0-9_/-]+\.py):(\d+):(\d+):\s+([EF]\d{3})\b")


def extract_failure(log: str) -> dict[str, Any] | None:
    # Only a known Ruff diagnostic identity, not arbitrary log contents or commands.
    matches = {(m[1], int(m[2]), m[4]) for m in DIAGNOSTIC.finditer(log[:300_000])}
    if len(matches) != 1:
        return None
    path, line, rule = matches.pop()
    if "/checks/" in path or "/fuzz/" in path or not PATH.fullmatch(path):
        return None
    return {"path": path, "line": line, "rule": rule}


def static_validate(path: Path, source: str, strict: bool = False,
                    rule: str | None = None) -> str | None:
    try:
        ast.parse(source)
    except SyntaxError as exc:
        return f"SyntaxError: {exc.msg} at line {exc.lineno}"
    with tempfile.TemporaryDirectory() as folder:
        candidate = Path(folder) / path.name
        candidate.write_text(source, encoding="utf-8")
        commands = [["ruff", "check", "--isolated", "--select", rule or "E,F", "--output-format", "concise",
                     str(candidate)]]
        if strict:
            commands.append(["ty", "check", "--error", "all", "--output-format", "concise", str(candidate)])
        for command in commands:
            try:
                result = subprocess.run(command, cwd=folder, text=True, capture_output=True, timeout=25)
            except (OSError, subprocess.TimeoutExpired):
                return "Validator unavailable or timed out"
            if result.returncode:
                diagnostic = (result.stdout or result.stderr).replace(str(candidate), path.name)
                return diagnostic[:600] or "Validator failed without a diagnostic"
    return None


def enclosing_block(source: str, line: int) -> tuple[int, int]:
    tree = ast.parse(source)
    nodes = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
             and n.lineno <= line <= (n.end_lineno or n.lineno)]
    if not nodes:
        raise LocalAIError("Failure is outside a supported AST block")
    node = min(nodes, key=lambda n: (n.end_lineno or n.lineno) - n.lineno)
    start = min([node.lineno] + [d.lineno for d in node.decorator_list])
    return start - 1, node.end_lineno or node.lineno


def propose(source: str, path: str, line: int, rule: str,
            generate: Callable[[dict[str, Any]], dict[str, Any]],
            validate: Callable[[str], str | None]) -> str:
    if not PATH.fullmatch(path) or not re.fullmatch(r"[EF]\d{3}", rule):
        raise LocalAIError("Unsupported static repair")
    initial = validate(source)
    if initial is None or rule not in initial:
        raise LocalAIError("Original failure not reproduced")
    start, end = enclosing_block(source, line)
    lines = source.splitlines(keepends=True)
    block = "".join(lines[start:end])
    if len(block.encode()) > 5500:
        raise LocalAIError("AST block too large")
    diagnostic = initial
    for _ in range(3):  # initial generation plus two retries
        response = generate({"rule": rule, "diagnostic": diagnostic[:600], "block": block})
        replacement = response.get("replacement")
        if response.get("abstain") is not False or not isinstance(replacement, str):
            break
        if len(replacement.encode()) > 6500:
            break
        if not replacement.endswith("\n"):
            replacement += "\n"
        candidate = "".join(lines[:start]) + replacement + "".join(lines[end:])
        try:
            ast.parse(candidate)
        except SyntaxError as exc:
            diagnostic = f"SyntaxError: {exc.msg} at line {exc.lineno}"
            continue
        error = validate(candidate)
        if error is None and candidate != source:
            return "".join(difflib.unified_diff(lines, candidate.splitlines(keepends=True),
                                               f"a/{path}", f"b/{path}"))
        diagnostic = error or "Candidate made no change"
    raise LocalAIError("No validated static repair")


def generate_repair(data: dict[str, Any], model: LocalModel) -> str:
    path, rule = str(data["path"]), str(data["rule"])
    def generate(evidence: dict[str, Any]) -> dict[str, Any]:
        return model.complete("Repair only the given AST block. Return its replacement, not a command.",
            evidence, {"type": "object", "additionalProperties": False,
                       "required": ["replacement", "abstain"], "properties": {
                           "replacement": {"type": "string"}, "abstain": {"type": "boolean"}}},
            output_limit=512)
    return propose(str(data["source"]), path, int(data["line"]), rule, generate,
                   lambda s: static_validate(Path(path), s, rule=rule))
