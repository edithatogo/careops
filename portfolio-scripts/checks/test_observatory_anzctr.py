"""Conservative imported public ANZCTR trial metadata; no site participation inferred."""
import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import translation,model

SRC='https://www.anzctr.org.au/Trial/Registration/TrialReview.aspx?ACTRN=12626001107314'

def trial(rid='ACTRN12626001107314',**overrides):
    d={'actrn':rid,'public_title':'Synthetic controlled trial','recruitment_status':'Not yet recruiting',
        'registered_on':'2026-09-08','secondary_nct':None,'source_url':SRC}
    d.update(overrides);return d

class ANZCTRTests(unittest.TestCase):
    def test_valid_actrn_and_provisional_suffix(self):
        self.assertEqual(model.identifier('actrn','ACTRN12626001107314'),'ACTRN12626001107314')
        self.assertEqual(model.identifier('actrn','ACTRN12615000923540p'),'ACTRN12615000923540p')
        self.assertIsNone(model.identifier('actrn','371456'))
    def test_trial_import_does_not_claim_local_sites_or_benefit(self):
        result=translation.anzctr_trials([trial()],'2026-11-19T11:00:00Z')
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]['entity_id'],'actrn:ACTRN12626001107314')
        self.assertIsNone(result[0]['site_participation'])
        self.assertIsNone(result[0]['clinical_benefit'])
        self.assertEqual(result[0]['registry'],'anzctr')
    def test_crossregistry_nct_only_when_explicit(self):
        row=trial(secondary_nct='NCT12345678')
        result=translation.anzctr_trials([row],'2026-11-19T11:00:00Z')
        self.assertEqual(result[0]['related_nct'],'NCT12345678')
    def test_duplicate_actrn_rejected(self):
        with self.assertRaises(ValueError):
            translation.anzctr_trials([trial(),trial()],'2026-11-19T11:00:00Z')
    def test_invalid_source_url_and_extra_fields_rejected(self):
        for row in [trial(source_url='https://other.org/trials/123'),trial(private_staff_name='x')]:
            with self.assertRaises(ValueError):
                translation.anzctr_trials([row],'2026-11-19T11:00:00Z')

if __name__=='__main__':unittest.main()
