# NSQHS official guidance action locators — 26 October 2026

This is an action-code navigation map from the pinned NSQHS second-edition
requirement register to two already captured Commission guidance documents. It
adds no normative text, local evidence expectation, applicability decision, or
sufficiency judgement.

## Reconciliation

The map contains one row for each of the 151 May 2021 action identities. It
matches publisher action codes and records physical PDF page and printed-page
locators for each guidance capture:

| Captured guidance | Native source identity | Action-code pointers |
|---|---|---:|
| NSQHS Standards Accreditation Workbook | `acsqhc:nsqhs:accreditation-workbook`; capture `capture:acsqhc:nsqhs:accreditation-workbook:4efd1de5886a7ecff0d05aee`; SHA-256 `4efd1de5886a7ecff0d05aeeeadaa4bb23a2b59a33c9e79bda0dffdda615e422`; native source IDs are in the private receipt; version 1.0 | 148 |
| Workbook addendum for the Preventing and Controlling Infections Standard | `acsqhc:nsqhs:workbook-addendum`; capture `capture:acsqhc:nsqhs:workbook-addendum:16a6d9ea4887c0ee7e5ee226`; SHA-256 `16a6d9ea4887c0ee7e5ee22686f90d31065fb1930f4fcf5636e744074e903806`; native source IDs are in the private receipt; version 1.0 | 19 |

The workbook contains 148 action-code entries. Sixteen are also referenced by
the addendum. The addendum contributes the three additional codes 3.17, 3.18,
and 3.19. Together, the two retained captures provide at least one code locator
for all 151 action identities. The generated file also retains both locators
when a code occurs in both documents.

The workbook is a November 2017 publication and its native catalogue record
retains `EditionKey=null`; no edition has been inferred. The addendum PDF states
that it supports the Infection Prevention and Control Standard (2021), while
the Commission landing page reports an update on 22 April 2026. These source
assertions and the retained capture identity remain separate. The official
workbook describes its examples as optional and non-exhaustive, to be
interpreted against an organisation's service model. They are not mandatory
evidence categories. [Commission workbook](https://www.safetyandquality.gov.au/sites/default/files/resources/attachments/National-Safety-and-Quality-Health-Service-Standards-Accreditation-Workbook.pdf),
[addendum update notice](https://www.safetyandquality.gov.au/news-and-media/latest-news/updates-nsqhs-standards-accreditation-workbook).

The `relation` field is deliberately `same-action-code-only`. The map does not
claim that the workbook wording, source edition, examples, or guidance scope is
equivalent to the May 2021 normative action. It does not claim these are all
relevant Commission guidance documents. Each captured source remains separately
versioned from the normative source.

## Rights and reproducibility

The JSON stores requirement keys, action codes, capture identities, file hashes,
page locators, and source-role assertions only. It contains no copied source
prose, images, or paraphrased examples. The retained PDFs remain the authoritative
texts. Regenerate from the private captured binaries and AC-04 audit with a new, non-existing private output path selected in `PPG_GUIDANCE_OUTPUT`:

```sh
.venv/bin/python scripts/build_accreditation_guidance_locator_map.py \
  --normative-audit .local/accreditation-normative-audit-20261025-v1/ledger-v5/normative-source-audit.json \
  --workbook-pdf .local/nsqhs-ac03-reconciliation-20261025-v2/native-cli-readback-r2/EC-4efd1de5886a7ecff0d05aeeeadaa4bb23a2b59a33c9e79bda0dffdda615e422.pdf \
  --addendum-pdf .local/nsqhs-ac03-reconciliation-20261025-v2/native-cli-readback-r2/EC-16a6d9ea4887c0ee7e5ee22686f90d31065fb1930f4fcf5636e744074e903806.pdf \
  --output "$PPG_GUIDANCE_OUTPUT"
```

The generator fails if the normative action count is not 151, the workbook
does not yield 148 unique action-code locators, the addendum does not yield 19,
or any guidance code is absent from the normative action index. The validated
result has 151/151 action identities with one or more code pointers and zero
unmatched codes. Exact per-row locators and identities are in
[`config/accreditation-guidance-locators-v1.json`](../config/accreditation-guidance-locators-v1.json).

## Remaining AC-10 boundary

This closes the official guidance **code locator** subtask for these two
captures. It does not provide a CHHHS/Cairns service-specific evidence
expectation, accountable evidence owner, custodian, or delegate. The searched
Executive Director accreditation evidence folder was empty, and the existing
Commission workbook's examples are optional. AC-10 therefore remains partial;
no local expectation or owner has been fabricated.

## Later scope update — 28 October 2026

AC-10 subsequently achieved the recorded owner-only fictional technical scope. The service-specific expectation and institutional authority described above remain unresolved; that technical acceptance does not establish either. Other-person participation is optional roadmap work.
