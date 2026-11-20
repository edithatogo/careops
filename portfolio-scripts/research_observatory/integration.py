"""Guarded additive CareOps integration. Dry-run default; no commit/push/merge.

The root source inventory and Conductor links are preserved. Requires a clean
feature branch, expected HEAD and the exact parent runtime before any write.
"""
from __future__ import annotations
import argparse, hashlib, json, os, platform, subprocess
from pathlib import Path

TRACK='chhhs_research_observatory_20261119'
ALLOWED=('portfolio-scripts/research_observatory/', 'portfolio-scripts/checks/test_observatory',
         'portfolio/research-observatory/', 'conductor/tracks/'+TRACK+'/', 'docs/research-observatory/')
WORKFLOW='.github/workflows/research-observatory.yml'
MARKER='<!-- external-research-observatory-20261119 -->'

def git(root,*args):
    return subprocess.check_output(['git',*args],cwd=root,text=True,stderr=subprocess.PIPE).strip()

def checked_path(root,relative):
    p=Path(relative)
    if p.is_absolute() or '..' in p.parts or '\\' in relative:raise ValueError('unsafe integration path')
    here=root
    for part in p.parts:
        here=here/part
        if here.is_symlink():raise ValueError('symlink source or destination refused')
    if here.exists() and not here.is_file():raise ValueError('file destination is not a regular file')
    return here

def source_files(source):
    result={}
    for p in sorted(source.rglob('*')):
        relative=p.relative_to(source).as_posix()
        if any(x in {'.git','__pycache__','.pytest_cache'} for x in p.relative_to(source).parts):continue
        if relative=='.gitignore' or p.suffix=='.pyc':continue
        if p.is_symlink():raise ValueError('overlay symlink refused')
        if not p.is_file():continue
        if not relative.startswith(ALLOWED) and relative!=WORKFLOW:raise ValueError('unexpected overlay path')
        result[relative]=checked_path(source,relative).read_bytes()
    if not result:raise ValueError('empty source overlay')
    return result

def _atomic(path,body):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.observatory-tmp')
    with tmp.open('xb') as f:f.write(body)
    try:os.replace(tmp,path)
    finally:
        if tmp.exists():tmp.unlink()

def install(source,target,*,apply=False,expected_head=None,runtime_version=None):
    source=Path(source);target=Path(target)
    if source.is_symlink() or target.is_symlink():raise ValueError('root symlink refused')
    source=source.resolve();target=target.resolve()
    if source==target or source.is_relative_to(target) or target.is_relative_to(source):raise ValueError('source and target must be disjoint')
    if Path(git(target,'rev-parse','--show-toplevel')).resolve()!=target:raise ValueError('target must be CareOps repository root')
    head=git(target,'rev-parse','HEAD');branch=git(target,'branch','--show-current')
    payloads=source_files(source);snapshots={};changes={}
    for relative,body in payloads.items():
        p=checked_path(target,relative);original=p.read_bytes() if p.exists() else None;snapshots[relative]=original
        if original is not None and original!=body:raise ValueError('existing source differs; reconcile explicitly rather than overwrite')
        if original is None:changes[relative]=body
    additions={
      'conductor/index.md':f'\n{MARKER}\n- [External research observatory](tracks/{TRACK}/index.md) — six-tier external-data programme; source-only implementation, operational acceptance held.\n',
      'conductor/tracks.md':f'\n{MARKER}\n## External research observatory — 19 November 2026\n\n- [~] [Six-tier programme](tracks/{TRACK}/index.md): source consolidation, enrichment, annotated views, translation, health-need comparability and evidence-qualified release. No private RIMS prerequisite; earlier tracks preserved.\n',
    }
    for relative,extra in additions.items():
        p=checked_path(target,relative)
        if not p.exists():raise ValueError('Conductor core missing; initialise or reconcile first')
        original=p.read_bytes();snapshots[relative]=original;text=original.decode('utf-8')
        if MARKER not in text:changes[relative]=(text.rstrip()+'\n'+extra).encode('utf-8')
    inventory=checked_path(target,'PUBLIC_SOURCE_FILES.json')
    original=inventory.read_bytes();snapshots['PUBLIC_SOURCE_FILES.json']=original;obj=json.loads(original)
    if obj.get('schemaVersion')!=1 or not isinstance(obj.get('files'),list) or not all(isinstance(x,str) for x in obj['files']):raise ValueError('unrecognised CareOps source inventory contract')
    names=sorted(set(obj['files'])|set(payloads)|set(additions))
    if names!=obj['files']:
        obj['files']=names;changes['PUBLIC_SOURCE_FILES.json']=(json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode()
    pin=checked_path(target,'.python-version').read_text().strip()
    result={'dry_run':not apply,'target_head':head,'target_branch':branch,'required_runtime':pin,
       'change_count':len(changes),'paths':sorted(changes),'applied':False,'upstream_pushed':False,
       'security_gates_modified':False,'earlier_tracks_preserved':True}
    if not apply:return result
    if not expected_head or expected_head!=head:raise ValueError('expected HEAD changed or not supplied')
    if not branch or branch in {'main','master'}:raise ValueError('apply requires an isolated feature branch')
    if pin!='3.15.1' or (runtime_version or platform.python_version())!=pin:raise ValueError('parent Python pin or execution runtime not qualified')
    if not changes:return result
    if git(target,'status','--porcelain'):raise ValueError('target worktree has in-flight changes; refusing writes')
    # Check the bytes again immediately before mutation. Race-free staging/merge
    # remains the responsibility of the real repository host, not this overlay.
    if git(target,'rev-parse','HEAD')!=expected_head:raise ValueError('HEAD changed during planning')
    for relative,original in snapshots.items():
        p=checked_path(target,relative);current=p.read_bytes() if p.exists() else None
        if current!=original:raise ValueError('destination changed during planning')
    done=[]
    try:
        for relative,body in sorted(changes.items()):
            p=checked_path(target,relative);_atomic(p,body);done.append(relative)
    except Exception:
        for relative in reversed(done):
            p=target/relative;original=snapshots[relative]
            if original is None:p.unlink(missing_ok=True)
            else:_atomic(p,original)
        raise
    result['applied']=True
    result['next_gate']='Inspect diff, run exact-runtime parent tests/security/privacy, then request a reviewed commit/PR. No push performed.'
    return result

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--target',type=Path,required=True)
    p.add_argument('--apply',action='store_true');p.add_argument('--expected-head')
    a=p.parse_args(argv)
    try:
        print(json.dumps(install(a.source,a.target,apply=a.apply,expected_head=a.expected_head),indent=2));return 0
    except (ValueError,OSError,subprocess.CalledProcessError) as exc:
        print('Integration refused: '+str(exc));return 2

if __name__=='__main__':raise SystemExit(main())
