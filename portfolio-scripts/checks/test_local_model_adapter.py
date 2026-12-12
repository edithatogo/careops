# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Synthetic contract tests for the optional local-model adapter schema."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest

import jsonschema

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / 'portfolio' / 'local-model-adapter.schema.v1.json').read_text(encoding='utf-8'))


def _sample_payload(purpose: str) -> dict:
    qual = {
        'modelId': 'example-org/small-adapter-synth',
        'revision': 'a' * 40,
        'quantisation': 'q4_k_m',
        'runtimeId': 'local-runtime-v1',
        'deviceId': 'cpu-isolated-01',
        'benchmarkVersion': 'models_lang-2026.11',
        'licenceDecision': 'approved-apache-2.0',
        'expiresAt': '2027-06-01T00:00:00Z',
        'productApproval': 'disabled-by-default-source-only',
    }
    return {
        'schemaVersion': 1,
        'disabledByDefault': True,
        'qualificationRef': qual,
        'request': {
            'traceId': f'trace-{purpose}-001',
            'qualificationRef': qual,
            'enabledByDefault': False,
            'allowExternalFallback': False,
            'noEgressEnforced': True,
            'purpose': purpose,
            'sensitivity': 'synthetic-non-sensitive',
            'jurisdiction': 'AU-QLD-SYNTH',
            'timeoutSeconds': 30,
            'pseudonymousSpans': [{'spanId': 'span-1', 'text': 'Synthetic clinical governance summary.'}],
        },
        'evidence': {
            'traceId': f'trace-{purpose}-001',
            'modelRevision': 'a' * 40,
            'draftOnly': True,
            'humanReviewStatus': 'pending_human_review',
            'sourceSpanRefs': ['span-1'],
            'missingOrConflictingFacts': [],
            'uncertainty': 'low-synthetic-fixture',
            'score': 0.85,
        },
    }


class LocalModelAdapterTests(unittest.TestCase):
    def test_positive_synthetic_purposes(self):
        for purpose in ('incident-signal-triage', 'committee-paper-draft'):
            jsonschema.validate(instance=_sample_payload(purpose), schema=SCHEMA)

    def test_mutable_latest_revision_rejected(self):
        bad = copy.deepcopy(_sample_payload('incident-signal-triage'))
        bad['qualificationRef']['revision'] = 'latest'
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bad, schema=SCHEMA)

    def test_mutable_version_tag_revision_rejected(self):
        bad = copy.deepcopy(_sample_payload('incident-signal-triage'))
        bad['qualificationRef']['revision'] = 'v1.2.3'
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bad, schema=SCHEMA)

    def test_enabled_by_default_rejected(self):
        bad = copy.deepcopy(_sample_payload('incident-signal-triage'))
        bad['request']['enabledByDefault'] = True
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bad, schema=SCHEMA)

    def test_external_fallback_rejected(self):
        bad = copy.deepcopy(_sample_payload('committee-paper-draft'))
        bad['request']['allowExternalFallback'] = True
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bad, schema=SCHEMA)

    def test_egress_not_enforced_rejected(self):
        bad = copy.deepcopy(_sample_payload('committee-paper-draft'))
        bad['request']['noEgressEnforced'] = False
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bad, schema=SCHEMA)

    def test_non_draft_evidence_rejected(self):
        bad = copy.deepcopy(_sample_payload('incident-signal-triage'))
        bad['evidence']['draftOnly'] = False
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bad, schema=SCHEMA)

    def test_missing_human_review_status_rejected(self):
        bad = copy.deepcopy(_sample_payload('incident-signal-triage'))
        del bad['evidence']['humanReviewStatus']
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bad, schema=SCHEMA)


if __name__ == '__main__':
    unittest.main()
