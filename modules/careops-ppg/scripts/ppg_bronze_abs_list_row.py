"""Lossless SharePoint row projection for the four full ABS API intakes.

SPDX-License-Identifier: Apache-2.0
Pure projection only; no native writes, source selection or checkpoint updates.
"""
import json
from pathlib import Path
from ppg_bronze_abs_prepare import row_key
from ppg_bronze_utilisation import canonical, digest


def fields(c):
    names = c['csv_columns']
    system = {'BronzeDatasetId', 'BatchId', 'SourceKey', 'ObservationKey', 'SourceRecordJson', 'Notes'}
    if len(names) != len(set(names)) or system.intersection(names):
        raise ValueError('ABS source/List field collision')
    return {**{name: 'Text' for name in names}, **{name: 'Text' for name in system - {'Notes', 'SourceRecordJson'}},
            'SourceRecordJson': 'Note', 'Notes': 'Note'}


def project(c, row):
    fields(c)
    if set(row) != set(c['csv_columns']) | {'BronzeDatasetId', 'BatchId', 'SourceKey', 'ObservationKey', 'SourceRecordJson'}:
        raise ValueError('Complete ABS source row required')
    source = json.loads(row['SourceRecordJson'])
    if set(source) != set(c['csv_columns']) or any(not isinstance(source[k], str) or source[k] != row[k] for k in source):
        raise ValueError('ABS source value drift')
    batch = row['BatchId']; key = row_key(c, source)
    if (row['BronzeDatasetId'] != c['dataset_id'] or row['SourceKey'] != key
            or len(batch) != 64 or any(char not in '0123456789abcdef' for char in batch)
            or row['ObservationKey'] != digest(canonical([batch, key]).encode())):
        raise ValueError('ABS source identity drift')
    # SharePoint projects an empty Text value as null. The full JSON retains
    # the publisher's exact empty string, separately from zero/suppression.
    return {**row, **{name: value if value else None for name, value in source.items()}}


def part_rows(c, manifest, part):
    """Verify and stream one complete prepared part without a JSONL copy."""
    from ppg_bronze_abs_prepare import list_payload_rows
    m = json.loads(Path(manifest).read_text())
    selected = [p for p in m['record_parts'] if p['name'] == part]
    if len(selected) != 1:
        raise ValueError('One exact ABS source part required')
    count = 0
    for row in list_payload_rows(c, manifest, part):
        count += 1
        yield project(c, row)
    if count != selected[0]['rows']:
        raise ValueError('Complete ABS List part row count drift')
