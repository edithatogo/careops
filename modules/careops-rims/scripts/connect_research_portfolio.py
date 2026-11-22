"""Connect retained RIMS source assertions without inventing project crosswalks.

Reuses the project-link projection, retained relationship projection and NHMRC
people/organisation projection. This is a read-only consumer, not another store.
SPDX-License-Identifier: Apache-2.0
"""
from collections import Counter, defaultdict
import copy
import hashlib
import json
import re

from scripts.source_relationship_evidence import normalise_doi


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def connect(retained, project_links, people, publications, studies, project_basket=None, activities=None):
    """Keep source keys and all evidence; resolve publication aliases only uniquely.

    Source co-occurrence never supplies a project/award/trial or employment link.
    Missing joins remain visible. No candidate is promoted to a reviewed bridge.
    """
    if (retained.get('schema') != 'retained_research_relationship_projection_v9'
            or retained.get('native_write') is not False
            or retained.get('project_count') != len(retained['projects'])
            or people.get('format') != 'rims-people-organisation-links-v1'
            or project_links.get('source_identity_adjudication') is not False):
        raise ValueError('Existing retained source projections required')
    if any(project_links['bridges'].values()):
        raise ValueError('Reviewed project bridges require separate adoption; preserve original')
    aliases = defaultdict(set)
    canonical = set()
    for row in publications:
        key = row['CanonicalKey']
        if not isinstance(key, str) or not key or key in canonical:
            raise ValueError('Unique canonical publication keys required')
        canonical.add(key)
        aliases[key].add(key)
        doi = normalise_doi(row.get('DOI'))
        if doi:
            aliases['doi:' + doi].add(key)
        pmid = row.get('PMID')
        if pmid:
            if not isinstance(pmid, str) or not pmid.isdecimal() or int(pmid) <= 0:
                raise ValueError('Exact PMID text required')
            aliases['pmid:' + pmid].add(key)
    nodes = {}
    edges = []
    seen = set()

    def node(kind, key):
        if not isinstance(key, str) or not key or key != key.strip():
            raise ValueError('Exact source entity key required')
        source_key = key
        resolution = 'source_identity'
        if kind == 'publication':
            matches = aliases.get(key, set())
            resolution = 'unique_identifier' if len(matches) == 1 else 'ambiguous' if matches else 'external_or_unmatched'
            if len(matches) == 1:
                key = next(iter(matches))
        identity = kind + '|' + key
        item = nodes.setdefault(identity, dict(kind=kind, key=key, source_keys=[], resolution=resolution))
        if source_key not in item['source_keys']:
            item['source_keys'].append(source_key)
        return identity

    def add(identity, kind, fk, f, tk, t, evidence, *, state='candidate'):
        if identity in seen:
            raise ValueError('Duplicate source relationship identity')
        if state not in {'candidate', 'withdrawn'}:
            raise ValueError('Only source candidate/withdrawn assertions in this consumer')
        seen.add(identity)
        edges.append(dict(edge_key=identity, kind=kind, from_node=node(fk, f),
                          to_node=node(tk, t), state=state,
                          source_assertion=copy.deepcopy(evidence)))

    kinds = {
        'award_lead_authorship_candidate': ('award', 'publication'),
        'award_publication_reference': ('award', 'publication'),
        'crossref_publication_update': ('publication', 'publication'),
        'datacite_research_output_reference': ('research_output', 'publication'),
        'publication_award_crosswalk': ('publication', 'award'),
        'publication_study_reference': ('publication', 'trial'),
    }
    for key in sorted(canonical):
        node('publication', key)
    # Older retained projections used dora-project:<id>. The accepted journal
    # qualifies that ID by resource. Expand only the explicit resource assertions
    # and compare the entire set, never join project numbers across resources.
    expected_projects = set()
    for row in retained['projects']:
        if not row['key'].startswith('dora-project:') or not row['source_resource_ids']:
            raise ValueError('Explicit retained project resource identity required')
        for resource in row['source_resource_ids']:
            expected_projects.add('dora-project:' + resource + ':' + row['key'].removeprefix('dora-project:'))
    for row in retained['award_context']:
        node('award', row['key'])
    for row in retained['edges']:
        fk, tk = kinds[row['kind']]
        if row['kind'] == 'datacite_research_output_reference':
            resource = row.get('identifiers', {}).get('resource_type_general')
            fk = {'Dataset': 'dataset', 'Software': 'software'}.get(resource, fk)
        add(row['edge_key'], row['kind'], fk, row['from_key'], tk, row['to_key'], row, state=row['state'])
    source_projects = set()
    for row in project_links['records']:
        if row.get('identity_scope') != 'dora-source':
            continue  # Never union the retained fictional qualification record.
        if row['output_kind'] != 'dora' or not row['project_id'].startswith('dora-project:'):
            raise ValueError('Exact DoRA source project reference required')
        source_projects.add(row['project_id'])
        add('project-link:' + row['link_id'], 'source_project_activity', 'project', row['project_id'],
            'activity', row['output_id'], row, state=row['status'])
    for collection, fk, tk, ff, tf in [
        ('person_award_links', 'person', 'award', 'PersonKey', 'AwardKey'),
        ('organisation_award_links', 'organisation', 'award', 'OrganisationKey', 'AwardKey'),
    ]:
        if people[collection.removesuffix('s') + '_count'] != len(people[collection]):
            raise ValueError('People/award projection count drift')
        for row in people[collection]:
            add(collection + ':' + digest(row), row['RelationshipType'], fk, row[ff], tk, row[tf], row)
    for row in people['organisations']:
        identity = node('organisation', row['OrganisationKey'])
        nodes[identity]['reference'] = copy.deepcopy(row)
    study_keys = set()
    for row in studies:
        key = row['SourceKey']
        if key in study_keys:
            raise ValueError('Duplicate study register key')
        study_keys.add(key)
        identity = node('trial', key)
        nodes[identity]['register_record'] = copy.deepcopy(row)
    # Reconcile the exact source-scoped project set; an unrelated local project ID
    # cannot silently acquire source references via a numeric/name coincidence.
    if source_projects != expected_projects:
        raise ValueError('Retained project inventories differ; reconcile source generations')
    basket_diagnostics = []
    if (project_basket is None) != (activities is None):
        raise ValueError('Project basket and retained activity inventory required together')
    if project_basket is not None:
        def reference_key(value, field):
            prefix = 'ssa' if field in {'Review Reference', 'SSA REF'} else 'hrec'
            token = value.strip().casefold()
            # These two Queensland source columns carry HREC/SSA codes. Shared
            # placeholders, years or labels such as N/A are not identifiers.
            return token if re.match(r'^' + prefix + r'/[0-9]{2,4}/[^/\s]+/[0-9]+(?:\s|$)', token) else None

        references = defaultdict(list)
        for row in activities:
            key = 'dora-project:' + row['DORAResourceID'] + ':' + row['Project ID']
            if key not in source_projects:
                raise ValueError('Activity project outside accepted source inventory')
            for field in ('Review Reference', 'HREC (Ethics) Reference Number'):
                value = row[field]
                if not isinstance(value, str):
                    raise ValueError('Literal source reference text required')
                token = reference_key(value, field)
                if token:
                    references[(field, token)].append((key, value, digest(row)))
        basket_keys = set()
        for row in project_basket:
            if (not isinstance(row.get('id'), str) or not re.fullmatch(r'pj[0-9]+', row['id'])
                    or row.get('link') != 'https://dora.health.qld.gov.au/qldresearchjspui/cris/project/' + row['id']
                    or row['id'] in basket_keys):
                raise ValueError('Unique literal DoRA CRIS project ID/URL required')
            basket_keys.add(row['id'])
            key = 'dora-cris-project:' + row['id']
            identity = node('project', key)
            nodes[identity]['register_record'] = copy.deepcopy(row)
            for left, right in [('HREC', 'HREC (Ethics) Reference Number'), ('SSA REF', 'Review Reference')]:
                value = row[left]
                if not isinstance(value, str):
                    raise ValueError('Literal project basket reference required')
                token = reference_key(value, left)
                matches = references.get((right, token), []) if token else []
                # Keep each matching source occurrence and both literal values.
                # A shared ethics/site reference never merges the project keys.
                for target, other, source_hash in matches:
                    evidence = dict(basket_id=row['id'], basket_row_sha256=digest(row),
                        activity_row_sha256=source_hash, basket_field=left, basket_value=value,
                        activity_field=right, activity_value=other,
                        method='literal' if value == other else 'case_and_outer_whitespace_only',
                        project_identity_merge=False, match_count=len(matches))
                    add('project-reference:' + digest(evidence), 'source_project_reference_candidate',
                        'project', key, 'project', target, evidence)
                if not matches and value.strip():
                    basket_diagnostics.append(dict(project_key=key, field=left, reason='no_retained_reference_match'))
            if row.get('investigator'):
                basket_diagnostics.append(dict(project_key=key, field='investigator',
                    reason='source_role_label_retained; no_person_identifier_merge'))
    degree = Counter(
        endpoint for edge in edges if edge['state'] == 'candidate'
        for endpoint in (edge['from_node'], edge['to_node'])
    )
    for identity, row in nodes.items():
        row['source_keys'].sort()
        row['connected'] = degree[identity] > 0
    return dict(format='rims-connected-source-portfolio-v1',
                nodes=[nodes[k] for k in sorted(nodes)], edges=sorted(edges, key=lambda e: e['edge_key']),
                node_counts=dict(Counter(r['kind'] for r in nodes.values())),
                edge_counts=dict(Counter(e['kind'] for e in edges)),
                unresolved=copy.deepcopy(retained['unresolved']) + copy.deepcopy(people['unresolved']),
                ambiguous_publication_aliases=sorted(k for k, v in aliases.items() if len(v) > 1),
                project_basket_diagnostics=basket_diagnostics,
                source_input_sha256={k: digest(v) for k, v in dict(retained=retained,
                    project_links=project_links, people=people, publications=publications, studies=studies,
                    **({} if project_basket is None else dict(project_basket=project_basket, activities=activities))).items()},
                reviewed_bridge_count=0, native_acceptance=False,
                retained_project_references=copy.deepcopy(retained['projects']),
                boundary='Source assertions only; no inferred project crosswalk, employment, funding or identity approval')


def main():
    """Consume one private hash-bound bundle; never read a native source here."""
    import argparse
    import os
    from pathlib import Path
    from scripts.plan_publication_stub_restore import private_output, strict_json_loads
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    private_output(args.output, [args.input])
    inputs = strict_json_loads(args.input.read_bytes())
    required = {'retained', 'project_links', 'people', 'publications', 'studies'}
    if (set(inputs) != {'inputs', 'sha256'}
            or set(inputs['inputs']) not in (required, required | {'project_basket', 'activities'})):
        raise ValueError('Exact retained portfolio input bundle required')
    if digest(inputs['inputs']) != inputs['sha256']:
        raise ValueError('Portfolio input bundle hash mismatch')
    result = connect(**inputs['inputs'])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with os.fdopen(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
    print(json.dumps(dict(nodes=len(result['nodes']), edges=len(result['edges']), native_acceptance=False)))


if __name__ == '__main__':
    main()
