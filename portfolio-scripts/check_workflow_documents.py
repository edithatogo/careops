# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Offline workflow-document inventory check; not a Mermaid renderer or native qualification."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath
import re

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = Path('docs/clinical-data-catalogue/workflows/v1.0.0')
SLUG = re.compile(r'[0-9]{2}-[a-z0-9-]+')
HASH = re.compile(r'[0-9a-f]{64}')
NODE = r'[A-Z][A-Z0-9]*(?:\[[^\[\]\r\n]+\]|\{[^{}\r\n]+\})?'
EDGE = re.compile(rf'({NODE})\s+-->(?:\|[^|\r\n]+\|)?\s+({NODE})')
SINGLE = re.compile(NODE)
NAME = re.compile(r'^[A-Z][A-Z0-9]*')


def checked_path(root: Path, rel: str) -> Path:
    if not isinstance(rel, str) or '\\' in rel or ':' in rel:
        raise ValueError('Expected a repository-relative source path')
    posix = PurePosixPath(rel)
    if posix.is_absolute() or not posix.parts or '..' in posix.parts or str(posix) != rel:
        raise ValueError('Unsafe source path')
    current = root
    for part in posix.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError('Symlink in source path')
    if not current.is_file():
        raise ValueError('Missing source path')
    return current


def check_flowchart(text: str) -> None:
    """Check only the small documented plain flowchart subset used by this pack."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if any(line.startswith('%%{') or '<' in line or '>' in line.replace('-->', '')
           for line in lines):
        raise ValueError('Unsupported Mermaid directive or markup')
    lines = [line for line in lines if not line.startswith('%%')]
    if not lines or lines.pop(0) not in ('flowchart TD', 'flowchart LR'):
        raise ValueError('Expected plain Mermaid flowchart header')
    defined, referenced, edges = {}, set(), 0
    for line in lines:
        match = EDGE.fullmatch(line)
        if match:
            endpoints = match.groups()
            edges += 1
        elif SINGLE.fullmatch(line):
            endpoints = (line,)
        else:
            raise ValueError('Unsupported flowchart statement')
        for endpoint in endpoints:
            name = NAME.match(endpoint).group()
            referenced.add(name)
            if endpoint != name:
                if name in defined and defined[name] != endpoint:
                    raise ValueError('Conflicting node definitions')
                defined[name] = endpoint
    if not edges or referenced != set(defined):
        raise ValueError('Empty graph or undefined node')


def validate(root: Path = ROOT) -> int:
    folder = root / DIRECTORY
    manifest = json.loads(checked_path(root, (DIRECTORY / 'manifest.json').as_posix()).read_text(encoding='utf-8'))
    if manifest.get('schemaVersion') != 1 or manifest.get('documentVersion') != '1.0.0' or manifest.get('status') != 'source-candidate-design-only':
        raise ValueError('Unexpected workflow document manifest')
    index = checked_path(root, (DIRECTORY / 'README.md').as_posix()).read_text(encoding='utf-8')
    entries = manifest.get('workflows')
    if not isinstance(entries, list) or not entries:
        raise ValueError('Nonempty workflow inventory required')
    files = set()
    for entry in entries:
        identifier = entry['id']
        if not SLUG.fullmatch(identifier) or entry['file'] != identifier + '.mmd' or entry['file'] in files:
            raise ValueError('Invalid or duplicate workflow identity')
        filename = entry['file']
        files.add(filename)
        if entry.get('status') != 'design-only' or not entry.get('title') or not entry.get('conductorScope'):
            raise ValueError('Workflow scope and design-only status required')
        content = checked_path(root, (DIRECTORY / filename).as_posix()).read_bytes()
        if not HASH.fullmatch(entry['sha256']) or hashlib.sha256(content).hexdigest() != entry['sha256']:
            raise ValueError('Workflow content differs from reviewed manifest')
        check_flowchart(content.decode('utf-8'))
        if f']({filename})' not in index:
            raise ValueError('Workflow missing from document index')
        refs = entry.get('authorityReferences')
        if not isinstance(refs, list) or not refs or len(set(refs)) != len(refs):
            raise ValueError('Unique authority references required')
        for ref in refs:
            checked_path(root, ref)
    if files != {path.name for path in folder.glob('*.mmd')}:
        raise ValueError('Unclassified or missing workflow document')
    return len(files)


if __name__ == '__main__':
    print(f'Workflow document inventory validated: {validate()} files; native qualification not performed.')
