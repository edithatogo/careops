# Stroke independent restore and publisher history

30 October 2026. The selected independent tenant restore is verified. It uses
separate recovery lists and distinct file objects within the existing site and
library; it does not claim cross-tenant or disaster recovery.

| Restored object | Count | Verification |
| --- | ---: | --- |
| Catalogue records | 198 | Exact business fields, explicit URL relocation, payload hashes |
| Framework edition | 1 | Exact saved fields and logical key |
| Hierarchy records | 9 | Parent standard plus eight statement locators |
| Indicator definitions | 25 | Exact source, edition, capture and framework bindings |
| Capture objects | 78 | Distinct objects, byte-for-byte SHA-256 readback |

All restored rows have version 1.0. A fresh read confirmed zero-create replay,
closed logical references and unchanged original source rows. The 22 pre-existing
unfinished local paths retain their exact hashes or prior absence. No source row,
original capture, permission, authentication profile, flow or notification was
changed. Recovery objects retain inherited permissions.

The original sealed archive supplied all data and capture bytes. Source schema
snapshots supplied field contracts; the new v2 recovery archive includes those
contracts, explicit destination relocations, restored rows and terminal readback.
Physical SharePoint IDs and timestamps are newly assigned. Historical business
assertions and publisher source URLs remain intact. Binary capture storage does
not establish native Office/PDF preview parity.

Private evidence is retained under `.local/stroke-independent-restore-20261030/`:
`terminal-receipt.json`, `relocations.json`, `recovery-v2-receipt.json` and
`stroke-independent-recovery-v2.zip`. These files contain tenant bindings and
source captures and must not be published.

## Publisher history resolved where supported

The [2026 publisher standard](https://www.safetyandquality.gov.au/resources/stroke-clinical-care-standard-2026),
Appendix, printed pages 49–52 (PDF pages 53–56), explicitly identifies amended,
new and retired indicators. The retained source hash is recorded in
[structured history](../config/accreditation-stroke-publisher-history-v1.json).
Its publisher codes were joined to exact identifiers in the retained METEOR
item titles, with no inference from statement-code prefixes.

- 13 edition-level amendment mappings are supported.
- Four explicitly renumber predecessors: 2019 2c → 2026 2b, 2b → 2c,
  2d → 2f and 4b → 4d.
- 11 current indicators are explicitly new.
- Three historical indicators are explicitly retired: 5d, 5e and 6a.

These findings account for all 25 current and 17 prior items, including the
unresolved entries; accounting is not full lineage verification. They supersede
the earlier blanket absence of publisher item crosswalk evidence, while retaining
the earlier observations as history.

Two conflicts remain explicit. Current indicator 6a is labelled amended, but
2019 6a is separately retired; no predecessor is identified for current 6a and
no disposition is identified for prior 6b. Similar subject matter is insufficient
to connect them. The [current publisher page](https://www.safetyandquality.gov.au/clinical-care-standards/stroke)
says four indicators were retired, while the retained appendix lists three.
A fourth retirement has not been invented.

The publisher records the standard's 2015 release, minor 2019 update and 2026
replacement. [METEOR set 817660](https://meteor.aihw.gov.au/content/817660)
explicitly supersedes set 719072. The [METEOR FAQ](https://meteor.aihw.gov.au/content/748428)
describes supersession relationships in place of versioning. The retained public
item pages, advanced exports and API route investigation do not provide complete
item revision sequences. Edition-change mappings are therefore not asserted as
METEOR registry supersession edges. Full registry history and whole-publisher
source completeness remain unverified; no account, API subscription or external
request was created.

The broader accreditation track remains archived with its unfinished acceptance
items visible. Neither the restore nor publisher metadata constitutes clinical
approval or operational acceptance.
