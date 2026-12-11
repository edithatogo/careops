"""Fictional isolated graph bindings; no service access or real identities."""
import copy
import unittest
from scripts.ppg_sharepoint_retained_stage import bind_retained_stage, OD_API, SP_API, SP_SLOT


class SharePointRetainedStage(unittest.TestCase):
    def fixture(self):
        site = 'https://example.sharepoint.com/sites/pilot'
        binding = {'provider': 'SharePoint', 'site': site,
                   'stagingFolder': '/sites/pilot/Evidence/stage'}
        for i, label in enumerate(['page', 'document'], 1):
            path = '/sites/pilot/Evidence/stage/' + label
            binding[label] = {'pin': {'UniqueId': f'00000000-0000-0000-0000-{i:012d}',
                'ETag': '"pin-1"', 'Length': '100', 'UIVersionLabel': '1.0',
                'ServerRelativeUrl': path}, 'destination': path, 'bytes': 100,
                'nativeURL': 'https://example.sharepoint.com' + path}
        old_file = {'uniqueId': 'old-file', 'bytes': 100}
        nodes = {'Profile': {'type': 'Compose', 'inputs': {'stagingRoot': '/old', 'stagingPath': '/old/document'}}}
        paths = {'page': '/old/page', 'document': '/old/document'}
        for label, path in paths.items():
            for suffix, op in [('before','GetFileMetadataByPath'), ('after','GetFileMetadataByPath'),
                               ('hash','GetFileMetadataByPath'), ('probe','GetFileMetadataByPath'),
                               ('read','GetFileContentByPath'), ('copy','CopyFile')]:
                nodes[label + '_' + suffix] = {'type': 'OpenApiConnection', 'runAfter': {},
                    'inputs': {'host': {'apiId': OD_API, 'operationId': op},
                               'parameters': {'destination' if op == 'CopyFile' else 'path': path}}}
        nodes['engine'] = {'type': 'OpenApiConnection', 'inputs': {'host': {
            'apiId': OD_API, 'operationId': 'GetFileMetadataByPath'},
            'parameters': {'path': '/engine/script.osts'}}}
        for i in range(3):
            nodes['context' + str(i)] = {'type': 'Compose', 'inputs': {'sourceFile': copy.deepcopy(old_file)}}
        flow = {'properties': {'connectionReferences': {SP_SLOT: {'id': SP_API, 'connectionName': 'existing'}},
            'definition': {'actions': {'Select_fixed_source': {'type': 'If', 'actions': nodes},
                'Page_read_source_file_version': {'type': 'OpenApiConnection', 'runAfter': {}},
                'Page_require_source_file_version': {'type': 'If', 'expression': 'old'},
                'Init_page_attempts': {'type': 'InitializeVariable', 'runAfter': {}}}}}}
        return flow, binding, paths, old_file

    def test_rebinds_only_staging_and_holds_missing_download_without_mutating_input(self):
        f, b, paths, old = self.fixture(); original = copy.deepcopy(f)
        out, proof = bind_retained_stage(f, b, paths, old)
        self.assertEqual(f, original)
        self.assertEqual((proof['metadataReads'],proof['contentReads'],proof['downloadHolds']), (8,2,2))
        self.assertFalse(proof['freshNativeAcquisitionQualified'])
        nodes = out['properties']['definition']['actions']['Select_fixed_source']['actions']
        for label in paths:
            self.assertEqual(nodes[label+'_before']['inputs']['host']['apiId'], SP_API)
            self.assertEqual(nodes[label+'_read']['inputs']['parameters']['inferContentType'], False)
            self.assertEqual(nodes[label+'_copy']['type'], 'Terminate')
        self.assertEqual(nodes['engine'], original['properties']['definition']['actions']['Select_fixed_source']['actions']['engine'])
        self.assertEqual(nodes['Profile']['inputs']['stagingRoot'], b['stagingFolder'])
        self.assertEqual(nodes['Profile']['inputs']['stagingPath'], '/Evidence/stage/document')

    def test_native_version_guards_bind_both_actual_files(self):
        f,b,paths,old = self.fixture();out,_ = bind_retained_stage(f,b,paths,old)
        actions = out['properties']['definition']['actions']
        for name, label in [('Page_require_source_file_version','document'),('SP_require_page_stage_pin','page')]:
            expression = actions[name]['expression']
            for value in b[label]['pin'].values(): self.assertIn(str(value).replace("'", "''"), expression)
        self.assertEqual(actions['Init_page_attempts']['runAfter'], {'SP_require_page_stage_pin':['Succeeded']})

    def test_external_native_url_or_wrong_pin_refuses(self):
        for field in ['nativeURL','destination','bytes']:
            with self.subTest(field=field):
                f,b,paths,old=self.fixture()
                b['page'][field]={'nativeURL':'https://other.example/file','destination':'/other/file','bytes':101}[field]
                with self.assertRaises(ValueError):bind_retained_stage(f,b,paths,old)

    def test_missing_stage_branch_or_source_binding_refuses(self):
        for key in ['page_copy','context0']:
            with self.subTest(key=key):
                f,b,paths,old=self.fixture();del f['properties']['definition']['actions']['Select_fixed_source']['actions'][key]
                with self.assertRaises(ValueError):bind_retained_stage(f,b,paths,old)

    def test_missing_existing_connection_refuses(self):
        f,b,paths,old=self.fixture();f['properties']['connectionReferences'][SP_SLOT]['connectionName']=''
        with self.assertRaises(ValueError):bind_retained_stage(f,b,paths,old)


class SharePointHashWorkbook(unittest.TestCase):
    def fixture(self):
        base=SharePointRetainedStage();flow,binding,_,_=base.fixture()
        old={'source':'me','drive':'old-drive','file':'old-book'}
        nodes=flow['properties']['definition']['actions']
        for i in range(7):
            nodes['hash'+str(i)]={'type':'OpenApiConnection','inputs':{'host':{
                'apiId':'/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness',
                'operationId':'RunScriptProdV2'},'parameters':{
                    **old,'scriptSource':'me','scriptDrive':'unchanged-drive','scriptId':'unchanged-script',
                    'ScriptParameters':{'requestJson':'fictional supplied bytes'}}}}
        row=binding['document']
        workbook={**row,'source':binding['site'],'driveId':'new-drive','fileId':'new-book',
                  'nativeEmptyWorkbookPackageQualified':True,'quietEffectsReadAfterCreate':True,
                  'inheritedAccess':True}
        return flow,workbook,old,binding['site']

    def test_changes_only_workbook_tuple_and_preserves_input(self):
        from scripts.ppg_sharepoint_retained_stage import bind_hash_workbook
        f,b,old,site=self.fixture();original=copy.deepcopy(f)
        out,proof=bind_hash_workbook(f,b,old,site)
        self.assertEqual(f,original);self.assertEqual(proof['hashCallsRebound'],7)
        self.assertFalse(proof['runtimeQualified'])
        for i in range(7):
            actual=out['properties']['definition']['actions']['hash'+str(i)]['inputs']['parameters']
            expected=original['properties']['definition']['actions']['hash'+str(i)]['inputs']['parameters']
            self.assertEqual(actual,{**expected,'source':site,'drive':'new-drive','file':'new-book'})

    def test_unqualified_or_other_site_workbook_refuses(self):
        from scripts.ppg_sharepoint_retained_stage import bind_hash_workbook
        for field,value in [('source','https://contoso.sharepoint.com/sites/x'),
                            ('nativeEmptyWorkbookPackageQualified',False),('quietEffectsReadAfterCreate',False)]:
            with self.subTest(field=field):
                f,b,old,site=self.fixture();b[field]=value
                with self.assertRaises(ValueError):bind_hash_workbook(f,b,old,site)

    def test_mixed_existing_workbooks_refuse(self):
        from scripts.ppg_sharepoint_retained_stage import bind_hash_workbook
        f,b,old,site=self.fixture();f['properties']['definition']['actions']['hash1']['inputs']['parameters']['file']='other'
        with self.assertRaises(ValueError):bind_hash_workbook(f,b,old,site)

    def test_native_viewer_url_keeps_separate_exact_file_url(self):
        from scripts.ppg_sharepoint_retained_stage import bind_hash_workbook
        f,b,old,site=self.fixture();b['fileURL']=b['nativeURL']
        b['nativeURL']=site+'/_layouts/15/Doc.aspx?sourcedoc=fictional'
        out,proof=bind_hash_workbook(f,b,old,site)
        self.assertEqual(proof['hashCallsRebound'],7)
        b['fileURL']='https://other.example/book.xlsx'
        with self.assertRaises(ValueError):bind_hash_workbook(f,b,old,site)
