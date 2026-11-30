"""Add bounded OpenCitations fact tables to an exact existing subject model.
SPDX-License-Identifier: Apache-2.0
"""
import base64
import copy
import json
import re
import uuid
from scripts.deploy_report_definition import parts,fingerprint
from scripts.prepare_ardc_activity_reader import require_private_archive_target
from scripts.prepare_outcome_reader import emit
from scripts.prepare_record_discovery import literal

COMMON=('SourceKey','DOI','CanonicalKey','BindingStatus','CanonicalCandidatesJSON')
SCHEMAS={
 'OpenCitationsObservations':(*COMMON,'CitationCount','MetadataDisposition','MetadataCandidateCount','IncomingObservationCount','CountObservedUTC','MetadataObservedUTC','IncomingObservedUTC','CountSourceURL','MetadataSourceURL','IncomingSourceURL','CountArchiveSHA256','MetadataArchiveSHA256','IncomingArchiveSHA256','ConfirmedRelationship'),
 'OpenCitationsMetadata':(*COMMON,'MetadataCandidateKey','ProviderID','ProviderTitle','AuthorsRaw','EditorsRaw','PublicationDateRaw','IssueRaw','VolumeRaw','VenueRaw','PagesRaw','PublicationTypeRaw','PublisherRaw','MetadataDisposition','ObservedUTC','SourceURL','SourceSHA256','RawCandidateJSON','ConfirmedRelationship'),
 'OpenCitationsIncoming':(*COMMON,'OCI','CitingIdentifiersRaw','CitedIdentifiersRaw','CitingDOIsJSON','CitedDOIsJSON','CreationRaw','TimespanRaw','AuthorSelfCitationRaw','JournalSelfCitationRaw','DOISelfCitation','ObservedUTC','SourceURL','SourceSHA256','RawRecordJSON','ConfirmedRelationship'),
 'OpenCitationsDOI':('DOI','CanonicalKey','BindingStatus','CanonicalCandidatesJSON')}
INTEGER={'CitationCount','MetadataCandidateCount','IncomingObservationCount'}
LOGICAL={'ConfirmedRelationship','DOISelfCitation'}
FILES={'OpenCitationsObservations':'observations.json','OpenCitationsMetadata':'metadata.json','OpenCitationsIncoming':'incoming.json'}
MEASURES={
 'Retained DOI observations':'COUNTROWS(OpenCitationsObservations)',
 'Uniquely bound DOI observations':'CALCULATE(COUNTROWS(OpenCitationsObservations),OpenCitationsObservations[BindingStatus]="Unique exact DOI")',
 'Ambiguous DOI observations':'CALCULATE(COUNTROWS(OpenCitationsObservations),OpenCitationsObservations[BindingStatus]="Ambiguous DOI")',
 'Retained metadata candidates':'COUNTROWS(OpenCitationsMetadata)',
 'Retained incoming citations':'COUNTROWS(OpenCitationsIncoming)',
 'Uniquely bound incoming citations':'CALCULATE(COUNTROWS(OpenCitationsIncoming),OpenCitationsIncoming[BindingStatus]="Unique exact DOI")'}


def prepare(model,*,expected_sha256,target,marker,profile):
    if fingerprint(model)!=expected_sha256:raise ValueError('Exact model preimage required')
    require_private_archive_target(target,profile)
    if not re.fullmatch(r'opencitations-consumer-[a-f0-9]{24}',target['child']):
        raise ValueError('Retained exact source archive required')
    if marker['doi_count']!=48 or marker['unique_bindings']!=47 or len(marker['ambiguous_dois'])!=1 or marker['incoming_observations']!=344 or marker['metadata_candidates']!=46 or marker['confirmed_relationships']!=0:
        raise ValueError('Frozen complete consumer generation required')
    old=parts(model);result=copy.deepcopy(model)
    if any('definition/tables/'+n+'.tmdl'in old for n in SCHEMAS):raise ValueError('Existing consumer must be reconciled')
    base='''let
    Root=SharePoint.Contents(SITE,[ApiVersion=15]),
    Folder=List.Accumulate(FOLDERS,Root,(Current,Segment)=>
        let Matches=Table.SelectRows(Current,each [Name]=Segment)
        in if Table.RowCount(Matches)=1 and Value.Is(Matches{0}[Content],type table)
        then Matches{0}[Content] else error "Missing/duplicate OpenCitations archive folder"),
    ReadFile=(Name as text) as binary =>
        let Matches=Table.SelectRows(Folder,each [Name]=Name)
        in if Table.RowCount(Matches)=1 then Binary.Buffer(Matches{0}[Content]) else error "Missing/duplicate OpenCitations file",
    ExpectedFiles=Json.Document(FILES),
    ExpectedBindings=Json.Document(BINDINGS),
    Marker=Json.Document(ReadFile("complete.json")),
    ValidMarker=Marker[format]="rims-opencitations-consumer-v1" and Marker[complete]=true and Marker[files]=ExpectedFiles and
        Marker[doi_bindings]=ExpectedBindings and Marker[doi_count]=48 and Marker[unique_bindings]=47 and
        Marker[ambiguous_dois]=Json.Document(AMBIGUOUS) and Marker[incoming_observations]=344 and Marker[metadata_candidates]=46 and
        Marker[confirmed_relationships]=0 and Marker[canonical_metadata_overwrite]=false,
    Spec=List.Select(ExpectedFiles,each _[name]=FILENAME){0},
    Bytes=if ValidMarker then ReadFile(FILENAME) else error "Different or incomplete OpenCitations generation",
    Rows=if Binary.Length(Bytes)=Spec[bytes] then Json.Document(Bytes) else error "OpenCitations file length differs",
    CheckRow=(R as record) as logical =>
        let Match=List.Select(ExpectedBindings,each _[DOI]=R[DOI])
        in if List.Count(Match)=1 then R[CanonicalKey]=Match{0}[CanonicalKey] and R[BindingStatus]=Match{0}[BindingStatus]
            and R[ConfirmedRelationship]=false else false,
    Checked=if List.Count(Rows)=Spec[rows] and List.AllTrue(List.Transform(Rows,CheckRow)) then Rows
        else error "OpenCitations membership/binding boundary differs",
    Selected=Table.FromRecords(Checked,COLUMNS,MissingField.Error),
    Unique=Table.RowCount(Table.Distinct(Table.SelectColumns(Selected,{KEY})))=Spec[rows],
    Result=if Unique then Table.TransformColumnTypes(Selected,TYPES,"en-US") else error "Duplicate OpenCitations record key"
in Result'''
    folders=target['parent'].strip('/').split('/')+[target['child']]
    modeltext=old['definition/model.tmdl'].decode();relationships=old['definition/relationships.tmdl'].decode()
    for name,columns in SCHEMAS.items():
        lines=['/// Retained source observations; canonical metadata and reviewed relationships unchanged.','table '+name]
        for column in columns:
            kind='int64'if column in INTEGER else'boolean'if column in LOGICAL else'string'
            lines+=['\tcolumn '+column,'\t\tdataType: '+kind,'\t\tsummarizeBy: none','\t\tsourceColumn: '+column]
        if name=='OpenCitationsObservations':
            for measure,dax in MEASURES.items():lines += ["\tmeasure '"+measure+"' = "+dax,'\t\tformatString: #,0']
        if name=='OpenCitationsDOI':
            source='Table.SelectColumns(OpenCitationsObservations,{"DOI","CanonicalKey","BindingStatus","CanonicalCandidatesJSON"})'
        else:
            key={'OpenCitationsObservations':'DOI','OpenCitationsMetadata':'MetadataCandidateKey','OpenCitationsIncoming':'OCI'}[name]
            source=base
            replacements={'SITE':literal(target['site']),'FOLDERS':'{'+','.join(map(literal,folders))+'}',
              'FILES':literal(json.dumps(marker['files'],separators=(',',':'))),'BINDINGS':literal(json.dumps(marker['doi_bindings'],separators=(',',':'))),
              'AMBIGUOUS':literal(json.dumps(marker['ambiguous_dois'],separators=(',',':'))),'FILENAME':literal(FILES[name]),
              'COLUMNS':'{'+','.join(map(literal,columns))+'}','KEY':literal(key),
              'TYPES':'{'+','.join('{'+literal(c)+','+('Int64.Type'if c in INTEGER else'type logical'if c in LOGICAL else'type text')+'}' for c in columns)+'}'}
            source=re.sub(r'\b(SITE|FOLDERS|FILES|BINDINGS|AMBIGUOUS|FILENAME|COLUMNS|KEY|TYPES)\b',lambda m:replacements[m[0]],source)
        lines+=['\tpartition '+name+' = m','\t\tmode: import','\t\tsource =']+['\t\t\t'+l for l in source.splitlines()]
        emit(result,'definition/tables/'+name+'.tmdl','\n'.join(lines)+'\n');modeltext+='\nref table '+name+'\n'
        if name!='OpenCitationsDOI':
            identity=str(uuid.uuid5(uuid.NAMESPACE_URL,'rims/opencitations-consumer/'+name+'/DOI'))
            relationships+='\nrelationship '+identity+'\n\tfromColumn: '+name+'.DOI\n\ttoColumn: OpenCitationsDOI.DOI\n'
    identity=str(uuid.uuid5(uuid.NAMESPACE_URL,'rims/opencitations-consumer/Publication/CanonicalKey'))
    relationships+='\nrelationship '+identity+'\n\tfromColumn: OpenCitationsDOI.CanonicalKey\n\ttoColumn: Publication.CanonicalKey\n'
    for path,text in [('definition/model.tmdl',modeltext),('definition/relationships.tmdl',relationships)]:
        next(p for p in result['definition']['parts']if p['path']==path)['payload']=base64.b64encode(text.encode()).decode()
    discovery_path='definition/tables/DiscoveryRecords.tmdl'
    discovery=old[discovery_path].decode()
    combined='Combined = Table.Buffer(Table.Combine({Grants,Activities,Publications,Assertions,QGIP,ARDCTyped,DoRAProjectReferences}))'
    if discovery.count(combined)!=1:raise ValueError('Exact accepted discovery generation required')
    addition='''OCCounts=Table.FromRecords(List.Transform(Table.ToRecords(OpenCitationsObservations),(R)=>
        [RecordScope="opencitations-counts",RecordKey=R[SourceKey],Title=R[DOI] & ": retained citation count " & Text.From(R[CitationCount],"en-US"),
         Source="OpenCitations counts",SourceStatus="Retained provider observation",ReviewStatus="Source observation",
         SourceURL=R[CountSourceURL],ObservedUTC=R[CountObservedUTC],
         Verification=R[BindingStatus] & "; canonical candidates: " & R[CanonicalCandidatesJSON] & "; provider-specific count; no canonical metadata overwrite"])),
    OCMetadata=Table.FromRecords(List.Transform(Table.ToRecords(OpenCitationsMetadata),(R)=>
        [RecordScope="opencitations-metadata",RecordKey=R[MetadataCandidateKey],Title=if R[ProviderTitle]=null or R[ProviderTitle]="" then R[DOI] else R[ProviderTitle],
         Source="OpenCitations metadata candidates",SourceStatus=R[MetadataDisposition],ReviewStatus="Provider candidate",
         SourceURL=R[SourceURL],ObservedUTC=R[ObservedUTC],
         Verification=R[BindingStatus] & "; canonical candidates: " & R[CanonicalCandidatesJSON] & "; raw publication date: " & (if R[PublicationDateRaw]=null then "unknown" else R[PublicationDateRaw]) & "; no canonical metadata overwrite"])),
    OCIncoming=Table.FromRecords(List.Transform(Table.ToRecords(OpenCitationsIncoming),(R)=>
        [RecordScope="opencitations-incoming",RecordKey=R[OCI],Title=R[CitingIdentifiersRaw] & " cites " & R[DOI],
         Source="OpenCitations incoming citations",SourceStatus="Retained incoming source link",ReviewStatus="Unreviewed source link",
         SourceURL=R[SourceURL],ObservedUTC=R[ObservedUTC],
         Verification=R[BindingStatus] & "; cited canonical candidates: " & R[CanonicalCandidatesJSON] &
            "; author self-citation: " & (if R[AuthorSelfCitationRaw]=null then "unknown" else R[AuthorSelfCitationRaw]) &
            "; journal self-citation: " & (if R[JournalSelfCitationRaw]=null then "unknown" else R[JournalSelfCitationRaw]) &
            "; DOI self-citation: " & Text.From(R[DOISelfCitation],"en-US") & "; no confirmed project relationship"])),
    '''
    source_lines=discovery.split('\t\tsource =\n',1)[1].splitlines()
    source_indent=re.match(r'^[ \t]*',source_lines[0])[0]
    addition=addition.replace('\n','\n'+source_indent)
    discovery=discovery.replace(combined,addition+combined.replace('DoRAProjectReferences}', 'DoRAProjectReferences,OCCounts,OCMetadata,OCIncoming}'))
    body=discovery.split('\t\tsource =\n',1)[1].splitlines()
    minimum=min(len(re.match(r'^[ \t]*',line)[0].expandtabs(4))for line in body if line.strip())
    if minimum<len(source_indent.expandtabs(4)):raise ValueError('Discovery source escaped its TMDL expression indentation')
    next(p for p in result['definition']['parts']if p['path']==discovery_path)['payload']=base64.b64encode(discovery.encode()).decode()
    if any(parts(result)[p]!=v for p,v in old.items()if p not in ['definition/model.tmdl','definition/relationships.tmdl',discovery_path]):raise ValueError('Protected model part changed')
    return {'candidate':result,'recovery':model,'changed_paths':[p for p,v in parts(result).items()if v!=old.get(p)],'native_admission':False}
