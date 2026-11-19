# Copyright 2026 PPG Workbench contributors
# SPDX-License-Identifier: Apache-2.0
import copy
import unittest
from scripts.ppg_case_workspace_audit import audit, compile_contract, formula_key


class CaseWorkspaceAuditTests(unittest.TestCase):
    def setUp(self):
        self.config = {'listTitle': 'Fictional events', 'fields': [{'name': 'CaseUID', 'type': 'Text', 'required': True}, {'name': 'State', 'type': 'Choice', 'required': False}], 'choices': {'State': ['Pending', 'Recorded']}, 'defaults': {'State': 'Pending'}, 'validationFormula': '=TRUE'}
        self.contract = compile_contract(self.config)
        self.snapshot = {'meta': {'Title': 'Fictional events', 'EnableVersioning': True, 'ItemCount': 0, 'ValidationFormula': '=TRUE'}, 'items': [], 'views': [], 'fields': [
            {'InternalName': 'CaseUID', 'TypeAsString': 'Text', 'Required': True, 'Indexed': True, 'EnforceUniqueValues': False, 'SchemaXml': '<Field />'},
            {'InternalName': 'State', 'TypeAsString': 'Choice', 'Required': False, 'Indexed': False, 'EnforceUniqueValues': False, 'SchemaXml': '<Field><CHOICES><CHOICE>Pending</CHOICE><CHOICE>Recorded</CHOICE></CHOICES><Default>Pending</Default></Field>'}]}

    def test_valid(self):
        self.assertTrue(audit(self.snapshot, self.contract)['passed'])

    def test_every_declared_property(self):
        for prop, value in [('TypeAsString', 'Number'), ('Required', False), ('Indexed', False)]:
            with self.subTest(prop=prop):
                s = copy.deepcopy(self.snapshot)
                s['fields'][0][prop] = value
                self.assertFalse(audit(s, self.contract)['passed'])
        for before, after in [('Pending</Default>', 'Other</Default>'), ('Recorded</CHOICE>', 'Other</CHOICE>')]:
            s = copy.deepcopy(self.snapshot)
            s['fields'][1]['SchemaXml'] = s['fields'][1]['SchemaXml'].replace(before, after)
            self.assertFalse(audit(s, self.contract)['passed'])

    def test_validation_and_unique(self):
        c = copy.deepcopy(self.contract)
        c['fields']['CaseUID'].update(EnforceUniqueValues=True, ValidationFormula='=LEN([CaseUID])>0')
        self.assertEqual(len(audit(self.snapshot, c)['drift']), 2)
        self.snapshot['meta']['ValidationFormula'] = '=FALSE'
        self.assertFalse(audit(self.snapshot, self.contract)['passed'])

    def test_incomplete_duplicate_and_missing(self):
        for change in ('count', 'duplicate', 'empty', 'next'):
            s = copy.deepcopy(self.snapshot)
            if change == 'count': s['meta']['ItemCount'] = 1
            if change == 'duplicate': s['fields'].append(s['fields'][0])
            if change == 'empty': s['fields'] = []
            if change == 'next': s['nextLink'] = 'remaining'
            with self.subTest(change=change), self.assertRaises(ValueError): audit(s, self.contract)
        self.snapshot['fields'].pop()
        self.assertFalse(audit(self.snapshot, self.contract)['passed'])

    def test_view_contract(self):
        self.contract['views'] = {'Case history': {'RowLimit': 100, 'Paged': True, 'ViewFields': ['CaseUID'], 'ViewQuery': ''}}
        self.assertFalse(audit(self.snapshot, self.contract)['passed'])

        self.snapshot['views'] = [{'Title': 'Case history', 'RowLimit': 100, 'Paged': True, 'ViewFields': ['CaseUID'], 'ViewQuery': ''}]
        self.assertTrue(audit(self.snapshot, self.contract)['passed'])
        self.snapshot['views'][0]['ViewFields'] = ['Title']
        self.assertFalse(audit(self.snapshot, self.contract)['passed'])

    def test_native_formula_brackets_only_outside_strings(self):
        self.assertEqual(formula_key('=LEN([CaseUID])=64'), '=LEN(CaseUID)=64')
        self.assertNotEqual(formula_key('=[State]="[CaseUID]"'), formula_key('=State="CaseUID"'))
