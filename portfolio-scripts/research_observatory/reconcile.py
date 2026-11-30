"""Conservative exact-ID reconciliation and same-affiliation geographic evidence."""
from __future__ import annotations
import hashlib,re
from collections import defaultdict
from datetime import timezone
from .model import validate,canonical_bytes,instant
WORK_IDS=('doi','pmid','pmcid','openalex','s2')

def resolve(observations: list[dict]) -> dict:
    versions={};latest={}
    for o in observations:
        validate(o);key=(o['provider'],o['source_record_id'],instant(o['observed_at']).astimezone(timezone.utc).isoformat())
        if key in versions and canonical_bytes({**versions[key],'observed_at':key[2]})!=canonical_bytes({**o,'observed_at':key[2]}):raise ValueError('contradictory observations for same provider record and snapshot')
        versions[key]=o
        stable=key[:2]
        if stable not in latest or instant(o['observed_at'])>instant(latest[stable]['observed_at']):latest[stable]=o
    others=[o for o in latest.values() if o['kind']!='work']
    rows=sorted((o for o in latest.values() if o['kind']=='work'),key=lambda o:(o['provider'],o['source_record_id']))
    parent=list(range(len(rows)))
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    by_id={}
    for i,o in enumerate(rows):
        for ns in WORK_IDS:
            val=o['identifiers'].get(ns)
            if not val:continue
            key=(ns,val)
            if key in by_id:parent[root(i)]=root(by_id[key])
            else:by_id[key]=i
    groups=defaultdict(list)
    for i,row in enumerate(rows):groups[root(i)].append(row)
    works=[];quarantine=[]
    for group in groups.values():
        namespaces=defaultdict(set)
        for o in group:
            for ns,v in o['identifiers'].items():
                if ns in WORK_IDS:namespaces[ns].add(v)
        conflicts={ns:sorted(v) for ns,v in namespaces.items() if len(v)>1}
        refs=[{'provider':o['provider'],'source_record_id':o['source_record_id'],'observed_at':o['observed_at']} for o in group]
        if conflicts:
            quarantine.append({'reason':'conflicting_strong_identifiers','conflicts':conflicts,'members':refs});continue
        ids={ns:next(iter(v)) for ns,v in namespaces.items()}
        key=next((ns+':'+ids[ns] for ns in WORK_IDS if ns in ids),None)
        if key is None:key='source:'+group[0]['provider']+':'+group[0]['source_record_id']
        works.append({'work_id':key,'identifiers':ids,'source_members':refs,'observations':group,'attribution_status':'candidate'})
    return {'schema_version':'1.0.0','works':sorted(works,key=lambda w:w['work_id']),
            'quarantine':quarantine,'other_entities':others,'input_observations':len(observations),
            'distinct_observation_versions':len(versions),'latest_source_records':len(latest),
            'identity_rule':'exact_ids_only; no title or author-name automatic joins'}

def affiliation_evidence(affiliations: list[dict], policy: dict) -> dict:
    aliases=[re.sub(r'\s+',' ',x.lower()).strip() for x in policy.get('aliases',[])]
    excluded=[x.lower() for x in policy.get('excluded_terms',[])]
    regions=[x.lower() for x in policy.get('region_terms',[])]
    wanted_country=policy.get('country_code');supported=[];ambiguous=[];bad=[]
    for a in affiliations:
        raw=re.sub(r'\s+',' ',a.get('raw') or '').lower()
        hit=any(re.search(r'(?<!\w)'+re.escape(name)+r'(?!\w)',raw) for name in aliases)
        bad_hit=any(x in raw for x in excluded) and any(name.split()[0] in raw for name in aliases)
        if bad_hit:bad.append(raw);continue
        if not hit:continue
        local=any(re.search(r'\b'+re.escape(x)+r'\b',raw) for x in regions)
        country=a.get('country_code')
        if country and wanted_country and country!=wanted_country:bad.append(raw)
        elif local:supported.append(raw)
        else:ambiguous.append(raw)
    status='source_supported' if supported else 'ambiguous' if ambiguous else 'excluded' if bad else 'not_found'
    return {'status':status,'supporting_affiliations':supported,'ambiguous_affiliations':ambiguous,'excluded_affiliations':bad,
            'human_verified':False,'limitation':'Same-affiliation evidence only; no employment or clinical affiliation decision.'}
