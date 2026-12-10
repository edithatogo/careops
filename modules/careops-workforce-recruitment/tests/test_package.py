import hashlib, json, re, unittest
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parents[1]
CONTRACT = json.loads((ROOT/'reference/list-contract.json').read_text())
INVENTORY = json.loads((ROOT/'reference/dataverse-projection-schema.json').read_text())
class PackageTests(unittest.TestCase):
    def test_all_list_scripts_and_actions(self):
        seen=set()
        for li in CONTRACT['lists']:
            p=ROOT/'site-scripts'/f"{li['id']}.json"
            data=json.loads(p.read_text())
            self.assertEqual(len(data['actions']),1)
            a=data['actions'][0]
            self.assertEqual(a['listName'],li['title'])
            self.assertEqual(a['templateType'],li['template'])
            self.assertLessEqual(1+len(a['subactions']),30)
            actual={}
            for x in a['subactions']:
                if x['verb']=='addSPFieldXml':
                    field=ET.fromstring(x['schemaXml'])
                    self.assertNotIn(field.attrib['ID'],seen)
                    seen.add(field.attrib['ID'])
                    actual[field.attrib['Name']]=field
            self.assertEqual(set(actual),{f['name'] for f in li['fields']})
            for f in li['fields']:
                x=actual[f['name']]
                self.assertEqual(x.get('Type'),f['type'])
                self.assertEqual(x.get('Required'),str(f['required']).upper())
                if f['indexed']: self.assertEqual(x.get('Indexed'),'TRUE')
                if f['type']=='Note': self.assertEqual(x.get('RichText'),'FALSE')
                if f['type']=='Choice': self.assertEqual([ch.text for ch in x.findall('CHOICES/CHOICE')],f['choices'])
            self.assertEqual(actual['jmow_key'].get('EnforceUniqueValues'),'TRUE')
            self.assertEqual(actual['jmow_key'].get('MaxLength'),'64')
            valid=set(actual)|{'Title','ID','Created','Modified','FileLeafRef'}
            for v in a['subactions']:
                if v['verb']=='addSPView':
                    self.assertLessEqual(set(v['viewFields']),valid)
                    q=ET.fromstring('<Query>'+v['query']+'</Query>')
                    self.assertLessEqual({r.get('Name') for r in q.iter('FieldRef')},valid)
            self.assertEqual(sum(v['verb']=='addSPView' and v['makeDefault'] for v in a['subactions']),1)
    def test_reference_targets_and_known_dataverse_fields(self):
        ids={x['id'] for x in CONTRACT['lists']}
        for li in CONTRACT['lists']:
            for f in li['fields']:
                if f['relation']: self.assertIn(f['relation'],ids)
                for table,col in re.findall(r'(jmow_[a-z]+)\.(jmow_[a-z]+)',f['dataverse']):
                    self.assertIn(col,INVENTORY['tables'][table]['fields'])
        self.assertEqual(INVENTORY['tables']['jmow_assignment']['fields']['jmow_fte']['display'],'FTE in thousandths')
    def test_automation_logic(self):
        import sys
        sys.path.insert(0,str(ROOT/'automation'))
        from offline_rules import fte_milli, reminder_key, offer_snapshot
        self.assertEqual(fte_milli('40','80'),500)
        self.assertEqual(fte_milli('76','76'),1000)
        with self.assertRaises(ValueError): fte_milli('40','0')
        with self.assertRaises(ValueError): fte_milli('-1','80')
        with self.assertRaises(ValueError): fte_milli('nan','80')
        k=reminder_key('task-1','2027-02-01')
        self.assertEqual(k,reminder_key('task-1','2027-02-01'))
        self.assertNotEqual(k,reminder_key('task-1','2027-02-02'))
        text='A'*2048+'\n'+'B'*4096
        c={'key':'c1','edition':'1','state':'Approved','text':text,'approval':'synthetic-approval','digest':hashlib.sha256(text.encode()).hexdigest()}
        r=offer_snapshot([c])
        self.assertEqual(r['clauses'][0]['text'],text)
        with self.assertRaises(ValueError): offer_snapshot([{**c,'state':'Draft'}])
        with self.assertRaises(ValueError): offer_snapshot([{**c,'text':text+'!'}])
        with self.assertRaises(ValueError): offer_snapshot([c,c])
if __name__=='__main__': unittest.main(verbosity=2)
