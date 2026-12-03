# SharePoint project and scenario workflow

Status: source design and fictional activity-core parity are implemented; the
native target, legacy position-budget formula bridge and cutover are unqualified.

## Source inspection

The selected solution bootstrap contains Project, Cost Centre, Budget
Submission and Position Budget Line entities. Position Budget Line has required
lookups to Budget Submission and Cost Centre and an optional Project lookup.
Each entity has main, quick-create and card forms; the exported forms show the
primary name, while the source views expose the records. Use the built-in
SharePoint List forms and views for the proposed route. No separate app form has
been added.

The source fields include 20-character project and cost-centre keys, 9-character
financial year, line-level hours and week fields at their exported precision,
two-decimal currency fields, four-decimal FTE fields, required grade and
position numbers, and the exported status/employee/hiring choices. The mapping
preserves source record IDs, requiredness, limits, choices, lookups and history
in [`contracts/sharepoint-project-scenario.mapping.json`](../contracts/sharepoint-project-scenario.mapping.json).

The solution export marks Total Cost, Rated Hourly Rate, Total Budget and Total
FTE as calculated but does not include auditable calculation definitions. The
existing `costing-core` defines an independent activity-cost formula using
quantity, integer minor-currency rates, period/currency identity, sensitivity
basis points and optional aggregate inputs. That core does not establish
position-budget formula parity. The mapping keeps both data shapes distinct and
blocks native cutover until the authoritative position-budget rules are
available and reconciled.

## Proposed standard-resource route

- Store projects, cost centres, scenarios, scenario activities and existing
  position-budget fields in SharePoint Lists with stable unique text keys and
  List lookups for the three source relationships.
- Keep the costing core authoritative for the activity-cost contract. The
  SharePoint adapter carries the exact project, scenario and activity row
  revisions into its output.
- Use List version history for human edits. Do not replace issued or human-edited
  outputs; create a new file and output revision that identifies source records,
  input revision, template version, calculation contract and content hash.
- Use library columns on the output document library. Evaluate SharePoint
  structured document generation only after creator entitlement, feature
  availability, output fidelity and access are qualified. Keep the maintained
  manual Word template route available until those prerequisites pass.
- Keep existing Dataverse solution and source records intact until a native
  replacement passes parity, access, history, uncertain-write recovery and
  restore checks.

## Local qualification

`costing-core/src/sharepoint-adapter.mjs` maps fictional SharePoint List rows to
the existing calculation function. Targeted tests verify equality with the
existing core output, relationship checks, duplicate identity rejection,
decimal precision, source-revision binding and output immutability behavior.
They are local source tests; they do not establish SharePoint deployment,
permissions, document generation or native cutover.
