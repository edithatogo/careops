"""Offline DataCite persistence adapter for the existing Source Assertions register.

Prepare and reconcile bounded write candidates; this CLI has no native transport.
SPDX-License-Identifier: Apache-2.0
"""
import argparse
import copy
import hashlib
import json
import re
import sys
from pathlib import Path
from scripts.deploy_report_definition import strict
from scripts.relationship_revisions import append, validate_history
from scripts.outcome_persistence import digest
from scripts.outcome_intake import ROOT, save

FORMAT = 'datacite-source-assertion-v1'
FIELDS = {'SourceKey':'Text','Source':'Text','ContextKind':'Text','SourceID':'Text',
          'RelatedID':'Text','SourceURL':'Text','FullSummary':'Note',
          'SourceProjectionJSON':'Note','SourceProvenanceJSON':'Note'}


def recovered_revision(edge, raw, *, projection_raw, projection_sha256):
    """Convert retained candidate edges to byte-bound, unresolved revisions.

    The manifest here is the independently pinned retained edge projection, not
    a fresh provider generation. This verifies one response/relationship only;
    upstream query coverage and target inventory remain separate requirements.
    """
    from scripts.source_relationship_evidence import normalise_doi
    if (not re.fullmatch('[0-9a-f]{64}', projection_sha256)
            or hashlib.sha256(projection_raw).hexdigest() != projection_sha256
            or edge.get('kind') != 'datacite_research_output_reference'
            or edge.get('state') != 'candidate'
            or not isinstance(edge.get('evidence'), list) or not edge['evidence']):
        raise ValueError('Pinned retained candidate projection required')
    projection = strict(projection_raw)
    if edge not in projection['edges'] or not any(
            source.get('sha256') == hashlib.sha256(raw).hexdigest()
            for source in projection['sources']):
        raise ValueError('Edge or response is absent from pinned projection')
    evidence = [e for e in edge['evidence'] if e.get('raw_sha256') == hashlib.sha256(raw).hexdigest()]
    if not evidence:
        raise ValueError('Source response bytes differ from retained evidence')
    response = strict(raw)
    status = response.get('http_status')
    if 'body' in response:
        if status != 200:
            raise ValueError('Successful retained DataCite response required')
        body = response['body']
    else:
        # Older captures retain the JSON:API body only. They can supply local
        # candidates without inventing an HTTP status or new runtime acceptance.
        if status is not None or 'errors' in response or not isinstance(response.get('data'), list):
            raise ValueError('Retained JSON:API query body required')
        body = response
    if isinstance(body, str): body = strict(body.encode())
    records = body['data']
    if not isinstance(records, list):
        raise ValueError('Retained query record array required')
    selected = []
    for e in evidence:
        index = e['source_record_index']
        if type(index) is not int or not 0 <= index < len(records):
            raise ValueError('Exact source record index required')
        record = records[index]; attrs = record['attributes']
        doi = normalise_doi(attrs['doi'])
        if (normalise_doi(e['source_record_doi']) != doi
                or edge['from_key'] != 'datacite:' + doi):
            raise ValueError('Source output identity differs')
        relations = attrs['relatedIdentifiers']; ri = e['related_identifier_index']
        if type(ri) is not int or not 0 <= ri < len(relations):
            raise ValueError('Exact related identifier index required')
        relation = relations[ri]
        if (relation['relatedIdentifierType'] != 'DOI'
                or relation['relatedIdentifier'] != e['related_identifier']
                or relation['relatedIdentifierType'] != e['related_identifier_type']
                or relation['relationType'] != e['source_relation_type']
                or edge['to_key'] != 'doi:' + normalise_doi(relation['relatedIdentifier'])
                or attrs['types']['resourceTypeGeneral'] != edge['identifiers']['resource_type_general']
                or relation['relationType'] != edge['identifiers']['relation_type']
                or attrs.get('version') != edge['identifiers']['version']):
            raise ValueError('Retained relationship or output type differs')
        selected.append(record)
    if any(record != selected[0] for record in selected):
        raise ValueError('Conflicting repeated source records')
    record = dict(RelationshipKind='datacite_output_reference',
                  EvidenceKey=edge['edge_key'], FromKey=edge['from_key'], ToKey=edge['to_key'],
                  SourceSnapshotID='retained-projection:' + projection_sha256,
                  SourceManifestSHA256=projection_sha256,
                  ResourceTypeGeneralRaw=edge['identifiers']['resource_type_general'],
                  SourceRecord=copy.deepcopy(selected[0]), RetainedEdge=copy.deepcopy(edge),
                  RetainedHTTPStatus=status,
                  CanonicalMatchCount=0, CanonicalKeys=[], CanonicalKey='',
                  ReviewState='Not reviewed', Confidence='candidate', IdentityQualified=False,
                  CanonicalAdmission=False, MutationAuthorized=False, NativeG06Admission=False)
    revision = dict(record=record, revision_id='retained:' + digest(record),
                    supersedes=None, state='active', reason='Recovered retained source candidate; canonical mapping unresolved')
    prepare(None, revision)  # Reuse lineage, field-capacity and admission guards.
    return revision


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def project(history):
    heads = validate_history(history)
    if len(heads) != 1: raise ValueError('Exactly one source assertion lineage per item')
    kinds = set()
    for entry in history:
        record = entry['record']
        if record.get('RelationshipKind') != 'datacite_output_reference':
            raise ValueError('Only retained DataCite references; no grants or diagnostics')
        kinds.add(record['ResourceTypeGeneralRaw'])
        if any(not isinstance(k,str) or not k or k != k.strip() for k in record['CanonicalKeys']):
            raise ValueError('Exact canonical keys required')
    if len(kinds) != 1: raise ValueError('Dataset/software family cannot change through correction')
    head = history[-1]; record = head['record']
    projection = {'format':FORMAT,'state':head['state'],'revision_id':head['revision_id'],
                  'assertions':[record] if head['state']=='active' else [],
                  'history_sha256':digest(history),'native_admission':False}
    provenance = {'format':FORMAT,'history':history,'history_sha256':digest(history)}
    fields = {'SourceKey':'datacite-assertion:'+digest(history[0]['identity']),
              'Source':'DataCite','ContextKind':'datacite_output_reference',
              'SourceID':record['FromKey'],'RelatedID':record['ToKey'],'SourceURL':'',
              'FullSummary':f"{record['ResourceTypeGeneralRaw']} source assertion ({head['state']}; not reviewed): {record['FromKey']} -> {record['ToKey']}",
              'SourceProjectionJSON':encode(projection),'SourceProvenanceJSON':encode(provenance)}
    for field,kind in FIELDS.items():
        maximum=255 if kind=='Text' else 60000
        if len(fields[field].encode('utf-16-le'))//2 > maximum:
            raise ValueError('Field capacity exceeded: '+field)
    return fields


def history_from(fields):
    if set(fields) != set(FIELDS): raise ValueError('Exact managed-field preimage required')
    provenance = strict(fields['SourceProvenanceJSON'].encode())
    if not isinstance(provenance,dict) or provenance.get('format') != FORMAT:
        raise ValueError('Legacy or other producer row; explicit adoption required')
    history=provenance['history']
    if project(history) != fields: raise ValueError('History/projection or human-edit drift; reconcile first')
    return history


def prepare(snapshot, revision):
    before = copy.deepcopy(snapshot['fields']) if snapshot else None
    history = history_from(before) if before is not None else []
    updated = append(history, **revision)
    fields = project(updated)
    plan = {'format':FORMAT,'operation':'create' if snapshot is None else 'update',
            'item_id':None if snapshot is None else snapshot['item_id'],
            'etag':None if snapshot is None else snapshot['etag'],
            'before':before,'after':fields}
    validate(plan)
    return plan


def validate(plan):
    if set(plan) != {'format','operation','item_id','etag','before','after'} or plan['format']!=FORMAT:
        raise ValueError('Exact persistence envelope required')
    history=history_from(plan['after'])
    if plan['operation']=='create':
        if plan['before'] is not None or plan['item_id'] is not None or plan['etag'] is not None or len(history)!=1:
            raise ValueError('Create needs one initial revision and no existing item')
    elif plan['operation']=='update':
        if type(plan['item_id']) is not int or plan['item_id']<1 or not isinstance(plan['etag'],str) or not re.fullmatch(r'(?:W/)?"[^"\r\n]+"',plan['etag']):
            raise ValueError('Exact item identity and ETag required')
        old=history_from(plan['before'])
        if len(history) not in {len(old),len(old)+1} or history[:len(old)]!=old:
            raise ValueError('Append at most one revision; preserve immutable history')
        if plan['after']['SourceKey']!=plan['before']['SourceKey']:raise ValueError('Stable lineage key required')
    else:raise ValueError('Unsupported operation')
    return plan


def schema_requirements(schema):
    """Report only known retained-schema compatibility; never manufacture live proof."""
    fields={f['InternalName']:f for f in schema}
    if len(fields)!=len(schema):raise ValueError('Duplicate schema identities')
    result=[]
    for name,kind in FIELDS.items():
        field=fields.get(name,{})
        if field.get('TypeAsString')!=kind:raise ValueError('Missing/incompatible existing field: '+name)
        required={'ReadOnlyField':False}
        if kind=='Note':required.update(RichText=False,AppendOnly=False)
        if name=='SourceKey':required.update(Indexed=True,EnforceUniqueValues=True)
        for prop,value in required.items():
            outcome='unverified' if prop not in field else 'pass' if field[prop]==value else 'fail'
            result.append({'field':name,'check':prop,'outcome':outcome,'scope':'supplied schema snapshot'})
    return result


def bind_inventory(metadata, response, *, expected_id):
    """Bind one complete retained REST item response to exact list metadata.

    Counts alone are not atomic snapshot proof; each write still needs the
    executor's fresh exact-item/ETag check. No target or schema is provisioned.
    """
    if (metadata.get('Id') != expected_id
            or metadata.get('Title') != 'CHHHS RIMS | Data spaces | Source assertions - DEV'
            or metadata.get('EnableVersioning') is not True
            or type(metadata.get('ItemCount')) is not int or metadata['ItemCount'] < 0):
        raise ValueError('Exact versioned Source Assertions metadata required')
    if (not isinstance(response.get('value'), list)
            or any(response.get(k) for k in ('odata.nextLink', '@odata.nextLink', '__next'))
            or len(response['value']) != metadata['ItemCount']):
        raise ValueError('Complete inventory matching retained list count required')
    items = []; keys = set(); ids = set()
    for row in response['value']:
        fields = {}
        for field in FIELDS:
            if field not in row or (row[field] is not None and not isinstance(row[field], str)):
                raise ValueError('All managed text fields must be explicitly captured')
            fields[field] = row[field] if row[field] is not None else ''
        ident = row.get('Id'); etag = row.get('odata.etag', row.get('@odata.etag'))
        key = fields['SourceKey']
        if (type(ident) is not int or ident < 1 or ident in ids
                or not key or key != key.strip() or key in keys
                or not isinstance(etag, str) or not re.fullmatch(r'(?:W/)?"[^"\r\n]+"', etag)):
            raise ValueError('Unique source identities and exact item ETags required')
        keys.add(key); ids.add(ident)
        items.append({'item_id': ident, 'etag': etag, 'fields': fields})
    return {'complete': True, 'next_links': [], 'items': items}


def prepare_batch(snapshot, revisions, schema):
    """Validate a complete bounded candidate batch before producing any plans.

    The supplied inventory must cover the exact target, including all pages.
    Its completeness is a caller assertion, not native permission or read proof.
    Missing candidates never imply withdrawal. No requests are executed here.
    """
    if (set(snapshot) != {'complete', 'next_links', 'items'}
            or snapshot['complete'] is not True or snapshot['next_links'] != []
            or not isinstance(snapshot['items'], list)):
        raise ValueError('Complete target inventory without continuation required')
    if not isinstance(revisions, list) or not 1 <= len(revisions) <= 50:
        raise ValueError('Select between one and fifty explicit revisions')
    checks = schema_requirements(schema)
    if any(check['outcome'] == 'fail' for check in checks):
        raise ValueError('Incompatible supplied target schema')
    inventory = {}
    identities = set()
    for item in snapshot['items']:
        if (set(item) != {'item_id', 'etag', 'fields'}
                or type(item['item_id']) is not int or item['item_id'] < 1
                or not isinstance(item['etag'], str)
                or not re.fullmatch(r'(?:W/)?"[^"\r\n]+"', item['etag'])
                or not isinstance(item['fields'], dict)):
            raise ValueError('Exact inventory item identity, ETag and fields required')
        key = item['fields'].get('SourceKey')
        if not isinstance(key, str) or not key or key != key.strip():
            raise ValueError('Exact inventory SourceKey required')
        if key in inventory or item['item_id'] in identities:
            raise ValueError('Duplicate target SourceKey or item identity')
        inventory[key] = item
        identities.add(item['item_id'])
    plans = []
    selected = set()
    unchanged = 0
    for entry in revisions:
        if set(entry) != {'source_key', 'revision'}:
            raise ValueError('Explicit source key and revision required')
        key = entry['source_key']
        if not isinstance(key, str) or not key or key in selected:
            raise ValueError('Select each source lineage exactly once')
        selected.add(key)
        current = inventory.get(key)
        plan = prepare(current, entry['revision'])
        if plan['after']['SourceKey'] != key:
            raise ValueError('Selected source key differs from revision lineage')
        if current is not None and current['fields'] == plan['after']:
            unchanged += 1
        else:
            plans.append(plan)
    return {'format': 'datacite-source-assertion-batch-v1',
            'snapshot_sha256': digest(snapshot), 'revisions_sha256': digest(revisions),
            'schema_sha256': digest(schema), 'schema_checks': checks,
            'selected_count': len(revisions), 'unchanged_count': unchanged,
            'create_count': sum(p['operation'] == 'create' for p in plans),
            'update_count': sum(p['operation'] == 'update' for p in plans),
            'plans': plans, 'native_ready': False, 'apply_deferred': True,
            'native_calls': 0, 'canonical_admission': False}


def prepare_selection(snapshot, revisions, schema):
    """Validate the entire selection before returning any bounded batch plans.

    A bad final revision rejects the selection; no successful-prefix artifact is
    saved. The same frozen complete inventory binds every batch. This does not
    authorize execution or remove the executor's fresh item guards.
    """
    if not isinstance(revisions, list) or not 1 <= len(revisions) <= 500:
        raise ValueError('Select one to five hundred explicit revisions')
    keys = set()
    for entry in revisions:
        if not isinstance(entry, dict) or set(entry) != {'source_key', 'revision'}:
            raise ValueError('Explicit source key and revision required')
        key = entry['source_key']
        if not isinstance(key, str) or not key or key in keys:
            raise ValueError('Duplicate or invalid lineage across selection')
        keys.add(key)
    batches = [prepare_batch(snapshot, revisions[start:start+50], schema)
               for start in range(0, len(revisions), 50)]
    return {'format': 'datacite-source-assertion-selection-v1',
            'snapshot_sha256': digest(snapshot), 'revisions_sha256': digest(revisions),
            'schema_sha256': digest(schema), 'batches': batches,
            **{field: sum(batch[field] for batch in batches) for field in
               ('selected_count', 'unchanged_count', 'create_count', 'update_count')},
            'native_ready': False, 'apply_deferred': True, 'native_calls': 0,
            'canonical_admission': False}


def request(plan, current):
    """Build one HTTP write only after exact native identity/preimage reconciliation.

    current is null or {item_id,etag,fields}; caller must provide a complete unique
    SourceKey lookup for creation, or an exact item read for updates.
    """
    validate(plan)
    if current and current['fields']==plan['after']:
        if plan['operation']=='update' and current['item_id']!=plan['item_id']:raise ValueError('Item identity drift')
        return {'outcome':'unchanged_replay','write':None}
    if plan['operation']=='create':
        if current is not None:raise ValueError('Existing SourceKey collision; no overwrite')
        return {'outcome':'prepared','write':{'method':'POST','path':'/items',
                'headers':{'Content-Type':'application/json;odata=nometadata'},
                'body':{**plan['after'],'Title':'DataCite source assertion'},'retries':0,'redirects':0}}
    if current is None or current['item_id']!=plan['item_id'] or current['etag']!=plan['etag'] or current['fields']!=plan['before']:
        raise ValueError('Concurrent edit; no write')
    return {'outcome':'prepared','write':{'method':'POST','path':f"/items({plan['item_id']})",
            'headers':{'Content-Type':'application/json;odata=nometadata','IF-MATCH':plan['etag'],'X-HTTP-Method':'MERGE'},
            'body':plan['after'],'retries':0,'redirects':0}}


def reconcile(plan, current):
    """Classify one post-write read; never suggest resending an uncertain write."""
    validate(plan)
    if current and current['fields']==plan['after']:
        if plan['operation']=='update' and current['item_id']!=plan['item_id']:
            return {'outcome':'conflict','retry_allowed':False}
        return {'outcome':'candidate_present','retry_allowed':False}
    unchanged = current is None if plan['operation']=='create' else current is not None and current['item_id']==plan['item_id'] and current['etag']==plan['etag'] and current['fields']==plan['before']
    return {'outcome':'preimage_present' if unchanged else 'conflict','retry_allowed':False}


def main():
    if sys.version_info[:3]!=(3,15,1):raise RuntimeError('Use repository Python 3.15.1')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',required=True);parser.add_argument('--schema',required=True);parser.add_argument('--output',required=True)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--batch', action='store_true', help='Prepare up to fifty explicit revisions against a complete supplied inventory')
    modes.add_argument('--selection', action='store_true', help='Validate up to five hundred revisions together, returning batches of at most fifty')
    parser.add_argument('--captured-inventory', help='Private JSON containing exact metadata and response objects')
    parser.add_argument('--expected-list-id', help='Exact retained target list identity')
    args=parser.parse_args();inputs=strict(Path(args.input).read_bytes());schema=strict(Path(args.schema).read_bytes())
    capture = None
    if args.captured_inventory or args.expected_list_id:
        if not (args.batch or args.selection) or not args.captured_inventory or not args.expected_list_id:
            parser.error('Captured inventory requires batch/selection mode and expected list identity')
        if set(inputs) != {'revisions'}:
            raise ValueError('Captured-inventory mode accepts revisions only; no alternate snapshot')
        capture = strict(Path(args.captured_inventory).read_bytes())
        if set(capture) != {'metadata', 'response'}:
            raise ValueError('Exact metadata and complete response capture required')
        inputs['snapshot'] = bind_inventory(**capture, expected_id=args.expected_list_id)
    schema = schema['value'] if isinstance(schema,dict) else schema
    if args.batch or args.selection:
        preparer = prepare_selection if args.selection else prepare_batch
        result = preparer(schema=schema, **inputs)
        if capture is not None:
            result['inventory_capture_sha256'] = digest(capture)
            result['expected_list_id'] = args.expected_list_id
    else:
        plan=prepare(**inputs);checks=schema_requirements(schema)
        result = {'plan':plan,'schema_checks':checks,'native_ready':False,'apply_deferred':True}
    output=Path(args.output).resolve()
    if not output.is_relative_to(ROOT/'private/ops'):raise ValueError('Private output required')
    result['required_before_apply'] = ['fresh exact register identity/versioning and schema','unique complete SourceKey lookup or exact item preimage','qualified same-client one-send executor and durable mutation journal','exact readback; preserve OperatorNotes, Title and unrelated fields']
    save(output,result)
    print('Prepared locally; no authentication, network or tenant mutation')


if __name__=='__main__':main()
