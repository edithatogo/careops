# CD-07 — Optional transcription and clinical-record exchange

## Delivery decision

The remaining offline contracts are implemented and tested. The speech evaluator is independent of a provider; the exchange model extends the existing CD-04 assurance/CD-03 handoff, with no second queue. Both options remain operationally Off. No speech resource, clinical-system interface, deployment profile, native permission or operational acceptance is established. Source tests do not select a service or authorise dispatch. G7 is evaluated separately for each selected option; unselected options do not delay the standard baseline.

Reuse the existing human transcription, originating-clinician approval and explicit manual transfer. There is no additional runtime package, cloud subscription, generic HTTP client, FHIR publisher, transcription service call, premium connector or automated clinical sign-off in this increment. Native Microsoft authoring and target-specific integration remain work requiring an approved nonproduction environment and actual target capabilities.

## Speech evaluation contract

`transcription.mjs` exports `wordErrors(reference, hypothesis)` and `evaluateBenchmark(packet)`. The first returns reference word count `N`, insertions `I`, deletions `D`, substitutions `S`, and `WER = (I + D + S) / N`. WER is a ratio and can exceed one. For an empty reference the ratio is null, and unexpected words remain insertions. Normalization is Unicode NFC plus whitespace; case, punctuation, decimals, units and negation are preserved. This is a reproducible comparison convention, not a clinical interpretation algorithm or exact imitation of a provider's scorer.

The alignment uses two rows, a deterministic tie rule and bounded inputs: 20,000 UTF-16 code units and 1,000 tokens per text, at most 100 cases and five million comparisons per packet. Larger evaluations require an independently qualified scorer and documented aggregation; do not truncate them to fit. Ordinary dense data arrays are required so scored rows cannot differ from the hashed evidence.

A packet contains:

- `kind`: `synthetic` or `service-benchmark`. These are supplied labels, not authentication.
- `context`: source revision, recognizer, model/version, locale, settings digest and cohort identity.
- `policy`: explicit minimum cases and successful-case percentage, maximum WER ratio, and separate maximum counts for terminology, medication/dose, identifier, negation, omission and addition errors.
- `expectedCases`: a complete roster with unique case identity, audio digest, reference text and its exact UTF-8 digest.
- `results`: the same binding/context with `success`, `failed` or `timeout`. Successful results include transcript and an independent review bound to reference and transcript digests. Unknown reviews are explicit. The executable tests give complete fictional examples.

The report separates all expected reference words from accuracy calculated on successful results. Failed/time-out cases remain visible in counts and the success denominator. A policy may explicitly permit some such failures; their texts are not silently assigned zero errors. Missing or duplicate results, changed bindings, unknown review, critical errors and failing thresholds hold eligibility. Human category annotations can overlap; the evaluator does not infer clinical errors from term presence. Aggregate output includes no raw transcript, case label or reviewer label. Digests bind supplied bytes but neither authenticate their source nor prove reviewer independence.

A passing fictional packet is labelled `synthetic_criteria_met`. A passing actual benchmark packet is only `eligible_for_owner_decision`. Both return `authorisesAction: false` and `nativeAcceptance: false`. There is no universal clinical WER threshold. Owners must approve the sample, error tolerances, minimum coverage, turnaround, correction workload and cost criteria before assessing the service.

### Actual speech qualification

Select an already approved service/resource and exact model/API/locale/settings. Compare a representative, independently transcribed cohort covering supported clients, accents, specialties, noise, silence, identifiers, doses/units, negation and long recordings. Keep tuning and acceptance cohorts separate. Retain the complete attempt roster, including failures and timeouts, and obtain independent clinical adjudication and service-owner review. No recognizer was called to produce this source increment.

Microsoft's [accuracy documentation](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-custom-speech-evaluate-data) describes evaluation against human-labelled audio and transcripts. Its general scoring guidance is not a clinical safety threshold. The [privacy documentation](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/speech-service/speech-to-text/data-privacy-security) describes different processing/storage arrangements by service mode. Verify the actual resource and application rather than inferring retention from an API name.

[Audio logging](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/logging-audio-transcription) is optional, can retain audio/transcripts for 30 days, and a custom endpoint's logging configuration can override a session setting. Those logs are not a complete authoritative recording. The [batch Submit contract](https://learn.microsoft.com/en-us/rest/api/speechtotext/transcriptions/submit?view=rest-speechtotext-2025-10-15) also distinguishes service TTL from outputs written into a destination container. Check original audio, destination outputs, logs, backups, local copies, retention/legal holds, deletion and access separately. Keep real resources, bindings and evidence private.

A selected machine transcript enters as an unverified suggestion. The assigned transcriptionist explicitly checks audio and corrections, then uses the existing `saveDraft`/`return` route with the current version. Originating-clinician verification remains mandatory. Any amendment invalidates previous approval under CD-03. An absent, failed or withdrawn speech option leaves manual transcription available. The native suggestion/import interaction is not supplied by the evaluator and requires actual authoring and qualification.

## Electronic handoff contract

`ExchangeModel` in `exchange.mjs` extends `AssuranceModel`. `exchangeProfiles` defaults to an empty map. A source fixture can supply a private logical service profile containing exactly `enabled`, `profileId`, `destination`, `documentNamespace` and `documentTypes`. A source profile is not a real tenant configuration or production approval. Current role and destination permissions remain independently checked.

`prepareExchange(actor, beginTransferCommand)` invokes the existing CD-03 version-conditional transfer transition. It commits the profile digest in the same job/handoff update and history entry. The resulting immutable envelope binds the exact approved text, author/time, patient/encounter references, document type/revision, target, profile, and attempt. Its `authorisesDispatch` is always false. A native implementation must commit the same additional handoff fields atomically with the existing pending state; do not add a second electronic queue.

Two identities are deliberately distinct. `publicationKey` identifies the approved document revision and stays stable across retries and confirmed-absence recovery. `handoffKey` identifies the pending attempt. An amendment and new approval produce a different publication revision. A native target mapping must preserve this distinction, including manual/electronic reconciliation and profile changes. Do not derive a new document identity from each network request.

`pendingExchange(actor, jobKey)` reconstructs an existing electronic envelope. A manual pending handoff cannot silently become an electronic lane. Changed or removed profiles hold electronic work without releasing ownership. A lost preparation response can be reconciled with the same command or pending state. No retry timer, resend, automatic release or network operation exists here.

`confirmExchange(actor, confirmTransferCommand, receipt)` requires current authority plus exact complete, single-match authoritative-readback evidence. The normalized receipt binds the envelope digest, publication namespace/key, destination, patient/encounter, type, revision, approved author/time/text, external record/version and private evidence reference. Pending, failed, unknown, ambiguous, incomplete, stale or mismatched evidence keeps `TransferPending`. Explicit owner confirmation then uses the existing transition; the receipt digest, external version and evidence reference are retained in the same history. Exact lost-response retry does not add another transition. Altered receipt replay fails.

The oracle cannot authenticate supplied evidence. A selected native adapter must obtain and validate actual target readback using the approved service identity and profile. A boolean, hash or simulated record reference alone cannot establish that a clinical record contains the intended document. Manual reconciliation remains explicit and available if the optional profile is withdrawn. An electronic receipt cannot retrospectively relabel a manual transfer as its exact electronic retry.

### Target selection and FHIR limits

Use the actual clinical-system owner's supported exchange route and deployment-specific profile. If FHIR is selected, inspect the instance [CapabilityStatement](https://hl7.org/fhir/R4/capabilitystatement.html), supported resources/profiles, conditional operations, security, document identity, content format and accepted patient/encounter mapping. The R4 references here explain protocol semantics; they do not select R4 for an unchosen target.

A [DocumentReference](https://hl7.org/fhir/R4/documentreference.html) indexes/describes a document; its creation is not sufficient evidence of authoritative clinical acceptance. A Composition is not by itself a complete [FHIR document](https://hl7.org/fhir/R4/documents.html). Choose the smallest supported mapping; a single-resource conditional creation may suffice. Use a transaction only when a selected multi-resource operation needs atomicity, and validate every expected response entry. A batch is not an atomic transaction.

Under [FHIR REST semantics](https://hl7.org/fhir/R4/http.html), conditional create can create a resource, reuse one matching resource, or reject multiple matches. `classifyAcknowledgement()` is diagnostic only: 200/201 are technical evidence, 202 is pending, 409/412 are conflicts, and missing outcomes are unknown. It is not a FHIR response parser. Neither a generic 2xx nor an accepted service job marks the local job transferred. The target-specific adapter must validate bodies, resource/version identities, duplicate responses and authoritative clinical acceptance.

After timeout, retain the pending attempt and reconcile using the stable publication identity. After confirmed absence, use the existing explicit `resolveAbsent` route; completeness, pagination, eventual consistency and authoritative absence must be independently established. An empty partial search is not absence. Rollback never releases uncertain work into a second route or modifies approved clinical content.

## Qualification and delivery

The [native matrix](native-tests.csv) separates speech, exchange and independent option checks. Neither option is an extra baseline acceptance gate when unselected. Native pilot use depends on accepted G5 plus option-specific approval, role/security tests, exact release/profile evidence, absence/failure/rollback and actual target validation. Investigations with approved fictional inputs can proceed earlier.

Use the existing direct Node runner and the updated Microsoft ALM offline CI step. The latest [receipt](evidence.json) reports executed source checks separately from native and operational status. The previous CD-00–06 evidence remains historical. No patient data, operational audio, private target URL, credentials, tenant export or native receipt belongs in public source. See [remaining work](../remaining-work.md) for the actual implementation/access and acceptance sequence.
