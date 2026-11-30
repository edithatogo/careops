"""Explicit existing-schema holds preserve scope and never invent expiry."""
import copy
import unittest
from scripts.ppg_purpose_disposition import prepare
from test_prepared_purpose_events import rows


class PurposeDispositionTests(unittest.TestCase):
    def target(self):
        row = rows()[-1]
        row.update(VerificationResult='Not verified', ImplementationState='Unknown')
        return row

    def request(self, kind):
        result = {'kind':kind, 'EventUID':'LC03-PURPOSE-DISPOSITION-FICTIONAL-'+kind,
            'EvidenceReference':'fictional://test/evidence', 'DecisionReference':'fictional://test/rule',
            'reason':'Explicit fictional technical assertion only'}
        if kind == 'expiry': result['expiresAt']='2026-10-20T00:00:00Z'
        return result

    def test_supported_states_preserve_target_and_link_exact_scope(self):
        for kind, outcome in [('cancellation','Rejected'), ('expiry','Deferred')]:
            target=self.target();before=copy.deepcopy(target)
            out=prepare(target,self.request(kind),as_of='2026-10-28T00:00:00Z')
            self.assertEqual(target,before)
            self.assertEqual(out['DecisionOutcome'],outcome)
            self.assertEqual(out['RecordState'],'Recorded')
            self.assertEqual(out['ConditionsState'],'Open')
            self.assertTrue(out['FictionalTest'])
            for k in ['CaseUID','DocumentReference','ReviewedVersionRef','DocumentSHA256']:
                self.assertEqual(out[k],target[k])
            self.assertEqual(out['SupersedesEventUID'],target['EventUID'])
            self.assertEqual(out['ParentEventUID'],target['EventUID'])
            self.assertNotIn('Id',out)
            self.assertNotIn('GUID',out)

    def test_expiry_is_explicit_aware_and_reached_without_backdating_native_audit(self):
        for expiry in ['2026-10-29T00:00:00Z','2026-10-18T00:00:00Z','2026-10-20',
                       '2026-10-20T00:00:00+00:60']:
            request=self.request('expiry');request['expiresAt']=expiry
            with self.assertRaises(ValueError):
                prepare(self.target(),request,as_of='2026-10-28T00:00:00Z')
        request=self.request('expiry');del request['expiresAt']
        with self.assertRaises(ValueError):prepare(self.target(),request,as_of='2026-10-28T00:00:00Z')

    def test_recorded_business_timestamp_is_normalized_to_utc(self):
        out=prepare(self.target(),self.request('cancellation'),as_of='2026-10-28T10:00:00+10:00')
        self.assertEqual(out['OccurredOn'],'2026-10-28T00:00:00Z')

    def test_native_seventh_fraction_digit_does_not_expire_an_assertion_early(self):
        request=self.request('expiry');request['expiresAt']='2026-10-28T00:00:00.0000002Z'
        with self.assertRaises(ValueError):
            prepare(self.target(),request,as_of='2026-10-28T00:00:00.0000001Z')
        out=prepare(self.target(),request,as_of='2026-10-28T10:00:00.0000002+10:00')
        self.assertEqual(out['OccurredOn'],'2026-10-28T00:00:00.0000002Z')

    def test_real_unknown_or_overlong_input_is_refused(self):
        for value in [False,'true',1]:
            target=self.target();target['FictionalTest']=value
            with self.assertRaises(ValueError):prepare(target,self.request('cancellation'),as_of='2026-10-28T00:00:00Z')
        request=self.request('cancellation');request['reason']='x'*300
        with self.assertRaises(ValueError):prepare(self.target(),request,as_of='2026-10-28T00:00:00Z')
        request=self.request('cancellation');request['expiresAt']='2026-10-20T00:00:00Z'
        with self.assertRaises(ValueError):prepare(self.target(),request,as_of='2026-10-28T00:00:00Z')


if __name__=='__main__':unittest.main()
