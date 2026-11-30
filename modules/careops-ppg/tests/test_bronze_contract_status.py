# SPDX-License-Identifier: Apache-2.0
import copy
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from check_bronze_contracts import check
CATALOGUE=json.loads((Path(__file__).resolve().parents[1]/'config/bronze/dataset-contracts.json').read_text())


class ContractStatusTests(unittest.TestCase):
    def test_bundle_cannot_claim_completion_with_undeployed_sibling(self):
        catalogue=copy.deepcopy(CATALOGUE)
        parent=next(x for x in catalogue['datasets'] if x['dataset_id']=='jsa_ivi_anzsco4_remoteness')
        parent['status']='publication_bundle_children_qualified';parent['runtime_contract']['status']='not_deployed_bundle_parent'
        parent['table_datasets'][0]['status']='contract_defined_not_deployed';parent['table_datasets'][0]['runtime_contract']['status']='not_qualified_not_deployed'
        self.assertTrue(any('bundle child completion is incomplete' in e for e in check(catalogue)['errors']))

    def test_child_cannot_claim_qualified_runtime_without_native_output_proof(self):
        catalogue=copy.deepcopy(CATALOGUE)
        parent=next(x for x in catalogue['datasets'] if x['dataset_id']=='jsa_ivi_anzsco4_remoteness')
        child=parent['table_datasets'][0];child['status']='native_qualified_runtime_enabled';child['runtime_contract']['status']=child['status'];child['verification']={}
        self.assertTrue(any('qualified child native output/timer/alert evidence missing' in e for e in check(catalogue)['errors']))
        child['verification']={'original_bytes_verified':True,'parquet_bytes_verified':True,'local_timer_run_exit_code':False,'flow_failure_alerts_off':True}
        self.assertTrue(any('qualified child native output/timer/alert evidence missing' in e for e in check(catalogue)['errors']))


if __name__=='__main__':unittest.main()
