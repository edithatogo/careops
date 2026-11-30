"""Type retained OpenCitations observations without canonical-field overwrite.

Reuse accepted source envelopes; DOI binding remains exact and ambiguity explicit.
SPDX-License-Identifier: Apache-2.0
"""
import hashlib
import json
from collections import defaultdict


def encode(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()


def prepare(counts, metadata, incoming, publications):
    if not counts or set(counts)!=set(metadata) or set(counts)!=set(incoming):
        raise ValueError('Complete matching retained DOI generations required')
    index=defaultdict(set)
    for r in publications:
        for field in ('DOI','RegisterCrossrefDOI'):
            if r.get(field):index[r[field].lower().removeprefix('https://doi.org/')].add(r['CanonicalKey'])
    observations=[];candidates=[];links=[];seen=set()
    for doi in sorted(counts):
        count,count_ref=counts[doi];meta,meta_ref=metadata[doi];inc,inc_ref=incoming[doi]
        if any(body.get('doi')!=doi or body.get('http_status')!=200 for body in (count,meta,inc)):
            raise ValueError('Exact successful retained source identity required')
        n=count['count']
        if type(n)is not int or n<0 or int(count['response'][0]['count'])!=n:
            raise ValueError('Retained nonnegative count required')
        disposition='no_hit'if not meta['response']else'single_match'if len(meta['response'])==1 else'multiple_matches_unadjudicated'
        if meta['disposition']!=disposition:raise ValueError('Source metadata disposition differs')
        keys=sorted(index[doi]);canonical=keys[0]if len(keys)==1 else None
        status='Unique exact DOI'if len(keys)==1 else'Ambiguous DOI'if keys else'Unmatched DOI'
        common={'SourceKey':'opencitations:'+doi,'DOI':doi,'CanonicalKey':canonical,'BindingStatus':status,'CanonicalCandidatesJSON':encode(keys).decode()}
        observations.append({**common,'CitationCount':n,'MetadataDisposition':disposition,'MetadataCandidateCount':len(meta['response']),
            'IncomingObservationCount':len(inc['response']),'CountObservedUTC':count['observed_utc'],'MetadataObservedUTC':meta['observed_utc'],'IncomingObservedUTC':inc['observed_utc'],
            'CountSourceURL':count['request_url'],'MetadataSourceURL':meta['request_url'],'IncomingSourceURL':inc['request_url'],
            'CountArchiveSHA256':count_ref['sha256'],'MetadataArchiveSHA256':meta_ref['sha256'],'IncomingArchiveSHA256':inc_ref['sha256'],
            'CountRawEnvelope':count,'MetadataRawEnvelope':meta,'IncomingRawEnvelope':inc,'ConfirmedRelationship':False})
        for ordinal,row in enumerate(meta['response']):
            if 'doi:'+doi not in row['id'].lower().split():raise ValueError('Metadata DOI mismatch')
            candidates.append({**common,'MetadataCandidateKey':common['SourceKey']+':metadata:'+str(ordinal),
                **{name:row.get(field) for name,field in [('ProviderID','id'),('ProviderTitle','title'),('AuthorsRaw','author'),('EditorsRaw','editor'),('PublicationDateRaw','pub_date'),('IssueRaw','issue'),('VolumeRaw','volume'),('VenueRaw','venue'),('PagesRaw','page'),('PublicationTypeRaw','type'),('PublisherRaw','publisher')]},
                'MetadataDisposition':disposition,'ObservedUTC':meta['observed_utc'],'SourceURL':meta['request_url'],'SourceSHA256':meta_ref['sha256'],'RawCandidateJSON':encode(row).decode(),'ConfirmedRelationship':False})
        for row in inc['response']:
            oci=row['oci']
            if oci in seen:raise ValueError('Duplicate OCI; no silent deduplication')
            seen.add(oci)
            cited=[x[4:]for x in row['cited'].replace(';',' ').lower().split()if x.startswith('doi:')]
            citing=[x[4:]for x in row['citing'].replace(';',' ').lower().split()if x.startswith('doi:')]
            if doi not in cited:raise ValueError('Incoming citation cited-DOI mismatch')
            links.append({**common,'OCI':oci,'CitingIdentifiersRaw':row['citing'],'CitedIdentifiersRaw':row['cited'],
                'CitingDOIsJSON':encode(citing).decode(),'CitedDOIsJSON':encode(cited).decode(),'CreationRaw':row.get('creation'),'TimespanRaw':row.get('timespan'),
                'AuthorSelfCitationRaw':row.get('author_sc'),'JournalSelfCitationRaw':row.get('journal_sc'),'DOISelfCitation':bool(set(citing)&set(cited)),
                'ObservedUTC':inc['observed_utc'],'SourceURL':inc['request_url'],'SourceSHA256':inc_ref['sha256'],'RawRecordJSON':encode(row).decode(),'ConfirmedRelationship':False})
    data={'observations.json':observations,'metadata.json':candidates,'incoming.json':links};files={k:encode(v) for k,v in data.items()}
    descriptors=[{'name':k,'rows':len(data[k]),'bytes':len(v),'sha256':hashlib.sha256(v).hexdigest()}for k,v in files.items()]
    marker={'format':'rims-opencitations-consumer-v1','complete':True,'files':descriptors,'doi_count':len(counts),
            'unique_bindings':sum(r['CanonicalKey']is not None for r in observations),'ambiguous_dois':[r['DOI']for r in observations if r['BindingStatus']=='Ambiguous DOI'],
            'incoming_observations':len(links),'metadata_candidates':len(candidates),'doi_keys':sorted(counts),'oci_keys':sorted(seen),'confirmed_relationships':0,
            'canonical_metadata_overwrite':False,'provider_calls':0,'doi_bindings':[{k:r[k]for k in ('DOI','CanonicalKey','BindingStatus')}for r in observations]}
    files['complete.json']=encode(marker)
    return {'files':files,'marker':marker,'tables':data,'generation_sha256':hashlib.sha256(files['complete.json']).hexdigest()}
