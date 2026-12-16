# SPDX-License-Identifier: Apache-2.0
import base64
import json
import unittest
import zlib

from scripts.prepare_publication_generation_reader import (
    packed,
    pubmed,
    prepare,
    append_registered_pubmed,
    unfreeze_publication_membership,
)
from scripts.deploy_report_definition import fingerprint


XML = b'''<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>123</PMID><Article><ArticleTitle>A <i>mixed</i> title</ArticleTitle><Journal><Title>Journal</Title><JournalIssue><PubDate><Year>2026</Year></PubDate></JournalIssue></Journal><AuthorList><Author><LastName>Example</LastName><ForeName>A</ForeName></Author></AuthorList></Article></MedlineCitation><PubmedData><ArticleIdList><ArticleId IdType="doi">10.1/own</ArticleId></ArticleIdList><ReferenceList><Reference><ArticleIdList><ArticleId IdType="doi">10.1/cited</ArticleId></ArticleIdList></Reference></ReferenceList></PubmedData></PubmedArticle></PubmedArticleSet>'''


class FrozenPubMedGeneration(unittest.TestCase):
    def setUp(self):
        self.manifest = dict(format='rims-pubmed-full-hedge-commit-v1', complete=True, source='pubmed', count=1, pmids=['123'], files=[dict(file='pmid-123.xml', ids=['123'])], run='test', archive_folder='/Documents/CHHHS Research System - DEV/01 Source archive/pubmed-acquisition-test')

    def test_complete_metadata_and_own_identifier_only(self):
        value = pubmed(self.manifest, {'pmid-123.xml': XML})
        self.assertEqual(value['rows'][0]['Title'], 'A mixed title')
        self.assertEqual(value['rows'][0]['DOI'], '10.1/own')
        self.assertIn('10.1/cited', value['metadata'][0]['MetadataJSON'])
        self.assertIn('mixed', value['metadata'][0]['MetadataJSON'])

    def test_inventory_and_membership_fail_closed(self):
        with self.assertRaises(ValueError):
            pubmed(self.manifest, {})
        self.manifest['files'][0]['ids'] = ['456']
        with self.assertRaises(ValueError):
            pubmed(self.manifest, {'pmid-123.xml': XML})

    def test_duplicate_identity_and_entities_are_rejected(self):
        self.manifest['pmids'] = ['123', '123']; self.manifest['count'] = 2
        with self.assertRaises(ValueError):
            pubmed(self.manifest, {'pmid-123.xml': XML})
        self.setUp()
        with self.assertRaises(ValueError):
            pubmed(self.manifest, {'pmid-123.xml': b'<!ENTITY x "unsafe">' + XML})

    def test_compressed_literal_roundtrip_preserves_unicode_and_long_text(self):
        value = [{'text': 'é # "\n' * 30000}]
        expression = packed(value)
        chunks = expression.split('Text.Combine({', 1)[1].split('})', 1)[0]
        encoded = ''.join(json.loads('[' + chunks + ']'))
        self.assertEqual(json.loads(zlib.decompress(base64.b64decode(encoded), -15)), value)

    def test_native_candidate_preserves_unselected_parts_and_target(self):
        site = 'https://example.sharepoint.com/personal/owner'
        def part(path, text):
            return dict(path=path, payload=base64.b64encode(text.encode()).decode(), payloadType='InlineBase64')
        table = 'table NAME\n\tcolumn PMID\n\t\tdataType: string\n\tpartition NAME = m\n\t\tmode: import\n\t\tsource = Old\n'
        model = {'definition': {'parts': [
            part('definition/expressions.tmdl', 'expression RetainedArchiveFiles = SharePoint.Contents("'+site+'")\nexpression RetainedPubMedFullMetadata = Old\nexpression Untouched = 1\n'),
            part('definition/tables/RetainedPubMedPublications.tmdl', table.replace('NAME','RetainedPubMedPublications')),
            part('definition/tables/RetainedDoraPublications.tmdl', table.replace('NAME','RetainedDoraPublications')),
            part('definition/tables/Publication.tmdl','canonical and reviewed metadata preimage'),
        ]}}
        dm = dict(format='rims-dora-publication-raw-commit-v1', complete=True, source='dora', count=1, keys=['7'], record_files=[dict(key='7',name='handle-1-7.html',saved_readback_equal=True)], run='test', archive_folder='/Documents/CHHHS Research System - DEV/01 Source archive/dora-publications-test')
        kwargs = dict(expected_sha256=fingerprint(model), pubmed_manifest=self.manifest, xml_files={'pmid-123.xml':XML}, prior_pubmed=[{'RetainedPubMedPublications[PMID]':'123'}], dora_manifest=dm, site=site)
        result, receipt = prepare(model, **kwargs)
        self.assertEqual(result['definition']['parts'][-1],model['definition']['parts'][-1])
        self.assertFalse(receipt['canonical_metadata_overwrite'])
        self.assertFalse(receipt['relationship_generation_changed'])
        source = '\n'.join(base64.b64decode(p['payload']).decode() for p in result['definition']['parts'])
        self.assertNotIn('Web.Contents', source)
        self.assertIn('Xml.Document(Read(F[file]))', source)
        self.assertIn('Html.Table(HTML', source)
        with self.assertRaises(ValueError):
            prepare(model, **dict(kwargs,site=site+'-different'))
        with self.assertRaises(ValueError):
            prepare(model, **dict(kwargs,expected_sha256='0'*64))

    def test_append_requires_exact_registered_identity_and_preserves_old_values(self):
        def part(path,text):
            return dict(path=path,payload=base64.b64encode(text.encode()).decode(),payloadType='InlineBase64')
        old={'CanonicalKey':'PMID:456','PMID':'456','Title':'Existing human text','PublicationDate':None,'OnlineDate':None,'RefreshedAtUTC':None}
        schema='\n'.join('    '+n+' = nullable '+('date' if n in {'PublicationDate','OnlineDate'} else 'datetime' if n=='RefreshedAtUTC' else 'text') for n in old)
        model={'definition':{'parts':[
            part('definition/expressions.tmdl','expression CanonicalPublications =\n let PublicationType = type table [\n'+schema+'\n], Result=1 in Result'),
            part('definition/tables/Publication.tmdl','table Publication\n\tpartition Publication = m\n\t\tsource =\n\t\t\tCanonical = Table.Buffer(CanonicalPublications[Publications]),\n\t\t\tExpectedKeys = {"PMID:456"},\n'),
            part('definition/tables/ProjectOutputBridge.tmdl','confirmed relationships unchanged'),
        ]}}
        registry=[dict(field_1='pubmed:123',field_2='PMID:123',field_10='123')]
        kwargs=dict(expected_sha256=fingerprint(model),publications=[old],pmids=['123'],registry=registry,promoted_pubmed=[dict(old,PMID='123',Title='New source title')])
        result,receipt=append_registered_pubmed(model,**kwargs)
        self.assertEqual(result['definition']['parts'][0],model['definition']['parts'][0])
        self.assertEqual(result['definition']['parts'][2],model['definition']['parts'][2])
        self.assertEqual(receipt['expected_count'],2)
        self.assertTrue(receipt['existing_source_fields_preserved'])
        text=base64.b64decode(result['definition']['parts'][1]['payload']).decode()
        chunks=text.split('Text.Combine({',1)[1].split('})',1)[0]
        frozen=json.loads(zlib.decompress(base64.b64decode(''.join(json.loads('['+chunks+']'))),-15))
        self.assertEqual(frozen,[old])
        with self.assertRaises(ValueError):
            append_registered_pubmed(model,**dict(kwargs,registry=registry+registry))
        with self.assertRaises(ValueError):
            append_registered_pubmed(model,**dict(kwargs,registry=[dict(registry[0],field_2='PMID:999')]))


class UnfreezePublicationMembershipTests(unittest.TestCase):
    def _part(self, path, text):
        return dict(path=path, payload=base64.b64encode(text.encode()).decode(), payloadType='InlineBase64')

    def _model(self):
        pub_tmdl = (
            'table Publication\n'
            '\tpartition Publication = m\n'
            '\t\tmode: import\n'
            '\t\tsource =\n'
            '\t\t\tlet\n'
            '\t\t\t\tCanonical = Table.Buffer(CanonicalPublications[Publications]),\n'
            '\t\t\t\tExpectedKeys = {"DORA:https://example.org/1", "PMID:123"},\n'
            '\t\t\t\tActualKeys = Canonical[CanonicalKey],\n'
            '\t\t\t\tFrozen = if List.Count(ActualKeys) = List.Count(ExpectedKeys)\n'
            '\t\t\t\t\tand List.Count(List.Distinct(ActualKeys)) = List.Count(ActualKeys)\n'
            '\t\t\t\t\tand List.IsEmpty(List.Difference(ActualKeys, ExpectedKeys))\n'
            '\t\t\t\t\tand List.IsEmpty(List.Difference(ExpectedKeys, ActualKeys)) then Canonical\n'
            '\t\t\t\t\telse error "Canonical membership changed; reconcile source generation before enrichment.",\n'
            '\t\t\t\tProject = (Registry as table, Canonical as table) =>\n'
            '\t\t\t\t\tlet\n'
            '\t\t\t\t\t\tExactUniverse = Table.RowCount(Matched) = List.Count(CanonicalKeys)\n'
            '\t\t\t\t\t\t\tand List.Count(List.Distinct(Matched[TypedKey])) = List.Count(CanonicalKeys),\n'
            '\t\t\t\t\t\tGuarded = if not UniqueRegisteredKeys then error "Duplicate"\n'
            '\t\t\t\t\t\t\telse if not ExactUniverse then error "Incomplete or ambiguous canonical analytics crosswalk."\n'
            '\t\t\t\t\t\t\telse Matched,\n'
            '\t\t\t\t\t\tDiagnostics = [RawRows = Table.RowCount(Buffered), CanonicalRows = Table.RowCount(Rows),\n'
            '\t\t\t\t\t\t\tAltersCanonicalMembership = false]\n'
            '\t\t\t\t\tin [Rows = Rows, Diagnostics = Diagnostics]\n'
            '\t\t\tin\n'
            '\t\t\t\tProject(Registry, Frozen)\n'
        )
        model_tmdl = 'model Model\n\tculture: en-AU\n\nref table Publication\n\nref cultureInfo en-US\n'
        return {'definition': {'parts': [
            self._part('definition/model.tmdl', model_tmdl),
            self._part('definition/tables/Publication.tmdl', pub_tmdl),
            self._part('definition/tables/ProjectOutputBridge.tmdl', 'confirmed relationships unchanged'),
        ]}}

    def test_unfreeze_removes_expected_keys_and_adds_audit_table(self):
        model = self._model()
        frozen = json.dumps(model, sort_keys=True)
        result, receipt = unfreeze_publication_membership(model, expected_sha256=fingerprint(model))
        self.assertEqual(json.dumps(model, sort_keys=True), frozen)
        self.assertEqual(receipt['removed_expected_keys_count'], 2)
        self.assertTrue(receipt['strict_exact_universe_relaxed'])
        self.assertTrue(receipt['duplicate_guard_preserved'])
        self.assertEqual(receipt['audit_table'], 'PublicationMembershipAudit')
        self.assertFalse(receipt['native_acceptance'])

        parts = {p['path']: base64.b64decode(p['payload']).decode() for p in result['definition']['parts']}
        self.assertEqual(parts['definition/tables/ProjectOutputBridge.tmdl'], 'confirmed relationships unchanged')
        pub = parts['definition/tables/Publication.tmdl']
        self.assertNotIn('ExpectedKeys', pub)
        self.assertNotIn('Canonical membership changed', pub)
        self.assertIn('List.Count(List.Distinct(ActualKeys)) = List.Count(ActualKeys)', pub)
        self.assertIn('UniqueMatchedKeys = List.Count(List.Distinct(Matched[TypedKey])) = Table.RowCount(Matched)', pub)
        self.assertIn('else if not UniqueMatchedKeys then error "Ambiguous canonical analytics crosswalk."', pub)
        self.assertIn('UnmatchedCanonicalRows = List.Count(CanonicalKeys) - Table.RowCount(Rows)', pub)

        self.assertIn('definition/tables/PublicationMembershipAudit.tmdl', parts)
        audit_tmdl = parts['definition/tables/PublicationMembershipAudit.tmdl']
        self.assertIn('table PublicationMembershipAudit', audit_tmdl)
        self.assertIn("measure 'Unmatched Canonical Publications'", audit_tmdl)
        self.assertIn('ref table PublicationMembershipAudit', parts['definition/model.tmdl'])

    def test_unfreeze_rejects_bad_sha_missing_table_or_missing_guard(self):
        model = self._model()
        with self.assertRaises(ValueError):
            unfreeze_publication_membership(model, expected_sha256='0' * 64)
        no_pub = {'definition': {'parts': [self._part('definition/model.tmdl', 'model Model\n')]}}
        with self.assertRaises(ValueError):
            unfreeze_publication_membership(no_pub, expected_sha256=fingerprint(no_pub))
        no_guard = {'definition': {'parts': [
            self._part('definition/model.tmdl', 'model Model\nref table Publication\n'),
            self._part('definition/tables/Publication.tmdl', 'table Publication\n\tpartition Publication = m\n\t\tsource = Canonical\n'),
        ]}}
        with self.assertRaises(ValueError):
            unfreeze_publication_membership(no_guard, expected_sha256=fingerprint(no_guard))


if __name__ == '__main__':
    unittest.main()
