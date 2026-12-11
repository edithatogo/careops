# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
from copy import deepcopy
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import registry_rims_links as links


class RegistryRimsLinkTests(unittest.TestCase):
    def setUp(self):
        self.pilot = {'item': {'data': {'results': [
            {'Id': 1, 'RegistrySourceID': 'arcr-10', 'ARCRName': 'Fictional Registry', 'ARCRAbbreviation': 'FR'},
            {'Id': 2, 'RegistrySourceID': 'arcr-10', 'ARCRName': 'Fictional Registry', 'ARCRAbbreviation': 'FR'},
        ]}}}
        self.dora = {'value': [{'Id': 8, 'DORAActivityKey': 'dora-activity:resource:5', 'DORAResourceID': 'resource',
                                 'DORARecordID': 5, 'Full_x0020_Project_x0020_Title': 'Fictional study',
                                 'Project_x0020_Description': 'Uses fictional registry', 'Project_x0020_ID': '123'}]}
        self.studies = {'value': [{'Id': 9, 'SourceKey': 'anzctr:ACTRN12345678901234', 'RegistryID': 'ACTRN12345678901234',
                                   'FullStudyTitle': 'FR research registry', 'SourceURL': 'https://www.anzctr.org.au/example'}]}
        self.candidates = {'candidates': [{'resourceId': 'resource', 'sourceRow': 5, 'registryCandidates': ['10'],
                                            'title': 'Fictional study', 'description': 'Uses fictional registry', 'projectId': '123'}]}
        self.forms = {'lists': [{'kind': k, 'id': k, 'forms': [{'FormType': 4, 'ServerRelativeUrl': f'/personal/example/{k}/DispForm.aspx',
                              '__metadata': {'id': f"https://example.sharepoint.com/personal/example/_api/Web/Lists(guid'{k}')/Forms(1)"}}]}
                                for k in ('dora', 'anzctr')]}
        self.packet = {'schema': 'careops.registry-rims-review/1', 'reviewScope': 'source identity and stated relationship only',
                       'reviewer': 'Fictional reviewer', 'reviewedAt': '2026-12-08T12:00:00+10:00', 'reviews': [
                           {'registryKey': 'arcr-10', 'kind': 'dora', 'rimsKey': 'dora-activity:resource:5', 'rimsItemId': 8,
                            'relation': 'study_uses_registry_data', 'basis': 'The fictional source says it uses the registry.'},
                           {'registryKey': 'arcr-10', 'kind': 'anzctr', 'rimsKey': 'anzctr:ACTRN12345678901234', 'rimsItemId': 9,
                            'relation': 'registry_study', 'basis': 'The fictional registration names the registry.'}]}
        self.anzctr_html = 'ACTRN12345678901234 FR'

    def build(self):
        return links.build(self.packet, self.pilot, self.dora, self.studies, self.candidates, self.forms, self.anzctr_html)

    def test_two_sources_multi_site_and_no_authorisation_inference(self):
        result = self.build()
        self.assertEqual(len(result['links']), 2)
        self.assertTrue(all(x['linkScope'] == 'registry' for x in result['links']))
        self.assertTrue(all('registrySiteItemIds' not in x for x in result['links']))
        self.assertTrue(all(x['localSiteAuthorisation'] == 'not assessed' for x in result['links']))
        self.assertIn('does not establish participation', result['warning'])
        self.assertIn('ID=9', result['links'][0]['rimsUrl'])

    def test_source_content_drift_refuses_review(self):
        self.dora['value'][0]['Project_x0020_Description'] = 'changed'
        with self.assertRaisesRegex(ValueError, 'source evidence'):
            self.build()

    def test_sharepoint_integral_number_and_fractional_identity(self):
        self.dora['value'][0]['DORARecordID'] = 5.0
        self.assertEqual(len(self.build()['links']), 2)
        self.dora['value'][0]['DORARecordID'] = 5.5
        with self.assertRaisesRegex(ValueError, 'positive integer'):
            self.build()

    def test_exact_target_identity_and_registration_required(self):
        self.packet['reviews'][0]['rimsItemId'] = 99
        with self.assertRaisesRegex(ValueError, 'target identity'):
            self.build()
        self.packet['reviews'][0]['rimsItemId'] = 8
        self.anzctr_html = 'FR without registration'
        with self.assertRaisesRegex(ValueError, 'ANZCTR evidence'):
            self.build()

    def test_duplicate_or_orphan_registry_refused(self):
        self.packet['reviews'].append(deepcopy(self.packet['reviews'][0]))
        with self.assertRaisesRegex(ValueError, 'Duplicate reviewed'):
            self.build()
        self.packet['reviews'].pop()
        self.packet['reviews'][0]['registryKey'] = 'arcr-unknown'
        with self.assertRaisesRegex(ValueError, 'Unknown registry'):
            self.build()

    def test_no_site_approval_field_or_unsupported_relation(self):
        self.packet['reviews'][0]['siteAuthorised'] = True
        with self.assertRaisesRegex(ValueError, 'source-only contract'):
            self.build()
        del self.packet['reviews'][0]['siteAuthorised']
        self.packet['reviews'][0]['relation'] = 'local_approval'
        with self.assertRaisesRegex(ValueError, 'Unsupported'):
            self.build()

    def test_unreviewed_candidate_does_not_become_a_link(self):
        other = deepcopy(self.candidates['candidates'][0])
        other['sourceRow'] = 6
        self.candidates['candidates'].append(other)
        self.assertEqual(len(self.build()['links']), 2)

    def test_logical_rows_are_stable_and_do_not_record_site_authorisation(self):
        result = self.build()
        pins = {'candidates': 'a' * 64, 'anzctr': 'b' * 64}
        rows = links.logical_rows(result, pins)
        self.assertEqual(rows, links.logical_rows(result, pins))
        self.assertEqual(len({r['LinkKey'] for r in rows}), 2)
        self.assertTrue(all(r['RecordState'] == 'source_reviewed' for r in rows))
        self.assertTrue(all(not any('authoris' in field.lower() or 'approv' in field.lower() for field in r) for r in rows))
        self.assertEqual({r['EvidenceSHA256'] for r in rows}, set(pins.values()))
        with self.assertRaisesRegex(ValueError, 'evidence hash'):
            links.logical_rows(result, {'candidates': 'invalid', 'anzctr': 'b' * 64})

    def test_review_scope_cannot_claim_site_approval(self):
        self.packet['reviewScope'] = 'local site authorisation'
        with self.assertRaisesRegex(ValueError, 'scope must exclude'):
            self.build()

    def test_ambiguous_form_or_source_url_refused(self):
        self.forms['lists'][0]['forms'].append(deepcopy(self.forms['lists'][0]['forms'][0]))
        with self.assertRaisesRegex(ValueError, 'unambiguous'):
            self.build()
        self.forms['lists'][0]['forms'].pop()
        self.studies['value'][0]['SourceURL'] = 'https://www.anzctr.org.au.evil.test/example'
        with self.assertRaisesRegex(ValueError, 'host differs'):
            self.build()


if __name__ == '__main__':
    unittest.main()
