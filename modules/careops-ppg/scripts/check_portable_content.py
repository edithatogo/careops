#!/usr/bin/env python3
"""Reject organisation-specific content and operational artefacts in Git inputs."""
import argparse
import re
import subprocess
from pathlib import PurePosixPath

# These terms are policy checks only, never published source data.
BLOCKED = re.compile(r"chhhs|cairns|hinterland|queensland|healthqld|health\.qld|\bpsqu\b|\bietp\b|/(?:Users|Volumes)/", re.I)
SHAREPOINT = re.compile(r"https?://([^/@\s\"'<>]+\.sharepoint\.com)", re.I)
SAFE_SHAREPOINT_HOSTS = {
    'example.sharepoint.com',
    'contoso.sharepoint.com',
    'fictional.sharepoint.com',
    'other.sharepoint.com',
    'different.sharepoint.com',
    'elsewhere.sharepoint.com',
    'tenant.sharepoint.com',
}
FORMATS = {'.xls', '.xlsx', '.xlsb', '.xlsm', '.msg', '.eml', '.pdf', '.docx', '.zip', '.bundle', '.pem', '.pfx', '.p12', '.key'}
PRIVATE_DIRS = {'.local', 'private', 'receipts', 'outputs', 'local-only', '.flowagent'}


def _iter_index_blobs(names: list[str]):
    """Read staged/indexed blobs in bounded `git cat-file --batch` chunks."""
    for i in range(0, len(names), 200):
        chunk = names[i:i + 200]
        out = subprocess.check_output(
            ['git', 'cat-file', '--batch'],
            input=b''.join(f':./{n}\n'.encode() for n in chunk),
        )
        pos = 0
        for name in chunk:
            nl = out.index(b'\n', pos)
            hdr = out[pos:nl].decode()
            pos = nl + 1
            if hdr.endswith('missing'):
                continue
            size = int(hdr.split()[-1])
            yield name, out[pos:pos + size]
            pos += size + 1


def check(staged=False):
    names = [n for n in subprocess.check_output(['git', 'ls-files', '-z']).decode().split('\0') if n]
    problems = []
    for name in names:
        path = PurePosixPath(name)
        if path.suffix.lower() in FORMATS or PRIVATE_DIRS.intersection(path.parts) or path.name.startswith('.env'):
            problems.append(name + ': operational file or credential format')
    for name, data in _iter_index_blobs(names):
        if name == 'scripts/check_portable_content.py':
            continue  # The deny-list itself contains the blocked terms.
        if b'\0' in data:
            problems.append(name + ': unexpected binary content')
            continue
        text = data.decode('utf-8', errors='replace')
        if BLOCKED.search(name + '\n' + text):
            problems.append(name + ': organisation-specific content')
        for match in SHAREPOINT.finditer(text):
            if match.group(1).lower() not in SAFE_SHAREPOINT_HOSTS:
                problems.append(name + ': non-example SharePoint binding')
    if problems:
        raise SystemExit('Portable content check failed:\n' + '\n'.join(problems))
    print('Portable content check passed (tracked index).')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--staged', action='store_true', help='Check the staged index (also the default)')
    check(parser.parse_args().staged)
