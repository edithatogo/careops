# CR-03 edition reconciliation and decisions — 27 October 2026

The user requested resolution of all edition holds locally and in QH, with explicit
options for any required decisions. Investigation and exact existing-item
reconciliation cover all 22 cases. Zero editions were selected or corrected;
all 22 remain held pending authoritative evidence or an explicit scope decision.

## Qualification

- Repo-local Python 3.15.1 executed the qualification.
- All 22 original retained file SHA256 values match. Text-hash validation and the
  existing edition extractor reproduce all 22 retained assertion sets exactly.
- Fourteen cases have front-page versus body-label contradictions. Eight also
  contain multiple body/footer edition labels. Every case has two distinct
  normalised edition assertions. Neither majority vote nor higher-number selection
  is an edition resolution; an apparent typo is not silently corrected.
- Eight focused evidence-gap unit checks passed. This does not establish policy
  correctness, current authority, clinical acceptance or rendered document parity.
- Four guarded exact QH GETs succeeded: catalogue/assessment list metadata and
  the existing 22 catalogue/assessment items. Stable catalogue item/DocumentUID
  mapping is verified. All 22 assessments say Source or extraction hold,
  AssessmentComplete=false and CurrentAuthorityVerified=false.
- A separate exact evidence-library GET returned HTTP401. It was stopped without
  retry or client switching. No fresh capture-library metadata claim is made.
  This failure does not invalidate the four successful exact-list observations.

Private evidence is under `.local/cr03-edition-resolution-20261027/`: per-case
label/identifier/hash decisions, a readable decision pack, source pins, native
responses, classified receipts and test log. Policy contents and operational
identifiers remain outside public source. Historical evidence is unchanged.

## Decisions presented — pending

| Option | Rationale and tradeoff | Contingency |
| --- | --- | --- |
| Preserve holds; explicitly defer operational edition resolution — recommended | Honest closeout of the investigation with original files/history retained; the 22 remain excluded from edition-qualified assessment and CR-03 is not fully complete | Reopen each case when authoritative correction or a matching verified original becomes available |
| Qualify provisional review by exact file hash | May enable analysis of a specific retained artifact without choosing an edition; needs contract/state/writer qualification and does not clear edition or current-authority uncertainty | Keep results provisional and separate; retain holds if existing schema, effects or source-scope safeguards cannot represent this safely |
| Supply authoritative per-case edition corrections | Can resolve the actual edition question without guessing; requires the asserted edition, correction basis/source and exact artifact linkage for each case | Conflicting or incomplete decisions remain held; preserve both assertions and all originals |

A blanket instruction to choose the newest/front-page/footer edition cannot
establish the underlying fact. No provisional route, administrative deferral or
case closure has been applied while the user decision is pending. A supplied
edition decision also does not establish current approval or clinical acceptance.
Native updates require exact preimages, current ownership/effects qualification,
a single conditional write, independent readback and zero-write replay. The401
operation remains stopped; no write or repeat-read is attempted around it.

## Scope and closeout

The investigation is complete; edition-resolution acceptance is not. Existing QH
holds already represent the supported disposition, so no native correction was
justified. CR-03 and its edition-resolution checkbox remain open. Other reviewers'
counts, packets and checkpoints and global track metadata are unchanged.

Five native GET attempts: four successful, one401; zero writes, native/cloud
objects, communications, flow operations or denied retries. F06/F08 untouched;
their Stopped state was not re-read by this PPG investigation. No real meetings,
Premium, Copilot, acquisition or source-file amendment.
