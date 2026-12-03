"""Append a bounded registered-Crossref view to the existing report; no I/O.

SPDX-License-Identifier: Apache-2.0
"""
import copy
import json
from scripts.deploy_report_definition import fingerprint, parts
from scripts.prepare_dashboard_overview import projection, literal
SCHEMA = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.13.0/schema.json'
from scripts.prepare_outcome_reader import emit

PAGE = 'CrossrefObservations'


def prepare(report, *, expected_sha256):
    if fingerprint(report) != expected_sha256:
        raise ValueError('Exact report preimage required')
    result = copy.deepcopy(report)
    old = parts(report)
    order_path = 'definition/pages/pages.json'
    order = json.loads(old[order_path])
    prefix = 'definition/pages/'+PAGE+'/'
    if PAGE in order['pageOrder'] or any(p.startswith(prefix) for p in old):
        raise ValueError('Existing Crossref page; reconcile')
    emit(result, prefix+'page.json', json.dumps({
        '$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json',
        'name':PAGE,'displayName':'Crossref observations','displayOption':'FitToPage',
        'height':720,'width':1200}))

    def text(name, y, height, words, size):
        emit(result,prefix+'visuals/'+name+'/visual.json',json.dumps({
            '$schema':SCHEMA,'name':name,
            'position':{'x':24,'y':y,'z':y,'height':height,'width':1152,'tabOrder':y},
            'visual':{'visualType':'textbox','objects':{'general':[{'properties':{
                'paragraphs':[{'textRuns':[{'value':words,'textStyle':{
                    'fontFamily':'Segoe UI','fontSize':str(size)+'pt'}}]}]}}]}}}))

    def table(name,y,height,columns):
        emit(result,prefix+'visuals/'+name+'/visual.json',json.dumps({
            '$schema':SCHEMA,'name':name,
            'position':{'x':24,'y':y,'z':y,'height':height,'width':1152,'tabOrder':y},
            'visual':{'visualType':'tableEx','query':{'queryState':{'Values':{
                'projections':columns}}},'objects':{
                'values':[{'properties':{'fontSize':literal('14D'),'wordWrap':literal('true')}}],
                'columnHeaders':[{'properties':{'fontSize':literal('14D'),
                    'autoSizeColumnWidth':literal('false'),
                    'columnAdjustment':literal("'fixedWidth'")}}],
                'columnWidth':[{'selector':{'metadata':p['queryRef']},
                    'properties':{'value':literal(str(w)+'D')}}
                    for p,w in zip(columns,[500] if len(columns)==1 else [620,300,120],strict=True)]}}}))

    text('crossref-heading',8,56,'Registered Crossref observations',24)
    text('crossref-scope',72,64,
         'Counts are provider-specific. Empty counts mean unavailable, not zero. '
         'Publication membership and classification review are unchanged.',15)
    table('crossref-coverage',144,120,[projection('Publication','Crossref count coverage',
          measure=True,label='Publications with a Crossref count')])
    table('crossref-records',280,408,[projection('Publication',field,label=label)
          for field,label in [('Title','Publication'),('RegisterCrossrefDOI','Registered DOI'),
                              ('RegisterCrossrefCitationCount','Crossref citations')]])
    order['pageOrder'].append(PAGE)
    for p in result['definition']['parts']:
        if p['path']==order_path:
            import base64
            p['payload']=base64.b64encode(json.dumps(order).encode()).decode()
    updated=parts(result)
    if any(updated[p]!=raw for p,raw in old.items() if p!=order_path):
        raise ValueError('Protected report part changed')
    return {'candidate':result,'recovery':report,'changed_pages':[PAGE],
            'changed_paths':[p for p in updated if updated[p]!=old.get(p)],
            'native_ready':False}
