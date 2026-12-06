# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""P5 gold-layer synthetic **reference only**: fail closed on unsafe field shapes.

This does not ingest real complaints or equipment data, bind a provider, prove
privacy release safety, or turn an archived design into source admission.
"""
from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
import re


class GoldInvalid(ValueError):
    """Reject invalid, ambiguous, sensitive or inconsistent synthetic data."""


MONTH = re.compile(r'^(?!0000)[0-9]{4}-(?:0[1-9]|1[0-2])$')
CODE = re.compile(r'^[A-Z][A-Z0-9_-]{1,63}$')
BANDS = frozenset({'open', '0-7d', '8-14d', '15-30d', '30+d'})
EQUIPMENT = frozenset({'period','assetClassCode','serviceUnitCode','utilisedHours',
                       'availableHours','utilisationRatio','maintenanceCostTotal'})
CONSUMER = frozenset({'period','serviceUnitCode','complaintCategoryCode',
                      'resolutionBand','complaintCount','suppressed'})


def _map(value: object, fields: frozenset[str], required: frozenset[str], label: str) -> Mapping:
    if not isinstance(value, Mapping):
        raise GoldInvalid(f'{label}: object required')
    if not required <= set(value) or not set(value) <= fields:
        raise GoldInvalid(f'{label}: missing or unrecognised fields')
    return value


def _month(value: object) -> str:
    if not isinstance(value, str) or not MONTH.fullmatch(value):
        raise GoldInvalid('month must be ISO YYYY-MM with a valid month')
    return value


def _code(value: object) -> str:
    if not isinstance(value, str) or not CODE.fullmatch(value):
        raise GoldInvalid('coded vocabulary key required; names/free text prohibited')
    return value


def _quantity(value: object, *, nullable: bool = False) -> Decimal | None:
    if nullable and value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise GoldInvalid('numeric JSON quantity required')
    try:
        d = Decimal(str(value))
    except (InvalidOperation, ValueError, OverflowError) as exc:
        raise GoldInvalid('invalid numeric quantity') from exc
    if not d.is_finite() or d < 0:
        raise GoldInvalid('quantity must be finite and nonnegative')
    return d


def audit_equipment_gold(rows: object) -> dict:
    """Check gold consistency; never certify denominator provenance."""
    if not isinstance(rows, list):
        raise GoldInvalid('equipment rows must be an array')
    seen = set()
    required = EQUIPMENT - {'maintenanceCostTotal'}
    for i, raw in enumerate(rows):
        row = _map(raw, EQUIPMENT, required, f'equipment[{i}]')
        grain = (_month(row['period']), _code(row['assetClassCode']), _code(row['serviceUnitCode']))
        if grain in seen:
            raise GoldInvalid('duplicate equipment gold grain')
        seen.add(grain)
        utilised = _quantity(row['utilisedHours'])
        available = _quantity(row['availableHours'], nullable=True)
        ratio = _quantity(row['utilisationRatio'], nullable=True)
        if 'maintenanceCostTotal' in row:
            _quantity(row['maintenanceCostTotal'])
        if available is None or not available:
            if ratio is not None:
                raise GoldInvalid('unknown or zero denominator requires null ratio')
        elif ratio is None or abs(ratio - utilised / available) > Decimal('0.0005'):
            raise GoldInvalid('utilisation ratio does not match declared quantities')
    return {'status': 'HELD' if rows else 'UNKNOWN', 'rows_checked': len(rows),
            'source_qualified': False, 'denominator_provenance_qualified': False,
            'native_qualified': False,
            'holds': ['untrusted-denominator-provenance', 'source-rights-owner-admission']}


def audit_consumer_gold(rows: object, *, minimum_cell_size: int = 5) -> dict:
    """Reject sensitive/small-cell data, but never certify aggregate release."""
    if type(minimum_cell_size) is not int or minimum_cell_size < 5:
        raise GoldInvalid('minimum cell size must not weaken approved floor')
    if not isinstance(rows, list):
        raise GoldInvalid('consumer rows must be an array')
    seen = set()
    for i, raw in enumerate(rows):
        row = _map(raw, CONSUMER, CONSUMER, f'consumer[{i}]')
        band = row['resolutionBand']
        if not isinstance(band, str) or band not in BANDS:
            raise GoldInvalid('unknown resolution band')
        grain = (_month(row['period']), _code(row['serviceUnitCode']),
                 _code(row['complaintCategoryCode']), band)
        if grain in seen:
            raise GoldInvalid('duplicate consumer gold grain')
        seen.add(grain)
        if type(row['suppressed']) is not bool:
            raise GoldInvalid('suppression flag must be boolean')
        count = row['complaintCount']
        if row['suppressed']:
            if count is not None:
                raise GoldInvalid('suppressed cell must not disclose count')
        elif type(count) is not int or count < minimum_cell_size:
            raise GoldInvalid('unsuppressed cells require an integer count above floor')
    return {'status': 'HELD' if rows else 'UNKNOWN', 'rows_checked': len(rows),
            'publishable': False, 'source_qualified': False, 'privacy_release_qualified': False,
            'holds': ['differencing', 'source-rights-owner-admission']}


def detect_consumer_schema_conflicts(schema: object) -> list[str]:
    """Expose contradiction between required integer and null-suppressed rows."""
    if not isinstance(schema, Mapping):
        raise GoldInvalid('schema must be an object')
    floor = schema.get('minimumCellSize')
    if type(floor) is not int or floor < 5:
        raise GoldInvalid('missing or weakened suppression threshold')
    fields = schema.get('requiredFields')
    if not isinstance(fields, list):
        raise GoldInvalid('requiredFields must be an array')
    counts = [f for f in fields if isinstance(f, Mapping) and f.get('name') == 'complaintCount']
    if len(counts) != 1:
        raise GoldInvalid('exactly one complaintCount field required')
    label = counts[0].get('type')
    if not isinstance(label, str):
        raise GoldInvalid('complaintCount type declaration missing')
    if label.strip().casefold() == 'integer':
        return ['suppressed-count-null-vs-integer']
    if label.strip().casefold() == 'integer or null':
        return []
    raise GoldInvalid('unsupported complaintCount type declaration')
