import hashlib,io,json,tarfile,tempfile,unittest
from pathlib import Path
from scripts.restore_completed_evidence import verify

class RestoreCompletedEvidenceTests(unittest.TestCase):
 def fixture(self,p):
  raw=b'fictional evidence\n';part=p/'bundle-00.tar.gz.part-000'
  with tarfile.open(part,'w:gz')as t:
   i=tarfile.TarInfo('raw/data.json');i.size=len(raw);t.addfile(i,io.BytesIO(raw))
  member={'path':'/fictional/owned/raw/data.json','root':'/fictional/owned','relative':'raw/data.json','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'source':{'bundle':0,'member':'raw/data.json'}}
  index={'bundles':[{'id':0,'root':'/fictional/owned','parts':[{'name':part.name}]}],'files':[member,{**member,'path':'/fictional/owned/duplicate.json','relative':'duplicate.json'}]}
  (p/'evidence-index.json').write_text(json.dumps(index));files=[]
  for name in [part.name,'evidence-index.json']:
   b=(p/name).read_bytes();files.append(dict(name=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
  (p/'complete.json').write_text(json.dumps(dict(format='rims-completed-evidence-archive-v1',complete=True,files=files)))
 def test_full_restore_with_duplicate_mapping_and_no_overwrite(self):
  with tempfile.TemporaryDirectory()as tmp:
   p=Path(tmp);self.fixture(p);self.assertEqual(verify(p)['unique_payloads_verified'],1)
   destination=p/'restored';r=verify(p,destination);self.assertTrue(r['restored']);self.assertEqual((destination/'owned/raw/data.json').read_bytes(),(destination/'owned/duplicate.json').read_bytes())
   with self.assertRaises(ValueError):verify(p,destination)
 def test_corrupt_part_stops_before_destination_creation(self):
  with tempfile.TemporaryDirectory()as tmp:
   p=Path(tmp);self.fixture(p);(p/'bundle-00.tar.gz.part-000').write_bytes(b'corrupt')
   with self.assertRaises(ValueError):verify(p,p/'restored')
   self.assertFalse((p/'restored').exists())
