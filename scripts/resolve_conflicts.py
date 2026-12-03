# SPDX-License-Identifier: Apache-2.0
"""Conservative diff3 resolver; only writes worktree files after all checks pass."""
from __future__ import annotations

import argparse
import ast
import io
import re
import subprocess
import tokenize
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from local_llm_runner import LocalAIError, LocalModel

MARKER = re.compile(r"^(?:<{7,}|[|]{7,}|={7,}|>{7,})(?:\s|$)", re.MULTILINE)
Generator = Callable[[str], str]
Validator = Callable[[str], str | None]


class ResolutionError(LocalAIError):
    pass


@dataclass(frozen=True)
class Hunk:
    start: int
    end: int
    ours: str
    base: str
    theirs: str


def parse_conflicts(source: str) -> list[Hunk]:
    lines = source.splitlines(keepends=True)
    result: list[Hunk] = []
    offset = 0
    start = -1
    stage = 0
    parts: list[list[str]] = [[], [], []]
    for line in lines:
        if MARKER.match(line):
            kind = line[0]
            if kind == "<" and start == -1:
                start, stage = offset, 0
                parts = [list[str](), list[str](), list[str]()]
            elif kind == "|" and start >= 0 and stage == 0:
                stage = 1
            elif kind == "=" and start >= 0 and stage == 1:
                stage = 2
            elif kind == ">" and start >= 0 and stage == 2:
                result.append(Hunk(start, offset + len(line), *map("".join, parts)))
                start = -1
            else:
                raise ResolutionError("Malformed or non-diff3 conflict")
        elif start >= 0:
            parts[stage].append(line)
        offset += len(line)
    if start >= 0:
        raise ResolutionError("Unterminated conflict")
    return result


def lexical(source: str) -> tuple[tuple[int, str], ...] | None:
    try:
        return tuple((t.type, t.string) for t in tokenize.generate_tokens(io.StringIO(source).readline)
                     if t.type not in {tokenize.ENDMARKER, tokenize.ENCODING})
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return None


def fast_path(hunk: Hunk) -> str | None:
    a, b, c = hunk.ours, hunk.base, hunk.theirs
    if a == c or c == b:
        return a
    if a == b:
        return c
    tokens = lexical(b)
    if tokens is not None:
        if lexical(a) == tokens:
            return c
        if lexical(c) == tokens:
            return a
    # Only independent additions of simple, unaliased, top-level imports.
    pattern = re.compile(r"import [A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*\n")
    al, bl, cl = a.splitlines(keepends=True), b.splitlines(keepends=True), c.splitlines(keepends=True)
    if all(pattern.fullmatch(line) for line in al + bl + cl):
        if al[:len(bl)] == bl and cl[:len(bl)] == bl:
            combined = al + [line for line in cl[len(bl):] if line not in al]
            bindings = [line[7:].split(".")[0].strip() for line in combined]
            if len(set(bindings)) == len(bindings):
                return "".join(combined)
    return None


def scope_prompt(source: str, hunk: Hunk, diagnostic: str) -> str:
    # Parse an ours-projected file, then select enclosing signatures and imports
    # referenced by the three conflict alternatives. Do not include unrelated bodies.
    projected = source
    for other in reversed(parse_conflicts(source)):
        projected = projected[:other.start] + other.ours + projected[other.end:]
    line = source[:hunk.start].count("\n") + 1
    prefix = source[:hunk.start]
    for other in reversed([x for x in parse_conflicts(source) if x.start < hunk.start]):
        prefix = prefix[:other.start] + other.ours + prefix[other.end:]
    line = prefix.count("\n") + 1
    words = set(re.findall(r"\b[A-Za-z_]\w*\b", hunk.ours + hunk.base + hunk.theirs))
    context: list[str] = []
    try:
        tree = ast.parse(projected)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if node.lineno <= line <= (node.end_lineno or node.lineno):
                    if isinstance(node, ast.ClassDef):
                        context.append(f"class {node.name}({', '.join(map(ast.unparse, node.bases))}):")
                    else:
                        context.append(f"def {node.name}({ast.unparse(node.args)}):")
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                if any((alias.asname or alias.name.split(".")[0]) in words for alias in node.names):
                    context.append(ast.unparse(node))
    except SyntaxError:
        raise ResolutionError("Cannot establish an AST scope") from None
    return ("Resolve only the replacement hunk; preserve both intents. Abstain if ambiguous.\n"
            + "\n".join(context) + "\nOURS:\n" + hunk.ours + "\nBASE:\n" + hunk.base
            + "\nTHEIRS:\n" + hunk.theirs + "\nValidation diagnostic:\n" + diagnostic)


def syntax_error(source: str) -> str | None:
    if MARKER.search(source):
        return "Conflict markers remain"
    try:
        ast.parse(source)
    except SyntaxError as exc:
        return f"SyntaxError: {exc.msg} (line {exc.lineno})"
    return None


def resolve_text(source: str, filename: str, generate: Generator | None,
                 validate: Validator) -> str:
    if not filename.endswith(".py"):
        raise ResolutionError("Only Python is qualified for automatic resolution")
    hunks = parse_conflicts(source)
    if not hunks:
        raise ResolutionError("No diff3 markers found")
    if len(hunks) > 12:
        raise ResolutionError("Too many conflict hunks")
    results = [fast_path(h) for h in hunks]
    unresolved = [i for i, result in enumerate(results) if result is None]
    # A single semantic hunk per file initially; interacting hunks require a human.
    if len(unresolved) > 1 or (unresolved and generate is None):
        raise ResolutionError("Semantic conflict requires review")
    def assembled(replacement: str | None = None) -> str:
        result = source
        for h, r in reversed(list(zip(hunks, results))):
            value = replacement if r is None else r
            if value is None:
                raise ResolutionError("Unresolved conflict")
            result = result[:h.start] + value + result[h.end:]
        return result
    if not unresolved:
        candidate = assembled()
        error = syntax_error(candidate) or validate(candidate)
        if error is not None:
            raise ResolutionError("Deterministic candidate failed validation")
        return candidate
    assert generate is not None
    diagnostic = ""
    hunk = hunks[unresolved[0]]
    attempted: set[str] = set()
    for _ in range(3):
        replacement = generate(scope_prompt(source, hunk, diagnostic))
        if replacement == "ABSTAIN":
            break
        if not isinstance(replacement, str) or len(replacement.encode()) > 8000:
            raise ResolutionError("Invalid replacement")
        candidate = assembled(replacement)
        if candidate in attempted:
            raise ResolutionError("Repeated merge resolution candidate")
        attempted.add(candidate)
        error = syntax_error(candidate) or validate(candidate)
        if error is None:
            return candidate
        diagnostic = error[:600]
    raise ResolutionError("No validated resolution after bounded attempts")


def resolve_worktree(root: Path, generate: Generator | None, validator: Callable[[Path, str], str | None],
                     apply: bool = False) -> dict[str, str]:
    raw = subprocess.check_output(["git", "-C", str(root), "diff", "--name-only",
                                   "--diff-filter=U", "-z"])
    paths = [Path(p.decode("utf-8")) for p in raw.split(b"\0") if p]
    if len(paths) > 5:
        raise ResolutionError("Too many conflicted files")
    planned: dict[Path, tuple[str, str]] = {}
    for path in paths:
        target = root / path
        if (target.is_symlink() or not target.resolve().is_relative_to(root.resolve())
                or not target.is_file() or target.stat().st_size > 100_000
                or path.parts[0] not in {"scripts", "portfolio-scripts", "modules"}
                or any(p.startswith(".") or p == "tests" for p in path.parts)):
            raise ResolutionError("Unsupported conflict path")
        original = target.read_text(encoding="utf-8")
        resolved = resolve_text(original, path.as_posix(), generate, lambda s: validator(path, s))
        planned[target] = original, resolved
    if apply:
        written: list[Path] = []
        try:
            for target, (original, resolved) in planned.items():
                if target.read_text(encoding="utf-8") != original:
                    raise ResolutionError("Worktree changed concurrently")
                target.write_text(resolved, encoding="utf-8")
                written.append(target)
        except BaseException:
            for target in written:
                target.write_text(planned[target][0], encoding="utf-8")
            raise
    return {p.relative_to(root).as_posix(): resolved for p, (_, resolved) in planned.items()}


def model_generator(model: LocalModel) -> Generator:
    def generate(prompt: str) -> str:
        response = model.complete("Resolve a diff3 conflict. Return replacement only, or abstain.",
                                  prompt, {"type": "object", "additionalProperties": False,
                                           "required": ["replacement", "abstain"],
                                           "properties": {"replacement": {"type": "string"},
                                                          "abstain": {"type": "boolean"}}},
                                  output_limit=512)
        replacement = response.get("replacement")
        if response.get("abstain") is not False or not isinstance(replacement, str):
            return "ABSTAIN"
        return replacement
    return generate


def main() -> None:
    from repair_ci import static_validate
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--fast-only", action="store_true")
    parser.add_argument("--server", type=Path)
    parser.add_argument("--weights", type=Path)
    args = parser.parse_args()
    validator = lambda p, s: static_validate(p, s, strict=True)
    if args.fast_only:
        result = resolve_worktree(args.root, None, validator, args.apply)
    elif args.server and args.weights:
        with LocalModel(args.server, args.weights) as model:
            result = resolve_worktree(args.root, model_generator(model), validator, args.apply)
    else:
        parser.error("Select --fast-only or provide --server and --weights")
    print(f"Validated {len(result)} worktree files; index unchanged.")


if __name__ == "__main__":
    main()
