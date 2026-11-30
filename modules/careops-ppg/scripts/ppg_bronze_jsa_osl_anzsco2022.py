"""Lossless annual OSL unit-group capture and full source List payload.

SPDX-License-Identifier: Apache-2.0
"""
import json
from pathlib import Path
import polars as pl
from ppg_bronze_jsa_ivi4 import prepare_wide, run_cli, digest, canonical, source_release


def prepare(contract, body, source_url, output):
    result = prepare_wide(contract, body, source_url, output,
        expected_dataset='jsa_osl_6digit_anzsco2022', dimension_names=('OccupationCode','OccupationTitle',
        'NationalRating','ConfidenceLabel','SkillLevelText','MajorGroupText'), state_index=None, layout='rows')
    path=Path(result['manifest']);manifest=json.loads(path.read_text())
    expected_year=source_release(contract,source_url)[1].year
    if type(manifest.get('release_year')) is not int or manifest['release_year']!=expected_year or manifest.get('release_month') is not None:
        raise ValueError('Annual manifest year drift')
    frame=pl.read_parquet(path.parent/'records.parquet');rows=[]
    for row in frame.iter_rows(named=True):
        rows.append({'ObservationKey':digest(canonical([manifest['batch_id'],row['SourceKey']]).encode()),
            'SourceKey':row['SourceKey'],'BatchId':manifest['batch_id'],
            'RatingYear':manifest['release_year'],'Classification':'ANZSCO 2022',
            **{key:row[key] for key in ['OccupationCode','OccupationTitle','NationalRating','SkillLevelText','MajorGroupText','SourceRecordJson']},
            'ConfidenceLabelJson':canonical(row['ConfidenceLabel'])})
    target=path.parent/'pending-list.json';body=canonical(rows)+'\n'
    if target.exists() and target.read_text()!=body:raise ValueError('Immutable List payload drift')
    if not target.exists():target.write_text(body);target.chmod(0o600)
    return {**result,'list_payload':str(target)}


if __name__=='__main__':run_cli('config/bronze/jsa_osl_6digit_anzsco2022.json',prepare)
