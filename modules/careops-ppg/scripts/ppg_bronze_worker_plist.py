"""Create one private launchd definition for this dataset's existing CLI runtime.

SPDX-License-Identifier: Apache-2.0
The operator loads the exact output with launchctl; no other jobs are changed.
"""
import argparse
import os
from pathlib import Path
import plistlib
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--binding', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
python = root / '.venv/bin/python'
actual = subprocess.check_output([str(python), '--version'], text=True).strip()
if actual != 'Python ' + (root / '.python-version').read_text().strip():
    raise RuntimeError('Repo-local Python pin mismatch')
node = subprocess.check_output(['/usr/bin/which', 'node'], text=True).strip()
binding = args.binding.resolve()
if not binding.is_file() or '.local' not in binding.parts:
    raise ValueError('Existing private binding required')
label = 'au.gov.health.ppg.bronze.myh0010'
config = {
    'Label': label,
    'ProgramArguments': [node, str(root / 'scripts/ppg_bronze_worker.mjs'), '--binding', str(binding), '--acquire'],
    'WorkingDirectory': str(root),
    'StartInterval': 300,
    'RunAtLoad': False,
    'ProcessType': 'Background',
    'StandardOutPath': str(binding.parent / 'scheduled-worker.stdout.log'),
    'StandardErrorPath': str(binding.parent / 'scheduled-worker.stderr.log'),
    'EnvironmentVariables': {'PATH': '/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin'},
}
fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, 'wb') as stream:
    plistlib.dump(config, stream)
print(label)
