# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Explicit local qualification; not part of clean-checkout test discovery."""
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from jsonschema import Draft4Validator


ROOT = Path(__file__).resolve().parents[3]
FLOW_DIR = Path(__file__).resolve().parent
SCHEMA = ROOT / '.local/microsoft-workflowdefinition-2016-06-01.json'
SCHEMA_SHA = '7795118ae8a8dcfe7bdf0b84229be08cde8bc7ebd9eeac9e6c372746c520499d'
CLI = ROOT / '.local/power-automate-python315/bin/power-automate'
FILES = ('arcr-refresh-preview.source.json', 'annual-review-preview.source.json')


def main():
    if (sys.version_info[:3] != (3, 15, 1)
            or Path(sys.prefix).resolve() != (ROOT / '.local/power-automate-python315').resolve()
            or version('power-automate-cli') != '0.3.0'):
        raise ValueError('Use the qualified repo-local Python 3.15.1 and power-automate-cli 0.3.0 environment')
    raw = SCHEMA.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SCHEMA_SHA:
        raise ValueError('Microsoft workflow schema does not match the recorded fingerprint')
    validator = Draft4Validator(json.loads(raw))
    with tempfile.TemporaryDirectory() as folder:
        env = {'PATH': '/usr/bin:/bin', 'POWER_AUTOMATE_CONFIG': str(Path(folder) / 'no-profile.json'),
               'LANG': 'C.UTF-8'}
        for filename in FILES:
            artifact = json.loads((FLOW_DIR / filename).read_text())
            if not artifact.get('sourceOnly') or artifact.get('deployable') is not False:
                raise ValueError('A source-only preview label is missing')
            if artifact.get('connectionReferences') != {}:
                raise ValueError('A preview must not include a connector binding')
            validator.validate(artifact['definition'])
            receipt = subprocess.run([
                str(CLI), 'create', '--profile', 'fictional-offline', '--environment-id',
                '00000000-0000-0000-0000-000000000000', '--solution', 'local_preview',
                str(FLOW_DIR / filename), '--dry-run',
            ], check=True, capture_output=True, text=True, env=env)
            result = json.loads(receipt.stdout)
            if not result.get('dryRun') or result.get('created') is not False or result.get('activate') is not False:
                raise ValueError('CLI did not report a non-creating, non-activating dry run')
            print(f'{filename}: Microsoft WDL schema and offline CLI dry run passed')
    print('Native designer, connection and runtime were not tested.')


if __name__ == '__main__':
    main()
