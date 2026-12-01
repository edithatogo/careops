"""Reconcile typed definition companions to original CSVs; export field dictionaries only.

No native access or deployment. A proposed type is not a verified native field.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

from registry_import import write_xlsx

ROOT = Path(__file__).resolve().parents[1]
INDEX = Path('portfolio/typed-definition-inventory.v1.json')
SCHEMA = Path('portfolio/typed-definition.schema.v1.json')
KINDS = {'string', 'integer', 'number', 'boolean', 'date-time'}
FLAGS = ('required', 'unique', 'indexed')
DSTATUS = {'declared-native-design', 'proposed-review-required'}
SHA = re.compile(r'[0-9a-f]{40}')
ID = re.compile(r'[A-Za-z][A-Za-z0-9-]*')
NATIVE_TYPES = {'Text': 'string', 'Note': 'string', 'Choice': 'string', 'DateTime': 'date-time', 'Number': 'number'}


def read_json(path: Path):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f'duplicate JSON key: {k}')
            out[k] = v
        return out
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)


def safe(root: Path, rel: str) -> Path:
    p = PurePosixPath(rel)
    if p.is_absolute() or '..' in p.parts or '\\' in rel or not p.parts:
        raise ValueError(f'unsafe source path: {rel}')
    path = root.joinpath(*p.parts)
    if not path.resolve().is_relative_to(root.resolve()) or any(x.is_symlink() for x in (path, *path.parents) if x != root and x.is_relative_to(root)):
        raise ValueError(f'unsafe resolved path: {rel}')
    return path


def blob_sha(path: Path) -> str:
    b = path.read_bytes()
    return hashlib.sha1(f'blob {len(b)}\0'.encode() + b, usedforsecurity=False).hexdigest()


def header(path: Path) -> list[str]:
    with path.open(encoding='utf-8-sig', newline='') as f:
        return next(csv.reader(f))


def check_source(root, entry):
    path = safe(root, entry['path'])
    if not SHA.fullmatch(entry['blobSHA']) or blob_sha(path) != entry['blobSHA']:
        raise ValueError(f'source blob changed: {entry["path"]}; reconcile, do not silently refresh')
    return path


def validate_definition(root: Path, d: dict, *, check_sources=True):
    if d['schemaVersion'] != 1 or not ID.fullmatch(d['definitionId']) or d['typeStatus'] not in DSTATUS:
        raise ValueError('unsupported definition identity/status')
    if d['deploymentAuthorized'] is not False or d['catalogueAdmission'] != 'source-only-until-reviewed':
        raise ValueError('definition cannot grant native access or catalogue admission')
    fields = d['fields']; names = [f['name'] for f in fields]
    if not names or len(set(names)) != len(names) or any(not isinstance(n,str) or not n.strip() for n in names):
        raise ValueError('empty or duplicate field names')
    for f in fields:
        if f['logicalType'] not in KINDS or any(f[k] is not None and type(f[k]) is not bool for k in FLAGS):
            raise ValueError(f'invalid field type/flag: {f["name"]}')
        c = f['choices']
        if c is not None and (not isinstance(c,list) or not all(isinstance(v,str) for v in c) or len(c) != len(set(c))):
            raise ValueError('invalid choice declaration')
        if c is not None and f['default'] is not None and f['default'] not in c:
            raise ValueError('default outside choices')
    if not d['sourceFiles']:
        raise ValueError('source required')
    if check_sources:
        for source in d['sourceFiles']:
            if header(check_source(root, source)) != names:
                raise ValueError(f'CSV column order differs: {source["path"]}')
    if d['typeStatus'] == 'declared-native-design':
        if d['authority']['nativeReadback'] is not False:
            raise ValueError('native readback not established by this adapter')
        if check_sources:
            design = read_json(check_source(root, d['authority']))
            # Preserve source list name and exact physical type/choice declaration.
            name = d['sourceFiles'][0]['path'].rsplit('/', 1)[-1].removesuffix('.csv')
            specs = design['lists'][name]['columns']
            if isinstance(specs, list):
                lookup = {f.get('internalName', f.get('name')): f for f in specs}
            else:
                lookup = specs
            for f in fields:
                native = lookup[f['name']]
                if isinstance(native,str):
                    nt, nc = native, None
                else:
                    nt, nc = native['type'], native.get('choices')
                if f['nativeType'] != nt or f['logicalType'] != NATIVE_TYPES[nt] or (f['choices'] or []) != (nc or []):
                    raise ValueError(f'native design differs: {name}/{f["name"]}')
    elif d['authority'] is not None or any(f['nativeType'] is not None for f in fields):
        raise ValueError('provisional definitions must not assert native types')
    return names


def tracked_csv(root: Path):
    out = subprocess.check_output(['git','-C',str(root),'ls-files','-z'], text=True)
    return {p for p in out.split('\0') if p.lower().endswith('.csv')}


def load_definitions(root: Path, *, check_sources=True, check_inventory=True):
    index = read_json(root / INDEX)
    seen_ids, seen_paths, covered, definitions = set(), set(), {}, []
    for entry in index['definitions']:
        d = read_json(safe(root, entry['path']))
        if entry['id'] != d['definitionId'] or entry['status'] != d['typeStatus'] or d['sourceRevision'] != index['sourceRevision'] or d['definitionId'] in seen_ids:
            raise ValueError('definition index mismatch')
        validate_definition(root,d,check_sources=check_sources)
        for source in d['sourceFiles']:
            if source['path'] in covered:
                raise ValueError('source has multiple definitions')
            covered[source['path']] = (d['definitionId'],source['blobSHA'])
        definitions.append(d); seen_ids.add(d['definitionId'])
    for row in index['csvInventory']:
        p = row['path']
        if p in seen_paths:
            raise ValueError('duplicate inventory path')
        seen_paths.add(p)
        if row['definitionId'] is not None and covered.get(p) != (row['definitionId'],row['blobSHA']):
            raise ValueError(f'inventory definition mismatch: {p}')
        if row['definitionId'] is None and p in covered:
            raise ValueError('defined source marked excluded')
    if not set(covered).issubset(seen_paths):
        raise ValueError('unlisted definition source')
    if check_inventory and tracked_csv(root) != seen_paths:
        raise ValueError('tracked CSV inventory changed; classify new/removed paths before release')
    return definitions


DICT_HEADERS = ('Ordinal','Field','LogicalType','SharePointType','Required','Unique','Indexed','ChoicesJSON','DefaultJSON','ConstraintStatus','Format','Unit','Description','DefinitionStatus','SourceRevision')


def dictionary_rows(d):
    def literal(value):
        return None if value is None else json.dumps(value, ensure_ascii=False)
    for i,f in enumerate(d['fields'],1):
        yield [i,f['name'],f['logicalType'],f['nativeType'],f['required'],f['unique'],f['indexed'],literal(f['choices']),literal(f['default']),f['constraintStatus'],f['format'],f['unit'],f['description'],d['typeStatus'],d['sourceRevision']]


def write_bundle(definitions, output: Path):
    output.mkdir(parents=True,exist_ok=False)
    for d in definitions:
        stem = d['definitionId']
        # Blank flags mean unknown, not false; workbook is a dictionary, not live-list import.
        fields = [{'name':n,'type':'Number' if n=='Ordinal' else 'Boolean' if n in ('Required','Unique','Indexed') else 'Text'} for n in DICT_HEADERS]
        rows = list(dictionary_rows(d))
        (output / f'{stem}.definition.json').write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        with (output / f'{stem}.definition.csv').open('w',encoding='utf-8',newline='') as f:
            w = csv.writer(f); w.writerow(DICT_HEADERS)
            w.writerows([["'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x for x in row] for row in rows])
        write_xlsx(output / f'{stem}.definition.xlsx', fields, [dict(zip(DICT_HEADERS, row)) for row in rows], table_name='FieldDictionary', sheet_name='FieldDictionary')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,help='new local directory for generated dictionaries; not Git')
    args = parser.parse_args()
    definitions = load_definitions(ROOT)
    if args.output:
        write_bundle(definitions,args.output)
    print(f'Reconciled {len(definitions)} typed definitions. No tenant operations performed.')


if __name__ == '__main__':
    main()
