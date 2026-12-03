"""Protect the existing canonical and registered-analytics consumer contracts."""
import base64
import copy
from pathlib import Path
import unittest
from scripts.deploy_report_definition import fingerprint, parts
from scripts.prepare_crossref_registered_reader import prepare, PATH


def model():
    projection = (Path(__file__).resolve().parents[1] /
                  'powerquery/fnReadRegisteredPublicationAnalytics.m').read_text()
    text = ('table Publication\n\tcolumn CanonicalKey\n\t\tdataType: string\n'
            '\tpartition Publication = m\n\t\tmode: import\n\t\tsource =\n'
            'let Frozen=ProtectedCanonical, Project = '+projection+'\n'
            'Expanded=Table.ExpandTableColumn(Frozen,"RegisteredAnalytics",'
            '{"RegisteredClinicalTrialID", "NativeModifiedRawJSON"},'
            '{"RegisterRegisteredClinicalTrialID", "RegisterNativeModifiedRawJSON"}) in Expanded\n')
    files = {PATH:text, 'definition/model.tmdl':'model Existing\nref table Publication\n',
             'definition/tables/Protected.tmdl':'table Protected\n',
             'definition/relationships.tmdl':'relationship Existing\n'}
    return {'definition':{'format':'TMDL','parts':[
        {'path':p,'payloadType':'InlineBase64','payload':base64.b64encode(v.encode()).decode()}
        for p,v in files.items()]}}


class CrossrefRegisteredReader(unittest.TestCase):
    def test_preserves_other_tables_relationships_and_canonical_source(self):
        before=model();frozen=copy.deepcopy(before)
        result=prepare(before,expected_sha256=fingerprint(before))
        self.assertEqual(before,frozen)
        self.assertEqual(result['recovery'],before)
        left,right=parts(before),parts(result['candidate'])
        self.assertEqual([p for p in right if right[p]!=left[p]],[PATH])
        for invariant in ('Frozen=ProtectedCanonical','UniqueSourceKeys',
                          'UniqueRegisteredKeys','InvalidOverlap','ExactUniverse'):
            self.assertIn(invariant,right[PATH].decode())
        self.assertFalse(result['canonical_membership_changed'])
        self.assertEqual(result['provider_count_aggregation'],'none')

    def test_wrong_preimage_and_repeated_promotion_refused(self):
        before=model()
        with self.assertRaises(ValueError):prepare(before,expected_sha256='0'*64)
        result=prepare(before,expected_sha256=fingerprint(before))['candidate']
        with self.assertRaises(ValueError):prepare(result,expected_sha256=fingerprint(result))

    def test_schema_drift_refused_before_candidate(self):
        before=model();part=before['definition']['parts'][0]
        text=base64.b64decode(part['payload']).decode().replace('{"NativeModified", {"Modified"}}',
                                                              '{"NativeModified", {"DifferentField"}}')
        part['payload']=base64.b64encode(text.encode()).decode()
        with self.assertRaises(ValueError):prepare(before,expected_sha256=fingerprint(before))


if __name__=='__main__':unittest.main()
