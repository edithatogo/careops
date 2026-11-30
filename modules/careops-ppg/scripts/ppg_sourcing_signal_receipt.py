"""Prepare a bounded, occurrence-preserving discovery receipt for a producer.

Local preparation only: this does not authenticate inputs, persist a native
receipt, or qualify a public-source download.
"""
from __future__ import annotations

import copy
import hashlib
import json

from scripts.ppg_sourcing_discovery import reconcile


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False).encode('utf-8')


def prepare(current, previous, allowed_origins, path_terms, selected_url):
    """Reconcile actual inputs and bind exactly one literal discovery lead.

    Keep every occurrence, including repeated signals; the receipt key binds
    their complete content and the reconciliation context. No URL equivalence,
    publisher identity, or source authentication is inferred.
    """
    report = reconcile(current, previous, allowed_origins, path_terms)
    matches = [row for row in report['leads'] if row['fetchURL'] == selected_url]
    if len(matches) != 1:
        raise ValueError('Exactly one literal selected discovery lead required')
    lead = copy.deepcopy(matches[0])
    if not lead['occurrences']:
        raise ValueError('At least one originating occurrence required')
    receipt = {
        'kind': 'ppg-discovery-signal-receipt-v1',
        'reconciliationKey': report['reconciliationKey'],
        'snapshotKey': report['snapshotKey'],
        'lead': lead,
        'allDeclaredSitemapChildrenParsed': report['allDeclaredSitemapChildrenParsed'],
        'authoritativeIndexPaginationComplete': report['authoritativeIndexPaginationComplete'],
        'sourceInputsAuthenticated': False,
        'nativePersistenceQualified': False,
        'nativeAcquisitionQualified': False,
        'catalogueWrites': 0,
        'checkpointAdvanced': False,
        'clinicalApplicabilityAccepted': False,
    }
    receipt['receiptKey'] = hashlib.sha256(_canonical(receipt)).hexdigest()
    return receipt
