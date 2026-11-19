# P2 Catalogue: isolated, lossless classification mapping candidate

**Status: code and synthetic tests implemented; not the maintained Catalogue implementation or accepted version-pair policy.** Sole suite coordinator is PR334. PR305 retains CKAN conceptual semantics and legacy compatibility; PR304 retains SharePoint physical/bootstrap source and qualification. Neither owner has accepted this candidate as its implementation. Do not edit their authoritative common manifest, schema, seed or module from this recovery lane.

## Motivation and pinned inputs

- Main, PR304 and PR305 share conceptual `portfolio/careops-catalogue-contract.v1.json` at blob `f17c48e94d01a532d7894dc2b838931c13186102`, version `1.1.0-proposed`. The `domain.Dataset.fields` list does not contain `DatasetKind`.
- PR304 physical descriptor blob `413bf236d6ae8efe6c9e87c13debd1e647495336` is `1.2.0-proposed`: a required/indexed `DatasetKind` Choice with six exact values and setup default `other`. PR305's prior descriptor `47091df80c798a716654fc84dbe914593b815d71` is `1.1.1-proposed` and lacks the field. The core definitions match when the single additive Choice/index entry is excluded.
- These proposed versions are **fixture labels only** here. No supported source-to-target version pair, sidecar persistence, field-level authorization or native migration has been approved by the owners.

## Bounded engineering increment

`tools/catalogue_mapping_candidate.py` is self-authored and intentionally isolated from the maintained Catalogue module. `encode` returns a fictional evidence envelope carrying an explicit source-field presence marker and SHA-256 content digest. A missing source `DatasetKind` becomes an unreviewed physical default `other` without rewriting source history. `decode` refuses missing/extended envelopes, unsupported versions, invalid classification, inconsistent absence/default state, lost fields or digest mismatch; it reconstructs the original fictional source record. `downgrade` refuses *all six* explicitly classified records because the legacy target cannot carry them without an owner-selected lossless representation. No change to domain/source/asset UUID, access/approval or provider/medallion fields is performed. Digest matching is not an authenticity signature or native authorization.

`tests/test_catalogue_mapping_candidate.py` is a separate test-first positive/negative suite. It runs the existing `tools/catalogue_p2_oracle.py` against the **actual candidate functions**, not the oracle's fake demonstration adapter. It additionally tests malformed envelopes, tampering, identity/authority stability, non-JSON values, nested non-string keys, and input immutability.

This is executable **candidate logic**, not an instruction for PR304/305 to adopt this envelope: they may instead choose another lossless, versioned representation. The actual owner-selected mapper, conceptual/physical contract update, consumer/seed/export qualification and SharePoint tenant evidence remain their work. All seven recovered Catalogue files remain on rights/privacy/source-admission hold. No historical seed import is authorised.

## Reproduce at a qualified environment

Run the repository-local Python 3.15.1 targeted test runner, selecting `test_catalogue_mapping_candidate.py` and the earlier `test_catalogue_p2_oracle.py` in the same recovery track. Test-only self-authored fictional fixture values are used. Local development RED/GREEN ran on Python 3.13.5: **14 new candidate tests** and **24 existing oracle tests** passed, with zero skips. No Python 3.15.1 CI, independent maintainer approval, native invocation, protected merge or receiving-main readback is inferred from those local results.

## Exit and routing

PR304/305: reconcile chosen field presence/absence and version-pair representation; map all six exact categories; reject unknown/future categories and lossy downgrade; prove UUID, access and approval isolation and unmodified records; run owner-selected mapping entry points against the independent oracle under the exact pinned runtime. PR334: coordinate independent review and protected integration. Until those occur, **P2 cannot be marked complete**, even though a tested source-only reference candidate now exists.
