# JMO staff walkthrough and acceptance

[Open the verified Sway link in the local private catalogue](../../../.private/CATALOGUE.md#jmo-workforce-presentation-and-document-set-v004). It points to the native workforce walkthrough v004; earlier editions used the same Sway.

## Illustrated document editions

Edition v004 shows all 16 screens from the two published developer apps. Each screenshot has three editable callouts. Ten staff instructions also show the screen used for that step. The 232-slide PowerPoint retains the 14 installed flow designers, two Microsoft Lists views and six Mermaid Gantt charts. The existing CHHHS Word documents are edition v003. [V004 evidence and files][playeredition] · [Annotated PowerPoint][playerppt]

The custodian reopened the same private Sway as v004. All 232 captions and accessible image descriptions matched the import source in order. The 16 annotated player images opened at full size. The audience was set to specific people or groups, with an empty invitation list. [Saved Sway readback][sway4] · [CHHHS reading pack][pack4]

The custodian opened fictional case 3 by reference. Case details showed its current Google review and a pending Ahpra review. The exception list returned five open items. Selecting one showed its owner and next step. The assigned queue displayed “The signed-in identity or selected case is unavailable” after refresh. Staff intake, the saved-receipt lookup and both guided review routes opened. The custodian stopped before saving a request. [Screen register][playerproof] · [T06] · [T07] · [T08] · [T14]

The 2 December audit found 14 installed developer flows Off and 24 retained runs. Two earlier screening runs failed in the actor parser. All nine runs on screening version 1.0.0.4 succeeded. The two subsequent Ahpra starts for edition 2 produced no new receipt. Eleven older recruitment flows had empty retained histories and still use connector patterns that failed in earlier rehearsals. The staff intake adapter is local, and the receipt list lacks its required snapshot field. A local closure rehearsal also showed that an edit between request submission and the flow’s first read could close a newer exception version. [Flow audit][flowaudit] · [T06] · [T15] · [T16] · [T23]

The preceding edition v003 brought together the 232-slide CHHHS PowerPoint, six editable CHHHS Word documents and six Mermaid Gantt charts. Its register describes the capture gaps at the time of that release. The verified-edition index advances when those capture and document checks pass. [Review edition v003](<../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v003/evidence.md>) · [Previous review edition v002](<../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v002/evidence.md>) · [Verified-edition index](<../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/latest.json>) · [Edition builder](../../../walkthrough_editions.py)

On 2 December the custodian reopened the Sway in the workforce account. Its 232 slide captions and 232 image descriptions matched the source in order. The reading view retained the corporate artwork and all six Gantts. Access was set to specific people or groups with an empty invitation list. For offline use, extract the document pack and open the web walkthrough. [Sway readback](<../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v003/verification/sway/hosted-readback.json>) · [Offline walkthrough](<../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v003/sway/JMO workforce web walkthrough v003.html>) · [Editable documents and diagrams](<../../../../outputs/JMO workforce walkthrough 2026-12-01/JMO workforce CHHHS document pack v003.zip>)

Use the repository Python 3.15.1 interpreter to run `walkthrough_editions.py plan --root DIR --inputs FILE`. The returned edition labels the PowerPoint and its document snapshots. Use `build` with those same arguments and `--edition`, `--presentation` and `--quality` to register the saved files. `verify DIR/vNNN` checks a registered edition. The private input file records the corporate template, source documents, capture evidence, diagrams and build tools.

To issue the CHHHS Word files, Sway import and Gantt charts with the deck, list them under `companions` with their edition-relative paths in `documents/`, `sway/` and `schedule/`. Include each final fingerprint in `companionSha256` in the quality receipt. The edition register checks the files and preserves the relative links between them. [Workforce schedule and chart sources](schedule/README.md)

The developer staff app was published on 1 December. A fresh download matched the 15-screen package, including the assigned queue, guided screening forms and full case exception view. All 14 developer flows read back Off. The illustrated edition includes the two Microsoft Lists views and the designers for 14 installed flows. The custodian subsequently granted SharePoint consent in both players. Edition v004 records the resulting screens. The SharePoint-triggered staff intake adapter is packaged locally. [Published app and flow states][publication]

## Earlier staff walkthrough

[Download the annotated PowerPoint](<../../../../outputs/JMO workforce walkthrough 2026-12-01/JMO workforce staff walkthrough.pptx>) · [Slide sources and verification](<../../../../outputs/JMO workforce walkthrough 2026-12-01/Walkthrough sources and verification.json>)

1 December 2026. The release uses staff Canvas, the authorised external recruitment channel, restricted SharePoint resources and the custodian’s fictional case. The requirement IDs, acceptance conditions and owners are defined in the [requirements]. Each task link opens its executable Conductor entry.

Before the 1 December staff app publication, the developer download contained one intake screen with one source and three case-request screens with one source. The local **0.12.2.1** candidate has 15 staff screens and six SharePoint sources bound to a fictional fixture. Forty-seven regression tests and 43 executed Power Fx examples passed. The fixtures included assigned cases and case exceptions beyond row 2,000. Fifty-three developer package members were preserved. All 12 workflow definitions in the package have inactive metadata. Connected save, consent, native paging and role access remain separate acceptance cases. [Saved developer apps][saved] · [Local Canvas qualification][canvas]

Earlier developer screening **1.0.0.4** used one Ahpra PDF and five Google PDFs at version 2.0. Case 3 verified both triggers, a current receipt per check and four exact replays on edition 1. Both flows read back Off at that checkpoint. The 1 December read also confirmed six restricted resources, six files and three grants. The separate management read returned both flows Stopped before the T15 exercise. [Case 3 release receipt][case3] · [Restricted resource readback][scope] · [Pre-exercise flow states][states]

At 9.30 pm Brisbane time the flow-management service returned **Stopped** for both checks. A separate Dataverse read returned **Draft** for both, and run history showed zero in flight. During the 15-minute window the Ahpra trigger skipped its polls and reported its next execution six hours later. Workforce can reopen the two saved requests before resuming and compare the current PDF version, case edition and reviewer grant. The review draft is prepared. [Final states and run history][off] · [Current trigger readback][trigger] · [Prepared review][draft]

## Requirement dispositions

| Requirement | Priority | What the evidence covers and what remains | Conductor |
| --- | --- | --- | --- |
| JMO-R01 | Must | The concern map distinguishes simulated personas, source records and team feedback. The workforce lead still needs to confirm coverage against the agreed team record and disposition the first cohort’s feedback. [Concern map][concerns] | [T01], [T26] |
| JMO-R02 | Must | The custodian consented to both published apps. Direct case lookup and exception access worked. Verify the saved request author, resource permissions and, after authorised expansion, ordinary-role access. [Staff app screens][playerproof] · [Published bindings][publication] | [T05], [T25] |
| JMO-R03 | Must | The local adapter uses a stable submission key and passed replay and lost-acknowledgement cases. The developer receipt list lacks the multiline SourceSnapshot field the adapter writes. Add and verify the field before qualifying a saved receipt from Canvas. [Flow audit][flowaudit] · [Packaged intake][intake] | [T06], [T09] |
| JMO-R04 | Must | Local intake and correction tests preserve the original record through changed answers and concurrent replay. Earlier developer work exercised fictional campaign correction and withdrawal. Finish the connected intake and historical archive, restore and target-switch cases. [Packaged intake][intake] · [Developer baseline][baseline] | [T06], [T09], [T17] |
| JMO-R05 | Must | The fictional campaign exercised replay, revision, withdrawal and matched source identities. Draft agreement 0.2 still needs the permitted publisher, scope, acknowledgement, late-match and reopening decisions. Wider roles remain deferred. [Campaign agreement][campaign] | [T03], [T25] |
| JMO-R06 | Must | The assigned queue displayed an identity-or-case error after refresh. Direct lookup opened unassigned fictional case 3. Resolve how the player sets the signed-in officer, then verify an assigned fixture, filtering, paging and permissions. [Queue capture][queueproof] | [T07], [T25] |
| JMO-R07 | Must | The custodian opened fictional case 3, saw five open exceptions and read the selected exception’s state, owner and next step. Qualify a saved correction and a decision against the current evidence edition. [Staff app screens][playerproof] · [Casework][casework] | [T08], [T09], [T14], [T16] |
| JMO-R08 | Must | Inspection found 616 table rows, 393 named rows, 19 repeated-name groups, one named row missing Unit and no existing application-key column. There is a private reconciliation sheet. The workbook owner must confirm the term scope, marker meanings and unique references before Apply. [Workbook inspection][workbook] · [Review-sheet receipt][rows] | [T10], [T11] |
| JMO-R09 | Must | An earlier create-only developer pilot created 257 fictional cases and preserved a recorded selection-sheet receipt across refresh. The approved shared table still needs a bounded Preview, exception reconciliation and create-only package qualification. [Selection-sheet pilot][sheets] | [T11], [T12], [T25] |
| JMO-R10 | Must | Retention authority and local Google screening rules are approved. The local form distinguishes a complete five-page search, natural end and obstruction. Confirm how the workbook’s IMG marker maps to role and stage, and which evidence permits offer and commencement. [Policy register][policy] · [Canvas][canvas] | [T02], [T20] |
| JMO-R11 | Must | Earlier developer Case 3 verified the six saved PDFs, both triggers and durable current receipts. The new form produces the same typed review fields from staff inputs and rejects invalid saved references. Qualify submission from connected Canvas and the managed test installation. [Case 3][case3] · [Canvas][canvas] | [T14], [T22] |
| JMO-R12 | Must | The new form re-reads the selected check’s edition before submission. Local tests distinguish a replaced Ahpra edition from an unchanged Google edition. The developer custodian replaced the fictional Ahpra PDF. SharePoint saved the content as version 3.0 and its metadata as 4.0. Ahpra advanced to edition 2. Google stayed on edition 1 with receipt 4. The original Ahpra receipt 3 remains historical. The new review is held while its task awaits a trigger receipt. [Native edition][edition] · [Trigger readback][trigger] [Canvas][canvas] | [T15] |
| JMO-R13 | Must | Five open case exceptions appeared in the player. The closure flow can accept an edit made between submission and its first read. Carry the version the officer reviewed into the request and qualify refusal, stale write and saved closure on the intended path. [Open exception evidence][playerproof] · [Flow audit][flowaudit] | [T08], [T16] |
| JMO-R14 | Must | Packaged tasks cover capacity and supervision, conflict/recusal and referees. Verify one selected packet against the funded position, term, capacity and evidence edition, with the intended decision audience. [Recruitment workflows][recruitment] | [T18], [T25] |
| JMO-R15 | Must | Packaged casework preserved the manager’s recommendation, a delegate return, a revised packet and a prior-edition refusal. The current signed appointment and substitute delegation and the connected decision path remain open. The policy register identifies the limits of the relocation instruments. [Casework][casework] · [Policy register][policy] | [T04], [T19] |
| JMO-R16 | Must | A local projection combined saved fictional case events with separately labelled owner receipts. It distinguished held, ready, commenced, start reported while held, deferred and withdrawn. Confirm applicable gates and actual receipts from the issuer, HR, education, access and receiving manager. [Readiness qualification][readiness] | [T02], [T18], [T19], [T20] |
| JMO-R17 | Must | Earlier custodian readbacks covered the restricted site, six screening resources, grants, files and run history. The app’s case, exception and screening-receipt sources are read-only. Verify the new bindings and defer ordinary-role, unrelated-case and copied-link tests until authorised. [Resource readback][scope] · [Canvas][canvas] | [T05], [T14], [T24], [T25] |
| JMO-R18 | Must | The developer screening export has an existing managed 1.0.0.4 test candidate and recovery evidence. Staff Canvas 0.12.2.1 is a local developer-compatible package. Qualify installation, separate test bindings, permissions, recovery and final Off readbacks for each release. [Screening export][case3] · [Canvas][canvas] | [T22], [T23], [T24] |
| JMO-R19 | Must | Fictional scenarios and the walkthrough support custodian review. Workforce acceptance, comparable staff touches and waits, support arrangements and first-cohort outcomes remain open. [Concern map][concerns] | [T25], [T26], [T29], [T30] |
| JMO-R20 | Must | Packaged recruitment separates approval, release and acknowledgement. Qualify the authorised issuer, exact material and provider receipt. Project email access is restricted to approved read-only CLI operations. [Recruitment workflows][recruitment] | [T19], [T20], [T21] |
| JMO-R21 | Should | The optional workbook update depends on the exact conditional SharePoint action. Test a competing staff edit and retain the existing create-only refresh and manual-review path. [Selection-sheet pilot][sheets] | [T13] |
| JMO-R22 | Should | The maintained Word template route and manual fallback are specified. The HR document owner still needs to confirm clauses, edition, rendering, edit preservation, permissions and issue history. [Document and handoff contract][handoffs] | [T21] |
| JMO-R23 | Should | The JMO main branch includes the combined local CareOps Workforce 0.13.0.0 package and its 15-flow inventory. Confirm the protected CareOps source port and the target’s managed release separately. [CareOps integration][careops] · [Protected planning PR][planning] | [T27] |
| JMO-R24 | Should | The local adapter validated Approved, Rejected, Cancelled and Failed receipts against the provider schemas. Duplicate and late cases passed. A returned packet uses local casework. Qualify the native provider and the single active decision writer. [Approve qualification][approve] | [T28] |
| JMO-R25 | Should | Local decision and selected capacity events survive replay and reordering. The full stage feed, aggregate denominators, BI refresh, audience and reconciliation to the cohort remain open. [Local Process evidence][intake] | [T29], [T30] |
| JMO-R26 | Could | The dated placement design covers term and split-FTE changes. Verify a real owning-system roster interface and historical reconciliation in the later increment. [Rotation design][rotations] | [T31] |
| JMO-R27 | Could | Later medical education and administration work covers assessment handoff and pathway-specific registration preparation or renewal. Qualify the applicable edition and owning-system acknowledgement. [Rotation design][rotations] | [T32] |
| JMO-R28 | Could | Medical Job Planning and registration assurance are candidate reference sources. Confirm ownership, field provenance, access and interface qualification. [CareOps integration][careops] | [T33] |
| JMO-R29 | Won’t this release | The external recruitment channel remains the applicant route. Staff-assisted Canvas intake is the local path. A public portal has no implementation task in this release. [Release boundary][boundary] | [T06] and [T26] guard the staff release scope. |
| JMO-R30 | Won’t this release | The new local intake adapter uses SharePoint. Historical Forms sources and replay evidence remain in the recovery contract. Verify the retained bindings and Off state at release. [Historical intake][historical] | [T06], [T17], [T24] |
| JMO-R31 | Won’t this release | The separate developer Dataverse 0.12.0.4 fictional pilot retains its earlier evidence. Team ownership, secured fields, app publication and managed update are distinct follow-on work. [Dataverse pilot][dataverse] | [T34] |

## Seven design stages

| Stage | Evidence and next handoff | Conductor |
| --- | --- | --- |
| Application received | The custodian opened both intake forms and the receipt lookup. The local adapter needs its missing receipt field and a connected create, replay and reopen check. The campaign owner must settle the operating agreement. [Staff app screens][playerproof] · [Flow audit][flowaudit] | [T03], [T05], [T06], [T09], [T17] |
| Allocated for follow-up | The assigned queue returned an identity-or-case error after refresh. Qualify a positive assigned result and paging. The separate selection-sheet List retains its own owner and received date. Confirm the shared workbook mapping and create-only run. [Queue capture][queueproof] · [Selection sheets][sheets] | [T07], [T10], [T11], [T12], [T13] |
| Selection packet prepared | Capacity, conflicts, recusal and referees have packaged examples. Workforce and the service or panel owner must verify the complete, current packet and access against one case. [Recruitment workflows][recruitment] | [T08], [T18], [T25] |
| Applicable screening reviewed | Developer Case 3 proved the reviewer flows for six saved PDFs. The custodian opened both guided review routes and inspected the fields against the saved PDF versions. The replacement advanced the Ahpra edition and preserved Google’s current receipt. Verify the new Ahpra review, guided app submission and the separate closure write. [Case 3][case3] · [Canvas][canvas] | [T02], [T14], [T15], [T16], [T22] |
| Recommendation and decision recorded | Packaged casework handles recommendation, return and revision. The local Approve adapter reconciles one decision revision. Confirm the operative HR delegation and provider response against the selected case. [Casework][casework] · [Approve qualification][approve] | [T04], [T18], [T19], [T28] |
| Offer and acceptance reconciled | The design separates the decision from issue and acceptance. The authorised issuer and HR still need to qualify the maintained offer, release/acceptance receipts and recovery from uncertain delivery. [Document and handoff contract][handoffs] | [T19], [T20], [T21] |
| Readiness and commencement confirmed | Fictional records exercise readiness, outstanding gates, actual start, withdrawal and deferral. HR, education, access owners and the receiving manager must supply their own saved outcomes before staff can confirm commencement. [Readiness qualification][readiness] | [T02], [T20], [T26] |

The PPG work identified 17 public sources and matched ten existing CHHHS controlled documents to their retained PDF hashes. Twenty-five proposed external rows passed the source checks and six awaited approved publisher origins. SharePoint writes recorded for that staging packet totalled zero. The signed local appointment delegation and the workbook’s IMG rule mapping remain owner decisions. [Policy register][policy] · [PPG staging validation][ppg]

[requirements]: requirements.md
[concerns]: requirements.md#concern-and-source-coverage
[boundary]: design.md#release-boundary
[baseline]: plan.md#verified-baseline
[intake]: plan.md#local-cli-implementation
[campaign]: campaign-custodian-agreement.md
[historical]: intake-qualification.md
[casework]: case-handoffs.md
[recruitment]: recruitment.md
[handoffs]: contracts.md#jmo-c10
[careops]: careops-integration.md
[planning]: https://github.com/edithatogo/careops/pull/241
[dataverse]: dataverse-delivery.md#pac-only-fictional-pilot
[rotations]: ../../rotations-and-registration.md
[sheets]: ../../../selection_sheet/README.md
[edition]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/native-edition-outcome.json
[trigger]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/trigger-live-observation.json
[case3]: ../../../.private/alm/clinician-onboarding-pilot/2026-12-01/single-case/replacement/managed-test-verification.json
[saved]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/saved-apps.json
[scope]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/case3-readback.json
[states]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/flow-management-current.json
[workbook]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/workbook-inspection.json
[rows]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/workbook-review-sheet.json
[readiness]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/commencement-qualification.json
[approve]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/careops-approve-qualification.json
[canvas]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/staff-release/qualification.json
[policy]: ../../../../work/jmo-ppg-walkthrough-20261201/policy-source-register.md
[ppg]: ../../../../work/jmo-ppg-walkthrough-20261201/bundle/validation.json
[T01]: plan.md#t01
[T02]: plan.md#t02
[T03]: plan.md#t03
[T04]: plan.md#t04
[T05]: plan.md#t05
[T06]: plan.md#t06
[T07]: plan.md#t07
[T08]: plan.md#t08
[T09]: plan.md#t09
[T10]: plan.md#t10
[T11]: plan.md#t11
[T12]: plan.md#t12
[T13]: plan.md#t13
[T14]: plan.md#t14
[T15]: plan.md#t15
[T16]: plan.md#t16
[T17]: plan.md#t17
[T18]: plan.md#t18
[T19]: plan.md#t19
[T20]: plan.md#t20
[T21]: plan.md#t21
[T22]: plan.md#t22
[T23]: plan.md#t23
[T24]: plan.md#t24
[T25]: plan.md#t25
[T26]: plan.md#t26
[T27]: plan.md#t27
[T28]: plan.md#t28
[T29]: plan.md#t29
[T30]: plan.md#t30
[T31]: plan.md#t31
[T32]: plan.md#t32
[T33]: plan.md#t33
[T34]: plan.md#t34

[off]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/native-edition-continuation.json
[draft]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/held-review-draft.json
[queuefields]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/staff-field-readback.json
[publication]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/developer-app-publication.json
[developerhandoff]: ../../../.private/conductor/forms_intake_20261126/workforce-walkthrough-20261201/developer-staff-capture-handoff.json

[playeredition]: <../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v004/evidence.md>
[playerppt]: <../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v004/JMO workforce walkthrough v004.pptx>
[playerproof]: <../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v004/sources/player/register.json>
[queueproof]: <../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v004/sources/player/AssignedCases.jpg>
[flowaudit]: <../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v004/sources/flow-audit/report.md>
[sway4]: <../../../../outputs/JMO workforce walkthrough 2026-12-01/editions/v004/verification/sway/hosted-readback.json>
[pack4]: <../../../../outputs/JMO workforce walkthrough 2026-12-01/JMO workforce CHHHS document pack v004.zip>
