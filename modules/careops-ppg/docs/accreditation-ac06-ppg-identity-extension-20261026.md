# AC-06 PPG identity and version extension — 26 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

This is a bounded technical extension to the existing NSQHS synthetic pilot. It
adds a source-linked PPG identity with both retained SharePoint file-history
versions and two Proposed navigation links. It does not assess the policy's
content, relevance, applicability, implementation or sufficiency, and it makes
no readiness or accreditation conclusion.

## Exact source identity

- Site: `[private SharePoint location; see the .local receipt]`
- PPG Catalogue item: list `[private native identifier; see the .local receipt]`, native item ID [private receipt].
- Title: `Discharge Summary - Completion & Distribution Procedure`.
- `DocumentUID`: `[private native identifier; see the .local receipt]`.
- Catalogue `sourceDocumentId`: `[private policy source ID; see .local receipt]`.
- SharePoint file: `UniqueId` `[private native identifier; see the .local receipt]`, native item ID [private receipt],
  at captured archive path in private receipt.
- Exact Catalogue item readback exposes no publisher-edition or currency field.
  The publisher edition therefore remains unconfirmed; the `V7` substring in
  the source identifier is retained as source data and is not promoted to an
  edition assertion.

The native file-history labels 1.0 and 2.0 are separate identities. Both
versions are 325,080 bytes and have SHA-256
`6e3c62522994a04389fa4b058449c9224fa66873eddfc696db21bb5261dda01d`. The
historical 1.0 bytes were fetched from version-history ID 512 and verified as a
PDF. Equal bytes do not merge the two native file-version identities. Publisher
edition, SharePoint file version, and list-item version remain separate.

## Bounded native records

Within context `review-context:nsqhs-tech-pilot-20261025` (the synthetic,
non-personal scope; period 1–2 October 2026), the target now contains:

| Record | Native keys / rows | State |
| --- | --- | --- |
| PPG evidence versions | `evidence:ppg:[private native identifier; see the .local receipt]:file:[private native identifier; see the .local receipt]:version:1.0` (row 3); same key ending `version:2.0` (row 4) | Exact source file labels and byte hash recorded; publisher edition unconfirmed |
| Requirement links | `mapping:nsqhs-tech-pilot-20261025:ppg-discharge-native-v2:nsqhs-2-2021-6.02` (row 11); corresponding key ending `nsqhs-2-2021-6.05` (row 12) | `Proposed`; whole-file identity only; no content locator or substantive review |
| Assessments | `assessment:nsqhs-tech-pilot-20261025:ppg-discharge-native-v2:nsqhs-2-2021-6.02` (row 3); corresponding key ending `nsqhs-2-2021-6.05` (row 4) | Applicability and outcome both `Unknown` |

The links retain separate requirement keys, point to the exact current native
file version 2.0 and the exact evidence-version row, and state that no content
or service assessment was made. Existing historical V6.0 Proposed mappings
were preserved unchanged. The existing synthetic non-policy evidence and its
two Unknown assessments also remain unchanged. Evidence presence and Proposed
links do not set an assessment to met.

## Native readback and correction evidence

The pre-change export and stable-key fingerprint are retained privately under
`OWNER_LOCAL_EVIDENCE`. Six unique-key records were created with
one guarded SharePoint REST POST per key through the retained M365 CLI browser
client. The CLI helper's automatic POST retry path was not used. Exact readback
confirmed 4 evidence-version rows, 12 mapping rows and 4 assessment rows in the
three lists; all six new keys resolve once. Unchanged replay resolved every
expected field and version with zero writes. All four context assessments
remain Unknown.

The first write attempt was rejected with an invalid-text error and created no
row. Schema inspection identified a 255-character `ExactVersion` text field;
the text was shortened before the successful bounded write. A subsequent
field-name probe was rejected with HTTP 400 and also created no row; the REST
entity property returned by native readback was restored before the successful
write. Exact-key reads after both errors found zero rows, so neither was blindly
retried.

Fresh readback then exposed a duplicated site path in the current-file URL.
Three exact-target updates were applied conditionally using their original
ETags: evidence-version row 4 `SourceURI`, and mapping rows 11 and 12 `EvidenceRef`
plus their source-edition wording. All three ETags advanced from `"1"` to
`"2"`; SharePoint item history shows each retained version 1.0 and current
version 2.0. The corrected link is
`[private SharePoint location; see the .local receipt]`.

The affected lists are versioned and inherit site permissions. The retained
writer evidence records nested membership in `the retained private group` and
Full Control through the SharePoint Owners group; no permission change was
made. This does not prove restricted-principal behavior.

## Limits and remaining AC-06 work

This extension closes only the exact PPG identity/version registration substep.
It does not pin a publisher edition, review the policy or its clauses, determine
whether the named procedure is relevant to either NSQHS action, or establish a
site/service applicability decision. Restricted-principal access, human
acceptance, findings/actions/owners, the source-backed request workflow, and
the other AC-06 acceptance checks remain open. Full-corpus source recovery and
AC-09 closeout also remain separate.
