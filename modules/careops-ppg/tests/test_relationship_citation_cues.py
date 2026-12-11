from functools import partial
import hashlib
import unittest
from scripts.ppg_relationship_citation_cues import citation_cues as find_cues, inspection_warnings


citation_cues = partial(find_cues, publisher_aliases=('ExampleHHS', 'ExampleService'))


class CitationCueTests(unittest.TestCase):
    def source(self,text):
        return dict(documentUID='subject',text=text,textSHA256=hashlib.sha256(text.encode()).hexdigest(),originalSHA256='a'*64,sourceVersion='retained-original')
    def catalogue(self):
        return [dict(DocumentUID='subject',sourceTitle='Subject'),dict(DocumentUID='cardiac',sourceTitle='Cardiac Monitoring of Adult Intravenous Drug Infusions'),dict(DocumentUID='antibody',sourceTitle='Safe Handling of Monoclonal Antibodies by Healthcare Personnel: Administration, Reconstitution and Waste Management')]
    def test_reordered_or_shorter_name_is_a_candidate_not_identity_or_relationship(self):
        s=self.source('ExampleHHS Procedure: Cardiac Monitoring of Adult Intravenous Drugs 2023')
        self.assertEqual(find_cues(self.catalogue(), s), [])
        rows=citation_cues(self.catalogue(),s);self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['candidateTargets'][0]['documentUID'],'cardiac')
        self.assertEqual(s['text'][rows[0]['start']:rows[0]['end']],rows[0]['literal'])
        for key in ['identityResolved','editionResolved','relationshipEstablished','assessmentComplete']:self.assertFalse(rows[0][key])
        self.assertEqual(rows,citation_cues(self.catalogue(),s))
    def test_wrapped_quoted_name_retains_complete_literal_and_no_duplicate_prefix(self):
        s=self.source('ExampleHHS procedure – “Handling of Monoclonal Antibodies by Healthcare Personnel:\nAdministration, Reconstitution and Waste Management”')
        rows=citation_cues(self.catalogue(),s);self.assertEqual(len(rows),1)
        self.assertIn('\n',rows[0]['literal']);self.assertEqual(rows[0]['candidateTargets'][0]['documentUID'],'antibody')
    def test_no_candidate_remains_unreviewed_not_no_finding(self):
        rows=citation_cues(self.catalogue(),self.source('as per Clinical and Related Waste Guideline'))
        self.assertEqual(len(rows),1);self.assertEqual(rows[0]['candidateTargets'],[])
        self.assertEqual(rows[0]['disposition'],'unreviewed-title-cue')
    def test_all_matching_titles_are_retained_without_top_n(self):
        c=self.catalogue()+[dict(DocumentUID='another',sourceTitle='Cardiac Monitoring of Adult Intravenous Drugs')]
        rows=citation_cues(c,self.source('ExampleHHS Procedure: Cardiac Monitoring of Adult Intravenous Drugs'))
        self.assertEqual(len(rows[0]['candidateTargets']),2)
    def test_duplicate_or_changed_source_refuses(self):
        s=self.source('ExampleHHS Procedure: Cardiac Monitoring of Adult Intravenous Drugs')
        with self.assertRaises(ValueError):citation_cues(self.catalogue()*2,s)
        s['text']+='edit'
        with self.assertRaises(ValueError):citation_cues(self.catalogue(),s)


    def test_signature_overlay_only_extraction_needs_visual_review(self):
        text=('Docusign Envelope ID: fictional-signature\nX\nEndorsed\n\f')*7
        self.assertEqual(len(inspection_warnings(text)),1)
        self.assertEqual(citation_cues(self.catalogue(),self.source(text)),[])
    def test_stamp_with_substantial_body_has_no_overlay_only_warning(self):
        text=('Docusign Envelope ID: fictional\n'+('Fictional operative workflow passage. '*50)+'\f')*3
        self.assertEqual(inspection_warnings(text),[])


    def test_malformed_original_pin_or_missing_version_refuses(self):
        for field,value in [('originalSHA256','not-a-hash'),('sourceVersion','')]:
            s=self.source('ExampleHHS Procedure: Cardiac Monitoring of Adult Intravenous Drugs');s[field]=value
            with self.assertRaises(ValueError):citation_cues(self.catalogue(),s)


if __name__=='__main__':unittest.main()
