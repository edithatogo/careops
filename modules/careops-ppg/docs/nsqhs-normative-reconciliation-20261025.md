# AC-04 — NSQHS normative source reconciliation

AC-04 is complete for the pinned **National Safety and Quality Health Service
Standards, Second Edition, updated May 2021**. This closes source enumeration and
bidirectional segment accounting for that normative standard. It does not close
the wider AC-03 supporting-source collection or AC-05 native storage/navigation.
It makes no applicability, accreditation or readiness determination.

The source is the existing publication/edition/capture binding
acsqhc:nsqhs / edition:nsqhs-2-2021 /
capture:f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97.
The retained 92-page PDF SHA-256 is
f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97.
Existing action and standard keys, edition identity, source capture and topic
summaries were preserved. No native records or schema were changed.

## Reconciled source inventory

| Source structure | Reconciled count | Evidence |
|---|---:|---|
| Standards | 8 | Existing standard keys and pinned overview-page locators |
| Criteria | 29 | Source “Criteria” overview pages, in publisher order: 4, 4, 2, 4, 4, 5, 3, 3 |
| Coded actions | 151 | Each existing action code found once in the PDF and page-matched to its edition-specific index |
| Lettered action clauses | 336 | PDF word-geometry scan; each action’s labels are sequential and source-located |
| Previously extracted clause leads | 281 | All 281 source lines matched by normalized token sequence to their PDF word boxes |
| Additional opening clauses found | 55 | Opening labels obscured by two-column layout were omitted by the earlier line-start-only extractor |
| Nested list items in action tables | 9 | Source locators and parent action/clause relationships retained |
| Printed “Item / Action” table headers | 40 | Page-level table headers, including page continuations; not criterion records |
| Explanatory-notes headings | 8 | All eight standards represented; Standard 3 notes span PDF pages 27–29 |
| Page coverage | 92 | Every PDF page has a layout-text hash; four pages are blank in text extraction |

The old 148-action value remains a historical comparator; it is not the selected
edition denominator. The earlier 31-criterion count was incorrect: it counted the
“Reprocessing reusable equipment and devices” and “Antimicrobial stewardship”
action-group headings under Standard 3 as criteria. The source overview lists two
Standard 3 criteria, with those two labels retained as subordinate action-group
headings.

The audit uses an independent full-document code scan and pdftotext -bbox-layout
word coordinates to separate the action column from left-column topic labels.
Action segments end at the next source action code on the same page or the printed
page footer. The 281 prior clause entries were checked individually for source
label and line-token parity; 55 omitted opening clauses were added to the new
source-derived denominator. Existing candidate text was not rewritten.

The requirement portion of the source-to-record and record-to-source ledgers
contains 533 locatable nodes: 8 standards, 29 criteria, 151 actions, 336
lettered clauses and 9 nested list items. A 27 October review found that the
prior v5 audit counted structural markers but kept them outside the bidirectional
ledgers and did not gate all published counts. The corrected audit includes the
66 structural markers (8 intention headings, 8 criteria headings, 8 explanatory
notes headings, 40 action-table headers, glossary and references) and 8 bounded
explanatory-notes section references in both ledgers. The resulting 607 entries
have unique, matching source-node keys, source order, exact publication/edition/
capture binding, locators and hashes; the 533 requirement-node keys are unchanged.
Action-body hashes cover each full bounded source span, including qualifiers;
no normative prose is copied, and summaries remain separate and non-normative.

PDF pages 28–29 contain explanatory material with a third-party hierarchy-of-
controls diagram and a reproduced Australian infection-control-guidelines cover.
Those assets are recorded as rights-separated visual references and are not copied
into the ledgers.

## Rights and retained source

The PDF copyright page states CC BY-NC-ND 4.0 except third-party, trademark and
otherwise identified material. To respect that licence boundary, the new audit
stores identities, source order, PDF page/word-box locators, hashes and
classification—not normative prose or images. The retained original PDF remains
the source of the text. Existing topic summaries remain separately labelled and
were not promoted to normative text.

## Reproducible evidence

The original v1–v5 audit iterations remain retained as history. The corrected
review run is stored under
.local/accreditation-normative-audit-20261027-review-v4/. Its manifest
SHA-256 is c928b593d0e4fa212c6e348ab784fa416e579c5f30cf5b5cda8695dc6d40f072.
It reports 607 source-to-record and 607 record-to-source entries, zero unresolved
audit issues, complete normative segment accounting, no copied source prose and
zero native writes. Its separate receipt records the pinned capture and run
inputs; the earlier v5 hash remains a historical result, not the final audit.

From the workbench root, reproduce it with the qualified Python 3.15.1 interpreter:

~~~sh
.venv/bin/python scripts/ppg_accreditation_normative_audit.py \
  --pdf .local/nsqhs-complete-baseline-20261025-v1/second-edition-2021.pdf \
  --layout-text .local/nsqhs-complete-baseline-20261025-v1/second-edition-2021.txt \
  --candidates .local/accreditation-foundation-20261025/register-v1/register-candidates.json \
  --catalogue .local/external-catalogue-20261024/contract-v4.json \
  --out .local/accreditation-normative-audit-20261027-review-v4
~~~

Validation used Python 3.15.1, the full pinned-source CLI audit, and focused
normative-audit and accreditation-register tests. The audit fails closed on
source, edition, key, page, code, criterion-range, clause-order, candidate-line,
structural-marker-count, note-span, bidirectional-key, capture-binding or
rights-pin mismatches.
