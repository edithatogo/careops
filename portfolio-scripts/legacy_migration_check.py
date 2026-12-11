# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Minimal offline legacy migration mapping and reconciliation helper."""
from __future__ import annotations

from typing import Any


def validate_packet(packet: dict[str, Any]) -> dict[str, Any]:
    """Verify dry-run, read-only, mapping completeness, and count parity invariants."""
    if packet.get('schemaVersion') != 1:
        raise ValueError('schemaVersion must be 1')
    if packet.get('dryRun') is not True or packet.get('nativeWrites') is not False:
        raise ValueError('Offline helper requires dryRun=True and nativeWrites=False')
    source_fields = set(packet.get('sourceFields') or [])
    target_fields = set(packet.get('targetFields') or [])
    mapping = packet.get('fieldMapping') or {}
    if not source_fields or set(mapping) != source_fields:
        raise ValueError('All sourceFields must be explicitly mapped')
    if not set(mapping.values()).issubset(target_fields):
        raise ValueError('Mapped target fields must exist in targetFields')
    if packet.get('sourceCount') != packet.get('reconciledCount'):
        raise ValueError('Source and reconciled record counts must match')
    return {'passed': True, 'mappedCount': len(mapping)}
