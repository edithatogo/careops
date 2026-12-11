# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Offline WireMD source inventory checks, not renderer or native acceptance."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from check_workflow_documents import checked_path

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = Path('docs/clinical-data-catalogue/wireframes/v1.0.0')
PHYSICAL = 'portfolio/registry-participation.sharepoint.v1.json'
SLUG = re.compile(r'[0-9]{2}-[a-z0-9-]+')


def validate(root: Path = ROOT) -> int:
    manifest = json.loads(checked_path(root, (DIRECTORY / 'manifest.json').as_posix()).read_text(encoding='utf-8'))
    index = checked_path(root, (DIRECTORY / 'README.md').as_posix()).read_text(encoding='utf-8')
    physical = json.loads(checked_path(root, PHYSICAL).read_text(encoding='utf-8'))
    fields = {f['name'] for f in physical['core']['lists'][0]['columns']}
    if (manifest.get('schemaVersion') != 1 or manifest.get('documentVersion') != '1.0.0'
            or manifest.get('syntax') != 'wiremd-markdown'
            or manifest.get('status') != 'source-candidate-design-only'
            or manifest.get('nativeDeployment') is not False):
        raise ValueError('Unexpected wireframe manifest')
    entries = manifest.get('screens')
    if not isinstance(entries, list) or not entries:
        raise ValueError('Nonempty screen inventory required')
    files = set()
    for entry in entries:
        name = entry['file']
        if (not SLUG.fullmatch(entry['id']) or name != entry['id'] + '.wireframe.md'
                or name in files or entry.get('status') != 'design-only' or not entry.get('phase')):
            raise ValueError('Invalid or duplicate screen identity')
        files.add(name)
        content = checked_path(root, (DIRECTORY / name).as_posix()).read_bytes()
        if hashlib.sha256(content).hexdigest() != entry['sha256']:
            raise ValueError('Wireframe content differs from reviewed manifest')
        text = content.decode('utf-8')
        if (not text.startswith('# ' + entry['title'] + '\n') or 'Design only.' not in text
                or '### Acceptance checks' not in text or f']({name})' not in index):
            raise ValueError('Wireframe heading, design boundary, acceptance or index missing')
        if re.search(r'<\s*/?\s*(?:script|iframe|object|embed)\b', text, re.I):
            raise ValueError('Active markup is not permitted')
        names = entry.get('registryFields')
        if not isinstance(names, list) or len(names) != len(set(names)) or not set(names) <= fields:
            raise ValueError('Unknown or duplicate field reference')
        for group in ('workflowReferences', 'authorityReferences'):
            refs = entry.get(group)
            if not isinstance(refs, list) or not refs or len(set(refs)) != len(refs):
                raise ValueError('Unique source references required')
            for ref in refs:
                if group == 'workflowReferences' and not ref.endswith('.mmd'):
                    raise ValueError('Expected Mermaid workflow source')
                checked_path(root, ref)
    if files != {p.name for p in (root / DIRECTORY).glob('*.wireframe.md')}:
        raise ValueError('Unclassified or missing wireframe')
    return len(files)


if __name__ == '__main__':
    print(f'Wireframe source inventory validated: {validate()} files; rendering and native qualification not performed.')
