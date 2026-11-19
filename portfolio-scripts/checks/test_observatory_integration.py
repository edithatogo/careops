"""Safe additive installation, not a remote push or automatic merge."""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import integration

class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);base=Path(self.tmp.name)
        self.root=base/'target';self.root.mkdir();self.src=base/'overlay';self.src.mkdir()
        self.git('init','-q','-b','feature/fixture');self.git('config','user.name','Synthetic test');self.git('config','user.email','test@example.invalid')
        for path,text in {'.python-version':'3.15.1\n','conductor/index.md':'# Existing index\n','conductor/tracks.md':'# Existing tracks\n','PUBLIC_SOURCE_FILES.json':json.dumps({'schemaVersion':1,'files':['.python-version','conductor/index.md','conductor/tracks.md','PUBLIC_SOURCE_FILES.json'],'gitlinks':{'kept':'sha'},'third_party_paths':['keep']})}.items():
            p=self.root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
        self.git('add','.');self.git('commit','-qm','synthetic base')
        self.head=self.git('rev-parse','HEAD').strip()
        p=self.src/'portfolio-scripts/research_observatory/test_example.py';p.parent.mkdir(parents=True);p.write_text('# synthetic source\n')
        p=self.src/'conductor/tracks/chhhs_research_observatory_20261119/index.md';p.parent.mkdir(parents=True);p.write_text('# New programme\n')
    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.root,text=True,stderr=subprocess.DEVNULL)
    def test_default_is_dry_and_non_destructive(self):
        r=integration.install(self.src,self.root,runtime_version='3.13.5')
        self.assertTrue(r['dry_run']);self.assertFalse((self.root/'portfolio-scripts').exists())
    def test_apply_preserves_existing_registry_and_inventory(self):
        r=integration.install(self.src,self.root,apply=True,expected_head=self.head,runtime_version='3.15.1')
        self.assertTrue(r['applied']);self.assertFalse(r['upstream_pushed'])
        self.assertTrue((self.root/'conductor/tracks.md').read_text().startswith('# Existing tracks'))
        inv=json.loads((self.root/'PUBLIC_SOURCE_FILES.json').read_text());self.assertEqual(inv['gitlinks'],{'kept':'sha'})
        self.assertIn('portfolio-scripts/research_observatory/test_example.py',inv['files'])
        self.assertIn('chhhs_research_observatory_20261119',(self.root/'conductor/index.md').read_text())
    def test_idempotent_without_duplicate_track_links(self):
        integration.install(self.src,self.root,apply=True,expected_head=self.head,runtime_version='3.15.1')
        r=integration.install(self.src,self.root,apply=True,expected_head=self.head,runtime_version='3.15.1')
        self.assertFalse(r['applied']);self.assertEqual(r['change_count'],0)
    def test_differing_file_refuses_before_any_mutation(self):
        p=self.root/'portfolio-scripts/research_observatory/test_example.py';p.parent.mkdir(parents=True);p.write_text('protect')
        original=(self.root/'conductor/tracks.md').read_bytes()
        with self.assertRaises(ValueError):integration.install(self.src,self.root)
        self.assertEqual(original,(self.root/'conductor/tracks.md').read_bytes());self.assertEqual(p.read_text(),'protect')
    def test_expected_head_and_runtime_required(self):
        with self.assertRaises(ValueError):integration.install(self.src,self.root,apply=True,runtime_version='3.15.1')
        with self.assertRaises(ValueError):integration.install(self.src,self.root,apply=True,expected_head='0'*40,runtime_version='3.15.1')
        with self.assertRaises(ValueError):integration.install(self.src,self.root,apply=True,expected_head=self.head,runtime_version='3.13.5')
    def test_main_branch_never_mutated(self):
        self.git('branch','-m','main')
        with self.assertRaises(ValueError):integration.install(self.src,self.root,apply=True,expected_head=self.head,runtime_version='3.15.1')
    def test_dirty_workspace_never_mutated(self):
        (self.root/'other.txt').write_text('in-flight')
        with self.assertRaises(ValueError):integration.install(self.src,self.root,apply=True,expected_head=self.head,runtime_version='3.15.1')
    def test_symlink_destination_refused(self):
        (self.root/'portfolio-scripts').symlink_to(self.src/'portfolio-scripts',target_is_directory=True)
        with self.assertRaises(ValueError):integration.install(self.src,self.root)
    def test_unexpected_source_path_refused(self):
        (self.src/'AGENTS.md').write_text('do not overwrite')
        with self.assertRaises(ValueError):integration.install(self.src,self.root)

if __name__=='__main__':unittest.main()
