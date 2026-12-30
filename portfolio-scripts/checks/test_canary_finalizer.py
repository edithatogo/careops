"""Check the qualified Python runtime and scheduled preview policy."""
import json
import tomllib
import unittest
from pathlib import Path

import yaml
from packaging.specifiers import SpecifierSet

ROOT = Path(__file__).resolve().parents[2]


class CanaryFinalizer(unittest.TestCase):
    def test_checked_in_runtime_pins_and_package_constraints_agree(self):
        expected = (ROOT / '.python-version').read_text().strip()
        inventory = json.loads((ROOT / 'PUBLIC_SOURCE_FILES.json').read_text())
        for name in inventory['files']:
            path = ROOT / name
            if path.name in {'.python-version', '.python-version-atlas'}:
                with self.subTest(path=name):
                    self.assertEqual(path.read_text().strip(), expected)
            elif path.name in {'pyproject.toml', 'uv.lock'}:
                with self.subTest(path=name):
                    data = tomllib.loads(path.read_text())
                    metadata = data.get('project', {}) if path.name == 'pyproject.toml' else data
                    if 'requires-python' in metadata:
                        self.assertIn(expected, SpecifierSet(metadata['requires-python']))

    def test_scheduled_python_runtime_preview_jobs_are_absent(self):
        paths = (
            ROOT / '.github/workflows/development-canary.yml',
            ROOT / '.github/workflows/clinical-hub-candidate.yml',
        )
        for path in paths:
            with self.subTest(workflow=path.name):
                workflow = yaml.safe_load(path.read_text())
                jobs = workflow['jobs']
                self.assertNotIn('runtime', jobs)
                for name, job in jobs.items():
                    for step in job.get('steps', []):
                        if str(step.get('uses', '')).startswith('actions/setup-python@'):
                            self.assertEqual(step['with']['python-version'], '3.15.1', f'{path.name}:{name}')
                            self.assertNotIn('allow-prereleases', step.get('with', {}), f'{path.name}:{name}')


if __name__ == '__main__':
    unittest.main()
