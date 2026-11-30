import json,unittest
from scripts.openaire_source import query_url,validate_page

class OpenAIRETests(unittest.TestCase):
    def test_five_identifier_limit_and_exact_scope(self):
        self.assertIn('pid=',query_url(['10.1234/fictional'],1))
        with self.assertRaises(ValueError):query_url(['10.1234/'+str(i) for i in range(6)],1)

    def test_truncation_count_drift_and_duplicate_fail(self):
        value={'header':{'numFound':2,'page':1,'pageSize':100},'results':[{'id':'fictional:a'},{'id':'fictional:b'}]}
        self.assertEqual(validate_page(json.dumps(value).encode(),1)[0],2)
        with self.assertRaises(ValueError):validate_page(json.dumps(value).encode(),1,3)
        value['results'][1]['id']='fictional:a'
        with self.assertRaises(ValueError):validate_page(json.dumps(value).encode(),1)
        value['results']=[]
        with self.assertRaises(ValueError):validate_page(json.dumps(value).encode(),1)
