import os
"""Stream one verified full ABS part as native List payload JSONL.

SPDX-License-Identifier: Apache-2.0
No fetch, temporary payload file, source state or native mutation.
"""
import argparse
import json
from pathlib import Path
from ppg_bronze_abs_list_row import part_rows
from ppg_bronze_abs import validate
from ppg_bronze_utilisation import canonical

DATASETS=('abs_erp_sa2','abs_lfs_monthly','abs_census2021_age_sa2','abs_census2021_occupation_sa2')


def run_cli():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',choices=DATASETS,required=True)
    parser.add_argument('--manifest',type=Path,required=True)
    parser.add_argument('--part',required=True)
    args=parser.parse_args()
    c=json.loads(Path('config/bronze',args.dataset+'.json').read_text());validate(c)
    if c['dataset_id']!=args.dataset:raise ValueError('Literal ABS payload identity drift')
    manifest=args.manifest.resolve();m=json.loads(manifest.read_text())
    root=Path(os.environ.get('BRONZE_DATA_ROOT', '.local/ppg-bronze-intake-20261106'), args.dataset).resolve()
    if manifest!=root/'batches'/m['batch_id']/'manifest.json':raise ValueError('Exact promoted ABS batch required')
    for row in part_rows(c,manifest,args.part):print(canonical(row))


if __name__=='__main__':run_cli()
