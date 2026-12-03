# SPDX-License-Identifier: Apache-2.0
"""Check bronze intake boundaries without acquiring data or changing native state."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path


def check(catalogue):
    errors = []
    datasets = catalogue.get('datasets', [])
    ids, flows, namespaces, lists = set(), set(), set(), set()
    children = 0

    def require(condition, identity, message):
        if not condition:
            errors.append(f'{identity}: {message}')

    def identity(entry):
        ident = entry.get('dataset_id', '')
        require(bool(re.fullmatch(r'[a-z][a-z0-9_]+', ident)), ident, 'invalid dataset ID')
        require(ident not in ids, ident, 'duplicate dataset ID')
        ids.add(ident)
        flow = entry.get('flow_name')
        require(flow == f'bronze_{ident}_intake', ident, 'flow must belong to this dataset')
        require(flow not in flows, ident, 'duplicate flow name')
        flows.add(flow)
        storage = entry.get('storage_contract', {})
        namespace = storage.get('namespace')
        require(namespace == f'bronze/{ident}', ident, 'missing independent storage namespace')
        require(namespace not in namespaces, ident, 'shared storage namespace')
        namespaces.add(namespace)
        title = storage.get('list_title')
        if title:
            require(title.casefold() not in lists, ident, 'shared List title')
            lists.add(title.casefold())
        runtime = entry.get('runtime_contract', {})
        require(runtime.get('concurrency') == 1, ident, 'concurrency must be one')
        require(bool(runtime.get('status')), ident, 'runtime qualification status missing')
        return ident

    require(catalogue.get('schema_version') == 1, 'catalogue', 'unsupported schema version')
    require(bool(catalogue.get('qualification_policy')), 'catalogue', 'qualification policy missing')
    for entry in datasets:
        ident = identity(entry)
        for field in ('source', 'source_grain', 'source_key_policy', 'cadence', 'licence',
                      'status', 'verification', 'activation_requirements'):
            require(bool(entry.get(field)), ident, f'missing {field}')
        storage = entry.get('storage', [])
        require('original' in storage, ident, 'original retention required')
        require(bool(entry.get('retention', {}).get('originals')), ident, 'original policy missing')
        require(bool(entry.get('retention', {}).get('revisions')), ident, 'revision policy missing')
        paths = entry.get('storage_contract', {}).get('paths', {})
        require(all(paths.get(k) for k in ('originals', 'parquet', 'manifest', 'state')),
                ident, 'storage paths/state reservation missing')
        source = entry.get('source', {})
        require(any(source.get(k) for k in ('data_url', 'download_url', 'metadata_url',
                                          'landing_url')), ident, 'source URL missing')
        require(bool(source.get('selection') or source.get('query_scope')),
                ident, 'complete source selection missing')
        if entry.get('delivery') == 'record_api':
            require({'original', 'parquet', 'dedicated_sharepoint_list'} <= set(storage),
                    ident, 'API original/Parquet/List contract incomplete')
            require(bool(entry.get('storage_contract', {}).get('list_title')),
                    ident, 'dedicated API List reservation missing')
        if entry.get('status') == 'supporting_original_no_parquet_claim':
            require('parquet' not in storage, ident, 'supporting PDF cannot claim observation Parquet')
        if entry.get('status') == 'publication_bundle_children_qualified':
            require(str(entry.get('deployment_role', '')).startswith('publication_bundle')
                    and bool(entry.get('table_datasets')), ident, 'bundle children required')
            require(all(child.get('status') == 'native_qualified_runtime_enabled'
                        for child in entry.get('table_datasets', [])), ident,
                    'bundle child completion is incomplete')
            require(entry.get('runtime_contract', {}).get('status') == 'not_deployed_bundle_parent',
                    ident, 'bundle parent must not claim an importer runtime')
        elif entry.get('status') == 'native_seed_in_progress':
            require(entry.get('runtime_contract', {}).get('status') == 'deployed_acceptance_pending',
                    ident, 'seed runtime must retain acceptance-pending status')
            require(entry.get('verification', {}).get('native_objects_provisioned') is True
                    and entry.get('verification', {}).get('flow_started') is True,
                    ident, 'seed requires provisioned native objects and started admission')
        elif entry.get('status') != 'native_qualified_runtime_enabled':
            require(entry.get('runtime_contract', {}).get('status') == 'not_qualified_not_deployed',
                    ident, 'undeployed contract claims qualified runtime')
        sheets = source.get('sheets', [])
        for child in entry.get('table_datasets', []):
            children += 1
            cid = identity(child)
            require(child.get('inherits_from') == ident, cid, 'source inheritance missing')
            require(child.get('source_sheet') in sheets, cid, 'sheet absent from inspected source')
            require(bool(child.get('source_grain')), cid, 'source grain missing')
            require(bool(child.get('original_file_policy')), cid, 'full original retention missing')
            require(bool(child.get('storage_contract', {}).get('state')), cid, 'independent state missing')
            status = child.get('status')
            runtime = child.get('runtime_contract', {}).get('status')
            if status == 'native_qualified_runtime_enabled':
                require(runtime == status, cid, 'child runtime qualification missing')
                require(child.get('storage_contract', {}).get('binding_status') == 'native_verified_private_binding',
                        cid, 'qualified child native binding missing')
                proof = child.get('verification', {})
                require(proof.get('original_bytes_verified') is True
                        and proof.get('parquet_bytes_verified') is True
                        and type(proof.get('local_timer_run_exit_code')) is int
                        and proof['local_timer_run_exit_code'] == 0
                        and proof.get('flow_failure_alerts_off') is True,
                        cid, 'qualified child native output/timer/alert evidence missing')
            elif status == 'native_seed_in_progress':
                require(runtime == 'deployed_acceptance_pending', cid, 'child seed runtime must retain pending status')
                require(child.get('verification', {}).get('native_objects_provisioned') is True
                        and child.get('verification', {}).get('flow_started') is True,
                        cid, 'child seed requires native stores and started flow')
            else:
                require(runtime == 'not_qualified_not_deployed', cid, 'undeployed child claims qualified runtime')

    require(bool(datasets), 'catalogue', 'no contracts')
    return {'products': len(datasets), 'table_definitions': children,
            'identities': len(ids), 'bundle_parents': sum(bool(d.get('table_datasets')) for d in datasets),
            'source_statuses': dict(Counter(d.get('status') for d in datasets)),
            'table_statuses': dict(Counter(c.get('status') for d in datasets for c in d.get('table_datasets', []))),
            'qualified_runtimes': sum(d.get('status') == 'native_qualified_runtime_enabled'
                for d in datasets) + sum(c.get('status') == 'native_qualified_runtime_enabled'
                for d in datasets for c in d.get('table_datasets', [])),
            'errors': errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalogue', type=Path, default=Path('config/bronze/dataset-contracts.json'))
    args = parser.parse_args()
    result = check(json.loads(args.catalogue.read_text()))
    print(json.dumps(result, indent=2))
    return bool(result['errors'])


if __name__ == '__main__':
    raise SystemExit(main())
