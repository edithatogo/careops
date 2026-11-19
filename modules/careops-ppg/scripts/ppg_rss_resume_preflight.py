"""Read-only RSS resume eligibility checks; does not submit a flow run."""
from __future__ import annotations

from datetime import datetime, timezone
from scripts.ppg_rss_recovery_record import validate_record


def validate_resume(run, *, environment, flow, origin, snapshot_key, claim_record,
                    observed_at, now):
    """Validate exact-target terminal run evidence and the supplied claim binding.

    The caller must obtain `run` and claim bytes through qualified native reads,
    verify the claim's stable native pins, and keep submission under its own
    one-send lease. This pure check does not authenticate evidence or authorize a run.
    """
    if not all(isinstance(v, str) and v and '/' not in v for v in (environment, flow, origin)):
        raise ValueError('exact literal environment, flow and origin required')
    if not isinstance(run, dict) or not isinstance(run.get('properties'), dict):
        raise ValueError('exact native run read required')
    suffix = f'/environments/{environment}/flows/{flow}/runs/{origin}'
    run_id = run.get('id')
    if (run.get('name') != origin or not isinstance(run_id, str)
            or run_id not in {prefix + suffix for prefix in ('/providers/Microsoft.Flow', '/providers/Microsoft.ProcessSimple')}):
        raise ValueError('native run target or origin differs')
    properties = run['properties']
    if properties.get('status') not in {'Succeeded', 'Failed', 'Cancelled', 'TimedOut'} or not properties.get('endTime'):
        raise ValueError('original run is not confirmed terminal')
    if not all(isinstance(v, datetime) and v.tzinfo is not None and v.utcoffset() is not None for v in (observed_at, now)):
        raise ValueError('timezone-aware observation timestamps required')
    try:
        ended = datetime.fromisoformat(properties['endTime'].replace('Z', '+00:00'))
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError('valid terminal time required') from exc
    if ended.tzinfo is None or ended.utcoffset() is None or ended > observed_at:
        raise ValueError('terminal time must precede native observation')
    age = (now.astimezone(timezone.utc) - observed_at.astimezone(timezone.utc)).total_seconds()
    if not 0 <= age <= 300:
        raise ValueError('fresh exact-target run read required')
    validate_record(claim_record, snapshot_key, origin)
    return {'eligibleForFurtherPreflight': True, 'nativeReadAuthenticated': False,
            'claimPinsVerified': False, 'runAuthorized': False, 'terminalStatus': properties['status']}


def validate_claim_readback(raw, before, after, *, expected_path, snapshot_key, origin):
    """Check claim bytes and stable native identity; does not authenticate their source."""
    import hashlib
    import json
    import uuid
    if (not isinstance(expected_path, str) or not expected_path.startswith('/')
            or not expected_path.endswith('/rss-claim-' + snapshot_key + '.json')):
        raise ValueError('exact claim path required')
    if not isinstance(raw, bytes) or not 0 < len(raw) <= 6 * 1048576:
        raise ValueError('bounded claim bytes required')
    keys = ('UniqueId', 'ETag', 'Length', 'UIVersionLabel', 'ServerRelativeUrl')
    if any(not isinstance(x, dict) or any(k not in x for k in keys) for x in (before, after)):
        raise ValueError('complete before and after native pins required')
    if any(str(before[k]) != str(after[k]) for k in keys):
        raise ValueError('claim native identity or version changed during read')
    try:
        identity = uuid.UUID(str(before['UniqueId']))
    except (TypeError, ValueError, AttributeError) as exc:
        raise ValueError('valid native claim identity required') from exc
    length_value = before['Length']
    if (identity.int == 0 or isinstance(length_value, bool)
            or not (type(length_value) is int or isinstance(length_value, str)
                    and length_value.isascii() and length_value.isdecimal())):
        raise ValueError('valid native claim identity and integer length required')
    length = int(length_value)
    if (not isinstance(before['ETag'], str) or not before['ETag']
            or before['UIVersionLabel'] != '1.0' or before['ServerRelativeUrl'] != expected_path
            or length != len(raw)):
        raise ValueError('claim native pins or byte length differ')
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate claim JSON key')
            result[key] = value
        return result
    try:
        record = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_pairs)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError('valid UTF-8 claim JSON required') from exc
    validate_record(record, snapshot_key, origin)
    return {'claimPinsVerified': True, 'nativeReadAuthenticated': False,
            'runAuthorized': False, 'claimSHA256': hashlib.sha256(raw).hexdigest()}


def validate_resume_readback(run, *, environment, flow, origin, snapshot_key,
                             claim_bytes, claim_before, claim_after, expected_path,
                             observed_at, now):
    """Combine terminal-run and immutable-claim checks before native authorization.

    Inputs must be collected by an authenticated operator, which must independently
    bind the live account, qualify destination effects and enforce its one-send lease.
    A passing result never authorizes or submits a flow run.
    """
    import json
    pin_proof = validate_claim_readback(claim_bytes, claim_before, claim_after,
        expected_path=expected_path, snapshot_key=snapshot_key, origin=origin)
    record = json.loads(claim_bytes.decode('utf-8'))  # duplicates already refused above
    run_proof = validate_resume(run, environment=environment, flow=flow, origin=origin,
        snapshot_key=snapshot_key, claim_record=record, observed_at=observed_at, now=now)
    return {'runStatus': run_proof['terminalStatus'], 'claimSHA256': pin_proof['claimSHA256'],
            'claimPinsVerified': True, 'nativeReadAuthenticated': False,
            'destinationEffectsQualified': False, 'runAuthorized': False}


def main():
    """Validate a single private JSON input from a qualified read-only operator."""
    import base64
    import json
    import sys
    try:
        if sys.version_info[:3] != (3, 15, 1):
            raise ValueError('qualified repo-local Python 3.15.1 required')
        data = json.load(sys.stdin)
        if set(data) != {'run', 'environment', 'flow', 'origin', 'snapshotKey', 'claimBase64',
                         'claimPin', 'expectedPath', 'observedAt', 'now'}:
            raise ValueError('exact native preflight payload required')
        raw = base64.b64decode(data['claimBase64'], validate=True)
        observed = datetime.fromisoformat(data['observedAt'].replace('Z', '+00:00'))
        now = datetime.fromisoformat(data['now'].replace('Z', '+00:00'))
        result = validate_resume_readback(data['run'], environment=data['environment'],
            flow=data['flow'], origin=data['origin'], snapshot_key=data['snapshotKey'],
            claim_bytes=raw, claim_before=data['claimPin'], claim_after=data['claimPin'],
            expected_path=data['expectedPath'], observed_at=observed, now=now)
        print(json.dumps(result, separators=(',', ':')))
    except (ValueError, TypeError, KeyError, AttributeError) as exc:
        print(json.dumps({'eligible': False, 'error': type(exc).__name__, 'reason': str(exc), 'runAuthorized': False}), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
