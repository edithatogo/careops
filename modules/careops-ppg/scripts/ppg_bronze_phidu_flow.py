"""Three independently bound standard SharePoint PHIDU admissions.

SPDX-License-Identifier: Apache-2.0
Only metadata is read in the cloud; full original/cell/context validation is CLI.
"""
import json
from ppg_bronze_myhospitals_flow import build_for
from ppg_bronze_utilisation_flow import hex_guard
from ppg_bronze_phidu import validate, sheet_schemas


def build(contract, binding):
    validate(contract)
    template = {'dataset_id':'aihw_myh0006','flow_name':'bronze_aihw_myh0006_intake',
        'measure_code':'MYH0006','endpoint':'https://myhospitalsapi.aihw.gov.au/api/v1/measures/MYH0006/data-items',
        'admission_mode':'original_metadata_then_worker_full_validation','acquisition_max_bytes':134217728}
    flow = build_for('MYH0006',template,binding);flow['properties']['displayName']=contract['flow_name']
    definition=flow['properties']['definition'];actions=definition['actions'];folder=binding['libraryFolder']
    valid=actions['Validate_capture']['inputs']['content']['valid']
    valid=valid.replace(template['endpoint'],contract['download_url']).replace('/capture-','/original-').replace("'.capture.json'","'.xlsx.source'")
    variant_guards=["and(equals(triggerBody()?['SourceSheetSchema'],'"+v['id']+"'),equals(triggerBody()?['SheetCount'],"+str(len(v['sheets']))+'))' for v in sheet_schemas(contract)]
    schema_guard=variant_guards[0] if len(variant_guards)==1 else 'or('+','.join(variant_guards)+')'
    extra=[hex_guard("triggerBody()?['BatchId']",64),hex_guard("triggerBody()?['CaptureSHA256']",64),schema_guard,
        "equals(triggerBody()?['SourceKey'],concat('original:',triggerBody()?['BatchId']))",
        "equals(triggerBody()?['CapturePath'],concat('"+folder+"/original-',triggerBody()?['BatchId'],'.xlsx.source'))"]
    actions['Validate_capture']['inputs']['content']['valid']='@and('+valid[1:]+','+','.join(extra)+')'
    pre=actions['Guard_preimage']['inputs']['content']['valid']
    fields=['SourceKey','CaptureSHA256','CaptureFileId','CaptureByteCount','RecordCount','SourceLink','BatchId','SourceSheetSchema','SheetCount']
    equal=["equals(body('Read_capture_preimage')?['"+k+"'],triggerBody()?['"+k+"'])" for k in fields]
    actions['Guard_preimage']['inputs']['content']['valid']='@and('+pre[1:]+','+','.join(equal)+')'
    actions['Verify_admission']['inputs']['content']['valid']=(
        "@and(or(equals(body('Readback_capture')?['ProcessingState'],'CapturedAwaitingBronzeWorker'),"
        "equals(body('Readback_capture')?['ProcessingState'],'Complete')),"
        "equals(body('Readback_capture')?['SourceKey'],triggerBody()?['SourceKey']),"
        "equals(body('Readback_capture')?['BatchId'],triggerBody()?['BatchId']),"
        "equals(body('Readback_capture')?['CaptureSHA256'],triggerBody()?['CaptureSHA256']))")
    queue=json.loads(json.dumps(actions['Read_capture_preimage']));queue['runAfter']={}
    queue['inputs']['parameters']['parameters/uri']="_api/web/lists(guid'"+binding['listId']+"')/items?$filter=ProcessingState eq 'Acquired'&$orderby=ID&$top=100"
    recurrence={'frequency':'Hour','interval':1}
    if binding.get('firstQueueCheckUtc'):recurrence['startTime']=binding['firstQueueCheckUtc']
    definition['triggers']={'Queue_check':{'type':'Recurrence','recurrence':recurrence,'runtimeConfiguration':{'concurrency':{'runs':1}}}}
    definition['actions']={'Read_acquired_queue':queue,'For_each_capture':{'type':'Foreach',
        'foreach':"@body('Read_acquired_queue')?['value']",'runAfter':{'Read_acquired_queue':['Succeeded']},
        'runtimeConfiguration':{'concurrency':{'repetitions':1}},
        'actions':json.loads(json.dumps(actions).replace('triggerBody()',"items('For_each_capture')"))}}
    return flow


def run_cli(dataset):
    import argparse,os
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--binding',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();contract=json.loads(Path('config/bronze/'+dataset+'.json').read_text())
    result=build(contract,json.loads(args.binding.read_text()))
    with os.fdopen(os.open(args.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w') as stream:json.dump(result,stream,indent=2)
