# SPDX-License-Identifier: Apache-2.0
import hashlib
import json
import unittest
from scripts.prepare_ardc_activity_observations import prepare
from tests import test_ardc_generation_lineage as lineage_fixture


class ActivityObservationTests(unittest.TestCase):
    def fixture(self):
        a, b, ma, mb = lineage_fixture.LineageTests().fixture()
        manifests = []
        raw = {}
        for label, result, source, key in [('baseline', a, ma, 'a'), ('increment', b, mb, 'b')]:
            manifest = json.loads(source); manifest['archive_folder'] = '/Documents/' + label
            source = json.dumps(manifest).encode(); manifests.append(source)
            result['manifest_sha256'] = hashlib.sha256(source).hexdigest()
            page = f'''<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><ListRecords><record>
<header><identifier>oai:ands.org.au::1</identifier><datestamp>2026-10-01</datestamp></header>
<metadata><registryObjects xmlns="http://ands.org.au/standards/rif-cs/registryObjects"><registryObject group="fixture">
<key>{key}</key><activity type="project"><name type="primary"><namePart>A source title</namePart></name>
<description type="unknown">Keep unknown metadata</description><extension custom="retained" /></activity>
</registryObject></registryObjects></metadata></record></ListRecords></OAI-PMH>'''.encode()
            raw[label] = page
            result['pages'] = [{'file': 'page-0.xml', 'sha256': hashlib.sha256(page).hexdigest()}]
        return a, b, *manifests, raw

    def test_full_metadata_and_occurrences_preserved_without_confirmation(self):
        a, b, ma, mb, raw = self.fixture()
        packet = prepare(a, b, ma, mb, lambda label, file: raw[label])
        self.assertEqual(packet['records'], 1)
        row = packet['rows'][0]
        self.assertEqual(row['RegistryKey'], 'b')
        self.assertEqual(row['Title'], 'A source title')
        self.assertEqual(len(row['RetainedOccurrences']), 2)
        self.assertIn('custom="retained"', row['RegistryObjectXML'])
        self.assertIn('Keep unknown metadata', row['RegistryObjectXML'])
        for field in ['AffiliationConfirmed', 'BusinessRelationshipConfirmed',
                      'OriginalTransportBytesVerified', 'PerRecordVersionOrderVerified']:
            self.assertIs(row[field], False)
        self.assertIs(packet['native_admission'], False)

    def test_changed_bytes_or_incomplete_activity_generation_refused(self):
        a, b, ma, mb, raw = self.fixture()
        with self.assertRaises(ValueError): prepare(a, b, ma, mb, lambda label, file: raw[label] + b' ')
        b['activities'] = []
        with self.assertRaises(ValueError): prepare(a, b, ma, mb, lambda label, file: raw[label])
