"""Fictional index-only metadata checks. No live source, auth or native writes."""
from functools import partial
import hashlib
import unittest

from scripts.ppg_qh_directive_metadata import HEADERS, parse_index as read_index, reconcile_index as reconcile

ROOT = 'https://policy.example/system-governance/policies-standards'
INDEX = ROOT + '/health-service-directives'
parse_index = partial(read_index, directory_url=ROOT)
reconcile_index = partial(reconcile, directory_url=ROOT)


def row(identifier='qh-hsd-fictional', link='/fictional', title='Fictional directive'):
    first = f'<a href="{link}">{title}</a>' if link else title
    return '<tr>' + ''.join(f'<td>{v}</td>' for v in [first, 'Health Service Directive', identifier,
                                                      'Publisher-stated scope', 'Fictional topic']) + '</tr>'


def fixture(rows=None, extra=''):
    header = '<thead><tr>' + ''.join('<th>' + h + '</th>' for h in HEADERS) + '</tr></thead>'
    raw = ('<html><main><h1>Health service directives</h1><table>' + header + '<tbody>'
           + (row() if rows is None else rows) + '</tbody></table>' + extra + '</main></html>').encode()
    receipt = {'requestedURL': INDEX, 'finalURL': INDEX, 'status': 200,
               'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw),
               'observedAt': '2026-10-28T00:00:00Z', 'headers': {'Content-Type': 'text/html; charset=utf-8'}}
    return raw, receipt


class DirectiveMetadata(unittest.TestCase):
    def parse(self, rows=None, extra=''):
        return parse_index(*fixture(rows, extra))

    def test_each_index_field_has_exact_provenance_without_clinical_acceptance(self):
        result = self.parse()
        candidate = result['entries'][0]
        self.assertEqual(candidate['observedFields']['publisherStatedAppliesTo'], 'Publisher-stated scope')
        self.assertEqual(candidate['fieldEvidence']['documentNumber']['sourceSHA256'], result['sourceSHA256'])
        self.assertEqual(candidate['fieldEvidence']['topic']['locator'], 'table/tbody/tr[1]/td[5]')
        self.assertFalse(candidate['clinicalApplicabilityAccepted'])
        self.assertFalse(candidate['identityAccepted'])
        self.assertEqual(result['linkedDocumentRequests'], 0)

    def test_edition_dates_issuer_and_required_representation_are_not_inferred(self):
        candidate = self.parse(row('qh-hsd-2026-v2', '/2026/edition-2.pdf'))['entries'][0]
        for field in ['edition', 'editionKey', 'publicationDate', 'effectiveDate', 'reviewDate',
                      'withdrawalDate', 'publisherStatus', 'issuerIdentity', 'requiredRepresentations']:
            self.assertIsNone(candidate[field], field)

    def test_duplicate_identifiers_remain_two_distinct_held_observations(self):
        result = self.parse(row() + row(title='Different title'))
        self.assertEqual(result['entryCount'], 2)
        self.assertEqual(len({r['sourceEntryKey'] for r in result['entries']}), 2)
        self.assertTrue(all(r['metadataDisposition'] == 'held-duplicate-official-identifier' for r in result['entries']))

    def test_missing_identifier_is_not_a_publication_identity(self):
        candidate = self.parse(row(identifier=''))['entries'][0]
        self.assertEqual(candidate['metadataDisposition'], 'held-missing-official-identifier')
        self.assertIsNone(candidate['publicationKey'])

    def test_same_url_does_not_merge_distinct_identifiers(self):
        result = self.parse(row(identifier='one') + row(identifier='two'))
        self.assertEqual(len({r['sourceEntryKey'] for r in result['entries']}), 2)
        self.assertTrue(all(r['publicationKey'] is None for r in result['entries']))

    def test_missing_link_remains_visible(self):
        candidate = self.parse(row(link=None))['entries'][0]
        self.assertEqual(candidate['linkState'], 'missing-or-ambiguous-index-links')

    def test_foreign_or_credentialed_links_are_not_qualified(self):
        for link in ['https://unrelated.example/file', 'https://user' + '@' + 'policy.example/file']:
            with self.subTest(link=link):
                self.assertEqual(self.parse(row(link=link))['entries'][0]['linkState'], 'held-unqualified-link')

    def test_pagination_holds_collection_completeness(self):
        for extra in ['<a href="?pagenum=2">Next</a>', '<a href="/next" rel="next">Next</a>', '<div class="pager"></div>']:
            with self.subTest(extra=extra):
                self.assertFalse(self.parse(extra=extra)['capturedTableEnumerationComplete'])

    def test_byte_hash_mismatch_refused(self):
        raw, receipt = fixture()
        with self.assertRaisesRegex(ValueError, 'byte receipt'):
            parse_index(raw + b'changed', receipt)

    def test_redirect_or_wrong_content_type_refused(self):
        for field, value in [('status', 302), ('finalURL', INDEX + '/moved'), ('headers', {'Content-Type': 'application/pdf'})]:
            raw, receipt = fixture()
            receipt[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                parse_index(raw, receipt)

    def test_empty_changed_layout_and_multiple_bodies_refused(self):
        for change in ['empty', 'headers', 'bodies', 'columns']:
            raw, receipt = fixture(rows='' if change == 'empty' else None)
            if change == 'headers': raw = raw.replace(b'Document number', b'Changed header')
            if change == 'bodies': raw = raw.replace(b'</tbody>', b'</tbody><tbody>' + row('two').encode() + b'</tbody>')
            if change == 'columns': raw = raw.replace(b'<td>Fictional topic</td>', b'')
            receipt.update(sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))
            with self.subTest(change=change), self.assertRaises(ValueError):
                parse_index(raw, receipt)

    def test_truncated_page_refused_even_with_matching_receipt(self):
        raw, receipt = fixture()
        raw = raw.replace(b'</html>', b'')
        receipt.update(sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))
        with self.assertRaises(ValueError):
            parse_index(raw, receipt)

    def test_not_a_publisher_universe_or_reference_coverage_claim(self):
        result = self.parse()
        self.assertTrue(result['capturedTableEnumerationComplete'])
        self.assertFalse(result['completeQHPublicationUniverse'])
        self.assertIsNone(result['referenceScope']['inspectedReferences'])
        self.assertFalse(result['metadataMilestonePassed'])


class IndexRefresh(unittest.TestCase):
    def compare(self, current, **kwargs):
        before=fixture();raw,receipt=current
        return reconcile_index(*before,raw=raw,receipt=receipt,**kwargs)

    def test_unchanged_and_duplicate_snapshot_are_idempotent(self):
        a=self.compare(fixture());b=self.compare(fixture())
        self.assertEqual(a,b);self.assertEqual(a['state'],'unchanged');self.assertFalse(a['baselineAdvanced'])

    def test_failure_and_truncated_or_missing_pages_hold_baseline(self):
        failed=reconcile_index(*fixture(),failure={'requestedURL':INDEX,'status':403})
        self.assertEqual(failed['state'],'held-retrieval-failure')
        for current in [(None,None),(b'truncated',fixture()[1])]:
            result=self.compare(current);self.assertEqual(result['state'],'held-invalid-snapshot');self.assertFalse(result['baselineAdvanced'])

    def test_paging_and_out_of_order_snapshots_hold_baseline(self):
        self.assertEqual(self.compare(fixture(extra='<a href="?page=2">Next</a>'))['state'],'held-incomplete-snapshot')
        raw,receipt=fixture(row(title='Changed'));receipt['observedAt']='2026-10-27T00:00:00Z'
        self.assertEqual(self.compare((raw,receipt))['state'],'held-out-of-order-snapshot')

    def test_additions_removals_and_changed_links_are_only_review_leads(self):
        result=self.compare(fixture(row('qh-new')+row(link='/moved',title='Changed')))
        self.assertEqual({r['kind'] for r in result['reviewLeads']},{'addition-observed','observedFields-changed-review-only','observedLinks-changed-review-only'})
        removed=self.compare(fixture(row('qh-new')))
        self.assertIn('apparent-removal-not-withdrawal',{r['kind'] for r in removed['reviewLeads']})
        self.assertEqual(result['catalogueStatusChanges'],0);self.assertFalse(result['baselineAdvanced'])

    def test_same_url_changed_bytes_are_observations_without_edition_inference(self):
        result=self.compare(fixture(extra='<!-- changed publisher bytes -->'))
        self.assertEqual(result['state'],'changed-bytes-review-only');self.assertIsNotNone(result['candidateSnapshotSHA256'])
        self.assertFalse(result['identityEditionApplicabilityAccepted']);self.assertFalse(result['baselineAdvanced'])
