import json,unittest
from scripts.nih_reporter_source import request_body,validate_page

class NIHReporterTests(unittest.TestCase):
    def test_exact_batch_and_limits(self):
        with self.assertRaises(ValueError):request_body([True],0)
        with self.assertRaises(ValueError):request_body([1,1],0)
        with self.assertRaises(ValueError):request_body([1],10000)
        self.assertEqual(request_body([1,2],0)['criteria'],{'pmids':[1,2]})

    def test_full_raw_identity_count_and_drift(self):
        body=request_body([1],0);value={'meta':{**{k:v for k,v in body.items() if k!='criteria'},'total':1},'results':[{'pmid':1,'coreproject':'Fictional','applid':None,'unknown':{'keep':True}}]}
        self.assertTrue(validate_page(json.dumps(value).encode(),body)[1][0]['unknown']['keep'])
        with self.assertRaises(ValueError):validate_page(json.dumps(value).encode(),body,2)
        value['results'][0]['pmid']=2
        with self.assertRaises(ValueError):validate_page(json.dumps(value).encode(),body)
        value['results']=[]
        with self.assertRaises(ValueError):validate_page(json.dumps(value).encode(),body)
