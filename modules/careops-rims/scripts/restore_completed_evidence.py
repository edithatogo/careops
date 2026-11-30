"""Verify or restore downloaded completed-evidence bundles without overwriting.

Use the selected repository Python 3.15.1. No authentication or network calls.
SPDX-License-Identifier: Apache-2.0
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import shutil
import tempfile
import tarfile


class Parts(io.RawIOBase):
    def __init__(self, paths):
        self.paths=iter(paths);self.current=None
    def readable(self):return True
    def readinto(self, buffer):
        while True:
            if self.current is None:
                try:self.current=next(self.paths).open('rb')
                except StopIteration:return 0
            n=self.current.readinto(buffer)
            if n:return n
            self.current.close();self.current=None
    def close(self):
        if self.current:self.current.close()
        super().close()


def safe(name):
    p=PurePosixPath(name)
    if p.is_absolute() or not p.parts or '..' in p.parts or '\\' in name:
        raise ValueError('Unsafe restoration member')
    return p


def verify(directory, destination=None):
    directory=Path(directory)
    marker=json.loads((directory/'complete.json').read_text())
    if marker['format']!='rims-completed-evidence-archive-v1' or marker['complete'] is not True:
        raise ValueError('Complete offload marker required')
    for f in marker['files']:
        safe(f['name']);p=directory/f['name']
        if p.is_symlink() or p.stat().st_size!=f['bytes']:raise ValueError('Archive part length/type differs')
        h=hashlib.sha256()
        with p.open('rb')as stream:
            while b:=stream.read(1048576):h.update(b)
        if h.hexdigest()!=f['sha256']:raise ValueError('Archive part hash differs')
    index=json.loads((directory/'evidence-index.json').read_text());expected={}
    for f in index['files']:
        safe(f['relative']);s=f['source'];safe(s['member']);key=(s['bundle'],s['member'])
        value=(f['sha256'],f['bytes'])
        if key in expected and expected[key]!=value:raise ValueError('Duplicate restoration source conflict')
        expected[key]=value
    if destination is not None:
        destination=Path(destination)
        if destination.exists():raise ValueError('A new empty restoration destination is required')
        destination.mkdir(mode=0o700,parents=True)
    unique=0;total=0
    with tempfile.TemporaryDirectory(prefix='rims-offload-restore-',dir=destination)if destination else tempfile.TemporaryDirectory(prefix='rims-offload-verify-')as scratch:
        blobs={}
        for bundle in index['bundles']:
            with io.BufferedReader(Parts([directory/f['name'] for f in bundle['parts']]))as stream,tarfile.open(fileobj=stream,mode='r|gz')as tar:
                for member in tar:
                    key=(bundle['id'],member.name);safe(member.name)
                    if not member.isfile() or key not in expected:raise ValueError('Unexpected or nonregular archive member')
                    wanted,size=expected.pop(key);h=hashlib.sha256();n=0
                    out=Path(scratch)/wanted if destination else None
                    with tar.extractfile(member)as source:
                        output=out.open('xb')if out else None
                        try:
                            while b:=source.read(1048576):
                                h.update(b);n+=len(b)
                                if output:output.write(b)
                        finally:
                            if output:output.close()
                    if n!=size or h.hexdigest()!=wanted:raise ValueError('Restored member hash differs')
                    if out:blobs[key]=out
                    unique+=1;total+=n
        if expected:raise ValueError('Missing archive members')
        if destination:
            root_names={b['id']:Path(b['root']).name for b in index['bundles']}
            if len(set(root_names.values()))!=len(root_names):raise ValueError('Ambiguous restoration roots')
            for f in index['files']:
                source=f['source'];out=destination/root_names[next(b['id']for b in index['bundles']if b['root']==f['root'])]/f['relative']
                out.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
                with blobs[(source['bundle'],source['member'])].open('rb')as src,out.open('xb')as dst:shutil.copyfileobj(src,dst)
                out.chmod(0o600)
    return {'status':'PASS_COMPLETE_RESTORATION_VERIFICATION','original_files':len(index['files']),'unique_payloads_verified':unique,'unique_bytes_verified':total,'restored':destination is not None}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--artifacts',required=True);p.add_argument('--destination');a=p.parse_args()
    print(json.dumps(verify(a.artifacts,a.destination)))
