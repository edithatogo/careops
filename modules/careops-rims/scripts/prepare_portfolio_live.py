"""Prepare an additive portfolio/ROR consumer for the existing RIMS definitions.

No native operations. Source candidates never become reviewed business links.
SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
import json
import re
from scripts.deploy_report_definition import parts, fingerprint


def _tokens(text):
    out=[];quote=None;i=0
    while i<len(text):
        c=text[i]
        if quote:
            out.append(c)
            if c==quote:
                if i+1<len(text) and text[i+1]==quote:
                    out.append(text[i+1]);i+=1
                else:quote=None
        elif c in {'"',"'"}:
            quote=c;out.append(c)
        elif not c.isspace():out.append(c)
        i+=1
    return ''.join(out)


def verify_native_model(before, candidate, saved):
    """Accept only observed TMDL formatting/property ordering, not content drift."""
    a,b,old=parts(candidate),parts(saved),parts(before)
    changed={'definition/model.tmdl','definition/expressions.tmdl','definition/relationships.tmdl'}
    new={'definition/tables/'+n+'.tmdl' for n in ('PortfolioEntity','PortfolioConnection','ROROrganisation')}
    if set(a)!=set(b) or set(b)!=set(old)|new:
        raise ValueError('Native model part inventory drift')
    if any(old[p]!=b[p] for p in old if p not in changed):
        raise ValueError('Protected native model part changed')
    for p in {'definition/expressions.tmdl'}:
        if _tokens(a[p].decode())!=_tokens(b[p].decode()):
            raise ValueError('Native expression/model content drift')
    def model_root(text):
        lines=text.splitlines()
        return (_tokens('\n'.join(x for x in lines if not x.startswith('ref '))),
                sorted(_tokens(x) for x in lines if x.startswith('ref ')))
    p='definition/model.tmdl'
    if model_root(a[p].decode())!=model_root(b[p].decode()):
        raise ValueError('Native model root/reference drift')
    def blocks(text, pattern, property_only=False):
        starts=list(re.finditer(pattern,text));result={}
        prefix=text[:starts[0].start()] if starts else text
        for i,m in enumerate(starts):
            chunk=text[m.start():starts[i+1].start() if i+1<len(starts) else len(text)]
            lines=chunk.splitlines();header=_tokens(lines[0])
            if header in result:raise ValueError('Duplicate native object')
            if property_only or lines[0].startswith('\tcolumn '):
                value=sorted(_tokens(line) for line in lines[1:] if line.strip())
            else:value=_tokens('\n'.join(lines[1:]))
            result[header]=value
        return _tokens(prefix),result
    p='definition/relationships.tmdl'
    if blocks(a[p].decode(),r'(?m)^relationship .+',True)!=blocks(b[p].decode(),r'(?m)^relationship .+',True):
        raise ValueError('Native relationship content drift')
    for p in new:
        if blocks(a[p].decode(),r'(?m)^\t(?:column|measure|partition) .+')!=blocks(b[p].decode(),r'(?m)^\t(?:column|measure|partition) .+'):
            raise ValueError('Native table content drift')
    return {'status':'PASS_NATIVE_MODEL_CONTENT','protected_parts':len(old)-len(changed),
            'new_tables':len(new),'qualification':'Only whitespace, root ref order and within-object property order normalized; quoted literals exact'}


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def rows(portfolio, inputs, ror):
    if portfolio['native_acceptance'] is not False or portfolio['reviewed_bridge_count'] != 0:
        raise ValueError('Source-only portfolio required')
    publications = {r['CanonicalKey']: r for r in inputs['publications']}
    projects = {}
    for r in inputs['activities']:
        key = 'dora-project:' + r['DORAResourceID'] + ':' + r['Project ID']
        projects.setdefault(key, []).append(r)
    people = {r['PersonKey']: r for r in inputs['people']['people']}
    entities = []
    for node in portfolio['nodes']:
        kind, key = node['kind'], node['key']
        record = node.get('register_record', {})
        label = record.get('title') or record.get('FullStudyTitle') or record.get('OfficialTitle')
        label = label or node.get('reference', {}).get('DisplayName') or publications.get(key, {}).get('Title')
        if not label and key in projects:
            titles = sorted({r['Full Project Title'] for r in projects[key] if r['Full Project Title']})
            label = '; '.join(titles)
        if not label and key in people:
            label = people[key].get('DisplayName')
        entities.append(dict(EntityKey=kind+'|'+key, EntityType=kind, SourceKey=key, Label=label or key,
            CanonicalPublicationKey=key if kind=='publication' and key in publications else None,
            ExistingProjectKey=key if key in projects else None,
            SourceURL=record.get('link') or record.get('SourceURL'),
            InvestigatorObservation=record.get('investigator'), SponsorObservation=record.get('sponsor'),
            SourceRecordJSON=wire(record).decode() if record else None))
    bykey = {r['EntityKey']: r for r in entities}
    if len(bykey) != len(entities):
        raise ValueError('Duplicate typed entity')
    links = []
    for r in portfolio['edges']:
        if r['state'] not in {'candidate', 'withdrawn'}:
            raise ValueError('A candidate or withdrawn source assertion is required')
        f, t = bykey[r['from_node']], bykey[r['to_node']]
        links.append(dict(ConnectionKey=r['edge_key'], RelationshipKind=r['kind'],
            FromEntityKey=f['EntityKey'], ToEntityKey=t['EntityKey'], FromLabel=f['Label'], ToLabel=t['Label'],
            FromType=f['EntityType'], ToType=t['EntityType'], FromKey=f['SourceKey'], ToKey=t['SourceKey'],
            State=r['state'], EvidenceJSON=wire(r['source_assertion']).decode()))
    organisations = []
    for row in ror['organisations']:
        organisations.append(dict(OrganisationKey=row['SourceKey'], RORId=row['RORId'], DisplayName=row['Name'],
            Status=row['Status'], ReferenceKind='exact_source_id', LocalOrganisationKey=None,
            EntityKey='organisation|'+row['SourceKey'], NamesJSON=wire(row['Names']).decode(),
            RelationshipsJSON=wire(row['Relationships']).decode()))
    for local in ror['local_reference_candidates']:
        for match in local['matches']:
            record = match['raw_record']; name = next(n['value'] for n in record['names'] if 'ror_display' in n['types'])
            organisations.append(dict(OrganisationKey='ror:'+record['id'].rsplit('/',1)[1],RORId=record['id'],
                DisplayName=name,Status=record['status'],ReferenceKind='label_candidate_only',
                LocalOrganisationKey=local['OrganisationKey'],EntityKey=None,
                NamesJSON=wire(record['names']).decode(),RelationshipsJSON=wire(record['relationships']).decode()))
    return dict(format='rims-live-portfolio-source-consumer-v1', confirmed_business_links=False,
                PortfolioEntity=entities, PortfolioConnection=links, ROROrganisation=organisations)


def table(name, columns, measures):
    lines=['/// Source observations/candidates only; no institutional census or identity confirmation.', 'table '+name]
    for measure, expression in measures:
        lines += ["\tmeasure '"+measure+"' = "+expression, '\t\tformatString: #,0']
    for c in columns:
        lines += ['\tcolumn '+c,'\t\tdataType: string','\t\tsummarizeBy: none','\t\tsourceColumn: '+c]
        if c in {'FromEntityKey','ToEntityKey','EntityKey','CanonicalPublicationKey','ExistingProjectKey'}:
            lines += ['\t\tisHidden']
    fields='{'+','.join(json.dumps(c) for c in columns)+'}'
    lines += ['\tpartition '+name+' = m','\t\tmode: import','\t\tsource =','\t\t\tlet',
        '\t\t\t    Rows = Record.Field(PortfolioSourcePayload,"'+name+'"),',
        '\t\t\t    Selected = Table.FromRecords(Rows,'+fields+',MissingField.Error),',
        '\t\t\t    Typed = Table.TransformColumnTypes(Selected,{'+','.join('{'+json.dumps(c)+',type text}' for c in columns)+'})',
        '\t\t\tin Typed']
    return '\n'.join(lines)+'\n'


def prepare(model, report, payload, target, *, model_sha256, report_sha256):
    if fingerprint(model)!=model_sha256 or fingerprint(report)!=report_sha256:
        raise ValueError('Exact current model/report preimages required')
    if payload['confirmed_business_links'] is not False:
        raise ValueError('Source consumer cannot confirm relationships')
    original=parts(model); result=copy.deepcopy(model); report_result=copy.deepcopy(report)
    if not target['parent'].startswith('/Documents/') or target['site'] not in original['definition/expressions.tmdl'].decode():
        raise ValueError('Reuse exact existing authenticated SharePoint source')
    def put(document,path,raw):
        item=next((p for p in document['definition']['parts'] if p['path']==path),None)
        if item is None:
            item=dict(path=path,payloadType='InlineBase64');document['definition']['parts'].append(item)
        item['payload']=base64.b64encode(raw).decode()
    raw=wire(payload); chunks=base64.b64encode(raw).decode()
    expected='Text.Combine({'+','.join(json.dumps(chunks[i:i+16384]) for i in range(0,len(chunks),16384))+'})'
    segments=target['parent'].strip('/').split('/')+[target['child']]
    expression='''expression PortfolioSourcePayload =
        let
            Root = SharePoint.Contents(SITE,[ApiVersion=15]),
            Folder = List.Accumulate(SEGMENTS,Root,(Current,Segment)=>
                let Matches=Table.SelectRows(Current,each [Name]=Segment)
                in if Table.RowCount(Matches)=1 then Matches{0}[Content] else error "Portfolio folder mismatch"),
            Files = Table.SelectRows(Folder,each [Name]="portfolio-consumer.json"),
            Bytes = if Table.RowCount(Files)=1 then Binary.Buffer(Files{0}[Content]) else error "Portfolio file mismatch",
            Parsed = if Binary.Length(Bytes)=LENGTH and Binary.ToText(Bytes,BinaryEncoding.Base64)=EXPECTED
                then Json.Document(Bytes) else error "Portfolio immutable bytes differ",
            Valid = if Parsed[format]="rims-live-portfolio-source-consumer-v1" and Parsed[confirmed_business_links]=false
                then Parsed else error "Portfolio admission boundary differs"
        in Valid
'''.replace('SITE',json.dumps(target['site'])).replace('SEGMENTS','{'+','.join(map(json.dumps,segments))+'}').replace('LENGTH',str(len(raw))).replace('EXPECTED',expected)
    old=original['definition/expressions.tmdl'].decode()
    if 'expression PortfolioSourcePayload' in old:
        raise ValueError('Existing portfolio source requires reconciliation')
    put(result,'definition/expressions.tmdl',(old+'\n'+expression).encode())
    model_root=original['definition/model.tmdl'].decode()
    measures={'PortfolioConnection': [
        ('Source connections', 'CALCULATE(COUNTROWS(PortfolioConnection), '
         'KEEPFILTERS(PortfolioConnection[State] = "candidate"))'),
        ('Incoming source connections', 'CALCULATE([Source connections], '
         'USERELATIONSHIP(PortfolioConnection[ToEntityKey],PortfolioEntity[EntityKey]), '
         'CROSSFILTER(PortfolioConnection[FromEntityKey],PortfolioEntity[EntityKey],NONE))')],
        'PortfolioEntity':[('Source portfolio entities','COUNTROWS(PortfolioEntity)')],
        'ROROrganisation':[('Exact source ROR references','CALCULATE(COUNTROWS(ROROrganisation),ROROrganisation[ReferenceKind]="exact_source_id")')]}
    for name in ('PortfolioEntity','PortfolioConnection','ROROrganisation'):
        path='definition/tables/'+name+'.tmdl'
        if path in original:raise ValueError('Existing portfolio table; reconcile before replacing')
        columns=list(payload[name][0]);put(result,path,table(name,columns,measures[name]).encode());model_root+='\nref table '+name+'\n'
    put(result,'definition/model.tmdl',model_root.encode())
    relationships=original['definition/relationships.tmdl'].decode()
    for name,f,t,inactive in [
        ('rimsPortfolioOutgoing','PortfolioConnection.FromEntityKey','PortfolioEntity.EntityKey',False),
        ('rimsPortfolioIncoming','PortfolioConnection.ToEntityKey','PortfolioEntity.EntityKey',True),
        ('rimsPortfolioPublication','PortfolioEntity.CanonicalPublicationKey','Publication.CanonicalKey',False),
        ('rimsPortfolioProject','PortfolioEntity.ExistingProjectKey','ProjectLinkProject.project_id',False),
        ('rimsPortfolioROR','ROROrganisation.EntityKey','PortfolioEntity.EntityKey',False)]:
        relationships+='\nrelationship '+name+'\n\tfromColumn: '+f+'\n\ttoColumn: '+t+'\n'+('\tisActive: false\n' if inactive else '')
    put(result,'definition/relationships.tmdl',relationships.encode())
    rp=parts(report);page='definition/pages/ProjectOutputRelationships/page.json';body=json.loads(rp[page]);body['height']=2040
    put(report_result,page,wire(body))
    template=json.loads(rp['definition/pages/ProjectOutputRelationships/visuals/relationship-audit/visual.json'])
    def visual(name,entity,fields,y,h,title):
        v=copy.deepcopy(template);v['name']=name;v['position']=dict(x=24,y=y,width=1872,height=h,z=10,tabOrder=10)
        v['visual']['query']['queryState']['Values']['projections']=[dict(field={'Column':{'Expression':{'SourceRef':{'Entity':entity}},'Property':c}},queryRef=entity+'.'+c,nativeQueryRef=c,displayName=c,active=True) for c in fields]
        v['visual']['visualContainerObjects']={'title':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}},'text':{'expr':{'Literal':{'Value':"'"+title.replace("'","''")+"'"}}}}}]}
        put(report_result,'definition/pages/ProjectOutputRelationships/visuals/'+name+'/visual.json',wire(v))
    visual('portfolio-source-connections','PortfolioConnection',['RelationshipKind','FromType','FromLabel','ToType','ToLabel','State'],1104,536,'Source connections and withdrawal history')
    visual('portfolio-ror-reference','ROROrganisation',['DisplayName','RORId','Status','ReferenceKind','LocalOrganisationKey'],1680,336,'ROR references — exact source IDs; local label candidates remain unassigned')
    return dict(model=result,report=report_result,source_bytes=raw)
