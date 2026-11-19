"""Fictional exact-host boundaries; no network or untracked callers."""
import unittest

from scripts.ppg_external_source_urls import official_source_url


class OfficialSources(unittest.TestCase):
    def test_exact_hosts_accepted(self):
        for host in ['www.safetyandquality.gov.au', 'www.health.qld.gov.au', 'www.careers.health.qld.gov.au',
                     'www.ahpra.gov.au', 'www.medicalboard.gov.au', 'meteor.aihw.gov.au']:
            for tail in ['/index', ':443/index']:
                url='https://'+host+tail
                self.assertEqual(official_source_url(url),url)

    def test_other_hosts_credentials_ports_fragments_and_normalization_refused(self):
        for url in ['http://www.health.qld.gov.au/a','https://health.qld.gov.au/a',
                    'https://www.health.qld.gov.au.evil.example/a','https://user' + '@' + 'www.health.qld.gov.au/a',
                    'https://www.health.qld.gov.au:444/a','https://www.health.qld.gov.au/a#x',
                    ' https://www.health.qld.gov.au/a','https://www.health.qld.gov.au/a b',
                    'https://www.health.qld.gov.au/\nfoo','https://www.health.qld.gov.au\\foo']:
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


class OfficialPublicationOrigins(unittest.TestCase):
    def test_qualified_publishers_preserve_exact_paths_and_queries(self):
        # Origins are explicit; no suffix, redirect or arbitrary subdomain trust.
        for host in ('www.safetyandquality.gov.au', 'meteor.aihw.gov.au',
                     'www.health.qld.gov.au', 'www.careers.health.qld.gov.au',
                     'www.ahpra.gov.au', 'www.medicalboard.gov.au'):
            url = 'https://' + host + '/documents/fictional.pdf?record=EXAMPLE%2F1&v=2'
            with self.subTest(host=host):
                self.assertEqual(official_source_url(url), url)

    def test_unqualified_and_ambiguous_origins_are_refused(self):
        for url in ('https://www.careers.health.qld.gov.au.evil.test/file.pdf',
                    'https://unqualified.health.qld.gov.au/file.pdf',
                    'https://user' + '@' + 'www.careers.health.qld.gov.au/file.pdf',
                    'https://www.careers.health.qld.gov.au:444/file.pdf',
                    'http://www.careers.health.qld.gov.au/file.pdf',
                    'https://www.careers.health.qld.gov.au/file.pdf#fragment',
                    'https://www.careers.health.qld.gov.au/file.pdf ',
                    'https://www.careers.health.qld.gov.au/\tfile.pdf',
                    'https://www.careers.health.qld.gov.au/\x7ffile.pdf',
                    'https://www.careers.health.qld.gov.au/\\file.pdf'):
            with self.subTest(url=url), self.assertRaises(ValueError):
                official_source_url(url)
        for value in (None, 1):
            with self.subTest(value=value), self.assertRaises(ValueError):
                official_source_url(value)
