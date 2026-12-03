import copy
import json
import unittest
from scripts.ppg_relationship_recovery import prepare, verify


def fixture():
    registers = {}
    for slot, key in [('assessments', 'AssessmentKey'), ('relationships', 'RelationshipKey')]:
        fields = [dict(name=key, type='Text', required=True, unique=True),
                  dict(name='Complete', type='Boolean', required=True),
                  dict(name='Count', type='Number', required=True)]
        one = dict(Title='Fictional', **{key: slot}, Complete=False, Count=0)
        two = dict(one, Complete=True, Count=1)
        current = dict(two, Id=7, OData__UIVersionString='2.0', GUID='source-guid')
        versions = [dict(one, VersionLabel='1.0', Created='original-time'),
                    dict(two, VersionLabel='2.0', Created='later-time')]
        registers[slot] = dict(sourceList=dict(Id='source-list', EnableVersioning=True),
            definition=dict(fields=fields), fields=dict(value=[dict(InternalName=f['name'],
            TypeAsString=f['type']) for f in fields]), items=dict(value=[current]),
            histories=[dict(id=7, versions=dict(value=versions))], views=[])
    return dict(schemaVersion=1, kind='relationship_maintenance_recovery_export',
                registers=registers, catalogue=dict(value=[]), evidence=dict(value=[]))


class RelationshipRecovery(unittest.TestCase):
    def test_all_versions_types_and_provenance_survive(self):
        source=fixture();before=copy.deepcopy(source);plan=prepare(json.dumps(source).encode())
        self.assertEqual((plan['recordCount'],plan['versionCount']),(2,4))
        restored={r['slot']:[dict(keyValue=x['keyValue'], sourcePlatform=x['sourcePlatform'],
            versions=[{k:v for k,v in s.items() if k!='sourceAudit'} for s in x['versions']])
            for x in r['records']] for r in plan['registers']}
        restored=copy.deepcopy(restored)
        self.assertTrue(verify(plan,restored)['allBusinessHistoryExact'])
        restored['relationships'][0]['versions'][0]['record']['Count']=99
        with self.assertRaisesRegex(ValueError,'history differs'):verify(plan,restored)
        self.assertEqual(source,before)

    def test_partial_missing_duplicate_and_changed_latest_fail_closed(self):
        for change in ['partial','missing','duplicate','gap','changed','type','identity','unmapped']:
            with self.subTest(change=change):
                source=fixture();reg=source['registers']['relationships']
                if change=='partial':source['evidence']['@odata.nextLink']='next'
                elif change=='missing':reg['histories']=[]
                elif change=='duplicate':reg['items']['value']*=2
                elif change=='gap':reg['histories'][0]['versions']['value'][0]['VersionLabel']='3.0'
                elif change=='changed':reg['items']['value'][0]['Count']=88
                elif change=='type':reg['items']['value'][0]['Complete']='false'
                elif change=='identity':reg['histories'][0]['versions']['value'][0]['RelationshipKey']='different'
                elif change=='unmapped':reg['fields']['value'].append(dict(InternalName='HumanNote',TypeAsString='Note',SchemaXml='<Field SourceID="source-list" />'))
                with self.assertRaises(ValueError):prepare(json.dumps(source).encode())
