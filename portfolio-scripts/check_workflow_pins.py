"""Refuse floating remote actions/workflows without replacing module tests."""
import argparse
import re
import shutil
import subprocess
from pathlib import Path

import yaml


def check_security_pin(root: Path, base: str) -> list[str]:
    """Reject PR-only policy commits even when the local clone contains them."""
    caller = root / '.github/workflows/security.yml'
    callee = '.github/workflows/reusable-source-security.yml'
    try:
        job = yaml.safe_load(caller.read_text())['jobs']['security']
        revision = job['with']['policy-revision']
    except (KeyError, TypeError, yaml.YAMLError):
        return ['security.yml must declare the shared security job and its policy revision.']
    if not re.fullmatch(r'[0-9a-f]{40}', base):
        return ['Expected the full commit ID of the published base.']
    if (not isinstance(revision, str) or not re.fullmatch(r'[0-9a-f]{40}', revision)
            or job.get('uses') != f'edithatogo/careops/{callee}@{revision}'):
        return ['security.yml must pin the shared workflow and policy to the same immutable commit.']

    git = shutil.which('git')
    if git is None:
        raise FileNotFoundError('Git executable is unavailable')

    def run(*args):
        return subprocess.run([git, *args], cwd=root, capture_output=True, text=True, timeout=30)

    if (run('cat-file', '-t', revision).stdout.strip() != 'commit'
            or run('merge-base', '--is-ancestor', revision, base).returncode != 0):
        return ['security.yml must use a commit already in the published base history. '
                'Fetch full history and pin the merged commit.']
    entry = run('ls-tree', revision, '--', callee)
    if entry.returncode or not entry.stdout.startswith(('100644 blob ', '100755 blob ')):
        return ['The pinned commit lacks the reusable source security workflow.']
    return []


def check(root: Path) -> list[str]:
    problems = []
    for path in sorted((root / '.github/workflows').glob('*')):
        if path.suffix not in ['.yml', '.yaml']:
            continue
        data = yaml.safe_load(path.read_text())
        def walk(node):
            if isinstance(node, dict):
                for key, value in node.items():
                    if key == 'uses' and isinstance(value, str):
                        local = value.startswith(('./', '$/'))
                        remote = re.fullmatch(r'[^\s@]+@[a-f0-9]{40}', value)
                        docker = re.fullmatch(r'docker://[^\s@]+@sha256:[a-f0-9]{64}', value)
                        if not (local or remote or docker):
                            problems.append(str(path.relative_to(root)) + ': floating or invalid uses reference')
                    else:
                        walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)
        walk(data)
    return problems


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--security-base', help='Verify the CareOps security caller against this published commit')
    args = parser.parse_args()
    if args.security_base is None:
        errors = check(args.root)
        success = 'All remote action/workflow references use immutable commits or image digests.'
    else:
        errors = check_security_pin(args.root, args.security_base)
        success = 'The shared security workflow and policy use a published base commit.'
    if errors:
        raise SystemExit('\n'.join(errors))
    print(success)
