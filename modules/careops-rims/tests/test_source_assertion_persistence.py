import copy
import hashlib
import json
import unittest
import subprocess
import sys
import tempfile
from pathlib import Path
from scripts.source_assertion_persistence import prepare,prepare_batch,prepare_selection,bind_inventory,recovered_revision,request,reconcile,schema_requirements,FIELDS


def revision(kind='Dataset',**changes):
    record=dict(RelationshipKind='datacite_output_reference',EvidenceKey='fictional-source-evidence',FromKey='datacite:10.1234/fictional',ToKey='doi:10.1234/publication',SourceSnapshotID='fictional-snapshot',SourceManifestSHA256='a'*64,ResourceTypeGeneralRaw=kind,ReviewState='Not reviewed',Confidence='candidate',IdentityQualified=False,CanonicalAdmission=False,MutationAuthorized=False,NativeG06Admission=False,SourceRecord={'id':'fictional','extra':{'preserved':True}},CanonicalMatchCount=1,CanonicalKeys=['PUB:fictional'],CanonicalKey='PUB:fictional')
    return dict(record=record,revision_id='r1',supersedes=None,state='active',reason='Fictional local fixture',**changes)


class SourceAssertionPersistenceTests(unittest.TestCase):
    def selection_inputs(self):
        inputs = self.batch_inputs(); entries = []
        for index in range(122):
            r = revision(); r['record']['EvidenceKey'] = 'fixture-edge-' + str(index)
            entries.append({'source_key': prepare(None, r)['after']['SourceKey'], 'revision': r})
        inputs['revisions'] = entries
        return inputs

    def test_selection_validates_all_batches_and_cross_boundary_duplicates(self):
        inputs = self.selection_inputs(); before = copy.deepcopy(inputs)
        result = prepare_selection(**inputs)
        self.assertEqual([b['selected_count'] for b in result['batches']], [50, 50, 22])
        self.assertEqual(result['create_count'], 122)
        self.assertEqual(inputs, before)
        inputs['revisions'][-1] = copy.deepcopy(inputs['revisions'][0])
        with self.assertRaises(ValueError): prepare_selection(**inputs)

    def test_selection_bad_final_revision_rejects_all(self):
        inputs = self.selection_inputs()
        inputs['revisions'][-1]['revision']['record']['CanonicalAdmission'] = True
        with self.assertRaises(ValueError): prepare_selection(**inputs)

    def test_cli_binds_capture_and_refuses_partial_without_output(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(dir=root/'private/ops') as tmp:
            folder = Path(tmp); inputs = self.batch_inputs()
            meta, response = self.inventory_inputs()
            for name, value in [('input', {'revisions': inputs['revisions']}), ('schema', inputs['schema']), ('capture', {'metadata': meta, 'response': response})]:
                (folder/(name+'.json')).write_text(json.dumps(value))
            output = folder/'prepared.json'
            args = [sys.executable, '-m', 'scripts.source_assertion_persistence', '--batch', '--input', str(folder/'input.json'), '--schema', str(folder/'schema.json'), '--captured-inventory', str(folder/'capture.json'), '--expected-list-id', 'fixture-list', '--output', str(output)]
            result = subprocess.run(args, cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            prepared = json.loads(output.read_text())
            self.assertEqual(prepared['unchanged_count'], 1)
            self.assertFalse(prepared['native_ready'])
            self.assertEqual(len(prepared['inventory_capture_sha256']), 64)
            selection = self.selection_inputs()
            selection['revisions'][-1]['revision']['record']['CanonicalAdmission'] = True
            (folder/'input.json').write_text(json.dumps({'revisions': selection['revisions']}))
            args[args.index('--batch')] = '--selection'
            rejected_selection = folder/'rejected-selection.json'; args[-1] = str(rejected_selection)
            self.assertNotEqual(subprocess.run(args, cwd=root, capture_output=True).returncode, 0)
            self.assertFalse(rejected_selection.exists())
            (folder/'input.json').write_text(json.dumps({'revisions': inputs['revisions']}))
            args[args.index('--selection')] = '--batch'
            response['@odata.nextLink'] = 'fixture-next-page'
            (folder/'capture.json').write_text(json.dumps({'metadata': meta, 'response': response}))
            rejected = folder/'rejected.json'; args[-1] = str(rejected)
            self.assertNotEqual(subprocess.run(args, cwd=root, capture_output=True).returncode, 0)
            self.assertFalse(rejected.exists())

    def inventory_inputs(self):
        metadata = {'Id': 'fixture-list', 'Title': 'CHHHS RIMS | Data spaces | Source assertions - DEV', 'EnableVersioning': True, 'ItemCount': 1}
        row = dict(prepare(None, revision())['after'], Id=9, **{'odata.etag': '"1"'}, OperatorNotes='Protected note')
        return metadata, {'value': [row]}

    def test_inventory_binding_feeds_existing_batch_and_ignores_unmanaged_fields(self):
        meta, response = self.inventory_inputs()
        snapshot = bind_inventory(meta, response, expected_id='fixture-list')
        self.assertNotIn('OperatorNotes', snapshot['items'][0]['fields'])
        inputs = self.batch_inputs(); inputs['snapshot'] = snapshot
        self.assertEqual(prepare_batch(**inputs)['unchanged_count'], 1)

    def test_inventory_binding_refuses_wrong_target_partial_and_duplicate_rows(self):
        meta, response = self.inventory_inputs()
        with self.assertRaises(ValueError): bind_inventory(meta, response, expected_id='other')
        for key in ('odata.nextLink', '@odata.nextLink', '__next'):
            with self.assertRaises(ValueError): bind_inventory(meta, {**response, key: 'next'}, expected_id='fixture-list')
        meta['ItemCount'] = 2
        with self.assertRaises(ValueError): bind_inventory(meta, response, expected_id='fixture-list')
        response['value'] *= 2
        with self.assertRaises(ValueError): bind_inventory(meta, response, expected_id='fixture-list')

    def test_inventory_binding_refuses_missing_fields_and_preserves_explicit_null(self):
        meta, response = self.inventory_inputs(); response['value'][0]['SourceURL'] = None
        self.assertEqual(bind_inventory(meta, response, expected_id='fixture-list')['items'][0]['fields']['SourceURL'], '')
        del response['value'][0]['SourceURL']
        with self.assertRaises(ValueError): bind_inventory(meta, response, expected_id='fixture-list')

    def recovery_inputs(self):
        relation = {'relatedIdentifier': '10.1234/publication', 'relatedIdentifierType': 'DOI', 'relationType': 'References'}
        record = {'id': '10.1234/dataset', 'attributes': {'doi': '10.1234/dataset', 'types': {'resourceTypeGeneral': 'Dataset'}, 'relatedIdentifiers': [relation], 'extra': {'retained': True}}}
        raw = json.dumps({'http_status': 200, 'body': {'data': [record]}}).encode()
        edge = {'kind': 'datacite_research_output_reference', 'state': 'candidate', 'edge_key': 'fixture-edge', 'from_key': 'datacite:10.1234/dataset', 'to_key': 'doi:10.1234/publication', 'identifiers': {'resource_type_general': 'Dataset', 'version': None, 'relation_type': 'References'}, 'evidence': [{'raw_sha256': hashlib.sha256(raw).hexdigest(), 'source_record_index': 0, 'source_record_doi': '10.1234/dataset', 'related_identifier_index': 0, 'related_identifier': relation['relatedIdentifier'], 'related_identifier_type': 'DOI', 'source_relation_type': 'References'}]}
        return edge, raw

    def recover(self, edge, raw):
        projection = json.dumps({'edges': [edge], 'sources': [{'sha256': edge['evidence'][0]['raw_sha256']}]}).encode()
        return recovered_revision(edge, raw, projection_raw=projection, projection_sha256=hashlib.sha256(projection).hexdigest())

    def test_recovery_preserves_record_and_deterministic_unresolved_revision(self):
        edge, raw = self.recovery_inputs()
        r = self.recover(edge, raw)
        self.assertEqual(r, self.recover(edge, raw))
        self.assertEqual(r['record']['CanonicalKeys'], [])
        self.assertEqual(r['record']['SourceRecord']['attributes']['extra'], {'retained': True})
        self.assertFalse(r['record']['CanonicalAdmission'])
        self.assertEqual(prepare(None, r)['after']['ContextKind'], 'datacite_output_reference')

    def test_recovery_refuses_tampered_bytes_direction_and_indices(self):
        edge, raw = self.recovery_inputs()
        with self.assertRaises(ValueError): self.recover(edge, raw+b' ')
        edge['to_key'] = 'doi:10.1234/other'
        with self.assertRaises(ValueError): self.recover(edge, raw)
        edge, raw = self.recovery_inputs();edge['evidence'][0]['source_record_index'] = -1
        with self.assertRaises(ValueError): self.recover(edge, raw)

    def test_recovery_does_not_infer_success_from_bare_response(self):
        edge, raw = self.recovery_inputs();raw = json.dumps(json.loads(raw)['body']).encode()
        edge['evidence'][0]['raw_sha256'] = hashlib.sha256(raw).hexdigest()
        self.assertIsNone(self.recover(edge, raw)['record']['RetainedHTTPStatus'])
        response = json.loads(raw); response['errors'] = [{'title': 'fixture error'}]
        raw = json.dumps(response).encode();edge['evidence'][0]['raw_sha256'] = hashlib.sha256(raw).hexdigest()
        with self.assertRaises(ValueError): self.recover(edge, raw)

    def batch_inputs(self):
        r = revision()
        key = prepare(None, r)['after']['SourceKey']
        return dict(snapshot={'complete': True, 'next_links': [], 'items': []},
                    revisions=[{'source_key': key, 'revision': r}],
                    schema=[{'InternalName': k, 'TypeAsString': v} for k,v in FIELDS.items()])

    def test_batch_create_and_exact_replay(self):
        inputs = self.batch_inputs()
        first = prepare_batch(**inputs)
        self.assertEqual(first['create_count'], 1)
        self.assertFalse(first['native_ready'])
        self.assertEqual(first['native_calls'], 0)
        inputs['snapshot']['items'] = [{'item_id': 9, 'etag': '"1"', 'fields': first['plans'][0]['after']}]
        replay = prepare_batch(**inputs)
        self.assertEqual(replay['unchanged_count'], 1)
        self.assertEqual(replay['plans'], [])

    def test_batch_correction_preserves_unselected_rows_and_input(self):
        inputs = self.batch_inputs()
        first = prepare_batch(**inputs)
        selected = {'item_id': 9, 'etag': '"1"', 'fields': first['plans'][0]['after']}
        inputs['snapshot']['items'] = [selected, {'item_id': 10, 'etag': '"2"', 'fields': {'SourceKey': 'other-producer'}}]
        r = inputs['revisions'][0]['revision']
        r.update(revision_id='r2', supersedes='r1')
        r['record']['SourceRecord']['extra']['preserved'] = 'corrected'
        before = copy.deepcopy(inputs)
        result = prepare_batch(**inputs)
        self.assertEqual(inputs, before)
        self.assertEqual(result['update_count'], 1)
        self.assertEqual(result['plans'][0]['etag'], '"1"')
        self.assertEqual(result['plans'][0]['item_id'], 9)

    def test_batch_incomplete_inventory_and_duplicate_targets_refused(self):
        for field, value in [('complete', False), ('next_links', ['next'])]:
            inputs = self.batch_inputs(); inputs['snapshot'][field] = value
            with self.assertRaises(ValueError): prepare_batch(**inputs)
        inputs = self.batch_inputs()
        row = {'item_id': 9, 'etag': '"1"', 'fields': {'SourceKey': 'other'}}
        inputs['snapshot']['items'] = [row, copy.deepcopy(row)]
        with self.assertRaises(ValueError): prepare_batch(**inputs)

    def test_batch_bad_last_revision_and_key_mismatch_refused(self):
        inputs = self.batch_inputs()
        invalid = copy.deepcopy(inputs['revisions'][0])
        invalid['source_key'] = 'datacite-assertion:other'
        invalid['revision']['record']['CanonicalAdmission'] = True
        inputs['revisions'].append(invalid)
        with self.assertRaises(ValueError): prepare_batch(**inputs)
        inputs = self.batch_inputs(); inputs['revisions'][0]['source_key'] = 'wrong'
        with self.assertRaises(ValueError): prepare_batch(**inputs)
        inputs = self.batch_inputs(); inputs['revisions'] *= 2
        with self.assertRaises(ValueError): prepare_batch(**inputs)

    def test_batch_incompatible_schema_or_human_drift_refused(self):
        inputs = self.batch_inputs(); inputs['schema'][0]['ReadOnlyField'] = True
        with self.assertRaises(ValueError): prepare_batch(**inputs)
        inputs = self.batch_inputs(); first = prepare_batch(**inputs)
        fields = first['plans'][0]['after']; fields['FullSummary'] = 'Human edit'
        inputs['snapshot']['items'] = [{'item_id': 9, 'etag': '"1"', 'fields': fields}]
        with self.assertRaises(ValueError): prepare_batch(**inputs)

    def test_both_kinds_create_replay_uncertain_write(self):
        for kind in ['Dataset','Software']:
            plan=prepare(None,revision(kind));write=request(plan,None)['write']
            self.assertEqual(write['path'],'/items');self.assertNotIn('OperatorNotes',write['body'])
            current={'item_id':9,'etag':'"1"','fields':plan['after']}
            self.assertIsNone(request(plan,current)['write'])
            self.assertEqual(reconcile(plan,current)['outcome'],'candidate_present')
            self.assertFalse(reconcile(plan,None)['retry_allowed'])
            stored=json.loads(plan['after']['SourceProjectionJSON'])['assertions'][0]
            self.assertEqual(stored,revision(kind)['record'])

    def test_correction_and_withdrawal_preserve_lineage_and_history(self):
        r=revision();first=prepare(None,r);snapshot={'item_id':9,'etag':'"1"','fields':first['after']}
        r=copy.deepcopy(r);r.update(revision_id='r2',supersedes='r1');r['record']['EvidenceKey']='corrected-evidence';r['record']['ToKey']='doi:10.1234/corrected'
        second=prepare(snapshot,r);self.assertEqual(first['after']['SourceKey'],second['after']['SourceKey'])
        write=request(second,snapshot)['write'];self.assertEqual(write['headers']['IF-MATCH'],'"1"');self.assertNotIn('Title',write['body'])
        r.update(revision_id='r3',supersedes='r2',state='withdrawn')
        third=prepare({'item_id':9,'etag':'"2"','fields':second['after']},r)
        self.assertEqual(json.loads(third['after']['SourceProjectionJSON'])['assertions'],[])
        self.assertEqual(len(json.loads(third['after']['SourceProvenanceJSON'])['history']),3)

    def test_human_edits_stale_etag_and_collision_refused(self):
        r=revision();first=prepare(None,r);current={'item_id':9,'etag':'"1"','fields':first['after']};r.update(revision_id='r2',supersedes='r1');second=prepare(current,r)
        with self.assertRaises(ValueError):request(second,{**current,'etag':'"2"'})
        changed=copy.deepcopy(current);changed['fields']['FullSummary']='Human summary'
        with self.assertRaises(ValueError):prepare(changed,r)
        with self.assertRaises(ValueError):request(first,changed)
        with self.assertRaises(ValueError):request(second,{'item_id':10,'etag':'"1"','fields':second['after']})
        self.assertEqual(reconcile(second,changed)['outcome'],'conflict')

    def test_no_admission_kind_drift_or_diagnostic_promotion(self):
        r=revision();r['record']['CanonicalAdmission']=True
        with self.assertRaises(ValueError):prepare(None,r)
        r=revision();first=prepare(None,r);r.update(revision_id='r2',supersedes='r1');r['record']['ResourceTypeGeneralRaw']='Software'
        with self.assertRaises(ValueError):prepare({'item_id':9,'etag':'"1"','fields':first['after']},r)
        r=revision();r['record']['RelationshipKind']='datacite_output_diagnostic'
        with self.assertRaises(ValueError):prepare(None,r)

    def test_schema_uncertainty_and_capacity_are_visible(self):
        schema=[{'InternalName':k,'TypeAsString':v} for k,v in FIELDS.items()]
        checks=schema_requirements(schema);self.assertTrue(any(x['outcome']=='unverified' for x in checks))
        schema[0]['EnforceUniqueValues']=False
        self.assertTrue(any(x['outcome']=='fail' for x in schema_requirements(schema)))
        r=revision();r['record']['SourceRecord']['oversized']='x'*61000
        with self.assertRaises(ValueError):prepare(None,r)
