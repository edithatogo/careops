import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from scripts.ppg_external_recovery import build_package, verify_package, reconstruct_package


class RecoveryPackage(unittest.TestCase):
    def fixture(self):
        members={'originals/fictional.docx.bin':b'original package bytes',
                 'source-native.json':json.dumps({'editionKey':None,'reason':'unverified','nativeId':'fictional'}).encode()}
        raw=build_package(members,{'selectedTargets':1,'fictional':True})
        return raw,hashlib.sha256(raw).hexdigest(),members

    def test_original_bytes_and_explicit_null_survive_download_reconstruction(self):
        raw,sha,members=self.fixture();manifest,verified=verify_package(raw,sha)
        self.assertEqual(verified,members)
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/'restore';reconstruct_package(raw,sha,target)
            self.assertEqual((target/'originals/fictional.docx.bin').read_bytes(),members['originals/fictional.docx.bin'])
            self.assertIsNone(json.loads((target/'source-native.json').read_bytes())['editionKey'])
            with self.assertRaises(FileExistsError):reconstruct_package(raw,sha,target)

    def test_changed_download_refused_before_creating_destination(self):
        raw,sha,_=self.fixture()
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/'restore'
            with self.assertRaises(ValueError):reconstruct_package(raw+b'x',sha,target)
            self.assertFalse(target.exists())

    def test_missing_extra_corrupt_or_unsafe_members_refused_even_with_new_outer_hash(self):
        raw,_,_=self.fixture()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:base={n:z.read(n) for n in z.namelist()}
        cases=[]
        a=dict(base);a.pop('originals/fictional.docx.bin');cases.append(a)
        a=dict(base);a['unexpected.txt']=b'extra';cases.append(a)
        a=dict(base);a['originals/fictional.docx.bin']=b'changed';cases.append(a)
        a=dict(base);a['../escape']=b'unsafe';cases.append(a)
        for members in cases:
            stream=io.BytesIO()
            with zipfile.ZipFile(stream,'w') as z:
                for n,v in members.items():z.writestr(n,v)
            bad=stream.getvalue()
            with self.assertRaises(ValueError):verify_package(bad,hashlib.sha256(bad).hexdigest())

    def test_deterministic_membership_and_invalid_source_names(self):
        raw,_,members=self.fixture()
        self.assertEqual(raw,build_package(members,{'selectedTargets':1,'fictional':True}))
        for name in ['../escape','/absolute','a\\b','a//b','a/./b','manifest.json']:
            with self.assertRaises(ValueError):build_package({name:b'x'}, {})

    def test_truncated_duplicate_and_symlink_members_refused(self):
        import stat
        raw,_,_=self.fixture()
        truncated=raw[:40]
        with self.assertRaises(ValueError):verify_package(truncated,hashlib.sha256(truncated).hexdigest())
        with zipfile.ZipFile(io.BytesIO(raw)) as z:base={n:z.read(n) for n in z.namelist()}
        for kind in ['duplicate','symlink']:
            stream=io.BytesIO()
            with zipfile.ZipFile(stream,'w') as z:
                for n,v in base.items():
                    info=zipfile.ZipInfo(n)
                    if kind=='symlink' and n!='manifest.json':info.external_attr=(stat.S_IFLNK|0o777)<<16
                    z.writestr(info,v)
                if kind=='duplicate':
                    with self.assertWarns(UserWarning):z.writestr('source-native.json',base['source-native.json'])
            bad=stream.getvalue()
            with self.assertRaises(ValueError):verify_package(bad,hashlib.sha256(bad).hexdigest())


class RecoveryBindings(unittest.TestCase):
    def fixture(self, kind='Capture'):
        source='https://example.sharepoint.com/sites/test/Evidence/original.bin'
        data={'nativeURL':source,'file':'original.bin','sha256':'a'*64,'bytes':12,'editionResolution':'unverified','editionUncertainty':{'reason':'not stated'},'sourceURL':'https://www.safetyandquality.gov.au/example'}
        if kind=='Collection':data={'nativeURL':source,'verificationManifestSHA256':'a'*64,'verificationManifestBytes':12}
        record={'kind':kind,'key':'capture:fixture','publicationKey':'pub:fixture','editionKey':None,'assertions':[{'field':'literal','value':'preserved'}],'data':data}
        bindings=[{'sourceURL':source,'restoredURL':source.replace('original.bin','ECR-original.bin'),'sourceName':'original.bin','sha256':'a'*64,'bytes':12}]
        return record,bindings,'https://example.sharepoint.com/sites/test/Lists/Recovery/AllItems.aspx'

    def test_capture_and_fileless_collection_restore_preserves_business_assertions(self):
        import copy
        from scripts.ppg_external_recovery import rebind_capture_record
        for kind in ['Capture','Collection']:
            r,b,url=self.fixture(kind);before=copy.deepcopy(r);result=rebind_capture_record(r,b,url)
            self.assertEqual(before,r);self.assertIsNone(result['editionKey']);self.assertEqual(result['assertions'],r['assertions'])
            self.assertEqual(result['data']['originNativeURL'],r['data']['nativeURL']);self.assertEqual(result['data']['file'],'original.bin')

    def test_missing_changed_ambiguous_or_foreign_artifacts_refused(self):
        import copy
        from scripts.ppg_external_recovery import rebind_capture_record
        r,b,url=self.fixture()
        for bad in [[],b+b,[{**b[0],'sha256':'b'*64}],[{**b[0],'restoredURL':'https://elsewhere.sharepoint.com/sites/test/file'}]]:
            with self.assertRaises(ValueError):rebind_capture_record(r,bad,url)

    def test_inventory_includes_fileless_and_other_collection_evidence(self):
        from scripts.ppg_external_recovery import artifact_inventory
        capture,bindings,_=self.fixture()
        c,b,_=self.fixture('Collection');c['key']='collection:fixture';c['data']['nativeURL']=c['data']['nativeURL'].replace('original.bin','manifest.json')
        records=[capture,c];files=artifact_inventory(records)
        self.assertEqual(len(files),2);self.assertEqual({x['name'] for x in files},{'original.bin','manifest.json'})
        bad={**c,'data':{**c['data'],'verificationManifestBytes':None}}
        with self.assertRaises(ValueError):artifact_inventory([bad])

    def test_full_business_graph_rejects_missing_duplicate_and_changed_edition_or_assertion(self):
        import copy
        from scripts.ppg_external_recovery import verify_business_graph, rebind_capture_record
        r,b,url=self.fixture();restored=rebind_capture_record(r,b,url)
        self.assertEqual(verify_business_graph([r],[restored])['businessRecordsVerified'],1)
        for other in [[],[restored,restored]]:
            with self.assertRaises(ValueError):verify_business_graph([r],other)
        for mutate in [lambda x:x.update(editionKey='invented'),lambda x:x['data'].update(editionUncertainty=None),lambda x:x['assertions'].clear()]:
            bad=copy.deepcopy(restored);mutate(bad)
            with self.assertRaises(ValueError):verify_business_graph([r],[bad])

    def test_binding_to_live_source_artifact_is_refused(self):
        from scripts.ppg_external_recovery import rebind_capture_record
        r,b,url=self.fixture();b[0]['restoredURL']=b[0]['sourceURL']
        with self.assertRaises(ValueError):rebind_capture_record(r,b,url)


class PackagePathConflicts(unittest.TestCase):
    def test_file_directory_collision_is_refused_before_output(self):
        with self.assertRaises(ValueError):build_package({'a':b'x','a/b':b'y'}, {})
        members={'a':b'x','a/b':b'y'}
        manifest={'schemaVersion':1,'members':[{'name':n,'bytes':len(v),'sha256':hashlib.sha256(v).hexdigest()} for n,v in members.items()]}
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,'w') as z:
            for n,v in members.items():z.writestr(n,v)
            z.writestr('manifest.json',json.dumps(manifest))
        raw=stream.getvalue()
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/'restore'
            with self.assertRaises(ValueError):reconstruct_package(raw,hashlib.sha256(raw).hexdigest(),target)
            self.assertFalse(target.exists())
