"""Additive live-consumer preparation preserves existing RIMS definitions."""
import base64,copy,json,unittest
from scripts.prepare_portfolio_live import prepare,rows,verify_native_model
from scripts.deploy_report_definition import parts,fingerprint


def definition(values):
    return {'definition':{'parts':[{'path':p,'payloadType':'InlineBase64','payload':base64.b64encode(v.encode()).decode()} for p,v in values.items()]}}


class PortfolioLiveTests(unittest.TestCase):
    def test_additive_parts_and_report_controls_preserved(self):
        model=definition({'definition/model.tmdl':'model Model\n', 'definition/expressions.tmdl':'expression Existing = "https://example.sharepoint.com/personal/example_operator"\n',
            'definition/relationships.tmdl':'', 'definition/tables/Publication.tmdl':'table Publication\n'})
        page='definition/pages/ProjectOutputRelationships/'
        report=definition({page+'page.json':json.dumps({'name':'ProjectOutputRelationships','height':1080,'width':1920}),
            page+'visuals/relationship-audit/visual.json':json.dumps({'name':'relationship-audit','visual':{'visualType':'tableEx','query':{'queryState':{'Values':{'projections':[]}}}}}),
            'definition/report.json':'{"preserve":"filters and theme"}'})
        payload={'format':'rims-live-portfolio-source-consumer-v1','confirmed_business_links':False,
            'PortfolioEntity':[{'EntityKey':'publication|PUB:1','Label':'Fictional'}],
            'PortfolioConnection':[{'FromEntityKey':'publication|PUB:1','ToEntityKey':'publication|PUB:1','State':'candidate'}],
            'ROROrganisation':[{'RORId':'https://ror.org/012345678','ReferenceKind':'exact_source_id'}]}
        before=copy.deepcopy((model,report))
        result=prepare(model,report,payload,{'site':'https://example.sharepoint.com/personal/example_operator','parent':'/Documents/Fictional archive','child':'completed-evidence-20261107-123456abcdef'},model_sha256=fingerprint(model),report_sha256=fingerprint(report))
        self.assertEqual((model,report),before)
        self.assertEqual(parts(result['model'])['definition/tables/Publication.tmdl'],parts(model)['definition/tables/Publication.tmdl'])
        self.assertEqual(parts(result['report'])['definition/report.json'],parts(report)['definition/report.json'])
        self.assertEqual(parts(result['report'])[page+'visuals/relationship-audit/visual.json'],parts(report)[page+'visuals/relationship-audit/visual.json'])
        connection_table = parts(result['model'])['definition/tables/PortfolioConnection.tmdl']
        self.assertIn(b'KEEPFILTERS(PortfolioConnection[State] = "candidate")', connection_table)
        self.assertIn(b"measure 'Incoming source connections' = CALCULATE([Source connections], USERELATIONSHIP", connection_table)
        self.assertIn(b'Binary.ToText',parts(result['model'])['definition/expressions.tmdl'])
        payload['confirmed_business_links']=True
        with self.assertRaisesRegex(ValueError,'cannot confirm'):
            prepare(model,report,payload,{},model_sha256=fingerprint(model),report_sha256=fingerprint(report))

    def test_preparer_refuses_wrong_model_preimage(self):
        with self.assertRaisesRegex(ValueError,'preimages'):
            prepare(definition({}),definition({}),{}, {}, model_sha256='wrong', report_sha256='wrong')


class NativeReadbackTests(unittest.TestCase):
    def test_formatting_only_accepted_and_literal_drift_rejected(self):
        before=definition({'definition/model.tmdl':'model Model\nref cultureInfo en-AU\n',
            'definition/expressions.tmdl':'expression Existing = "Keep Space"\n',
            'definition/relationships.tmdl':'',
            'definition/tables/Publication.tmdl':'table Publication\n'})
        values={k:v.decode() for k,v in parts(before).items()}
        for name in ('PortfolioEntity','PortfolioConnection','ROROrganisation'):
            values['definition/model.tmdl']+='ref table '+name+'\n'
            values['definition/tables/'+name+'.tmdl']='table '+name+'\n\tcolumn Key\n\t\tdataType: string\n\t\tisHidden\n'
        candidate=definition(values)
        values['definition/model.tmdl']='model Model\n'+''.join('ref table '+n+'\n' for n in ('PortfolioEntity','PortfolioConnection','ROROrganisation'))+'ref cultureInfo en-AU\n'
        values['definition/expressions.tmdl']='expression Existing =\n    "Keep Space"\n'
        values['definition/tables/PortfolioEntity.tmdl']='table PortfolioEntity\n\tcolumn Key\n\t\tisHidden\n\t\tdataType: string\n'
        saved=definition(values)
        self.assertEqual(verify_native_model(before,candidate,saved)['protected_parts'],1)
        values['definition/expressions.tmdl']='expression Existing = "KeepSpace"\n'
        with self.assertRaisesRegex(ValueError,'content drift'):
            verify_native_model(before,candidate,definition(values))
        values['definition/expressions.tmdl']='expression Existing = "Keep Space"\n'
        values['definition/tables/Publication.tmdl']='table Changed\n'
        with self.assertRaisesRegex(ValueError,'Protected'):
            verify_native_model(before,candidate,definition(values))
