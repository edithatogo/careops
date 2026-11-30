"""Reject known old model/cache and metadata regressions in a saved PBIX.

A passing result is NOT an attestation about opaque binary model contents.
Re-open in Desktop and validate a saved PBIP as required by T05.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path
import zipfile
from project_utils import save_json
from audit_pbix import decode
from validate_project import LEGACY

def reference_model_digest(audit: Path, expected_sha256: str) -> str:
    """Use only the explicitly selected, hash-bound private source audit."""
    if not re.fullmatch(r'[0-9a-f]{64}', expected_sha256 or ''):
        raise ValueError('Exact reference audit SHA-256 required')
    raw = audit.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError('Reference audit bytes differ')
    try:
        old = json.loads(raw)['original']['entries']['DataModel']['sha256']
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError('Reference audit lacks the original model digest') from exc
    if not isinstance(old, str) or not re.fullmatch(r'[0-9a-f]{64}', old):
        raise ValueError('Invalid original model digest')
    return old


def inspect(path:Path, *, reference_audit:Path, reference_audit_sha256:str)->dict:
    old=reference_model_digest(reference_audit, reference_audit_sha256)
    flags=[];scanned=0
    with zipfile.ZipFile(path) as archive:
        if 'DataModel' in archive.namelist():
            digest=hashlib.sha256(archive.read('DataModel')).hexdigest()
            if digest==old: flags.append('Active model equals the original employment model byte-for-byte')
        else: digest=None
        for name in archive.namelist():
            if name in {'Report/Layout','Report/LinguisticSchema','DiagramLayout','DiagramState'} or name.endswith(('.tmdl','.json')):
                data=archive.read(name)
                if not data: continue
                try: text=decode(data)
                except UnicodeError: continue
                scanned+=1
                if LEGACY.search(text): flags.append('Employment vocabulary in '+name)
                if 'Sql.Database' in text: flags.append('SQL query remains in '+name)
    return {'status':'FAIL' if flags else 'PASS_METADATA_GATE_ONLY','flags':flags,'active_model_sha256':digest,'metadata_entries_scanned':scanned,'binary_model_semantics_decoded':False,'required_next_check':'Reopen in Desktop and inspect active model; save PBIP and validate its definitions.'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('pbix',type=Path);p.add_argument('--reference-audit',type=Path,required=True);p.add_argument('--reference-audit-sha256',required=True);p.add_argument('--output',type=Path);args=p.parse_args()
    result=inspect(args.pbix,reference_audit=args.reference_audit,reference_audit_sha256=args.reference_audit_sha256)
    if args.output: save_json(args.output,result)
    print(json.dumps(result,indent=2));raise SystemExit(1 if result['flags'] else 0)
