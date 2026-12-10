"""Offline reference functions only: no network, live data or dispatch."""
import hashlib, json
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
def fte_milli(hours, full_time_hours):
    try:
        a,b=Decimal(str(hours)),Decimal(str(full_time_hours))
        if not a.is_finite() or not b.is_finite() or a<0 or b<=0:
            raise ValueError('Invalid hours or denominator')
        result=int((1000*a/b).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
        if result>2147483647: raise ValueError('Outside Dataverse int range')
        return result
    except (InvalidOperation,OverflowError) as e: raise ValueError('Invalid hours') from e
def reminder_key(task_key, local_date):
    if not isinstance(task_key,str) or not task_key.strip(): raise ValueError('Task key required')
    day=date.fromisoformat(local_date).isoformat()
    # Canonical, stable, readable 64-character digest; no personal information.
    return hashlib.sha256(json.dumps(['overdue-v1',task_key,day],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def offer_snapshot(clauses):
    """Verify full text, status, approval and checksum. Applicability, effective dates,
    permissions and final approval must still be established by the operator."""
    if not clauses: raise ValueError('No clauses')
    seen=set(); out=[]
    for c in clauses:
        k=c.get('key')
        if not k or k in seen or not c.get('edition') or c.get('state')!='Approved' or not c.get('approval'):
            raise ValueError('Missing, duplicate or unapproved clause')
        text=c.get('text')
        if not isinstance(text,str) or not text.strip(): raise ValueError('Missing text')
        if hashlib.sha256(text.encode('utf-8')).hexdigest()!=c.get('digest'):
            raise ValueError('Clause digest mismatch')
        seen.add(k)
        out.append({x:c[x] for x in ['key','edition','text','approval','digest']})
    return {'clauses':out,'digest':hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest()}


def plan_followups(tasks, queue, local_date, *, mode='Off', complete=False):
    """Plan draft queue rows from complete authorised scope snapshots, never send.

    The standard Lists route uses UUID task keys and a native concatenated daily
    key, not the separate SHA-256 reminder_key helper. Queue input covers only
    this calendar cycle. Re-read source state and authorisation before action.
    """
    from uuid import UUID
    import re

    counts = dict(create=0, unchanged=0, review_required=0)
    result = {'status':'Hold','counts':counts,'drafts':[]}
    if mode == 'Off':
        return {**result,'status':'Off'}

    def check(ok):
        if not ok:
            raise ValueError('Invalid or incomplete queue input')

    def day(value):
        parsed = date.fromisoformat(value)
        check(parsed.isoformat() == value)
        return parsed

    def task_key(value):
        check(isinstance(value,str) and str(UUID(value)) == value)
        return value

    def app_key(value):
        if isinstance(value,str) and re.fullmatch('[0-9a-f]{64}',value):
            return value
        return task_key(value)

    def key_for(value):
        return 'R-'+task_key(value)+'-'+today.strftime('%Y%m%d')

    def owner(value):
        check(isinstance(value,str) and bool(value.strip()) and len(value)<=254)
        return value

    try:
        check(mode in ('Observe','Publish') and complete is True)
        check(isinstance(tasks,list) and isinstance(queue,list) and len(tasks)<=1000 and len(queue)<=1000)
        today = day(local_date)
        eligible, existing, seen = {}, {}, set()
        for row in tasks:
            k = task_key(row['jmow_key']); check(k not in seen); seen.add(k)
            app = app_key(row['ApplicationKey']); state = row['TaskState']
            check(state in ('Open','Waiting','Complete','Held','Not applicable'))
            due = row.get('DueDate'); due_day = day(due) if due is not None else None
            if state not in ('Open','Waiting') or due_day is None or due_day >= today:
                continue
            key = key_for(k)
            eligible[key] = {'jmow_key':key,'Title':key,'TaskKey':k,'ApplicationKey':app,
                'ReminderCycle':local_date,'DueDate':due,'ReviewOwner':owner(row.get('TaskOwner')),
                'ReviewState':'Pending review','DraftText':'Review the outstanding task and its evidence before taking further action.'}
        for row in queue:
            k = key_for(row['TaskKey'])
            check(row['jmow_key']==k and k not in existing and row['ReminderCycle']==local_date)
            check(row['ReviewState'] in ('Pending review','Dismissed','Completed manually','Held'))
            app_key(row['ApplicationKey']); day(row['DueDate']); owner(row.get('ReviewOwner'))
            existing[k] = row
        drafts=[]
        for key, draft in sorted(eligible.items()):
            if key not in existing:
                counts['create']+=1; drafts.append(draft); continue
            old = existing[key]
            check(all(old.get(field)==draft[field] for field in ('TaskKey','ApplicationKey','ReminderCycle','DueDate','ReviewOwner')))
            counts['unchanged']+=1
        counts['review_required'] = sum(row['ReviewState']=='Pending review' and k not in eligible
                                        for k,row in existing.items())
        return {'status':mode,'counts':counts,'drafts':drafts if mode=='Publish' else []}
    except (ValueError,TypeError,KeyError,AttributeError):
        return {'status':'Hold','counts':dict(create=0,unchanged=0,review_required=0),'drafts':[]}
