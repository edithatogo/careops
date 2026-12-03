"""Lossless review preparation, endpoint holds and integrity; fictional data only."""
import copy
import hashlib
import unittest

from scripts.ppg_catalogue_relationships import coverage, literal_leads
from scripts.ppg_relationship_workset import prepare_workset
from tests.test_catalogue_relationships import fixture


class RelationshipWorkset(unittest.TestCase):
    def pack(self):
        inputs = fixture()
        return inputs, coverage(**inputs), {'leads': literal_leads(inputs['catalogue'], inputs['sources'][0])}

    def test_leads_preserved_and_missing_endpoint_never_completed(self):
        args = self.pack()
        before = copy.deepcopy(args)
        result = prepare_workset(*args)
        self.assertEqual(result['reviewCaseCount'], 1)
        self.assertEqual(result['frozenLeadCount'], 1)
        self.assertEqual(result['leads'][0]['frozenLead'], args[2]['leads'][0])
        self.assertEqual(result['endpointEvidenceCounts'], {'missing_text': 1})
        self.assertEqual(result['leads'][0]['endpoints'][1]['citedEditionStatus'], 'not_yet_reviewed')
        self.assertFalse(result['cases'][0]['assessmentComplete'])
        self.assertFalse(result['cases'][0]['fullTextReviewed'])
        self.assertEqual(result['reviewedLeads'], 0)
        self.assertEqual(args, before)

    def test_tampered_text_lead_scope_and_duplicates_refused(self):
        for change in ('text', 'quote', 'unknown_target', 'duplicate', 'scope'):
            inputs, report, leads = self.pack()
            if change == 'text': inputs['sources'][0]['text'] += 'Changed'
            if change == 'quote': leads['leads'][0]['quote'] = 'Changed'
            if change == 'unknown_target': leads['leads'][0]['targetCandidates'] = ['unknown']
            if change == 'duplicate': leads['leads'].append(copy.deepcopy(leads['leads'][0]))
            if change == 'scope': report['rows'].pop()
            with self.subTest(change=change), self.assertRaises(ValueError):
                prepare_workset(inputs, report, leads)

    def test_edition_hold_stays_a_hold_even_when_text_exists(self):
        inputs, report, leads = self.pack()
        target = copy.deepcopy(inputs['sources'][0])
        target.update(documentUID='b', versionConflict=True)
        inputs['sources'].append(target)
        result = prepare_workset(inputs, report, leads)
        self.assertEqual(result['endpointEvidenceCounts'], {'edition_or_extraction_hold': 1})
        self.assertEqual(result['leads'][0]['endpoints'][1]['citedEditionStatus'], 'not_yet_reviewed')

    def test_operative_cues_keep_exact_offsets_and_do_not_dispose_leads(self):
        inputs, report, leads = self.pack()
        text = inputs['sources'][0]['text'] + '\fMust follow the fictional handover process.\n'
        inputs['sources'][0].update(text=text, textSHA256=hashlib.sha256(text.encode()).hexdigest())
        leads = {'leads': literal_leads(inputs['catalogue'], inputs['sources'][0])}
        result = prepare_workset(inputs, report, leads)
        cues = result['cases'][0]['operativeCues']
        self.assertEqual(len(cues), 1)
        self.assertEqual(text[cues[0]['start']:cues[0]['end']], cues[0]['quote'])
        self.assertEqual(cues[0]['page'], 2)
        self.assertEqual(result['leads'][0]['reviewState'], 'Unreviewed')


if __name__ == '__main__':
    unittest.main()
