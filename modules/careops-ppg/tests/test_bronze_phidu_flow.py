# SPDX-License-Identifier: Apache-2.0
import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from ppg_bronze_phidu_flow import build

class PhiduFlowTests(unittest.TestCase):
 def test_separate_serial_metadata_admissions_pin_source_schema_and_preimage(self):
  for i,dataset in enumerate(['phidu_pha_qld','phidu_lga_qld','phidu_phn_pha'],1):
   c=json.loads((ROOT/'config/bronze'/f'{dataset}.json').read_text());b={'listId':str(i)*8+'-0000-0000-0000-000000000000','site':'https://fictional.invalid','sitePath':'/sites/fictional','libraryFolder':'/sites/fictional/'+dataset,'sharepoint':{'id':'/providers/Microsoft.PowerApps/apis/shared_sharepointonline','source':'Embedded','connectionName':'fictional'}}
   p=build(c,b)['properties'];definition=p['definition'];loop=definition['actions']['For_each_capture'];actions=loop['actions'];text=json.dumps(actions)
   self.assertEqual(p['displayName'],'bronze_'+dataset+'_intake');self.assertEqual(p['state'],'Stopped');self.assertFalse(p['flowFailureAlertSubscribed'])
   self.assertEqual(definition['triggers']['Queue_check']['recurrence'],{'frequency':'Hour','interval':1});self.assertEqual(loop['runtimeConfiguration']['concurrency']['repetitions'],1)
   self.assertIn(c['download_url'],text);self.assertIn('.xlsx.source',text);self.assertNotIn('triggerBody()',text);self.assertNotIn('MYH0006',text)
   for variant in c.get('sheet_schemas',[{'id':'base'}]):self.assertIn(variant['id'],actions['Validate_capture']['inputs']['content']['valid'])
   for field in ['SourceKey','BatchId','CaptureSHA256','CaptureFileId','CaptureByteCount','RecordCount','SourceSheetSchema','SheetCount','SourceLink']:self.assertIn(field,actions['Guard_preimage']['inputs']['content']['valid'])
   for action in [definition['actions']['Read_acquired_queue'],*actions.values()]:
    self.assertIn(action['type'],['OpenApiConnection','ParseJson'])
    if action['type']=='OpenApiConnection':self.assertEqual(action['inputs']['host']['apiId'],'/providers/Microsoft.PowerApps/apis/shared_sharepointonline');self.assertEqual(action['inputs']['retryPolicy'],{'type':'none'})

if __name__=='__main__':unittest.main()
