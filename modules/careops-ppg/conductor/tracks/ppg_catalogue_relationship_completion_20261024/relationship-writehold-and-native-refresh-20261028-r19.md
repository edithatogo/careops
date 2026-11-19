# Relationship write-hold qualification and native refresh — 28 October 2026

## Existing assessment-list effects

The existing, exact-list realtime-effects route was re-read with the retained
M365 CLI SDK client and the explicit PAC CLI environment. At 00:05:17 UTC the
guarded effects check returned `qualified=true` for the existing PPG
Relationship Assessments list and its saved SharePoint service binding. The
same subscription identity was active; the live socket ID, client state,
notification endpoint and expiry matched it. Eleven first-party event
receivers pointed to that endpoint, the list had zero rules, and two SharePoint
alerts targeted another list. Email was disallowed. The observed subscription
expiry was 28 October 2026 at 23:50:34 UTC; this effects qualification expires
one hour after observation, at 01:05:17 UTC.

The PAC CLI reread the explicitly selected Default environment at 00:05 UTC:
65 flow definitions were returned and parsed, 32 active, with no reference to
the assessment-list ID and no trigger types outside Request or Recurrence. The
flow inventory hash matched the prior scoped read. This scope is the accessible
Default environment, not a tenant-wide guarantee. The check made zero native
writes and did not create, renew, remove or alter a subscription, alert, rule,
flow, schedule or notification. Use the existing guarded writer, which repeats
the effects check immediately before any conditional assessment merge; stop if
that exact check is no longer qualified.

Private effect evidence, including raw endpoints, is retained under
`.local/relationship-writehold-current-20261028-r19/`. Do not publish those
raw files because they contain native subscription endpoint data.

A separate exact-list read at 00:08:41 UTC qualified the existing PPG Document
Relationships list effects for the same one-hour bounded window. The existing
subscription remained active, with eleven first-party receivers, zero list
rules and two alerts targeting another list. The accessible Default environment
still exposed 65 parsed flow definitions (32 active); one published manual
on-demand flow references the relationship list, with a Request trigger and no
automatic row-write trigger. Its actions were not run. This qualification also
made zero writes; it does not qualify assessment-list writes, which require the
separate immediate preflight above. Private evidence is retained under
`.local/relationship-effects-current-20261028-r3/`.

## Exact native progress snapshot

The retained M365 CLI SDK route reread the exact Catalogue, Assessment and
Relationship lists at 00:05:38 UTC. It returned the same payload hashes as R34
and zero native writes:

| List | Rows | Unique identity/key count | SHA-256 |
|---|---:|---:|---|
| PPG Catalogue | 987 | 987 DocumentUIDs | `6f0df98e7ba70469009a4201befb6a1fbeb2f825d7f7542c7edd39870b5943d3` |
| PPG Relationship Assessments | 987 | 987 DocumentUIDs | `d2512960a0bfc651520b87eb730b337c2063359889174afbc00d98128065bacd` |
| PPG Document Relationships | 48 | 48 RelationshipKeys | `849c36b1fb5dfce17c8f94bcb55a81b9a215977c491cb21ccb7017906ae53293` |

Catalogue and assessment UID membership remains equal and unique at 987/987.
The projection audit reports zero relationship count, manifest-key or source
count mismatches. Of 987 assessments, 12 are complete with candidates and 34
complete with no finding; 819 still need relationship review, 100 need
evidence, and 22 are on source/extraction hold. All 48 relationship rows are
Proposed. Current-authority verification is false on every row. The active
source snapshot has 985 identities and two retained outside it.

The latest reviewable denominator remains 865: 46 complete and 819 incomplete.
The separate 2,160 retrieval leads, 100 text/identity gaps and 22 edition
holds are not resolved by this read. The refreshed receipt and projection
audit are under `.local/relationship-current-native-reconciliation-20261028-r35/`.

## Case 672 additive evidence

The R35 exact catalogue and assessment rows, plus a fresh exact capture-library
read, now resolve case 672's OVP candidate endpoint to catalogue item 501. Both
rows bind UID `PRIVATE-NATIVE-BINDING-0108` and source ID
`CHHHS-Corp-Proc-WHS-1464-V1-12/27`; the retained PDF and extracted-text hashes
match the current capture receipt, and page 1 identifies the same document
number, Procedure, and version 1.0. The cited case 672 passage explicitly names
the OVP Procedure. Its Proposed `references` candidate remains unwritten.

The additive review refreshed all 13 endpoints: one resolved, nine held for
target capture payload or identity gaps, two unresolved exact identities, and
one external reference. The assessment remains incomplete and
`CurrentAuthorityVerified=false`; no truthful completion packet is available
while 12 endpoints remain held, unresolved or external. The prior four-dimension
review and packet are preserved. Sealed review manifest:
`.local/relationship-assessment-delegation-20261025/agent-02/case-672-r35-ovp-reassessment-20261028/manifest.json`
(SHA-256 `4c8cf4f20cfc4eca9f63a2ce9cd0c97f18508a8a35a004a92db04aadbf8d16cf`).
No native rows were written.

## Publication boundary

The new reviewer blocks remain held or partial; this qualification does not
make them publishable. Before a batch write, centrally validate the reviewed
packet against the current exact source bytes, catalogue and relationship rows,
assessment preimage and effects qualification. Then use the existing
conditional writer, retain exact after-image readback and execute a separate
duplicate-free replay. Keep coverage, replay, recovery and clinical acceptance
as separate results.

## R36 exact-list confirmation — 28 October 2026, 00:36:17 UTC

A fresh retained M365 CLI SDK exact-list read returned the same payload hashes
and 987/987 Catalogue-to-Assessment UID membership as R35, with 48 unique
Proposed relationships and zero writes. Counts remain 46 complete of 865
reviewable cases (12 with candidates, 34 no-finding), 819 needing relationship
review, 100 needing evidence and 22 on source/extraction hold. All 987
`CurrentAuthorityVerified` flags remain false. This confirms no native change
since R35; it does not refresh the expired one-hour webhook effects qualification.
Receipt: `.local/relationship-current-native-reconciliation-20261028-r36/`.
