# Copyright 2026 PPG Workbench contributors
# SPDX-License-Identifier: Apache-2.0
import copy
import json
import unittest

from scripts.ppg_workspace_measure_reconcile import attach_action_source, attach_condition_source, attach_file_readback, reconcile, render_snapshot
from scripts.ppg_source_standards import digest


def fixture():
    def page(rows):
        return {'rows': rows, 'pages': 1, 'terminalPageReached': True}
    return {'readOnly': True, 'nativeWrites': 0, 'identityVerified': True, 'siteAdminVerified': True,
            'scope': 'scope', 'observedAt': '2026-01-01T00:00:00Z',
            'reqKeys': ['r1', 'r2'], 'queries': {
                'context': page([{'ReviewContextKey': 'scope', 'PeriodStart': '2026-01-01', 'PeriodEnd': '2026-02-01'}]),
                'requirements': page([{'RequirementKey': 'r1', 'EditionKey': 'edition', 'FrameworkKey': 'framework', 'CaptureKey': 'capture', 'SourceLocator': 'p1', 'RequirementKind': 'Action'},
                                      {'RequirementKey': 'r2', 'EditionKey': 'edition', 'FrameworkKey': 'framework', 'CaptureKey': 'capture', 'SourceLocator': 'p2', 'RequirementKind': 'Action'}]),
                'assessments': page([{'AssessmentKey': 'a1', 'RequirementKey': 'r1', 'ReviewContextKey': 'scope', 'Applicability': 'Unknown'},
                                     {'AssessmentKey': 'a2', 'RequirementKey': 'r2', 'ReviewContextKey': 'scope', 'Applicability': 'Unknown'}]),
                'mappings': page([{'MappingKey': 'm1', 'RequirementKey': 'r1', 'ReviewContextKey': 'scope', 'EvidenceVersionKey': 'v1', 'MappingState': 'Proposed'},
                                  {'MappingKey': 'm2', 'RequirementKey': 'r1', 'ReviewContextKey': 'scope', 'EvidenceVersionKey': 'v1', 'MappingState': 'Proposed'}]),
                'versions': page([{'EvidenceVersionKey': 'v1'}])}}


class WorkspaceMeasureTests(unittest.TestCase):
    def check(self, receipt):
        return reconcile(receipt, edition='edition', framework='framework', capture='capture')

    def test_distinct_requirements_and_mapping_rows(self):
        result = self.check(fixture())
        self.assertEqual(result['pendingMappings'], {'numerator': 1, 'denominator': 1, 'mappingRows': 2, 'numeratorKeys': ['r1'], 'denominatorKeys': ['r1']})
        self.assertEqual(result['unknownApplicability'], {'numerator': 2, 'denominator': 2, 'numeratorKeys': ['r1', 'r2'], 'denominatorKeys': ['r1', 'r2']})
        self.assertEqual(result['missingEvidenceCandidate'], {'numerator': 0, 'denominator': 0})

    def test_applicable_requires_period_proof(self):
        receipt = fixture()
        receipt['queries']['assessments']['rows'][0]['Applicability'] = 'Applicable'
        self.assertEqual(self.check(receipt)['missingEvidenceCandidate']['status'], 'unavailable')

    def test_snapshot_discloses_unavailable_and_static_state(self):
        output = render_snapshot(self.check(fixture()))
        self.assertIn('| Overdue actions | Unavailable:', output)
        self.assertIn('| Outstanding external conditions | Unavailable:', output)
        self.assertIn('native workspace has not been refreshed', output)
        self.assertIn('not a readiness score or accreditation decision', output)

    def test_currency_uses_exact_version_and_terminal_catalogue(self):
        receipt = fixture()
        q = receipt['queries']
        q['mappings']['rows'][0].update(EvidenceVersionKey='evidence:ppg:1', DocumentUID='doc', DocumentVersion='native file version 2.0')
        q['versions']['rows'].append({'EvidenceVersionKey': 'evidence:ppg:1', 'ExactVersion': 'Current native file version 2.0', 'SourceItemKey': 'DocumentUID:doc'})
        q['catalogueQueries'] = [{'documentUID': 'doc', 'pages': 1, 'terminalPageReached': True,
                                  'rows': [{'DocumentUID': 'doc', 'sourceStatus': 'OVERDUE', 'sourceNextReviewMonth': '2025-12'}]}]
        result = self.check(receipt)['staleEvidence']
        self.assertEqual((result['numerator'], result['denominator']), (1, 1))
        self.assertEqual(result['unknownCurrencyMappingKeys'], ['m2'])
        q['catalogueQueries'][0]['terminalPageReached'] = False
        with self.assertRaises(ValueError):
            self.check(receipt)
        q['catalogueQueries'][0]['terminalPageReached'] = True
        q['versions']['rows'][1]['SourceItemKey'] = 'DocumentUID:document-other'
        with self.assertRaises(ValueError):
            self.check(receipt)

    def test_snapshot_displays_normalized_utc_and_preserves_original_timestamp(self):
        receipt = fixture()
        receipt['observedAt'] = '2026-01-01T00:30:00+10:00'
        result = self.check(receipt)
        self.assertEqual(result['observedAt'], receipt['observedAt'])
        self.assertEqual(result['observedAtUtc'], '2025-12-31T14:30:00Z')
        self.assertIn('Read time (UTC): 2025-12-31T14:30:00Z', render_snapshot(result))

    def test_currency_observation_uses_utc_and_requires_timezone(self):
        receipt = fixture()
        q = receipt['queries']
        q['mappings']['rows'][0].update(EvidenceVersionKey='evidence:ppg:1', DocumentUID='doc', DocumentVersion='native file version 2.0')
        q['versions']['rows'].append({'EvidenceVersionKey': 'evidence:ppg:1', 'ExactVersion': 'Current native file version 2.0', 'SourceItemKey': 'DocumentUID:doc'})
        q['catalogueQueries'] = [{'documentUID': 'doc', 'pages': 1, 'terminalPageReached': True,
                                  'rows': [{'DocumentUID': 'doc', 'sourceStatus': 'OVERDUE', 'sourceNextReviewMonth': '2025-12'}]}]
        receipt['observedAt'] = '2026-01-01T00:30:00+10:00'
        with self.assertRaises(ValueError):
            self.check(receipt)
        receipt['observedAt'] = '2026-01-01T00:30:00'
        with self.assertRaises(ValueError):
            self.check(receipt)
        receipt['observedAt'] = '2026-01-01T00:30:00Z'
        self.assertEqual(self.check(receipt)['staleEvidence']['numerator'], 1)

    def test_file_readback_binds_bytes_and_input(self):
        receipt = fixture()
        q = receipt['queries']
        q['mappings']['rows'][0]['EvidenceVersionKey'] = 'evidence:ppg:1'
        digest = 'a' * 64
        q['versions']['rows'].append({'EvidenceVersionKey': 'evidence:ppg:1', 'SourceItemKey': 'fileUniqueId:abc',
                                      'ExactVersion': 'Current native file version 2.0; SHA-256 ' + digest})
        file_read = {'inputSha256': 'input', 'nativeWrites': 0, 'terminalPageReached': True, 'pages': 1,
                     'versionMatches': True, 'hashMatches': True, 'lengthMatches': True,
                     'fileId': 'abc', 'observedAt': '2026-01-01T00:00:01Z', 'actualVersion': '2.0',
                     'assertedVersion': '2.0', 'actualSha256': digest, 'assertedSha256': digest,
                     'byteCount': 5, 'metadataLength': 5}
        output = attach_file_readback({'limitations': []}, receipt, file_read, 'input')
        self.assertEqual(output['nativeFileReadback']['sha256'], digest)
        file_read['actualSha256'] = 'b' * 64
        with self.assertRaises(ValueError):
            attach_file_readback({'limitations': []}, receipt, file_read, 'input')

    def test_action_source_rejects_changed_reference(self):
        receipt = fixture()
        source = {'recordKey': 'action', 'recordVersion': '1', 'recordType': 'FictionalAction',
                  'ownerRoleRef': 'role', 'state': 'completed', 'dueDate': '2026-01-01', 'completedAt': '2026-01-01'}
        action = {k[0].upper() + k[1:]: v for k, v in source.items()}
        action.update(SourceLocator='/action', SourceDocumentExactVersion='file version 1.0; UniqueId abc; SHA-256 digest')
        receipt['queries']['improvements'] = {'terminalPageReached': True, 'pages': 1, 'rows': [
            {'ReviewContextKey': 'scope', 'ContractCaseJSON': json.dumps({'actionReferences': [action]})}]}
        read = {'inputSha256': 'input', 'nativeWrites': 0, 'actionLocator': '/action', 'action': source,
                'fileId': 'abc', 'fileVersion': '1.0', 'sha256': 'digest', 'observedAt': '2026-01-01'}
        output = attach_action_source({'limitations': []}, receipt, read, 'input')
        self.assertEqual(output['selectedActionSource']['state'], 'completed')
        for field, prefix in (('fileId', 'ab'), ('fileVersion', '1'), ('sha256', 'dige')):
            shortened = dict(read, **{field: prefix})
            with self.subTest(field=field), self.assertRaises(ValueError):
                attach_action_source({'limitations': []}, receipt, shortened, 'input')
        read['action']['state'] = 'open'
        with self.assertRaises(ValueError):
            attach_action_source({'limitations': []}, receipt, read, 'input')

    def test_condition_source_preserves_fictional_boundary_and_state(self):
        package = {'fixtureOnly': True, 'decisions': [{'DecisionKey': 'd', 'SourceLocator': 'JSON Pointer /package/decisions/0'}],
                   'conditions': [{'ConditionKey': 'c', 'DecisionKey': 'd', 'ConditionState': 'outstanding'}]}
        details = json.dumps({'fixtureOnly': True, 'realIssuerAuthorityVerified': False, 'packageSha256': digest(package)})
        def page(rows):
            return {'rows': rows, 'pages': 1, 'terminalPageReached': True}
        native = {'scope': 'scope', 'observedAt': 't1', 'readOnly': True, 'identityVerified': True,
                  'siteAdminVerified': True, 'nativeWrites': 0, 'queries': {
                      'decisions': page([{'DecisionKey': 'd', 'ReviewContextKey': 'scope', 'SourceEvidenceVersionKey': 'v',
                                          'SourceLocator': 'JSON Pointer /package/decisions/0', 'DecisionDetailsJSON': details}]),
                      'events': page([{'EventKind': 'condition', 'ConditionKey': 'c', 'DecisionKey': 'd',
                                       'EventState': 'outstanding', 'EventDetailsJSON': details}]),
                      'versions': page([{'EvidenceVersionKey': 'v', 'ExactVersion': 'file version 1.0; UniqueId abc; SHA-256 digest'}])}}
        source = {'inputSha256': 'input', 'nativeWrites': 0, 'observedAt': 't2', 'fileId': 'abc', 'fileVersion': '1.0', 'sha256': 'digest',
                  'package': package}
        result = attach_condition_source({'scope': 'scope', 'limitations': []}, native, source, 'input')
        self.assertEqual(result['selectedFictionalConditions']['count'], 1)
        for query, field in (('decisions', 'DecisionDetailsJSON'), ('events', 'EventDetailsJSON')):
            altered = copy.deepcopy(native)
            row = altered['queries'][query]['rows'][0]
            provenance = json.loads(row[field])
            provenance['packageSha256'] = '0' * 64
            row[field] = json.dumps(provenance)
            with self.subTest(query=query), self.assertRaises(ValueError):
                attach_condition_source({'scope': 'scope', 'limitations': []}, altered, source, 'input')
        changed_package = copy.deepcopy(source)
        changed_package['package']['unrelatedProvenance'] = 'changed'
        with self.assertRaises(ValueError):
            attach_condition_source({'scope': 'scope', 'limitations': []}, native, changed_package, 'input')
        for field, prefix in (('fileId', 'ab'), ('fileVersion', '1'), ('sha256', 'dige')):
            shortened = dict(source, **{field: prefix})
            with self.subTest(field=field), self.assertRaises(ValueError):
                attach_condition_source({'scope': 'scope', 'limitations': []}, native, shortened, 'input')
        source['package']['conditions'][0]['ConditionState'] = 'externally-cleared'
        with self.assertRaises(ValueError):
            attach_condition_source({'scope': 'scope', 'limitations': []}, native, source, 'input')
        source['package']['conditions'][0]['ConditionState'] = 'outstanding'
        native['queries']['decisions']['rows'][0]['DecisionDetailsJSON'] = json.dumps({'fixtureOnly': True, 'realIssuerAuthorityVerified': True})
        with self.assertRaises(ValueError):
            attach_condition_source({'scope': 'scope', 'limitations': []}, native, source, 'input')
    def test_incomplete_or_inconsistent_inputs_fail_closed(self):
        for change in ('pagination', 'duplicate', 'dangling', 'scope', 'state', 'edition', 'capture', 'period'):
            with self.subTest(change=change):
                receipt = copy.deepcopy(fixture())
                q = receipt['queries']
                if change == 'pagination':
                    q['mappings']['terminalPageReached'] = False
                elif change == 'duplicate':
                    q['mappings']['rows'][1]['MappingKey'] = 'm1'
                elif change == 'dangling':
                    q['mappings']['rows'][0]['EvidenceVersionKey'] = 'missing'
                elif change == 'scope':
                    q['assessments']['rows'][0]['ReviewContextKey'] = 'other'
                elif change == 'state':
                    q['mappings']['rows'][0]['MappingState'] = None
                elif change == 'edition':
                    q['requirements']['rows'][0]['EditionKey'] = 'other'
                elif change == 'capture':
                    q['requirements']['rows'][0]['CaptureKey'] = 'other'
                else:
                    q['context']['rows'][0]['PeriodEnd'] = None
                with self.assertRaises(ValueError):
                    self.check(receipt)


if __name__ == '__main__':
    unittest.main()
