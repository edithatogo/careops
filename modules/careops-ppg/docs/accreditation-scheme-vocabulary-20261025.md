# NSQHS scheme vocabulary and authority boundary — 25 October 2026

This AC-02 increment defines the current NSQHS external assessor rating vocabulary
from the exact Fact Sheet 4 capture in the source collection. It does not assign
a rating, create an accreditation decision, or use the terms for internal review.

## Source and roles

The Commission's [Fact Sheet 4: Rating scale](https://www.safetyandquality.gov.au/resources/fact-sheet-4-rating-scale-assessment)
states that NSQHS action ratings use `Met`, `Met with recommendations`, and
`Not met`. The source inventory identifies the captured PDF as publication
`acsqhc:ahssqa:fact-sheet-4`, capture
`capture:acsqhc:ahssqa:fact-sheet-4:3111e7702c726ae100b6ef8c`, SHA-256
`3111e7702c726ae100b6ef8c7ffbc746339bfd8afefe8e8d6b122add5d271bd3`, native
file version 1.0, locator Table 1. Its `EditionKey` remains unresolved; this
contract retains the exact capture and does not infer an edition.

The Australian Commission on Safety and Quality in Health Care is represented as
the source publisher and scheme guidance authority. The Commission's
[accreditation process page](https://www.safetyandquality.gov.au/accreditation/national-safety-and-quality-standards)
states that the accrediting agency assesses relevant actions and determines the
accreditation outcome. The actual agency is intentionally left unbound until an
authorized report identifies it. The scheme vocabulary binds the NSQHS second
edition only; it does not reuse the separate clinical-trial-framework maturity
rating vocabulary.

## Data boundary

`config/accreditation-scheme-vocabularies-v1.json` stores the three external
ratings as an authority- and source-bound versioned vocabulary. An external rating
record must retain the exact report/version, assessment stage and assessed scope.
Internal applicability and outcome remain `Unknown` or human-recorded using their
own fields. A mapping or evidence link cannot assign an external rating; an
external rating cannot by itself be treated as an accreditation award; no numeric
or universal score is derived.

This qualifies the AC-02 vocabulary and role model locally. No native list schema
or assessment record was changed. AC-01/02 remain partial pending the remaining
producer-contract, native promotion and vocabulary coverage work; no actual
accrediting agency or award is asserted.
