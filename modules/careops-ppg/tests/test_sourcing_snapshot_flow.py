"""Offline source scope, exact binding and continuation guards; no native calls."""
import copy
import hashlib
import base64
import unittest
from uuid import UUID

from scripts.ppg_sourcing_snapshot_flow import build, validate, _names, verify_observation
from tests.test_integrated_acquisition import runtime
from tests.test_url_acquisition_qualification import profile, nodes
from tests.test_source_discovery import sitemap


def sources():
    result = []
    for i, kind in enumerate(('rss', 'sitemap-index', 'sitemap-urlset', 'html')):
        p = profile()
        p.update(qualificationId=str(UUID(int=i + 1)), sourceKey='fictional-' + kind,
                 sourceURL='https://publisher.example/' + kind)
        result.append({'kind': kind, 'profile': p})
    return result


class SnapshotFlowTests(unittest.TestCase):
    def test_all_cases_have_unique_action_labels_and_exact_static_selection(self):
        s, r = sources(), runtime(); old = copy.deepcopy((s, r))
        f = build(s, r); self.assertEqual(validate(f, s, r), [])
        self.assertEqual((s, r), old)
        labels = _names(f['properties']['definition']['actions'])
        self.assertEqual(len(labels), len(set(labels)))
        trigger = f['properties']['definition']['triggers']['manual']
        self.assertEqual(trigger['kind'], 'Button')
        self.assertEqual(set(trigger['inputs']['schema']['properties']['sourceKey']['enum']),
                         {'discovery-cohort'})
        ops = [n for n in nodes(f) if n['type'] == 'OpenApiConnection']
        self.assertTrue(all(n['inputs']['retryPolicy'] == {'type': 'none'} for n in ops))
        uploads = [n for n in ops if n['inputs']['host']['operationId'] == 'CopyFile']
        self.assertEqual(len(uploads), 4)
        self.assertTrue(all(n['inputs']['parameters']['overwrite'] is False for n in uploads))

    def test_cross_case_action_references_remain_within_the_selected_case(self):
        f = build(sources(), runtime())
        cases = {k:v for k,v in f['properties']['definition']['actions'].items() if k.startswith('Cohort_source_')}
        for number, case in enumerate(cases.values()):
            import json
            text = json.dumps(case)
            for other in range(4):
                if other != number:
                    self.assertNotIn(f'S{other:02d}_', text)
            self.assertNotIn("body('Read_content')", text)
            self.assertNotIn("outputs('Report_integrated_candidate')", text)

    def test_native_annotation_is_the_only_ignored_definition_change(self):
        s, r = sources(), runtime(); f = build(s, r)
        for n in nodes(f):
            if n['type'] == 'OpenApiConnection':
                n['inputs']['authentication'] = "@parameters('$authentication')"
        self.assertEqual(validate(f, s, r), [])
        next(n for n in nodes(f) if n['type'] == 'OpenApiConnection')['inputs']['authentication'] = 'unknown'
        self.assertTrue(validate(f, s, r))

    def test_mutated_pins_scope_script_and_alerts_refuse(self):
        s, r = sources(), runtime()
        for key in ('url', 'script', 'retry', 'alerts', 'state', 'unknown'):
            f = build(s, r)
            if key == 'url':
                n = next(n for n in nodes(f) if n['type'] == 'OpenApiConnection' and n['inputs']['host']['operationId'] == 'CopyFile')
                n['inputs']['parameters']['source'] = 'https://other.example/file'
            elif key == 'script':
                n = next(n for n in nodes(f) if n['type'] == 'OpenApiConnection' and n['inputs']['host']['operationId'] == 'RunScriptProdV2')
                n['inputs']['parameters']['scriptId'] = 'unknown'
            elif key == 'retry':
                next(n for n in nodes(f) if n['type'] == 'OpenApiConnection')['inputs']['retryPolicy'] = {'type': 'fixed'}
            elif key == 'alerts': f['properties']['flowFailureAlertSubscribed'] = True
            elif key == 'state': f['properties']['state'] = 'Started'
            else: f['properties']['definition']['actions']['Unreviewed'] = {'type': 'Workflow', 'runAfter': {}}
            with self.subTest(key=key): self.assertTrue(validate(f, s, r))
        for bad in (None, {}, {'properties': {}}):
            self.assertTrue(validate(bad, s, r))

    def test_xml_declaration_and_shape_guards_precede_results(self):
        f = build(sources(), runtime())
        cases = {k:v for k,v in f['properties']['definition']['actions'].items() if k.startswith('Cohort_source_')}
        for i, case in enumerate(list(cases.values())[:3]):
            a = case['actions']; prefix = f'S{i:02d}_'
            self.assertIn('<!DOCTYPE', a[prefix + 'Require_safe_XML']['expression'])
            self.assertIn('<!ENTITY', a[prefix + 'Require_safe_XML']['expression'])
            self.assertEqual(a[prefix + 'Discovery_result']['runAfter'], {prefix + 'Require_XML_shape': ['Succeeded']})
            self.assertFalse(a[prefix + 'Discovery_result']['inputs']['checkpointAdvanced'])

    def test_duplicate_sources_paths_and_runtime_mismatch_refuse(self):
        s = sources()
        for item in (s + [s[0]], [], s * 5):
            with self.assertRaises(ValueError): build(item, runtime())
        s[1]['profile']['qualificationId'] = s[0]['profile']['qualificationId']
        with self.assertRaises(ValueError): build(s, runtime())

    def test_changed_xml_digest_is_a_discovery_observation_with_all_other_guards(self):
        s=sources()[:3]
        for row in s:row['digestPolicy']='observe-changes'
        f=build(s,runtime());self.assertEqual(validate(f,s,runtime()),[])
        cases={k:v for k,v in f['properties']['definition']['actions'].items() if k.startswith('Cohort_source_')}
        for i,case in enumerate(cases.values()):
            a=case['actions'];prefix=f'S{i:02d}_';text=str(a)
            self.assertIn('Observe_digest_characters',text)
            self.assertIn('Metadata_after_hash',text)
            self.assertIn("['sourceProvenanceAuthenticated'],false",text)
            self.assertFalse(a[prefix+'Discovery_result']['inputs']['editionChangeInferred'])
            self.assertEqual(a[prefix+'Discovery_result']['inputs']['digestPolicy'],'observe-changes')
        s=sources();s[-1]['digestPolicy']='observe-changes'
        with self.assertRaises(ValueError):build(s,runtime())


class SnapshotObservationTests(unittest.TestCase):
    def fixture(self):
        raw=sitemap('urlset',['https://publisher.example/item']);p=profile();p.update(
            sourceURL='https://publisher.example/map.xml',expectedBytes=len(raw),
            expectedSHA256=hashlib.sha256(b'older reference').hexdigest())
        source={'kind':'sitemap-urlset','digestPolicy':'observe-changes','profile':p};r=runtime()
        digest=hashlib.sha256(raw).hexdigest();path=p['stagingRoot']+'/'+p['qualificationId']+'.captured'
        pin={'Id':'fictional-file','ETag':'fictional-etag','Size':len(raw),'IsFolder':False,'Path':path}
        hashed={'kind':'ppg-supplied-byte-hash-result-v1','qualificationId':p['qualificationId'],
            'sourceKey':p['sourceKey'],'actualBytes':len(raw),'actualSHA256':digest,'expectedSHA256':p['expectedSHA256'],
            'integrityMatches':False,'sourceProvenanceAuthenticated':False,'nativeAcquisitionQualified':False}
        transport={'sourceKey':p['sourceKey'],'qualificationId':p['qualificationId'],
            'frameworkEditionId':p['frameworkEditionId'],'metadataSnapshotStable':True,
            'requestedSourceURL':p['sourceURL'],'stagingPath':path,'expectedRawSHA256':p['expectedSHA256'],
            'finalSourceURL':None,'actualRawSHA256':None,'content':{'$content':base64.b64encode(raw).decode()},
            'metadataBefore':copy.deepcopy(pin),'metadataAfter':copy.deepcopy(pin)}
        for k in ('redirectsVerified','byteIntegrityVerified','representationVerified','checkpointAdvanced',
                  'nativeAcquisitionQualified','clinicalApplicabilityAccepted','notificationsEnabled'):transport[k]=False
        acquired={'kind':'ppg-integrated-transport-hash-observation-v1','transport':transport,'hashResult':hashed,
            'metadataAfterHash':copy.deepcopy(pin),'scriptPackageSHA256':r['scriptPackageSHA256'],
            'runtimeSourceSHA256':r['runtimeSourceSHA256'],'associationPersisted':False,'checkpointAdvanced':False,
            'fullAcquisitionQualified':False,'clinicalApplicabilityAccepted':False}
        report={'kind':'ppg-native-discovery-snapshot-v1','sourceKind':source['kind'],'sourceKey':p['sourceKey'],
            'sourceURL':p['sourceURL'],'rootCount':1,'entryCount':1,
            'observations':{'loc':['https://publisher.example/item'],'lastmod':['publisher-raw-date']},
            'acquisition':acquired,'catalogueWrites':0,'checkpointAdvanced':False,'fullAcquisitionQualified':False,
            'clinicalApplicabilityAccepted':False,'digestPolicy':'observe-changes',
            'referenceComparison':'differs-from-reference','editionChangeInferred':False}
        return source,r,report,raw

    def test_changed_reference_digest_keeps_exact_hash_projection_and_false_authority(self):
        s,r,report,raw=self.fixture();proof=verify_observation(s,r,report,raw)
        self.assertTrue(proof['rawBytesAndHashAgree']);self.assertTrue(proof['XMLProjectionExact'])
        self.assertFalse(proof['referenceMatches']);self.assertFalse(proof['editionChangeInferred'])
        self.assertFalse(proof['nativeProvenanceAuthenticated'])

    def test_hash_source_metadata_projection_and_false_flag_splices_refuse(self):
        for kind in ('hash','metadata','projection','flag','boolean-count','reference'):
            s,r,report,raw=self.fixture()
            if kind=='hash':report['acquisition']['hashResult']['actualSHA256']='0'*64
            elif kind=='metadata':report['acquisition']['metadataAfterHash']['ETag']='edited'
            elif kind=='projection':report['observations']['loc']=['https://other.example/forged']
            elif kind=='flag':report['acquisition']['hashResult']['sourceProvenanceAuthenticated']=0
            elif kind=='boolean-count':report['rootCount']=True
            else:report['referenceComparison']='matches-reference'
            with self.subTest(kind=kind),self.assertRaises(ValueError):verify_observation(s,r,report,raw)
        s = sources(); s[1]['profile']['connectionReference']['connectionName'] = 'other'
        with self.assertRaises(ValueError): build(s, runtime())


if __name__ == '__main__': unittest.main()
