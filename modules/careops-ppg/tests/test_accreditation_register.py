import copy
import hashlib
import unittest
from scripts.ppg_accreditation_register import prepare


class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.pdf=b'%PDF-fictional-only'
        self.sha=hashlib.sha256(self.pdf).hexdigest()
        self.text='Title\f\nItem     1.01 Fictional action\n            a. Fictional clause\n         1.02 Fictional second action\n'
        self.index=[dict(sourceSha256=self.sha,frameworkEditionId='fixture-edition',requirements=[
            dict(code=c,requirementId='fixture-'+c,parentRequirementId='fixture-standard',pdfPage=2,printedPage=1)
            for c in ['1.01','1.02']])]
        self.catalogue=dict(records=[dict(key='fixture-edition-key',kind='Edition',sourceStatus='Published',frameworkKeys=['fixture-edition']),
            dict(key='fixture-capture',kind='Capture',editionKey='fixture-edition-key',publicationKey='fixture-publication',data=dict(sha256=self.sha))])

    def test_exact_offsets_hash_pages_and_false_completeness(self):
        r=prepare(self.pdf,self.text,self.index,self.catalogue)
        self.assertEqual(r['summary']['actionCandidates'],2)
        self.assertEqual(r['summary']['subclauseLeads'],1)
        self.assertFalse(r['summary']['normativeRequirementsComplete'])
        for row in r['records']:
            self.assertEqual(row['candidateText'],self.text[row['startOffset']:row['endOffset']])
            self.assertEqual(row['candidateTextSha256'],hashlib.sha256(row['candidateText'].encode()).hexdigest())
        self.assertEqual(r,prepare(self.pdf,self.text,self.index,self.catalogue))

    def test_missing_duplicate_and_wrong_page_refused(self):
        for text in [self.text.replace('1.02','9.99'),self.text+' 1.01 Duplicate\n',self.text.replace('\f','\n')]:
            with self.assertRaises(ValueError):prepare(self.pdf,text,self.index,self.catalogue)

    def test_empty_index_refused(self):
        with self.assertRaises(ValueError):prepare(self.pdf,'',[],self.catalogue)

    def test_statistical_decimal_is_not_an_action(self):
        text='Fictional rate from 1.02 to 0.6\n'+self.text
        self.assertEqual(prepare(self.pdf,text,self.index,self.catalogue)['summary']['actionCandidates'],2)

    def test_source_and_edition_pins_refused(self):
        for variant in ['sha','edition','capture']:
            index=copy.deepcopy(self.index);catalogue=copy.deepcopy(self.catalogue)
            if variant=='sha':index[0]['sourceSha256']='0'*64
            elif variant=='edition':index[0]['frameworkEditionId']='wrong'
            else:catalogue['records']=catalogue['records'][:1]
            with self.assertRaises(ValueError):prepare(self.pdf,self.text,index,catalogue)


if __name__=='__main__':unittest.main()
