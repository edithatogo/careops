import copy
import unittest
from scripts.ppg_sourcing_rss_persistence import build,validate,SP,OD
from tests.test_sourcing_rss_flow import REF
from tests.test_integrated_acquisition import runtime
from tests.test_url_acquisition_qualification import nodes


def destination():
    return {'site':'https://fictional.sharepoint.com/personal/fictional',
            'folder':'/personal/fictional/Documents/Fictional RSS snapshots',
            'connectionReference':{'id':SP,'connectionName':'fictional-sp','source':'Embedded'},
            'oneDriveReference':{'id':OD,'connectionName':'fictional-od','source':'Embedded'},
            'scriptPath':'/Fictional RSS snapshots/projection.osts',
            'scriptMetadata':{'Id':'fictional-drive.script-id','ETag':'fictional-etag','Size':100,'IsFolder':False}}


class RSSPersistenceTests(unittest.TestCase):
    def test_exact_source_script_destination_and_manual_serial_contract(self):
        b=destination();r=runtime();old=copy.deepcopy((b,r));f=build(REF,r,b)
        self.assertEqual((b,r),old);self.assertEqual(validate(f,REF,r,b),[])
        trigger=f['properties']['definition']['triggers']['manual']
        self.assertEqual(trigger['runtimeConfiguration'],{'concurrency':{'runs':1}})
        self.assertNotIn('pattern',trigger['inputs']['schema']['properties']['resumeSnapshotKey'])
        ops=[n for n in nodes(f) if n['type']=='OpenApiConnection']
        self.assertTrue(all(n['inputs']['retryPolicy']=={'type':'none'} for n in ops))
        creates=[n for n in ops if n['inputs']['parameters'].get('parameters/method')=='POST']
        self.assertEqual(len(creates),1);self.assertIn('overwrite=false',creates[0]['inputs']['parameters']['parameters/uri'])

    def test_resume_characters_and_missing_existing_snapshot_hold_before_writes(self):
        f=build(REF,runtime(),destination());a=f['properties']['definition']['actions']
        self.assertEqual(a['Read_source']['runAfter'],{'Require_safe_resume':['Succeeded']})
        retained=a['Read_source']['else']['actions'];self.assertEqual(retained['Read_retained_content']['runAfter'],{'Require_retained_snapshot':['Succeeded']})
        self.assertIn("equals(outputs('Resume_key'),outputs('Fingerprint')?['snapshotKey'])",a['Require_fingerprint']['expression'])
        self.assertIn('SnapshotEdited',a['Require_existing_exact']['else']['actions']['Hold_SnapshotEdited']['inputs']['runError']['code'])
        self.assertEqual(a['Create_snapshot_if_missing']['runAfter'],{'Require_existing_exact':['Succeeded']})
        self.assertFalse(a['Report_snapshot']['inputs']['checkpointAdvanced'])

    def test_existing_snapshot_identity_cannot_change_during_readback(self):
        f=build(REF,runtime(),destination());a=f['properties']['definition']['actions']
        expression=a['Require_saved_exact']['expression']
        self.assertIn("or(equals(outputs('Read_snapshot_before')?['statusCode'],404),and(",expression)
        for field in ('UniqueId','ETag','Length','UIVersionLabel','ServerRelativeUrl'):
            with self.subTest(field=field):
                self.assertIn("equals(string(body('Read_snapshot_before')?['"+field+"']),string(body('Read_saved_after')?['"+field+"']))",expression)
        self.assertEqual(a['Read_engine_final']['runAfter'],{'Require_saved_exact':['Succeeded']})
        changed=copy.deepcopy(f)
        changed['properties']['definition']['actions']['Require_saved_exact']['expression']='@true'
        self.assertTrue(validate(changed,REF,runtime(),destination()))

    def test_script_pin_expressions_snapshot_write_and_hidden_delivery_mutations_refuse(self):
        b=destination();r=runtime()
        for kind in ('engine','write','ref','alerts','delivery'):
            f=build(REF,r,b);a=f['properties']['definition']['actions']
            if kind=='engine':a['Read_engine_before']['inputs']['parameters']['path']='/other/script.osts'
            elif kind=='write':a['Create_snapshot_if_missing']['actions']['Create_snapshot']['inputs']['parameters']['parameters/uri']='_api/web/lists'
            elif kind=='ref':f['properties']['connectionReferences']['shared_sharepointonline']['connectionName']='other'
            elif kind=='alerts':f['properties']['flowFailureAlertSubscribed']=True
            else:a['Indirect']={'type':'Workflow','runAfter':{}}
            with self.subTest(kind=kind):self.assertTrue(validate(f,REF,r,b))

    def test_sharepoint_library_and_separate_script_folder_are_explicit(self):
        b=destination();b.update(site='https://fictional.sharepoint.com/teams/review',
            libraryRoot='/teams/review/Evidence', folder='/teams/review/Evidence/rss',
            scriptFolder='/Fictional RSS snapshots')
        f=build(REF,runtime(),b);a=f['properties']['definition']['actions']
        self.assertEqual(validate(f,REF,runtime(),b),[])
        self.assertEqual(a['Read_snapshot_before']['inputs']['parameters']['dataset'],b['site'])
        self.assertIn(b['folder'],a['Read_snapshot_before']['inputs']['parameters']['parameters/uri'])
        self.assertEqual(a['Read_engine_before']['inputs']['parameters']['path'],b['scriptPath'])
        self.assertEqual(f['properties']['definition']['triggers']['manual']['runtimeConfiguration'],{'concurrency':{'runs':1}})
        for key,value in [('libraryRoot','/teams/review/Other'),('folder','/teams/review/Evidence2/rss'),
                          ('scriptFolder','/Other'),('scriptPath','/Other/projection.osts'),
                          ('libraryRoot','/teams/review/Evidence/../Other'),('folder','/teams/review/Evidence/./rss'),
                          ('site','https://fictional.sharepoint.com/teams/%2e%2e')]:
            invalid=copy.deepcopy(b);invalid[key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):build(REF,runtime(),invalid)
        invalid=copy.deepcopy(b);del invalid['scriptFolder']
        with self.assertRaises(ValueError):build(REF,runtime(),invalid)

    def test_dynamic_foreign_or_escaping_destinations_refuse(self):
        for key,value in [('site','https://evil.example/x'),('folder','/other/Documents/target'),
                          ('folder','/personal/fictional/Documents/../escape'),
                          ('scriptPath','/scripts/@{triggerBody()}.osts')]:
            b=destination();b[key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):build(REF,runtime(),b)
        b=destination();b['scriptMetadata']['IsFolder']=True
        with self.assertRaises(ValueError):build(REF,runtime(),b)
        self.assertTrue(validate({},REF,runtime(),destination()))


if __name__=='__main__':unittest.main()
