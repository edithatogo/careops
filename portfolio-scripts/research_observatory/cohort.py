"""Separate cohort decisions from bibliographic source assertions."""
from __future__ import annotations
from .model import instant
from .metrics import unique_works
STATES={'candidate','source_supported','human_verified','excluded'}
FIELDS={'decision_id','work_id','status','evidence_ids','reviewed_by','reviewed_at','reason','policy_version'}

def select(works,decisions,*,allowed_states=None):
    unique_works(works);allowed_states=set({'human_verified'} if allowed_states is None else allowed_states)
    if not allowed_states or not allowed_states<=(STATES-{'excluded'}):raise ValueError('invalid cohort admission states')
    known={w['work_id'] for w in works};bywork={};seen=set()
    for d in decisions:
        if set(d)!=FIELDS or d['work_id'] not in known or d['status'] not in STATES:raise ValueError('malformed or foreign cohort decision')
        if not d['decision_id'] or d['decision_id'] in seen or d['work_id'] in bywork:raise ValueError('duplicate/conflicting decision')
        if not d['reason'] or not d['policy_version']:raise ValueError('reason and policy version required')
        if d['status']!='candidate' and (not d['evidence_ids'] or not all(isinstance(x,str) and x.strip() for x in d['evidence_ids'])):
            raise ValueError('source evidence required for cohort assertion')
        if d['status']=='human_verified':
            if not isinstance(d['reviewed_by'],str) or not d['reviewed_by'].strip():raise ValueError('human-review authority must be supplied separately')
            instant(d['reviewed_at'])
        bywork[d['work_id']]=d;seen.add(d['decision_id'])
    selected=[];excluded=0;held=0
    for w in works:
        d=bywork.get(w['work_id']);status=d['status'] if d else 'candidate'
        if status=='excluded':excluded+=1
        elif status in allowed_states:selected.append({**w,'cohort_status':status})
        else:held+=1
    return {'selected':selected,'denominator':len(works),'selected_count':len(selected),'excluded_count':excluded,
            'held_count':held,'allowed_states':sorted(allowed_states),
            'authority_boundary':'Validates decision structure; does not authenticate human authority or confer employment.'}
