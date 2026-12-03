"""Deterministic file evidence and fail-closed source-release checks."""
from __future__ import annotations
import hashlib,re
from pathlib import Path,PurePosixPath
from urllib.parse import urlsplit
from .model import canonical_bytes

SOURCE_CHECKS = ('tests', 'contracts', 'privacy', 'security', 'parent_ci', 'source_rights')
RESULT_CHECKS = ('independent_review', 'cohort_validation')
REQUIRED = SOURCE_CHECKS + RESULT_CHECKS

def file_manifest(root,paths):
    root=Path(root).resolve();out=[]
    if not paths or len(paths)!=len(set(paths)):raise ValueError('nonempty distinct source paths required')
    for text in sorted(paths):
        p=PurePosixPath(text)
        if p.is_absolute() or '..' in p.parts or '\\' in text:raise ValueError('path traversal refused')
        current=root
        for part in p.parts:
            current=current/part
            if current.is_symlink():raise ValueError('symlink refused in release inventory')
        if not current.is_file() or not current.resolve().is_relative_to(root):raise ValueError('source outside inventory root')
        data=current.read_bytes();out.append({'path':p.as_posix(),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    return {'files':out,'code_digest':hashlib.sha256(canonical_bytes(out)).hexdigest()}

def evaluate(checks,*,runtime_version,expected_runtime,code_digest):
    if not re.fullmatch(r'[a-f0-9]{64}',code_digest):raise ValueError('exact code digest required')
    blockers=[]
    if runtime_version!=expected_runtime:blockers.append('runtime_version')
    for name in REQUIRED:
        item=checks.get(name)
        valid=isinstance(item,dict) and item.get('status')=='passed' and item.get('code_digest')==code_digest
        if valid:
            valid=bool(re.fullmatch(r'[a-f0-9]{64}',str(item.get('artifact_sha256',''))))
            valid=valid and bool(item.get('authority')) and urlsplit(item.get('evidence_uri','')).scheme in {'https','file'}
        if not valid:blockers.append(name)
    source_blockers = [name for name in blockers if name not in RESULT_CHECKS]
    blockers.append('independent_acceptance')  # Structural receipts cannot authenticate human decisions.
    return {'schema_version':'1.0.0','scope':'source_only','runtime_version':runtime_version,'expected_runtime':expected_runtime,
            'code_digest':code_digest,'source_gate_passed':not source_blockers,
            'source_blockers':source_blockers,'archive_eligible':False,'blockers':blockers,
            'native_deployed':False,'dataset_validated':False,
            'limitation':'Structural evidence gate only; does not authenticate reviewer authority, deploy software or certify a publication census.'}
