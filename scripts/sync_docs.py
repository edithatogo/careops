# SPDX-License-Identifier: Apache-2.0
"""Identify likely public-interface drift and draft release notes."""
from __future__ import annotations

import ast
import re
from typing import Any

from local_llm_runner import LocalModel

SIGNATURE = re.compile(r"\b(?:def|class)\s+[A-Za-z]\w*|add_argument\s*\(|--[a-z][a-z-]+|(?:os\.environ|os\.getenv)\b")


def public_signatures(source: str) -> set[str]:
    result: set[str] = set()
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            result.add(f"{node.name}({ast.unparse(node.args)}) -> {ast.unparse(node.returns) if node.returns else ''}")
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            result.add(f"class {node.name}")
            for method in node.body:
                if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)) and not method.name.startswith("_"):
                    result.add(f"{node.name}.{method.name}({ast.unparse(method.args)})")
    return result


def drift(changes: list[dict[str, Any]]) -> list[str]:
    if any(x.get("filename") == "README.md" or str(x.get("filename", "")).startswith("docs/")
           for x in changes):
        return []
    findings: list[str] = []
    for entry in changes[:50]:
        path = str(entry.get("filename", ""))
        if path.startswith(".github/workflows/"):
            findings.append(path + ": workflow interface changed")
        elif path.endswith(".py"):
            if "before" in entry and "after" in entry:
                try:
                    if public_signatures(str(entry["before"])) != public_signatures(str(entry["after"])):
                        findings.append(path + ": public Python signature changed")
                        continue
                except SyntaxError:
                    findings.append(path + ": signature analysis incomplete")
            for line in str(entry.get("patch", "")).splitlines():
                if line.startswith(("+", "-")) and not line.startswith(("+++", "---")) and SIGNATURE.search(line):
                    findings.append(path + ": CLI, environment or interface change")
                    break
    return sorted(set(findings))[:20]


def draft_notes(items: list[str], model: LocalModel | None) -> list[str]:
    clean = [re.sub(r"[\x00-\x1f\x7f]", " ", x)[:180] for x in items[:12]]
    if model is None or not clean:
        return clean
    result = model.complete("Summarise the supplied changes into concise documentation or draft release notes.",
        clean, {"type": "object", "additionalProperties": False, "required": ["notes"],
                "properties": {"notes": {"type": "array", "maxItems": 6,
                                         "items": {"type": "string", "maxLength": 240}}}})
    notes = result.get("notes")
    if not isinstance(notes, list) or not all(isinstance(x, str) for x in notes):
        return clean
    return [re.sub(r"[\x00-\x1f\x7f]", " ", x)[:240] for x in notes[:6]]
