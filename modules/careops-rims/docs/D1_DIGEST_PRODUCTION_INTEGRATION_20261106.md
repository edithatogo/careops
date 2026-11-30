# D1 digest production integration — 6 November 2026

## Completed source scope

D1's finish line is the reviewable production-compatible source change, using
accepted recovery evidence and preserving existing guards. It does not include
native deployment/current-edition delivery, which belongs to D5. That source
scope is complete in scripts/prepare_digest_production_recovery.py, with focused
checks in tests/test_prepare_digest_production_recovery.py.

An exact CLI read captured the existing manual-only digest Stopped. Preparation
binds the full capture fingerprint, returns a stopped candidate and exact inverse,
and refuses baseline drift, active/recurring flows, altered sender retry settings,
conflicting SharePoint references, existing recovery additions or sender dependants.
It preserves all 57 upstream actions byte-for-value, original parameters, existing
connection references and the original sender's inputs. No freshness, completeness,
source, prompt/context, recipient or authorization guard is relaxed. In particular,
sendAuthorityQualified remains false. No activation, native save, run or email
occurred. Existing schedules and **RMD-05 pending for 1 December** are preserved.

## Integration and resolved blockers

| Previous gap | Implemented treatment |
|---|---|
| Normal sender has no durable claim | Splice the accepted delivery-worker pattern after the original authorization guard. Claim in the existing private ledger before the unchanged sender, with no automatic send retries. |
| Historical test worker replaces the entire production graph | Preserve the normal content/query/rendering/guard graph; move only its terminal sender into the unclaimed branch. No second worker flow or new list. |
| Test identity cannot safely represent a normal digest | Distinct DIGEST key binds recipient, edition dates and test/production mode. Full immutable rendered message, edition and source/model context are retained in EventIdentity. Native base64 supplies the bounded key; no unsupported native hashing function is introduced. Storage bounds refuse truncation. |
| Ambiguous prior attempt could be sent again | Existing claim suppresses the sender. Post-attempt reconciliation runs after success, failure or timeout; full identity/caller/attempt comparison fails closed. Changed content for an already-claimed edition is held for explicit reconciliation, never automatically reissued. |
| Subject-only receipt can select an older/unrelated message | Require exact recipient, non-draft Message-ID, claim-created-time boundary and complete result page. Owner delivery requires matching received/Sent Message-IDs. Sent-only is submitted, never recipient-delivery success. Duplicate/partial receipt results fail closed. |
| Duplicate ledger rows / concurrent claims | Require complete claim query results, refuse multiple rows and serialize the existing manual trigger to one run. Existing Title is not unique: the candidate requires a sole writer for its DIGEST namespace. Cross-flow concurrent atomic claims are not qualified. |
| Connection-reference restoration limitation | Preserve every existing logical reference. Add only the already-existing SharePoint connection reference in the source candidate. D5 must qualify the exact save/readback route; the known Dataverse definition update ignores supplied connection references and must not be treated as a successful reference save. |

This reuses the [accepted T4 interruption/replay](T4_DELIVERY_LIFECYCLE_20261106.md#native-digest-interruptionreplay-accepted--6-november-2026).
The additional receipt narrowing and production splice have source/structural
verification, not native execution proof. A pending/unknown claim is retained;
there is no automatic resend, deletion or claim reset. A changed/oversized edition
requires explicit resolution rather than silent truncation or a fresh key.

## Verification and retained packet

- Actual repo-local interpreter: Python 3.15.1.
- Nine focused integration/accepted-worker tests passed.
- Actual captured candidate audit: 57 original upstream actions unchanged; sender
  inputs, original parameters and existing references preserved; all action
  references resolve; 21 recovery actions added; candidate remains Stopped.
- Installed Flow definition validator returned valid=true for the final candidate.
  This is structural validation, not native save/runtime acceptance.
- validate_project.py passed 446 checks. webfirst_contracts.py validate returned
  PASS_LOCAL_ONLY with no errors; no native acceptance inferred.
- Required full unittest discovery ran 2,579 tests, with 22 skips and one import
  error: the shared repo launcher lacks locked python-docx. No D1 test failed.
  The sole affected module was rerun in the existing repo-local document
  qualification environment (actual Python 3.15.1); all seven tests passed.
  Shared interpreter/packages were not modified, and unchanged tests were not
  repeated. This is not a claim that the original full command returned green.

Private capture, generated candidate/inverse, fingerprints, full test log,
source-acceptance summary and validator receipt are retained in
private/ops/d1-digest-integration-20261106/. They contain native bindings and are
not tracked. Source-only tests use synthetic fixtures, not operational content.

## D5 handover and ownership

D5 consumes the completed source packet. Before native save, take a fresh exact
baseline, confirm sole-writer/native/auth ownership, reconcile reference handling
through the existing qualified operation and preserve the inverse. The prepared
packet is not a replayable blind-save instruction. Deployment must preserve
Stopped state and all existing authorization guards unless a separate exact
execution allowance changes that scope.

Current-edition source/context/prompt/freshness eligibility, applicable activation/
send authority, native save/readback and recovery/delivery qualification remain
D5 requirements. Historical owner-test authority is not fresh production authority.
No external recipient delivery or recurrence is accepted by D1. Genuine grants
policy/events/opt-in are independent D5 gates. Existing report exclusions and
candidate-versus-confirmed totals are outside this surgical sender change.

Owner: chat 01a1a944-3a20-75a1-b8a1-7da8910be886, isolated source checkout
<workspace>/GitHub/RIMS/flow-conductor-reconciliation-20261105.
No native operation is in flight. Main integration remains with the existing
integrator; this commit does not claim main or CareOps promotion. No new list,
flow, model, dashboard, connection, credentials or schedule was created.

## D5 native deployment continuation — 6 November 2026

[D5 saved-state acceptance](D5_DELIVERY_BUSINESS_LIFECYCLE_20261106.md) supersedes the native-save gap above: exact candidate definition and complete references are saved/read back independently, Stopped with send authority false. The six service-added SharePoint display fields were qualified after exact inverse restoration, then one corrected save. Current-edition runtime/delivery, genuine grants events and native documentation parity remain open. No activation/run/send or recurrence change.
