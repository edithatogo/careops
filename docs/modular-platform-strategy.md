# How modules fit together

## Current decision — 8 November 2026

CareOps consolidates maintained reusable source into one repository while every
module remains optional and independently usable. Ordinary integrated module
source is the default for the selected consolidation programme. External sources
and exact-pinned gitlinks remain until their admission tasks are complete, or
where an independent engine such as MCHS should retain ownership.

The previous permanent-polyrepo recommendation is superseded by the user's
consolidation direction and the integrations already present. Physical source
location does not determine native record ownership, deployment or permissions.

Use [the standard-suite decision](standard-suite.md) for module responsibilities,
Clinical Hub's optional Decisions relationship, PPG's policy-management role,
the dataset catalogue, premium extensions and lean governance.
Use [the executable migration queue](source-migration-plan.md) for remaining repos.

The default selected capability uses non-premium Microsoft 365 or its existing
portable offline route. Premium/Copilot work is retained as optional source.
Modules exchange versioned references, events or files and retain manual fallback
when another provider is absent. There is no required shared operational database.

Do not infer native deployment, entitlement, business approval or clinical authority
from a source merge. Preserve current owners, private recovery references, exact
checks and explicit send-approval boundaries.

## Service planning registry landing page

Create a standalone page in the same site as the registry. Use the page title
to identify the registry and one sentence to explain its scope. Link to the
saved views in these three groups.

- **Services and locations.** Link the service directory, organisational hierarchy,
  site directory, service locations, clinical spaces and clinical space use.
- **Planning and evidence.** Link planning returns, plans and models of care,
  clinical capability evidence, service dependencies and service measures.
- **Request a correction.** Link the change requests view.

This fictional binding pairs each key with a view path relative to the site.

```json
{
  "schemaVersion": 1,
  "classification": "fictional",
  "nativeWrites": false,
  "siteUrl": "https://planning.example.test/sites/service-planning",
  "views": {
    "services": "Lists/Services/Directory.aspx",
    "organisational-units": "Lists/Units/Hierarchy.aspx",
    "sites": "Lists/Sites/SiteDirectory.aspx",
    "service-locations": "Lists/ServiceLocations/Locations.aspx",
    "clinical-spaces": "Lists/Spaces/Spaces.aspx",
    "space-use": "Lists/SpaceUse/Use.aspx",
    "planning-returns": "Lists/PlanningReturns/Returns.aspx",
    "plans-and-models": "Lists/PlansAndModels/Editions.aspx",
    "capability-evidence": "Lists/CapabilityAssessments/Evidence.aspx",
    "service-dependencies": "Lists/Dependencies/Dependencies.aspx",
    "service-measures": "Lists/Measures/Observations.aspx",
    "change-requests": "Lists/ChangeRequests/Requests.aspx"
  }
}
```

Use the link labels as the displayed text in a web part. Confirm each saved
view and compare its audience with the page audience before publishing. Reopen
the saved page, record its version and test each link as an intended reader.
