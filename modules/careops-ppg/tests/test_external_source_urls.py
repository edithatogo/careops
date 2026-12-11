"""Fictional exact-host boundaries; no network or untracked callers."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.ppg_external_source_urls import official_source_url


class OfficialSourceProfile(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        profile = Path(folder.name) / 'official-sources.json'
        profile.write_text(json.dumps({'schemaVersion': 1,
                                       'officialHosts': ['www.policy.example', 'careers.policy.example']}))
        self.enterContext(patch.dict(os.environ, {'PPG_OFFICIAL_SOURCE_PROFILE': str(profile)}))


class OfficialSources(OfficialSourceProfile):
    def test_deployment_origin_requires_explicit_profile(self):
        with patch.dict(os.environ, {'PPG_OFFICIAL_SOURCE_PROFILE': ''}):
            with self.assertRaisesRegex(ValueError, 'Official HTTPS'):
                official_source_url('https://www.policy.example/a')
            self.assertEqual(official_source_url('https://www.safetyandquality.gov.au/a'),
                             'https://www.safetyandquality.gov.au/a')

    def test_invalid_profile_denies_wildcards(self):
        profile = Path(os.environ['PPG_OFFICIAL_SOURCE_PROFILE'])
        profile.write_text(json.dumps({'schemaVersion': 1, 'officialHosts': ['*.policy.example']}))
        with self.assertRaisesRegex(ValueError, 'Exact unique DNS hosts'):
            official_source_url('https://www.policy.example/a')

    def test_exact_hosts_accepted(self):
        for host in ['www.safetyandquality.gov.au', 'www.policy.example', 'careers.policy.example',
                     'www.ahpra.gov.au', 'www.medicalboard.gov.au', 'meteor.aihw.gov.au']:
            for tail in ['/index', ':443/index']:
                url='https://'+host+tail
                self.assertEqual(official_source_url(url),url)

    def test_other_hosts_credentials_ports_fragments_and_normalization_refused(self):
        for url in ['http://www.policy.example/a','https://policy.example/a',
                    'https://www.policy.example.evil.example/a','https://user' + '@' + 'www.policy.example/a',
                    'https://www.policy.example:444/a','https://www.policy.example/a#x',
                    ' https://www.policy.example/a','https://www.policy.example/a b',
                    'https://www.policy.example/\nfoo','https://www.policy.example\\foo']:
            with self.subTest(url=url), self.assertRaises(ValueError): official_source_url(url)

    def test_other_boards_are_not_qualified_by_domain_suffix_or_directory_membership(self):
        for url in ['https://www.dentalboard.gov.au/index','https://evil.medicalboard.gov.au/a',
                    'https://www.ahpra.gov.au.evil.example/a','https://user@www.medicalboard.gov.au/a']:
            with self.subTest(url=url), self.assertRaises(ValueError): official_source_url(url)

    def test_opaque_document_query_is_preserved_without_claiming_identity(self):
        a='https://www.ahpra.gov.au/documents/default.aspx?record=fictional-A&dbid=AP'
        b='https://www.ahpra.gov.au/documents/default.aspx?record=fictional-B&dbid=AP'
        self.assertEqual(official_source_url(a),a)
        self.assertEqual(official_source_url(b),b)
        self.assertNotEqual(a,b)


class OfficialPublicationOrigins(OfficialSourceProfile):
    def test_qualified_publishers_preserve_exact_paths_and_queries(self):
        # Origins are explicit; no suffix, redirect or arbitrary subdomain trust.
        for host in ('www.safetyandquality.gov.au', 'meteor.aihw.gov.au',
                     'www.policy.example', 'careers.policy.example',
                     'www.ahpra.gov.au', 'www.medicalboard.gov.au'):
            url = 'https://' + host + '/documents/fictional.pdf?record=EXAMPLE%2F1&v=2'
            with self.subTest(host=host):
                self.assertEqual(official_source_url(url), url)

    def test_unqualified_and_ambiguous_origins_are_refused(self):
        for url in ('https://careers.policy.example.evil.test/file.pdf',
                    'https://unqualified.policy.example/file.pdf',
                    'https://user' + '@' + 'careers.policy.example/file.pdf',
                    'https://careers.policy.example:444/file.pdf',
                    'http://careers.policy.example/file.pdf',
                    'https://careers.policy.example/file.pdf#fragment',
                    'https://careers.policy.example/file.pdf ',
                    'https://careers.policy.example/\tfile.pdf',
                    'https://careers.policy.example/\x7ffile.pdf',
                    'https://careers.policy.example/\\file.pdf'):
            with self.subTest(url=url), self.assertRaises(ValueError):
                official_source_url(url)
        for value in (None, 1):
            with self.subTest(value=value), self.assertRaises(ValueError):
                official_source_url(value)
