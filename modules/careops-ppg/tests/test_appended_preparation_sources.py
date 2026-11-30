"""Append-only fictional preparation scopes retain prior source contracts."""
import copy
import sys
import unittest
from pathlib import Path
from uuid import UUID
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/lifecycle'))
from test_readonly_preparation_source import fixture
from test_prepared_closure_check import Expressions
from build_operator_entry import _flatten
from build_multisource_case_context import (with_readonly_preparation_source,
    with_additional_context_sources,with_additional_preparation_sources,
    with_ownership_projection_source,with_additional_ownership_projection_sources,
    _check_context_shape,digest)


def prepared():
    flow,profiles=fixture()
    flow=with_readonly_preparation_source(flow,profiles[1]['UniqueId'],digest(flow['properties']['definition']),
        artifact_folder_relative='/site/qualification-drafts',required_fictional_roles=['FICTIONAL content-review role'])
    extras=[{**profiles[1],'UniqueId':str(UUID(int=i)),
             'DocumentUID':f'FICTIONAL-APPENDED-{i}','DocumentReference':f'https://example.invalid/site/source{i}.txt'} for i in (21,22)]
    flow=with_additional_context_sources(flow,extras,digest(flow['properties']['definition']))
    return flow,profiles,extras


class AppendedPreparationTests(unittest.TestCase):
    def test_explicit_modes_roles_and_preservation(self):
        flow,profiles,extras=prepared();before=copy.deepcopy(flow)
        out=with_additional_preparation_sources(flow,[r['UniqueId'] for r in extras],digest(flow['properties']['definition']))
        self.assertEqual(flow,before)
        self.assertEqual(_check_context_shape(out['properties']['definition']),profiles+extras)
        old=_flatten(flow['properties']['definition']['actions']);new=_flatten(out['properties']['definition']['actions'])
        for name in ('Verify_prepared_selection','Find_prepared_receipt','Read_prepared_source_final','Native_prepared_revision'):
            self.assertEqual(new[name],old[name],name)
        operation=new['SourceProfiles_operation']['expression'].replace("triggerBody()?['text']","outputs('Test_operation')")
        for row in profiles+extras:
            for mode in ('Check context','Check preparation','Check readiness','Project ownership','Close review','Publish'):
                actual=Expressions(outputs={'SourceProfiles_selected':row,'Test_operation':mode}).evaluate(operation)
                expected=(mode=='Check context' or row==profiles[0] or mode in ('Check preparation','Check readiness'))
                self.assertEqual(actual,expected,(row['UniqueId'],mode))
            role=Expressions(outputs={'SourceProfiles_selected':row}).evaluate(new['Ready_consultation_Receipt']['inputs']['requiredRoleResults'][0]['SubjectRole'])
            self.assertEqual(role,'FICTIONAL test role' if row==profiles[0] else 'FICTIONAL content-review role')
        self.assertEqual(out['properties']['state'],'Stopped')

    def test_rejects_unknown_duplicate_seed_and_wrong_pin(self):
        flow,profiles,extras=prepared();pin=digest(flow['properties']['definition'])
        for ids in ([],[profiles[0]['UniqueId']],[profiles[1]['UniqueId']],[str(UUID(int=99))],[extras[0]['UniqueId']]*2):
            with self.assertRaises(ValueError):with_additional_preparation_sources(flow,ids,pin)
        with self.assertRaises(ValueError):with_additional_preparation_sources(flow,[extras[0]['UniqueId']],'0'*64)
        out=with_additional_preparation_sources(flow,[extras[0]['UniqueId']],pin)
        with self.assertRaises(ValueError):with_additional_preparation_sources(out,[extras[0]['UniqueId']],digest(out['properties']['definition']))
        second=with_additional_preparation_sources(out,[extras[1]['UniqueId']],digest(out['properties']['definition']))
        self.assertEqual(_flatten(second['properties']['definition']['actions'])['Selected_case_context']['inputs']['limits']['additionalPreparationContextSources'],[r['UniqueId'] for r in extras])

    def test_later_projection_extension_retains_preparation_scopes(self):
        flow,profiles,extras=prepared()
        out=with_additional_preparation_sources(flow,[r['UniqueId'] for r in extras],digest(flow['properties']['definition']))
        out=with_ownership_projection_source(out,profiles[1]['UniqueId'],digest(out['properties']['definition']))
        out=with_additional_ownership_projection_sources(out,[extras[0]['UniqueId']],digest(out['properties']['definition']))
        self.assertEqual(_check_context_shape(out['properties']['definition']),profiles+extras)
        nodes=_flatten(out['properties']['definition']['actions'])
        gate=nodes['SourceProfiles_operation']['expression'].replace("triggerBody()?['text']","outputs('Test_operation')")
        for row in extras:
            self.assertTrue(Expressions(outputs={'SourceProfiles_selected':row,'Test_operation':'Check preparation'}).evaluate(gate))
            self.assertEqual(Expressions(outputs={'SourceProfiles_selected':row,'Test_operation':'Project ownership'}).evaluate(gate),row==extras[0])

    def test_guard_drift_is_refused(self):
        flow,_,extras=prepared();out=with_additional_preparation_sources(flow,[extras[0]['UniqueId']],digest(flow['properties']['definition']))
        for target in ('Verify_prepared_selection','Ready_consultation_Receipt'):
            changed=copy.deepcopy(out);node=_flatten(changed['properties']['definition']['actions'])[target]
            if target=='Verify_prepared_selection':node['expression']='@true'
            else:node['inputs']['coverageHistoryComplete']='@true'
            with self.assertRaises(ValueError):_check_context_shape(changed['properties']['definition'])


if __name__=='__main__':unittest.main()
