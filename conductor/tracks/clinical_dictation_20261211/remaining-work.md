# Remaining work — clinical dictation programme

Status checked 11 December 2026. This programme is not deployed. The candidate contains source contracts, synchronous acceptance models, tests and native authoring/runbooks. It contains no qualified tenant app, data sources, flows, speech recognizer, clinical-system connector, live pilot or accepted cutover. Successful source tests do not close the native tasks below.

## What this increment completes

- CD-07 provider-independent word-error and independently reviewed clinical-error evaluation, complete-case provenance/coverage checks and explicit policy thresholds.
- CD-07 optional electronic handoff contracts using the existing approval, pending ownership, same-row profile/receipt binding and manual fallback. No outbound publisher.
- Corrections to CD-01/02 role checks and CD-03 destination checks: malformed strings cannot grant substring permissions, including after configuration changes.
- CD-00 media-probe hardening: explicit fixed-tool calls with no shell or interactive input and bounded execution time, replacing the generic subprocess helper.
- Integration of all dictation tests into the existing Microsoft ALM offline workflow, preserving its read-only ordinary-PR execution boundary.
- Reconciliation against actual public CareOps main, retaining the public-source inventory and all existing safeguards. Current source validation is recorded in `cd07/evidence.json`; previous receipts are historical.

## Work still required, in execution order

| Work | Existing task/gate | Concrete completion evidence | Required access or owner |
|---|---|---|---|
| Receive and merge source | CD-04.4; source part of G4 | Exact reviewed source transferred through the registered managed chain; normal PR; all current-head required checks; receiving-main readback | Authenticated CLI in a qualified managed checkout |
| Settle actual workflow, client and licence scope | CD-00.1; G0 | Confirmed service owners, ordinary-role groups, incumbent workflow/gaps, supported clients/devices, approved thresholds, actual entitlement | Clinical/transcription service and platform owners |
| Prove native architecture | CD-00.2–00.3; G0 | Fictional capture/playback in the actual client, ordinary-role direct-source denial, two-user conditional claim, effective DLP/retention and supported connector behaviour | Approved isolated Microsoft environment and test identities |
| Build and qualify the native baseline | CD-01–03; G1–G3 | Authoritative supported app/flow source, restricted list/library, durable submission, claim/transcription/review, explicit manual record handoff and fault recovery | Qualified Power Apps/Power Automate/SharePoint authoring route and clinical-system simulation |
| Complete integrated assurance | CD-04.1–04.3; native G4 | Actual privacy/security and clinical-safety review; direct URL/API/search denial; restore and reconciliation; restricted monitoring, records and support evidence | Platform, clinical-safety, privacy/records and operational owners |
| Rehearse, pilot and cut over | CD-05.1–05.3; G5 | Fictional end-to-end rehearsal; separately authorised bounded real pilot; approved metrics, continuity and rollback; reconciled incumbent work; explicit cutover/retirement decisions | Service/clinical/operational owners and approved pilot scope |
| Qualify needed recording/peripheral features | CD-06.1–06.2; G6 only when selected | Proven native gap; actual headset/pedal/client/codec/long-recording evidence; absence and rollback | Representative physical clients/devices and feature owner |
| Qualify speech option | CD-07.1 and option-specific CD-07.3; G7 speech | Approved service/configuration, actual representative benchmark with independent review, privacy/retention/logging, cost/entitlement, native suggestion-import and manual fallback | Speech/platform and clinical/transcription owners |
| Qualify electronic-record option | CD-07.2 and option-specific CD-07.3; G7 exchange | Actual supported target profile, matching/identity and service permissions, duplicate/timeout/absence/recovery and authoritative clinical-readback tests | Receiving clinical-system and clinical owners |

The current checkout has direct Git read access and the exact local qualification tools. CLI publication is not authenticated. The required registered managed dispatcher is absent; the repository's managed installer updates an existing registered installation and cannot bootstrap an unknown one. A standalone hook installation is not evidence that the registered chain exists. Preserve that boundary; do not invent a registry or use connector uploads to route around it.

No connected managed workstation or approved native Microsoft test environment/session was established during this increment. A target environment and qualified authoring access are needed to produce native source and real results. A source-plan instruction is not evidence of actual ordinary-role permissions, clinical acceptance or production authority.

## Native acceptance inventory

| Scope | Planned cases | Executed native cases |
|---|---:|---:|
| CD-00 feasibility | 18 | 0 |
| CD-01 submission | 22 | 0 |
| CD-02 transcription | 24 | 0 |
| CD-03 verification/handoff | 36 | 0 |
| CD-04 assurance | 40 | 0 |
| CD-05 pilot/cutover | 33 | 0 |
| **Baseline CD-00–05** | **173** | **0** |
| Optional CD-06 media/peripherals | 24 | 0 |
| Optional CD-07 speech/exchange | 32 | 0 |
| **All planned matrices** | **229** | **0** |

These are unexecuted qualification cases, not observed failures. The 56 optional cases do not become additional MVP gates when their features are unselected. If a media/peripheral feature is essential to safe baseline work, promote that specific requirement to G0/G5 explicitly. Speech and exchange acceptance remain independent.

## Receiving and replay

Use the current-main consolidated patch when none of the programme source has been received. Use the incremental patch only against the exact prior CD-00–06 candidate, preserving unrelated current repository content. The delivery guide identifies the actual receiving base and exact source hashes. On the receiving checkout, review current instructions and context, apply with `git apply --check`, retain all inventory entries and run the applicable current checks. Do not apply both alternatives or create a second programme PR.

All checked-in examples are fictional or public technical material. Actual accounts, tenant bindings, native artifacts, operational audio/text, clinical-record observations, private receipts and execution logs stay in the approved private locations. No migration, real sending, pilot activation or incumbent retirement is performed by this source package.
