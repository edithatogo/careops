# METEOR legacy/current item content review — 27 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Scope and method

Compared all 17 captured 2019 Stroke indicator items against all 25 captured
2026 items (425 pairs). Every input HTML capture was checked against its
edition-ledger SHA-256 and byte length before parsing. The review compared the
publisher-rendered short name, description, numerator, denominator and
computation-description fields. A private receipt retains item IDs, capture
hashes, field hashes/lengths and normalized lexical-similarity scores; it
contains no source text:

`OWNER_LOCAL_EVIDENCE`

The similarity ranking is a triage aid only. Shared population language,
denominator structure and calculation boilerplate produce false positives; for
example, the top lexical candidate for legacy 2a is not the same item as the
same-code 2026 2a. The automated score cannot establish semantic equivalence.
The candidate dispositions below are manual, content-level interpretations of
the captured fields, not METEOR assertions.

## Candidate dispositions

| 2019 item | 2026 content candidate(s) | Content-level classification |
| --- | --- | --- |
| 719046 (1a) | 817898 (1a) | Ambulance screening topic continues; wording and field definitions differ. Candidate only. |
| 719048 (2a) | 817906 (2a) | Acute IV thrombolysis topic continues; definition fields differ. Candidate only. |
| 719088 (2b) | 817911 (2c) | Endovascular-thrombectomy topic continues under a shifted code. This is the clearest non-same-code candidate. |
| 719050 (2c) | 817909 (2b) | Thrombolysis timeliness topic continues, but the older threshold proportion and newer median-time measure are different metrics. |
| 719091 (2d) | 817929 (2f) | Arrival-to-thrombectomy timing topic continues under a shifted code; field definitions and measure details differ. |
| 719052 (3a) | 817933 (3a) | Documented stroke-unit treatment topic continues; candidate only. |
| 719054 (3b) | none established | Same-code 817935 (3b) measures time to stroke-unit admission, unlike the older proportion-of-admission-in-unit measure. Treat as a code collision, not an alias. |
| 719107 (4a) | 817941 (4a) | Physiotherapy-within-48-hours topic continues; the timing origin differs. Candidate only. |
| 719058 (4b) | 817947 (4d); related 817949 (4e) | Rehabilitation-needs assessment has a plausible relationship to the newer multidisciplinary assessment. Referral is an adjacent outcome, not an equivalent definition. Same-code 817943 (4b) is a different speech-pathology measure. |
| 719060 (5a) | 817951 (5a) | Antihypertensive-at-discharge topic continues; candidate only. Similarity rankings also surfaced 5b because the fields share medication/population language. |
| 719062 (5b) | 817953 (5b) | Lipid-lowering-at-discharge topic continues; candidate only. |
| 719114 (5c) | 817955 (5c) | Anticoagulation for atrial fibrillation at discharge continues as a topic; candidate only. |
| 719116 (5d) | none established | No direct 2026 definition was identified. Similarity to other medication measures is insufficient to claim replacement. |
| 719066 (5e) | none established | No direct 2026 definition was identified for the older risk-modification-advice measure. |
| 719068 (6a) | 817957 (6a) | Carer-needs assessment and newer family/support-person information/practical assistance are related, but not the same measure. Candidate relationship only. |
| 719070 (6b) | 817957 (6a) | Carer training and newer family/support-person assistance have partial subject overlap, not an equivalent measure. No direct successor established. |
| 719120 (7a) | 817959 (7a) | Care-plan topic continues; wording, scope and discharge context differ. Candidate only. |

Codes that recur are lexical tokens, not stable identities. The known
counterexamples include 2b (older thrombectomy versus newer IV-thrombolysis
timing), 3b (older stroke-unit duration versus newer admission timing), and 4b
(older rehabilitation assessment versus newer speech-pathology timing). The
2019 2b to 2026 2c content candidate and 2019 2d to 2026 2f candidate also
show why code-only matching misses possible topic continuity.

## Disposition and remaining evidence

This review improves the *candidate* crosswalk and explains why some legacy
codes were selected for comparison. It does not create aliases, publisher
successor links, revision records, or edition equivalence. Current and prior
item pages still expose no item-level relational attributes; the public API
inventory has no documented revision-history operation. The API response
schema's `versionId`/relationship fields remain unobserved for these items.
Credentialed access would require a natural-person account, registration and
approval; no account, API key, request or new consent was created.

Accordingly, the official set-level supersession (2026 set 817660 supersedes
2019 set 719072), all 42 captured item identities, and the candidate
content-level relationships remain separate evidence. Historical item
revision lineage is unresolved, `sourceCompletenessClaim` remains `false`,
and AC-17 / AC-16 are not complete on this evidence.

## Hash-bound current-to-historical link scan — 28 October 2026

A repo-local metadata-only scan revalidated all 25 current item HTML captures
against the pinned ledger hashes, assembled the exact 17 retained 2019
indicator IDs from their capture receipts, then searched each current page for
those IDs in `/content/<id>` links and for explicit lineage terms. All 25
current capture hashes and lengths matched; no current page linked to any of
the 17 historical IDs, and none contained the searched lineage labels. This
confirms that the retained rendered HTML does not supply an item-level
crosswalk; it does not prove the publisher's authenticated API lacks one.
Mode-0600 audit receipt:
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `c689a975fda412849189f2245b1f2c6fd8e0b69e4f6b8f12502377d8e0976497`).
No publisher text was copied into the report, and no account, subscription or
native record was created. The lineage and source-completeness gates remain
open.
