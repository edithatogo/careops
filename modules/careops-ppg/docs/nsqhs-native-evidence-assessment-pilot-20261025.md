# Bounded NSQHS native evidence and assessment pilot

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

Completed 25 October 2026 in the existing SharePoint workbench. This is a synthetic technical test of native records and navigation, not a service review or evidence of NSQHS performance. The fictional scope contains no patient, staff, care, audit, or compliance data. No organisation-wide readiness conclusion is made.

## Exact scope and identities

| Role | Native identity | Version and integrity |
|---|---|---|
| Normative source | NSQHS Standards, second edition, May 2021; edition key `edition:nsqhs-2-2021`; capture key `capture:f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`; SharePoint file UniqueId `[private native identifier; see the .local receipt]`, native item ID [private receipt]; captured PDF, page 10 (exact SharePoint link in private receipt) | Current source-file version 2.0; SHA-256 `f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`; prior version 1.0 remains in file history. |
| Synthetic evidence | `NSQHS-SYNTHETIC-EVIDENCE-PILOT-20261025.txt` (exact SharePoint link in private receipt); SharePoint file UniqueId `[private native identifier; see the .local receipt]`, native item ID [private receipt] | Exact current version 1.0; 1,313 bytes; SHA-256 `35c4672461aeefc14f052de6ea01a4f066a39435114769886d89baa0dff27e6f`. Downloaded bytes matched the local fixture. |
| Review context | `review-context:nsqhs-tech-pilot-20261025`, context native item ID [private receipt] | Scope `scope:synthetic-non-personal:2026-10-25`; period 1–2 October 2026, displayed in the site’s Brisbane timezone; state `Open`. |
| Evidence-version record | `evidence:nsqhs-tech-pilot-20261025:version:1.0`, version native item ID [private receipt] | `SharePoint`, exact file UniqueId/item ID, version 1.0, source URI and SHA-256 are stored and read back. |

The two requirement targets are `nsqhs-2-2021-1.01` (register native item ID [private receipt]) and `nsqhs-2-2021-1.02` (native item ID [private receipt]). Each register row retains the exact source capture link to PDF page 10 (printed page 6) and its own captured word-box locator. The synthetic evidence points to lines 9–10, the fixture’s identity-only assertion. It contains no normative quotation.

The review period is a synthetic fixture period, not a period of service activity. The SharePoint date-only fields read back as 1 October and 2 October 2026 in Brisbane. The review context explicitly limits the case to a non-personal technical workflow test.

The retained exact context-item export at
`OWNER_LOCAL_EVIDENCE`
records the synthetic `ScopeKey`, period, and purpose and contains no `CycleKey`.
The technical workflow is intentionally
cycle-free; it does not create an accreditation cycle or imply a service review.

## Native records and behavior

Two version-1.0 mapping rows were saved as `Proposed`, each with its own stable `MappingKey`, requirement key, review-context key, evidence-version key, exact file identity/version, evidence locator and separate rationale. The rationales state that the links are deliberately non-substantive and do not establish relevance, applicability, implementation, sufficiency or compliance.

Before creating assessments, a fresh read of the assessment list returned zero rows after the context, evidence-version and mapping records had been written. No assessment was created automatically from evidence presence or mapping. Two assessment rows were then explicitly created with `Applicability=Unknown` and `Outcome=Unknown`. No score, “meets” result, or accreditation decision was produced.

Forward queries from either requirement resolve to its mapping, the exact evidence-version record and the explicit Unknown assessment; the requirement row resolves to the exact NSQHS capture and page locator. Reverse queries from the evidence-version identity return both requirement keys, and each key resolves back to its exact source-linked register row. Context and evidence-version filters returned exactly the two pilot mappings and assessments; page-size-one traversal returned all expected rows. The replay verifier made 21 bounded reads and rejected every non-read request.

The original eight mapping rows were compared field by field with the pre-pilot readback; all eight remain unchanged. The mapping list now has ten rows (the original eight plus these two pilot links). The evidence library item count increased from 4,567 to 4,568 for the one new synthetic file. No sharing permissions or access settings were changed; the new file stays in the existing versioned evidence library.

## Replay and edit preservation

Assessment native item ID [private receipt] began at version 1.0 with Unknown applicability and outcome. A single conditional SharePoint update used ETag `"1"`; it returned HTTP 204 and advanced the narrative record to version 2.0 / ETag `"2"`. Its version history retains both the original version 1.0 rationale and the version 2.0 edit. Assessment native item ID [private receipt] remains version 1.0, with both states Unknown.

The version-2 narrative contains a clearly labelled **manual-edit preservation test sentinel**. The unchanged identity replay compared stable keys and immutable relationships, skipped updates, and retained the exact sentinel; it issued zero create, update or delete requests and found no duplicate pilot keys. The sentinel was inserted by the technical test through the assigned account; it is not an independently authored reviewer judgement.

## Limits and remaining AC-06 work

This proves a bounded synthetic relationship-and-assessment path using the completed register. It does not qualify a PPG or a real service scope, assess actual evidence, establish a human applicability decision, exercise a substantive finding or action owner/due date, or qualify organisation-wide readiness. The broader AC-06 acceptance task remains open for those items. Existing list versioning was enabled for the context, evidence-version, mapping and assessment lists; no schema or permission changes were required for this pilot.

## 28 October exact native source-byte readback

The fresh SharePoint CLI read of the exact source file returned the bound
UniqueId, current file version `2.0`, ETag, exact server-relative path and
2,794,382-byte length. A local download of the current file matched the pinned
May 2021 source capture byte-for-byte, including SHA-256
`f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`. The
separate file-version inventory returned prior version `1.0` (history ID 512),
so both native versions remain represented; the exact requirement link targets
the same file with its page fragment. Readback receipt:
`OWNER_LOCAL_EVIDENCE`
(mode 0600; SHA-256 `a8fe1f9093f69d4d2ce9956887f90142292ddd57ed4459966bdf5bb91cd435b1`).
The CLI output does not identify its principal/app, so no identity attribution
is made from the separate internal-browser account display. Attempts to fetch
the historical file bytes through two unsupported direct-download forms
returned 404 and 401; they do not establish that the historical version is
absent. Existing prior recovery evidence remains the basis for its retained
bytes. No native object or version was changed.
