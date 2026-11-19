# Bounded catalogue qualification — owner review packet

6 November 2026, Brisbane. Proposed operation only. This document grants no native authority and is not an executed or qualified adapter.

## Ownership and source contract

The user explicitly chose to keep catalogue qualification with PPG owner chat `01a1876a-768c-7281-80fd-85277afdbe6c`. That owner retains the original PPG External Publications list, saved client/session, authentication renewal and native journals. This lane owns only isolated source/planning work. The integrator owns source review/admission. No takeover, competing native call or replacement authentication is proposed.

Exact owner source was compared without execution against the retained planning copy:

| Contract | SHA-256 |
|---|---|
| `tools/external-catalogue/native.mjs` | `cf0cddd5ffa39a295bcd5365815f00496a66291e0125216ab78fd75c0220526f` |
| `tools/external-catalogue/records.mjs` | `697921e5b0ef16aa79dee51c99dc75e87a81fbfb3bc3946038f56312d0ab48b0` |

The native adapter is GET-only; the records engine permits an independently qualified injected client. Source tests do not qualify that client. Canonical guard-parity fix `fafae9d` preserves the same hold; canonical official-host behavior differs and must not be copied over the owner's current contract.

Private target identity is retained in `.local/clinical-registries-20261106/bindings/native-bindings.json`, `lists[key=external]`. The owner must use its existing explicitly selected private config, not discover one by globbing, borrow another client's cache or copy credentials. Connection name, SDK location and account/tenant/application/object pins are not present in the public adapter and must be read from that owner-selected config. Native binding/config drift stops qualification.

## Concrete selected operation

Qualify one representative create-only Publication item in the original list, clearly titled **FICTIONAL — catalogue route qualification**. Use one fixed owner-recorded unique `pub:qualification:cqr-20261106:<nonce>` identity, `Proposed` review state, `Unknown` source status and `Supporting` role, with `fictional=true`, `qualificationOnly=true` and `clinicalApplicabilityAccepted=false` in its business data. Retain a valid authoritative publisher URL as a technical URL value without claiming the fictional item is a real publication. No real standard registration, source file upload, evidence/assessment mutation, applicability decision, view/schema/formatter change or email/notification is included.

Prepare the complete row using the owner's current `fields` and `checkRows` contract. Freeze its RecordJSON, PayloadSHA256 and exact field projection before execution. This single representative proves only that observed catalogue POST/readback path; it does not prove native Edition/Capture business coverage, source-library upload, clinical assurance or production adoption. The qualification item remains visibly fictional and retained as technical evidence; no deletion/rollback is implied. If that retained item is unsuitable, stop for the owner's disposition before any create rather than substituting the real standard.

Concrete owner-contract projection: use every field in the owner's `fields` list, including `ReferringDocumentUID=null` for this Publication. Set `RecordKind=Publication`, `RecordKey=K`, `PublicationKey=K`, `EditionKey=null`, `ReviewState=Proposed`, `SourceStatus=Unknown` and `SourceRole=Supporting`, where K is the single frozen qualification key. `RecordJSON.key`, `.kind`, `.publicationKey` and `.editionKey` must equal those row values; `.title` must equal the displayed Title after the contract's 255-character projection, `.issuer` must equal Issuer, `.sourceStatus` must equal SourceStatus and `.role` must equal SourceRole. EvidenceURL and RelatedRecordsURL are null; no referring-document identity or clinical acceptance is introduced. Calculate PayloadSHA256 from the exact retained UTF-8 RecordJSON bytes. Use the owner's current projection, not the canonical module's different field set or historical fixture shape.

## Execution boundary to admit

The owner should review a small qualification-specific wrapper around the existing `difference`/`persist` engine. Keep the default native CLI and saved-session transport read-only. A new write capability is admitted only for the frozen original list/item payload after the following exact-target checks; it must not be a boolean flag that generally enables POST/PATCH.

1. Reuse the existing same-client session and identity validation without renewal or new consent. Read the exact list ID/title, versioning, complete required field metadata, unique indexed RecordKey constraint and current effective permissions. Record actual evidence of the selected create capability; a successful GET is insufficient. Preserve current permissions and schema.
2. Collect complete current subscriptions, receivers and rules, resolve the list relationships of the site alerts, and inspect accessible relevant flows/indirect notification actions. Reuse existing qualified list-effects machinery only where its exact first-party/socket and target conditions actually match. Retain live execution evidence and honest inspection scope. A rule-creation dialog, partial collection, old receipt, caller assertion or another list's qualification cannot pass. Unknown effects or unapproved notification paths stop before create. Do not change subscriptions, rules, alerts or flows to clear the gate.
3. Run the current complete native read and `difference` against the fixed payload. Preserve the preimage projection and duplicate/conflict disposition. Confirm the RecordKey is absent and no existing managed row will be corrected. Recheck material target/schema/effects drift at the write boundary. The server's unique key is required for an intervening duplicate; no PATCH, MERGE, delete or overwrite fallback exists.
4. Open one fixed private journal with exclusive create semantics, durable ordered events and the frozen target/key/payload/source/effects hashes. Serialize initialization under the existing owner. Record intent and fsync before the sole POST to the exact list's `/items` collection. Keep redirects and generic retries disabled. The request method, route and complete row must equal the frozen capability; arbitrary methods, list IDs, fields or payload changes refuse before SDK dispatch. Never expose bearer tokens or raw private responses in source/logs.
5. Read the created row by its exact indexed key with a maximum of two returned matches. Require exactly one and compare every managed field and payload hash, retaining the native item ID/version and request outcome. Verify target/schema/effects preservation within the inspected scope. Reconstruct/download the saved managed projection and compare it to the frozen row.
6. Run an unchanged replay: existing exact row means zero POSTs and preserved original native ID. If the POST response or readback is uncertain, recovery is a separate **read/reconcile-only** mode using the original journal/key. Matching native state can resolve it; missing, multiple or differing state remains held. Neither an absent read nor a fresh output/journal filename authorizes a second POST after an uncertain intent.

Do not call exported helpers with an unqualified direct request client to bypass the existing hold. The owner must review/admit the exact wrapper and private capability before it can dispatch its one selected POST. Library upload and conditional presentation writes remain held separately.

## Finite qualification evidence and review

Use focused fixtures for: one create/exact readback/zero-write replay; changed existing row or duplicate key with zero writes; response loss followed by reconcile-only recovery (including missing/multiple/drifted state, zero second POST); foreign method/target/payload, stale effects or unapproved delivery with zero dispatch. Reuse existing records fixtures for their unchanged business validation. This is a small adapter increment, not a common framework or a request for broad new test infrastructure.

Native closure requires the owner's source/capability hashes, actual target/permission/effects preflight, preimage, durable intent, sole request outcome, exact readback/reconstruction and replay/recovery disposition. Catalogue technical qualification is checked only when this receipt exists. A source commit, green fixture suite, 3,278-item metadata read or this design cannot close it. Record any actual refused step precisely and leave unperformed steps open.

Review fixes in this packet: separated the representative Publication proof from Edition/Capture and file-upload coverage; made uncertain recovery read-only even when the key is absent; retained the fictional item instead of implying destructive cleanup; preserved both existing holds and exact source/config binding. No native calls or new code were executed to prepare this document.
