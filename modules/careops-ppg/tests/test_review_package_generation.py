"""Offline package integrity and preservation, using fictional fields only."""
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / 'conductor/archive/qw2_checked_review_20261013/generate_package.py'
spec = importlib.util.spec_from_file_location('review_package_generation', MODULE)
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


class PackageGeneration(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.template = self.root / 'template.md'
        self.template.write_bytes((ROOT / 'templates/review-package.md').read_bytes())
        self.inputs = self.root / 'inputs.json'
        fields = re.findall(r'\{\{([A-Za-z_][A-Za-z_0-9]*)\}\}', self.template.read_text())
        self.data = dict.fromkeys(fields, 'Not recorded')
        self.data.update(case_title='Fictional case', CaseUID='fictional-case',
                         source_snapshot='fictional-dated-snapshot', version='draft-1')
        self.inputs.write_text(json.dumps(self.data))
        self.output = self.root / 'candidate.md'

    def test_generated_draft_binds_unchanged_inputs_and_template(self):
        before = self.template.read_bytes(), self.inputs.read_bytes()
        receipt = generator.generate(self.template, self.inputs, self.output)
        self.assertIn('Status: DRAFT / AWAITING REVIEW', self.output.read_text())
        self.assertNotIn('{{', self.output.read_text())
        self.assertFalse(receipt['humanReadinessObtained'])
        self.assertFalse(receipt['nativeWrites'])
        self.assertEqual(before, (self.template.read_bytes(), self.inputs.read_bytes()))

    def test_replay_preserves_human_edits(self):
        generator.generate(self.template, self.inputs, self.output)
        self.output.write_text('Human edit')
        with self.assertRaises(FileExistsError):
            generator.generate(self.template, self.inputs, self.output)
        self.assertEqual(self.output.read_text(), 'Human edit')

    def test_status_changed_template_is_refused_before_output(self):
        self.template.write_text(self.template.read_text().replace(
            'Status: DRAFT / AWAITING REVIEW', 'Status: APPROVED'))
        with self.assertRaisesRegex(ValueError, 'draft status'):
            generator.generate(self.template, self.inputs, self.output)
        self.assertFalse(self.output.exists())

    def test_extra_status_field_and_unresolved_input_refused(self):
        for data in ({**self.data, 'status': 'APPROVED'},
                     {**self.data, 'case_title': '{{unknown}}'}):
            self.inputs.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                generator.generate(self.template, self.inputs, self.output)
            self.assertFalse(self.output.exists())

    def test_output_cannot_replace_inputs_or_template(self):
        for target in (self.inputs, self.template):
            before = target.read_bytes()
            with self.assertRaises(ValueError):
                generator.generate(self.template, self.inputs, target)
            self.assertEqual(target.read_bytes(), before)
