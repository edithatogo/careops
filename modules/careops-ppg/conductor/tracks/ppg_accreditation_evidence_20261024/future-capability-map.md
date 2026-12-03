# Future capability map — deferred, not an implementation backlog

Purpose: preserve plausible reuse opportunities while keeping current work focused.
No row below is commissioned, scheduled or a dependency of existing milestones.
NSQHS -> one Clinical Care Standard -> PMAQ PGY1 remains the delivery sequence.
The bounded audit/quality-improvement example already in the track is unchanged;
this map describes broader future applications, not extra work for that example.

## Potential consumer modules

| Domain | Reusable foundation | Domain-owned rules / boundary |
|---|---|---|
| Clinical audit and quality improvement | Requirements, indicators, measurements, evidence, findings and follow-up links | Audit design, sampling and effectiveness judgements; extend beyond the current bounded example only on demonstrated need |
| Committee and clinical governance | Typed versioned references, decisions and evidence | Clinical Hub owns meeting series/occurrences, papers, minutes and actions; no parallel action register |
| Research governance and clinical trials | Requirements, scoped evidence, conditions and review periods | Existing ethics/site/trial authorities own approvals and obligations; publications do not imply projects or approvals |
| Education and training quality | Program scope, requirements, evidence and assessments | Educational outcomes, supervision and competency rules; broader use beyond PMAQ proof is deferred |
| Risk and assurance | Requirement/practice/evidence/judgement relationships | Specialist risk ratings, control testing and escalation remain domain-specific; no universal risk engine |
| Service planning and evaluation | Objectives, indicators, measurements, decisions and evidence | Population needs, service models, implementation and benefits methods remain separate |
| Other accreditation frameworks | Versioned hierarchy, scope, evidence and optional accreditation workflow | Source authority, applicability, vocabulary and formal assessment rules qualified per framework |
| Obligation and policy-change management | Source monitoring, editions and impact links | Interpretation and authorised implementation decisions remain with responsible roles |

## Integrate with authoritative systems before considering replacement

| Domain | Possible future integration | Preserve at source |
|---|---|---|
| Incidents and complaints | Selected findings, improvement actions and permitted evidence references | Sensitive case records, reporting and investigation workflows |
| Credentialing and scope of practice | Verified scoped status and supporting-record references | Practitioner records, formal authority and credentialing decisions |
| Workforce learning and competency | Verified completion/competency evidence with effective dates | Learning/workforce identities, personal records and assessment processes |
| Equipment and facilities assurance | Inspection, maintenance and certification evidence | Asset identity, maintenance scheduling and asset-management workflows |
| Contracts and funding obligations | Deliverables, deadlines and evidence references | Contract authority, financial transactions and protected commercial records |

These are design candidates, not claims that connected systems or tenant access
exist. A future proposal must identify the actual owner, keys, versions, access
boundary and useful workflow. Link rather than copy sensitive content where possible.

## When to commission an extension

Require a concrete user workflow, demonstrated reuse/gap, named authoritative
source, bounded first example and measurable acceptance/recovery outcome. First
consider configuration or a small adapter; retain independent module operation when
a peer is unavailable. Preserve semantics, native identities and existing writers.
Avoid speculative framework code, duplicated workflows or a common database mandate.

Prefer existing SharePoint/M365 capabilities, CLI provisioning and qualified standard
Power Automate routes. Premium connectors, Copilot, licence purchases, consent changes,
external sharing or notifications are not implied. If no permitted route works,
record the specific gap rather than importing a prohibited dependency.

After the three commissioned examples, broader audit/quality improvement and Clinical
Hub linking are plausible next evaluations; research governance may follow a concrete
need. This is a recommendation for future selection, not an execution queue.
