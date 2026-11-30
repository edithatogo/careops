"""Append claim, occurrence and commit persistence to the source producer graph.

The generated actions use the producer's existing Standard SharePoint and
Excel/Office Script bindings. They are preparation only; a flow run remains
subject to the exact source URL and current-record guards in the parent graph.
"""
from __future__ import annotations

import hashlib
import json


FALSE_SHA256 = '0' * 64


def _ordered(value):
    """Return insertion-ordered JSON objects in the association canonical order."""
    if isinstance(value, dict):
        return {key: _ordered(value[key]) for key in sorted(value)}
    if isinstance(value, list):
        return [_ordered(item) for item in value]
    return value


def append_association(*, actions, persistence, profile, runtime, compose, http,
                       content, check, after, literal, folder_relative, pins,
                       context):
    """Add exact replay-key, occurrence and commit writes after observation proof."""
    b = persistence
    claim = json.loads(b['claimJSON'])
    selected_records = {}
    for row in b['records']:
        parsed = json.loads(row['recordJSON'])
        selected_records[row['key']] = parsed
    selection = {
        'publication': selected_records[b['binding']['publicationKey']],
        'edition': selected_records[b['binding']['editionKey']],
        'capture': selected_records[b['binding']['captureKey']],
    }
    claim_source = claim['catalogueSourceURL']
    folder = b['folder']
    relative = folder_relative
    excel_api = runtime['connectionReference']['id']
    excel_slot = 'shared_excelonlinebusiness'

    def make_hash(label, object_action, previous):
        safe = label.title().replace('_', '')
        profile_name = 'Association_' + safe + '_Hash_profile'
        base64_name = 'Association_' + safe + '_Hash_base64'
        request_name = 'Association_' + safe + '_Hash_request'
        run_name = 'Association_' + safe + '_Hash_run'
        result_name = 'Association_' + safe + '_Hash_result'
        source_key = 'association-' + label.replace('_', '-')
        actions[profile_name] = compose({
            'kind': 'ppg-supplied-byte-hash-v1',
            'qualificationId': profile['qualificationId'],
            'sourceKey': source_key,
            'expectedBytes': 0,
            'expectedSHA256': FALSE_SHA256,
        }, previous)
        encoded = "@base64(string(outputs('" + object_action + "')))"
        actions[base64_name] = compose(encoded, profile_name)
        b64 = "outputs('" + base64_name + "')"
        byte_length = ("sub(div(mul(length(" + b64 + "),3),4),if(endsWith(" + b64 + ",'=='),2,"
                       "if(endsWith(" + b64 + ",'='),1,0)))")
        request = "@setProperty(setProperty(outputs('" + profile_name + "'),'contentBase64',outputs('" + base64_name + "')),'expectedBytes'," + byte_length + ")"
        actions[request_name] = compose(request, base64_name)
        parameters = {key: runtime[key] for key in ('source', 'drive', 'file', 'scriptSource', 'scriptDrive', 'scriptId')}
        parameters['ScriptParameters/requestJson'] = "@string(outputs('" + request_name + "'))"
        actions[run_name] = {
            'type': 'OpenApiConnection', 'runAfter': after(request_name),
            'inputs': {'host': {'apiId': excel_api, 'connectionName': excel_slot,
                                'operationId': 'RunScriptProdV2'},
                       'parameters': parameters,
                       'retryPolicy': {'type': 'none'}},
        }
        actions[result_name] = compose("@json(body('" + run_name + "')?['result'])", run_name)
        actions['Require_' + result_name] = check(
            "and(equals(outputs('" + result_name + "')?['kind'],'ppg-supplied-byte-hash-result-v1'),"
            "equals(outputs('" + result_name + "')?['qualificationId']," + literal(profile['qualificationId']) + "),"
            "equals(outputs('" + result_name + "')?['sourceKey']," + literal(source_key) + "),"
            "equals(outputs('" + result_name + "')?['actualBytes']," + byte_length + "),"
            "equals(length(outputs('" + result_name + "')?['actualSHA256']),64))",
            result_name, 'Association_' + safe + '_hash_invalid')
        return result_name, 'Require_' + result_name

    # Hash the bytes that were actually written as the observation receipt.
    actions['Association_observation_bytes'] = compose("@string(outputs('Expected_observation'))",
                                                       'Require_saved_observation')
    _, previous = make_hash('observation_receipt', 'Association_observation_bytes',
                            'Association_observation_bytes')

    # Replay key uses the same sorted canonical binding as association.mjs.
    actions['Association_binding'] = compose(_ordered(b['binding']), previous)
    replay_hash, previous = make_hash('replay_key', 'Association_binding', 'Association_binding')
    actions['Association_require_replay_key'] = check(
        "equals(outputs('" + replay_hash + "')?['actualSHA256']," + literal(b['replayKey']) + ")",
        previous, 'Association_replay_key_drift')
    previous = 'Association_require_replay_key'

    # Preserve the catalogue URL as a separate assertion. The URL discrepancy
    # holds before any association file is read or written.
    actions['Association_require_exact_url'] = check(
        "equals(" + literal(claim_source) + "," + literal(b['binding']['requestedSourceURL']) + ")",
        previous, 'Association_URL_binding_unconfirmed')
    previous = 'Association_require_exact_url'

    observation = {
        'observedAt': "@outputs('Expected_observation')?['observedAtUtc']",
        'workflowId': "@outputs('Expected_observation')?['workflowId']",
        'runId': "@outputs('Expected_observation')?['originRunId']",
        'sourceFile': _ordered(b['sourceFile']),
        'receiptSHA256': "@outputs('" + 'Association_ObservationReceipt_Hash_result' + "')?['actualSHA256']",
    }
    handoff = {
        'kind': 'ppg-acquisition-existing-capture-handoff-v1',
        'state': 'reuse-existing-capture',
        'binding': _ordered(b['binding']),
        'replayKey': "@outputs('" + replay_hash + "')?['actualSHA256']",
        'occurrenceKey': '',
        'observation': observation,
        'catalogueSourceURL': claim_source,
        'existingRetainedOriginalURL': b['retainedOriginalURL'],
        'sourceLocatorExact': True,
        'providedURLByteEvidence': [],
        'selectedRecords': _ordered(selection),
        'selectedRecordSHA256': _ordered(claim['selectedRecordSHA256']),
        'suppliedHashResultMatchesIndependentBytes': True,
        'providedEvidenceAuthenticated': False,
        'nativeMutationAllowed': False,
        'checkpointAllowed': False,
        'fullAcquisitionQualified': False,
        'catalogueEdits': [],
        'originalFilesToCreate': [],
        'clinicalApplicabilityAccepted': False,
    }
    # The key preimage is the same binding plus workflow/run/source-file pins.
    occurrence_key_preimage = {
        **b['binding'],
        'workflowId': "@outputs('Expected_observation')?['workflowId']",
        'runId': "@outputs('Expected_observation')?['originRunId']",
        'sourceFile': _ordered(b['sourceFile']),
    }
    actions['Association_occurrence_key_preimage'] = compose(_ordered(occurrence_key_preimage), previous)
    occurrence_hash, previous = make_hash('occurrence_key', 'Association_occurrence_key_preimage',
                                          'Association_occurrence_key_preimage')
    actions['Association_handoff'] = compose(_ordered(handoff), previous)
    actions['Association_handoff']['inputs']['occurrenceKey'] = "@outputs('" + occurrence_hash + "')?['actualSHA256']"
    actions['Association_handoff']['inputs']['replayKey'] = "@outputs('" + replay_hash + "')?['actualSHA256']"
    previous = 'Association_handoff'
    actions['Association_occurrence'] = compose(_ordered({
        'kind': 'ppg-source-acquisition-occurrence-v1',
        'replayKey': "@outputs('" + replay_hash + "')?['actualSHA256']",
        'occurrenceKey': "@outputs('" + occurrence_hash + "')?['actualSHA256']",
        'handoff': "@outputs('Association_handoff')",
    }), previous)
    occurrence_file_hash, previous = make_hash('occurrence_file', 'Association_occurrence', 'Association_occurrence')
    actions['Association_require_occurrence_size'] = check(
        "lessOrEquals(outputs('" + occurrence_file_hash + "')?['actualBytes'],1048576)",
        previous, 'Association_occurrence_too_large')
    previous = 'Association_require_occurrence_size'

    occurrence_key = "outputs('" + occurrence_hash + "')?['actualSHA256']"
    replay_key = "outputs('" + replay_hash + "')?['actualSHA256']"
    observation_file = 'source-occurrence-'
    occurrence_name = "@concat('" + observation_file + "'," + occurrence_key + ",'.json')"
    commit_name = "@concat('source-commit-'," + occurrence_key + ",'.json')"
    claim_path = relative + '/' + b['claimName']
    occurrence_path = "@concat(" + literal(relative + '/source-occurrence-') + "," + occurrence_key + ",'.json')"
    commit_path = "@concat(" + literal(relative + '/source-commit-') + "," + occurrence_key + ",'.json')"
    previous = context('association_initial', previous)
    actions['Association_claim_content'] = content(claim_path, previous)
    actions['Association_require_claim_exact'] = check(
        "equals(body('Association_claim_content')?['$content'],base64(" + literal(b['claimJSON']) + "))",
        'Association_claim_content', 'Association_claim_changed')
    previous = 'Association_require_claim_exact'

    actions['Association_occurrence_filename'] = compose(occurrence_name, previous)
    actions['Association_occurrence_path'] = compose(occurrence_path, 'Association_occurrence_filename')
    actions['Association_commit_filename'] = compose(commit_name, 'Association_occurrence_path')
    actions['Association_commit_member_list'] = compose([{
        'bytes': "@outputs('" + occurrence_file_hash + "')?['actualBytes']",
        'name': "@outputs('Association_occurrence_filename')",
        'sha256': "@outputs('" + occurrence_file_hash + "')?['actualSHA256']",
    }], 'Association_occurrence_path')
    actions['Association_claim_hash'] = compose({
        'bytes': len(b['claimJSON'].encode('utf-8')),
        'name': b['claimName'],
        'sha256': hashlib.sha256(b['claimJSON'].encode('utf-8')).hexdigest(),
    }, 'Association_commit_member_list')
    actions['Association_commit'] = compose(_ordered({
        'checkpointAdvanced': False,
        'cataloguePromotionPerformed': False,
        'fullAcquisitionQualified': False,
        'kind': 'ppg-source-association-commit-v1',
        'members': [
            "@outputs('Association_claim_hash')",
            "@outputs('Association_commit_member_list')[0]",
        ],
        'occurrenceKey': "@outputs('" + occurrence_hash + "')?['actualSHA256']",
        'replayKey': "@outputs('" + replay_hash + "')?['actualSHA256']",
    }), 'Association_claim_hash')
    commit_file_hash, previous = make_hash('commit_bytes', 'Association_commit', 'Association_commit')

    # Names are deterministic. Inspect both files before any create; mismatches,
    # unknown read errors and a commit with a missing occurrence all fail closed.
    occurrence_uri = ("@concat('_api/web/GetFileByServerRelativePath(decodedurl=''" + folder +
                      "/',outputs('Association_occurrence_filename'),''')?$select=" + ','.join(pins) + "')")
    commit_uri = ("@concat('_api/web/GetFileByServerRelativePath(decodedurl=''" + folder +
                  "/',outputs('Association_commit_filename'),''')?$select=" + ','.join(pins) + "')")
    actions['Read_association_occurrence_before'] = http('GET', occurrence_uri, previous)
    actions['Read_association_commit_before'] = http('GET', commit_uri, 'Read_association_occurrence_before')
    actions['Read_association_commit_before']['runAfter'] = {
        'Read_association_occurrence_before': ['Succeeded', 'Failed', 'TimedOut'],
        'Association_commit_filename': ['Succeeded']}
    actions['Require_association_members_readable'] = check(
        "and(or(equals(outputs('Read_association_occurrence_before')?['statusCode'],200),equals(outputs('Read_association_occurrence_before')?['statusCode'],404)),"
        "or(equals(outputs('Read_association_commit_before')?['statusCode'],200),equals(outputs('Read_association_commit_before')?['statusCode'],404)),"
        "or(equals(outputs('Read_association_commit_before')?['statusCode'],404),equals(outputs('Read_association_occurrence_before')?['statusCode'],200)))",
        'Read_association_commit_before', 'Association_namespace_unreadable')
    actions['Require_association_members_readable']['runAfter'] = {
        'Read_association_commit_before': ['Succeeded', 'Failed', 'TimedOut']}
    actions['Read_association_occurrence_existing'] = {'type': 'If',
        'runAfter': after('Require_association_members_readable'),
        'expression': "@equals(outputs('Read_association_occurrence_before')?['statusCode'],200)",
        'actions': {'Read_association_occurrence_existing_content': content(occurrence_path, None)},
        'else': {'actions': {}}}
    actions['Read_association_commit_existing'] = {'type': 'If',
        'runAfter': after('Read_association_occurrence_existing'),
        'expression': "@equals(outputs('Read_association_commit_before')?['statusCode'],200)",
        'actions': {'Read_association_commit_existing_content': content(commit_path, None)},
        'else': {'actions': {}}}
    # A present member must match both exact bytes and stable native metadata.
    # Missing files are created once, with overwrite disabled and no retry.
    actions['Association_occurrence_preimage_check'] = check(
        "if(equals(outputs('Read_association_occurrence_before')?['statusCode'],404),true,"
        "equals(body('Read_association_occurrence_existing_content')?['$content'],base64(string(outputs('Association_occurrence')))))",
        'Read_association_commit_existing', 'Association_occurrence_conflict')
    actions['Association_commit_preimage_check'] = check(
        "if(equals(outputs('Read_association_commit_before')?['statusCode'],404),true,"
        "equals(body('Read_association_commit_existing_content')?['$content'],base64(string(outputs('Association_commit')))))",
        'Association_occurrence_preimage_check', 'Association_commit_conflict')
    before_occurrence = context('association_before_occurrence', 'Association_commit_preimage_check')
    actions['Create_association_occurrence_if_missing'] = {'type': 'If',
        'runAfter': after(before_occurrence),
        'expression': "@equals(outputs('Read_association_occurrence_before')?['statusCode'],404)",
        'actions': {'Create_association_occurrence': http('POST',
            "@concat('_api/web/GetFolderByServerRelativePath(decodedurl=''" + folder +
            "'')/Files/AddUsingPath(decodedurl=''',outputs('Association_occurrence_filename'),''',overwrite=false)')",
            None, "@string(outputs('Association_occurrence'))")},
        'else': {'actions': {}}}
    actions['Read_association_occurrence_after'] = http('GET', occurrence_uri, 'Create_association_occurrence_if_missing')
    actions['Read_association_occurrence_after_content'] = content(occurrence_path, 'Read_association_occurrence_after')
    actions['Read_association_occurrence_after_pin'] = http('GET', occurrence_uri, 'Read_association_occurrence_after_content')
    occurrence_check = [
        "equals(body('Read_association_occurrence_after_content')?['$content'],base64(string(outputs('Association_occurrence'))))",
        "equals(body('Read_association_occurrence_after')?['UniqueId'],body('Read_association_occurrence_after_pin')?['UniqueId'])",
        "equals(body('Read_association_occurrence_after')?['ETag'],body('Read_association_occurrence_after_pin')?['ETag'])",
        "equals(body('Read_association_occurrence_after')?['Length'],body('Read_association_occurrence_after_pin')?['Length'])",
        "equals(body('Read_association_occurrence_after_pin')?['UIVersionLabel'],'1.0')",
        "equals(int(body('Read_association_occurrence_after_pin')?['Length']),outputs('" + occurrence_file_hash + "')?['actualBytes'])",
    ]
    occurrence_check += [
        "or(equals(outputs('Read_association_occurrence_before')?['statusCode'],404),equals(body('Read_association_occurrence_before')?['" + key + "'],body('Read_association_occurrence_after_pin')?['" + key + "']))"
        for key in pins]
    occurrence_check.append(
        "equals(body('Read_association_occurrence_after_pin')?['ServerRelativeUrl'],concat(" +
        literal(folder + '/') + ",outputs('Association_occurrence_filename')))")
    actions['Require_association_occurrence_verified'] = check(
        'and(' + ','.join(occurrence_check) + ')', 'Read_association_occurrence_after_pin',
        'Association_occurrence_unverified')
    before_commit = context('association_before_commit', 'Require_association_occurrence_verified')
    actions['Create_association_commit_if_missing'] = {'type': 'If',
        'runAfter': after(before_commit),
        'expression': "@equals(outputs('Read_association_commit_before')?['statusCode'],404)",
        'actions': {'Create_association_commit': http('POST',
            "@concat('_api/web/GetFolderByServerRelativePath(decodedurl=''" + folder +
            "'')/Files/AddUsingPath(decodedurl=''',outputs('Association_commit_filename'),''',overwrite=false)')",
            None, "@string(outputs('Association_commit'))")},
        'else': {'actions': {}}}
    actions['Read_association_commit_after'] = http('GET', commit_uri, 'Create_association_commit_if_missing')
    actions['Read_association_commit_after_content'] = content(commit_path, 'Read_association_commit_after')
    actions['Read_association_commit_after_pin'] = http('GET', commit_uri, 'Read_association_commit_after_content')
    commit_check = [
        "equals(body('Read_association_commit_after_content')?['$content'],base64(string(outputs('Association_commit'))))",
        "equals(body('Read_association_commit_after')?['UniqueId'],body('Read_association_commit_after_pin')?['UniqueId'])",
        "equals(body('Read_association_commit_after')?['ETag'],body('Read_association_commit_after_pin')?['ETag'])",
        "equals(body('Read_association_commit_after')?['Length'],body('Read_association_commit_after_pin')?['Length'])",
        "equals(body('Read_association_commit_after_pin')?['UIVersionLabel'],'1.0')",
        "equals(int(body('Read_association_commit_after_pin')?['Length']),outputs('" + commit_file_hash + "')?['actualBytes'])",
    ]
    commit_check += [
        "or(equals(outputs('Read_association_commit_before')?['statusCode'],404),equals(body('Read_association_commit_before')?['" + key + "'],body('Read_association_commit_after_pin')?['" + key + "']))"
        for key in pins]
    commit_check.append(
        "equals(body('Read_association_commit_after_pin')?['ServerRelativeUrl'],concat(" +
        literal(folder + '/') + ",outputs('Association_commit_filename')))")
    actions['Require_association_commit_verified'] = check(
        'and(' + ','.join(commit_check) + ')', 'Read_association_commit_after_pin',
        'Association_commit_unverified')
    # Final guard re-reads all human-owned records and source pins after the
    # complete association set has been verified. It never advances a checkpoint.
    final_context = context('final_association', 'Require_association_commit_verified')
    claim_pin_uri = "_api/web/GetFileById('" + b['claimPin']['UniqueId'] + "')?$select=" + ','.join(pins)
    actions['Read_final_association_claim_content'] = content(claim_path, final_context)
    actions['Read_final_association_claim_pin'] = http('GET', claim_pin_uri,
        'Read_final_association_claim_content')
    claim_pin_checks = [
        "equals(body('Read_final_association_claim_pin')?['" + key + "']," + literal(b['claimPin'][key]) + ")"
        for key in pins]
    actions['Require_final_association_claim'] = check(
        "and(equals(body('Read_final_association_claim_content')?['$content'],base64(" +
        literal(b['claimJSON']) + "))," + ','.join(claim_pin_checks) + ")",
        'Read_final_association_claim_pin', 'Final_association_claim_changed')
    actions['Read_final_association_occurrence'] = http('GET', occurrence_uri,
        'Require_final_association_claim')
    actions['Read_final_association_occurrence_content'] = content(occurrence_path,
        'Read_final_association_occurrence')
    actions['Read_final_association_occurrence_pin'] = http('GET', occurrence_uri,
        'Read_final_association_occurrence_content')
    final_occurrence_checks = [
        "equals(body('Read_final_association_occurrence_content')?['$content'],base64(string(outputs('Association_occurrence'))))",
    ]
    for key in pins:
        final_occurrence_checks.extend([
            "equals(body('Read_final_association_occurrence')?['" + key + "'],body('Read_final_association_occurrence_pin')?['" + key + "'])",
            "equals(body('Read_association_occurrence_after_pin')?['" + key + "'],body('Read_final_association_occurrence_pin')?['" + key + "'])",
        ])
    actions['Require_final_association_occurrence'] = check(
        'and(' + ','.join(final_occurrence_checks) + ')',
        'Read_final_association_occurrence_pin', 'Final_association_occurrence_changed')
    actions['Read_final_association_commit'] = http('GET', commit_uri,
        'Require_final_association_occurrence')
    actions['Read_final_association_commit_content'] = content(commit_path,
        'Read_final_association_commit')
    actions['Read_final_association_commit_pin'] = http('GET', commit_uri,
        'Read_final_association_commit_content')
    final_commit_checks = [
        "equals(body('Read_final_association_commit_content')?['$content'],base64(string(outputs('Association_commit'))))",
    ]
    for key in pins:
        final_commit_checks.extend([
            "equals(body('Read_final_association_commit')?['" + key + "'],body('Read_final_association_commit_pin')?['" + key + "'])",
            "equals(body('Read_association_commit_after_pin')?['" + key + "'],body('Read_final_association_commit_pin')?['" + key + "'])",
        ])
    actions['Require_final_association_commit'] = check(
        'and(' + ','.join(final_commit_checks) + ')',
        'Read_final_association_commit_pin', 'Final_association_commit_changed')
    actions['Report_association_persisted'] = compose({
        'kind': 'ppg-source-association-persistence-v1',
        # A partial set still persists a missing member. Only a complete,
        # pre-existing set can report zero-write replay after final verification.
        'state': "@if(and(equals(outputs('Read_association_occurrence_before')?['statusCode'],200),equals(outputs('Read_association_commit_before')?['statusCode'],200)),'replayed','persisted')",
        'created': "@if(equals(outputs('Read_association_commit_before')?['statusCode'],200),0,if(equals(outputs('Read_association_occurrence_before')?['statusCode'],200),1,2))",
        'replayKey': "@outputs('" + replay_hash + "')?['actualSHA256']",
        'occurrenceKey': "@outputs('" + occurrence_hash + "')?['actualSHA256']",
        'associationCommitVerified': True,
        'catalogueRowsChanged': 0,
        'originalCapturesCreated': 0,
        'checkpointAdvanced': False,
        'fullAcquisitionQualified': False,
        'clinicalApplicabilityAccepted': False,
    }, 'Require_final_association_commit')
    return actions
