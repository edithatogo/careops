"""Public-source end-to-end pipeline without a private registry dependency."""
import contextlib, io, json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import cli

class CLITests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
    def call(self,*args):
        self.out=io.StringIO();self.err=io.StringIO()
        with contextlib.redirect_stdout(self.out),contextlib.redirect_stderr(self.err):
            return cli.main(list(map(str,args)))
    def write(self,name,data):
        p=self.p/name;p.write_text(json.dumps(data));return p
    def test_normalise_reconcile_analyse_render_without_rims(self):
        p=self.write('response.json',{'message':{'DOI':'10.1234/a','title':['Synthetic A'],'published':{'date-parts':[[2023]]},'is-referenced-by-count':4}})
        obs=self.p/'obs.jsonl';works=self.p/'resolved.json';figs=self.p/'figs.json';html=self.p/'out.html'
        self.assertEqual(self.call('normalise','--provider','crossref','--input',p,'--observed-at','2026-11-19T01:00:00Z','--request-url','https://api.crossref.org/works/10.1234/a','--output',obs),0)
        self.assertEqual(self.call('reconcile','--inputs',obs,'--output',works),0)
        self.assertEqual(self.call('analyse','--input',works,'--provider','crossref','--snapshot','2026-11-19','--complete-through','2025','--allow-candidates','--output',figs),0)
        payload=json.loads(figs.read_text());self.assertEqual(payload['cohort']['selected_count'],1)
        self.assertIn('candidate',payload['figures'][0]['cohort_id'])
        self.assertEqual(self.call('render','--input',figs,'--output',html),0)
        self.assertIn('source',html.read_text().lower())
        self.assertIn('Not independently adjudicated',html.read_text())
    def test_analysis_requires_explicit_cohort_policy(self):
        p=self.write('resolved.json',{'works':[],'quarantine':[]})
        self.assertEqual(self.call('analyse','--input',p,'--provider','crossref','--snapshot','2026-11-19','--complete-through','2025','--output',self.p/'x.json'),2)
        self.assertFalse((self.p/'x.json').exists())
    def test_demo_prominently_synthetic_and_no_network(self):
        self.assertEqual(self.call('demo','--output-dir',self.p/'demo'),0)
        html=(self.p/'demo'/'index.html').read_text()
        self.assertIn('SYNTHETIC DEMONSTRATION',html)
        self.assertNotIn('cdn.',html)
        self.assertTrue((self.p/'demo'/'figures.json').is_file())
    def test_default_harvest_is_a_scrubbed_dry_run(self):
        select=self.write('selector.json',{'doi':'10.1234/a'})
        self.assertEqual(self.call('harvest','--provider','crossref','--selector',select,'--output-dir',self.p/'harvest'),0)
        plan=json.loads(self.out.getvalue());self.assertTrue(plan['dry_run']);self.assertFalse((self.p/'harvest').exists())
    def test_existing_outputs_not_overwritten(self):
        p=self.p/'demo';p.mkdir();(p/'index.html').write_text('retain')
        self.assertEqual(self.call('demo','--output-dir',p),2)
        self.assertEqual((p/'index.html').read_text(),'retain')
    def test_unknown_jsonl_record_fails_closed(self):
        p=self.p/'x.jsonl';p.write_text('{"fake":true}\n')
        self.assertEqual(self.call('reconcile','--inputs',p,'--output',self.p/'y.json'),2)
        self.assertFalse((self.p/'y.json').exists())
    def test_diagnostic_error_does_not_echo_credentials(self):
        p=self.write('selector.json',{'doi':'bad','api_key':'never-echo-test-secret'})
        self.assertEqual(self.call('harvest','--provider','crossref','--selector',p,'--output-dir',self.p/'bad'),2)
        self.assertNotIn('never-echo-test-secret',self.out.getvalue()+self.err.getvalue())

if __name__=='__main__':unittest.main()
