# SPDX-License-Identifier: Apache-2.0
"""Prepare private draft-only offer inputs or restricted internal workforce counts.
No tenant connection, template rendering, approval, issuance or email delivery.
"""
import argparse
import json
import os
import re
from collections import Counter
from datetime import date
from pathlib import Path

from automation.offline_rules import offer_snapshot
from prepare_migration import SCHEMAS, json_digest, nonblank, normalized, reconcile, require, ValidationError
from sync.reconcile import local_key


def day(value):
    require(date.fromisoformat(value).isoformat() == value, 'invalid-date')
    return value


def matched(prepared, observed, complete, tables):
    require(reconcile(prepared, observed, complete=complete)['status'] == 'Matched', 'readback-not-matched')
    require(prepared['receipt'].get('manifestVersion') == 2, 'version-two-required')
    require(all(prepared['receipt']['tables'][t]['excluded'] == 0 for t in tables), 'excluded-input-requires-review')
    return prepared['records']


def draft_offer(prepared, observed, request, *, complete=False):
    """Use exact selected clause revisions and full text; human applicability/terms review is still required."""
    try:
        rows = matched(prepared, observed, complete, ('applications','candidates','clauses'))
        require(set(request) == {'applicationKey','templateRef','templateEdition','templateSha256',
            'selectionReviewRef','termsReviewRef','effectiveDate','clauseKeys','requiredKinds'}, 'invalid-offer-request')
        for field in ('templateRef','templateEdition','selectionReviewRef','termsReviewRef'):
            require(nonblank(request[field]) and len(request[field]) <= 254, 'missing-review-reference')
        require(isinstance(request['templateSha256'],str) and re.fullmatch('[0-9a-f]{64}',request['templateSha256']), 'invalid-template-digest')
        effective = day(request['effectiveDate'])
        app = next((r for r in rows['applications'] if r['jmow_key'] == local_key(request['applicationKey'])), None)
        require(app is not None and app['RecruitmentStage'] == 'Offer drafting', 'application-not-in-draft-stage')
        require(all(app.get(k) for k in ('Classification','ContractStart','ContractEnd')), 'incomplete-appointment-terms')
        candidate = next(r for r in rows['candidates'] if r['jmow_key'] == app['CandidateKey'])
        require(candidate['IdentityState'] == 'Verified', 'identity-review-required')
        by_key = {r['jmow_key']:r for r in rows['clauses']}
        keys, kinds = request['clauseKeys'], request['requiredKinds']
        require(isinstance(keys,list) and 0 < len(keys) <= 100 and all(local_key(k)==k for k in keys)
                and len(set(keys))==len(keys), 'invalid-clause-selection')
        allowed = SCHEMAS['clauses']['ClauseKind']['choices']
        require(isinstance(kinds,list) and all(k in allowed for k in kinds) and len(set(kinds))==len(kinds), 'invalid-required-kinds')
        selected = [by_key[k] for k in keys]
        require(all(r['EffectiveFrom'] <= effective <= (r['EffectiveTo'] or '9999-12-31') for r in selected), 'clause-not-effective')
        require(set(kinds) <= {r['ClauseKind'] for r in selected}, 'required-clause-absent')
        for kind in ('Appointment expenses','Refund expenses'):
            require(sum(r['ClauseKind']==kind for r in selected)<=1, 'ambiguous-expense-clause')
        # Reuse the full-text/status/approval/digest checker rather than duplicate it.
        snap = offer_snapshot([{'key':r['jmow_key'],'edition':r['Edition'],'state':r['ClauseState'],
            'approval':r['ApprovalRef'],'text':r['ClauseText'],'digest':r['ContentDigest']} for r in selected])
        clause_manifest = [{k:r[k] for k in ('jmow_key','ClauseCode','ClauseKind','Edition','ContentDigest','ApprovalRef',
            'EffectiveFrom','EffectiveTo')} for r in selected]
        manifest = {'version':1,'request':request,'applicationDigest':json_digest(app),'candidateDigest':json_digest(candidate),
            'sourceRecordsDigest':prepared['receipt']['recordsDigest'],
            'appointment':{k:app[k] for k in ('jmow_key','Classification','ContractStart','ContractEnd','Facility','Service')},
            'clauses':clause_manifest,'fullClauseSnapshotDigest':snap['digest']}
        draft_digest = json_digest(manifest)
        def full_text(kind):
            return next((r['ClauseText'] for r in selected if r['ClauseKind']==kind), None)
        other = '\n\n'.join(r['ClauseText'] for r in selected if r['ClauseKind'] not in ('Appointment expenses','Refund expenses')) or None
        row = normalized('offers',{'jmow_key':draft_digest,'ApplicationKey':app['jmow_key'],'TemplateRef':request['templateRef'],
            'TemplateEdition':request['templateEdition'],'ClauseKeys':json.dumps(clause_manifest,ensure_ascii=False,sort_keys=True),
            'AppointmentExpenses':full_text('Appointment expenses'),'RefundExpenses':full_text('Refund expenses'),
            'OtherClauses':other,'DraftDigest':draft_digest,'OfferState':'Review required'})
        return {'status':'Review required','offer':row,'manifest':manifest,'clauseSnapshot':snap['clauses']}
    except (ValueError,TypeError,KeyError,AttributeError,StopIteration,ArithmeticError) as exc:
        return {'status':'Hold','reason':str(exc) if isinstance(exc,ValidationError) else 'invalid-or-unapproved-offer-input'}


def workforce_report(prepared, observed, as_of, term, *, complete=False):
    """Snapshot application counts and point-in-time reviewed allocation FTE. No inferred employment or actual FTE."""
    try:
        rows = matched(prepared, observed, complete, ('applications','allocations','establishment'))
        as_of = day(as_of)
        require(nonblank(term), 'missing-term')
        def active(r):
            return r['TermRef']==term and r['StartDate']<=as_of<=r['EndDate']
        est = {r['jmow_key']:r for r in rows['establishment'] if active(r) and r['EstablishmentState']=='Approved'}
        require(bool(est), 'no-active-approved-establishment')
        # ponytail: point-in-time, one reviewed active allocation per person in this scope;
        # hold split placements until the owner supplies an accepted overlap/aggregation rule.
        alloc = [r for r in rows['allocations'] if active(r) and r['AllocationState']=='Reviewed']
        require(len({r['CandidateKey'] for r in alloc})==len(alloc), 'ambiguous-overlapping-allocations')
        app = {r['jmow_key']:r for r in rows['applications']}
        require(all(r['EstablishmentKey'] in est and app[r['ApplicationKey']]['RecruitmentStage'] not in
                    ('Declined','Withdrawn','Held') for r in alloc), 'unlinked-or-ineligible-reviewed-allocation')
        funded = [r['FundedFteMilli'] for r in est.values()]
        approved = sum(r['ApprovedFteMilli'] for r in est.values())
        reviewed = sum(r['FteMilli'] for r in alloc)
        counts = Counter(r['RecruitmentStage'] for r in app.values())
        return {'status':'Prepared','scope':prepared['receipt']['scope'],'sourceVersion':prepared['receipt']['sourceVersion'],
            'sourceRecordsDigest':prepared['receipt']['recordsDigest'],'asOfDate':as_of,'termRef':term,
            'pipelineBasis':'Current reconciled snapshot; distinct applications, not historical as-of counts',
            'pipeline':dict(sorted(counts.items())), 'fteMilli':{'approved':approved,
                'funded':sum(funded) if all(v is not None for v in funded) else None,
                'reviewedAllocation':reviewed,'approvedLessReviewed':approved-reviewed},
            'activeEstablishmentStates':dict(Counter(r['EstablishmentState'] for r in rows['establishment'] if active(r))),
            'activeAllocationStates':dict(Counter(r['AllocationState'] for r in rows['allocations'] if active(r))),
            'publication':'Restricted internal review only; no small-cell clearance or BI feed acceptance'}
    except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError) as exc:
        return {'status':'Hold','reason':str(exc) if isinstance(exc,ValidationError) else 'invalid-report-input'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command',required=True)
    offer = commands.add_parser('offer'); offer.add_argument('request',type=Path)
    report = commands.add_parser('report'); report.add_argument('as_of'); report.add_argument('term')
    for command in (offer,report):
        command.add_argument('prepared',type=Path); command.add_argument('observed',type=Path)
        command.add_argument('output',type=Path); command.add_argument('--complete',action='store_true')
    args = parser.parse_args()
    try:
        prepared=json.loads(args.prepared.read_text(encoding='utf-8'))
        observed=json.loads(args.observed.read_text(encoding='utf-8'))
        if args.command=='offer':
            result=draft_offer(prepared,observed,json.loads(args.request.read_text(encoding='utf-8')),complete=args.complete)
        else:
            result=workforce_report(prepared,observed,args.as_of,args.term,complete=args.complete)
        # Never overwrite a prior draft or receipt. Use approved restricted storage.
        with os.fdopen(os.open(args.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w',encoding='utf-8') as output:
            json.dump(result,output,ensure_ascii=False,indent=2); output.write('\n')
        print(result['status'])
        return 2 if result['status']=='Hold' else 0
    except (OSError,ValueError):
        print('Hold: input or output unavailable or invalid'); return 2


if __name__=='__main__':
    raise SystemExit(main())
