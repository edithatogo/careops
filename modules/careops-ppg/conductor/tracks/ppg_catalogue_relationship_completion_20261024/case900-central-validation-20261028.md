# Case 900 central relationship validation — 28 October 2026

## Result

Central validation passed for the one proposed `references` row from assessment
item 900 to catalogue item 871. Exact live Catalogue and Assessment reads match
the R40 preimages for both endpoints. The two current assessment rows remain
`Needs relationship review`, incomplete, with `CurrentAuthorityVerified=false`.
Their existing incoming/outgoing counts and manifest key sets match the exact
48-row Relationship list. The deterministic proposal key and exact endpoint
tuple are absent from that list.

The two current native Capture files were read through the retained M365 CLI
SDK binding. Their metadata remained stable around each byte read. Source and
target byte hashes, extracted-text hashes, captured DocumentUIDs, source IDs,
edition associations and quoted passage checks match the candidate evidence.
The source capture retains the `qualified_edition_variant` identity assertion
and printed edition `1.1`; the target retains `exact_register_identifier` and
printed edition `1`. These are exact retained-version references, not claims of
current authority or applicability.

Private exact receipt: `.local/central-candidate-r40-case900/validation-r2.json`,
SHA-256 `d14d639fa6257b2f5491d0f8992fc44156a9c42d1a9481ebebe20db02254be62`.
The first diagnostic receipt remains preserved as a failed source-identifier
check; R2 correctly used the capture's exact, non-conflicting edition
association for this documented variant.

## Publication and acceptance

No native relationship or assessment row was written. Both endpoint rows remain
incomplete. The assessment-list effects gate is still unqualified because the
current socket notification endpoint differs from the subscription endpoint
and the exact PAC flow inventory is stale. A future write requires fresh exact
preimages and a passing effects validator, then exact native after-image
readback and separate duplicate-free replay. Clinical acceptance and current
authority remain unset.
