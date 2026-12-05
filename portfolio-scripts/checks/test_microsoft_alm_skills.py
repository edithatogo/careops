# SPDX-License-Identifier: Apache-2.0
"""Validate optional Microsoft skill pins without fetching or executing upstream code."""
import configparser
import json
import re
import unittest
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
SKILL_IDS = {
    'dataverse-skills', 'power-platform-skills', 'skills-for-fabric',
    'microsoft-skills', 'cli-microsoft365', 'fabric-cli',
    'tabular-editor-cli', 'pnp-powershell',
}


def verify(sources, inventory, modules, process_sources):
    ids = [source['id'] for source in sources]
    if len(ids) != len(SKILL_IDS) or set(ids) != SKILL_IDS:
        raise ValueError('Missing or duplicate Microsoft skill source')
    for source in sources:
        path = '.agents/plugins/' + source['id']
        section_key = 'submodule "' + path + '"'
        if section_key not in modules:
            raise ValueError('Missing .gitmodules section for: ' + path)
        section = modules[section_key]
        if (source['path'] != path or section.get('path') != path
                or section.get('url') != source['url']
                or section.get('update') != 'none' or 'branch' in section
                or section.get('ignore', 'none') in {'all', 'dirty'}
                or not re.fullmatch(r'https://github\.com/[\w.-]+/[\w.-]+\.git', source['url'])
                or not re.fullmatch(r'[0-9a-f]{40}', source['commit'])
                or inventory['gitlinks'].get(path) != source['commit']
                or inventory['files'].count(path) != 1
                or source['license'] != 'MIT'):
            raise ValueError('Unreviewed Microsoft skill pin: ' + path)
        for entry in [source['license_path'], *source['entrypoints']]:
            relative = PurePosixPath(entry)
            if not entry or relative.is_absolute() or '..' in relative.parts or '\\' in entry:
                raise ValueError('Unsafe upstream entrypoint: ' + path)
        if not source['entrypoints'] or any(PurePosixPath(entry).name != 'SKILL.md' for entry in source['entrypoints']):
            raise ValueError('Missing upstream skill entrypoint: ' + path)
    by_id = {source['id']: source for source in sources}
    for historical in process_sources:
        if historical['id'] not in by_id:
            continue
        source = by_id[historical['id']]
        if any(source[key] != historical[key] for key in ('url', 'commit')):
            raise ValueError('Reconcile Process skill provenance before changing root pin')


class MicrosoftSkillContract(unittest.TestCase):
    def setUp(self):
        self.sources = [{'id': name, 'path': '.agents/plugins/' + name,
                         'url': 'https://github.com/example/' + name + '.git',
                         'commit': 'a' * 40, 'license': 'MIT', 'license_path': 'LICENSE',
                         'entrypoints': ['skills/example/SKILL.md']} for name in sorted(SKILL_IDS)]
        self.inv = {'files': [s['path'] for s in self.sources], 'gitlinks': {s['path']: s['commit'] for s in self.sources}}
        self.mod = configparser.ConfigParser(interpolation=None)
        for s in self.sources:
            self.mod['submodule "' + s['path'] + '"'] = {'path': s['path'], 'url': s['url'], 'update': 'none'}

    def test_consistent(self):
        verify(self.sources, self.inv, self.mod, self.sources[:5])

    def test_floating_branch_refused(self):
        self.mod['submodule "' + self.sources[0]['path'] + '"']['branch'] = 'main'
        with self.assertRaises(ValueError):
            verify(self.sources, self.inv, self.mod, [])

    def test_missing_gitmodules_section_refused(self):
        path = self.sources[0]['path']
        self.mod.remove_section('submodule "' + path + '"')
        with self.assertRaisesRegex(ValueError, r'Missing \.gitmodules section for: ' + re.escape(path)):
            verify(self.sources, self.inv, self.mod, [])

    def test_mismatched_gitlink_refused(self):
        self.inv['gitlinks'][self.sources[0]['path']] = 'b' * 40
        with self.assertRaises(ValueError):
            verify(self.sources, self.inv, self.mod, [])

    def test_unsafe_path_refused(self):
        self.sources[0]['entrypoints'] = ['../SKILL.md']
        with self.assertRaises(ValueError):
            verify(self.sources, self.inv, self.mod, [])

    def test_historical_pin_mismatch_refused(self):
        prior = dict(self.sources[0], commit='b' * 40)
        with self.assertRaises(ValueError):
            verify(self.sources, self.inv, self.mod, [prior])

    def test_repository_root_contract(self):
        registry = json.loads((ROOT / '.agents/microsoft-alm-skills.json').read_text(encoding='utf-8'))
        self.assertEqual(1, registry['schema_version'])
        inventory = json.loads((ROOT / 'PUBLIC_SOURCE_FILES.json').read_text(encoding='utf-8'))
        modules = configparser.ConfigParser(interpolation=None)
        modules.read_string((ROOT / '.gitmodules').read_text(encoding='utf-8'))
        process = json.loads((ROOT / 'modules/careops-process/.agents/skills-manifest.json').read_text(encoding='utf-8'))
        verify(registry['sources'], inventory, modules, process['sources'])
