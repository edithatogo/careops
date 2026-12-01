# SharePoint commissioning — fictional one-List pilot

**Status:** not executed. The site-owner route is a guided manual prototype only. Do not use a personal List for an authoritative organisational record. Use the existing approved governance site for production after acceptance. No patient-level information, real operational records, external sharing, notifications or flow activation. No administrator or connector permission changes are requested.

## 1. Create the pilot List

1. Verify the signed-in work account and destination. Inspect existing registry and participation Lists by purpose, fields and views, including Lists with different titles. If the site already records participation episodes, map the registry, facility, service and episode keys with the existing steward. An ended episode and a later rejoin can share one registry–facility–service key. Preserve both episodes and their evidence when building a current summary. Continue with creation only in an approved empty test scope.
2. In Microsoft Lists select New list, then From Excel. Upload the supplied fictional workbook `Clinical_Registry_Import_Fictional.xlsx`. Select only the named `RegistryImport` table. Do not import instructions or the dictionary. Microsoft may save the upload in Site Assets; check access and retain only fictional material.
3. At the mapping screen, preserve Title and exact stable column names where supported. Use the checklist below. Verify the count and text IDs (including 001 and 002); do not convert identifiers to numbers. Do not substitute a guessed field type if the needed type is not available. Record unresolved fields for manual creation and migration.
4. Name the new List `CareOps Clinical Registry Register - PILOT` (display name); save to the nominated test location only. Confirm the location and distinct List identity. The manually created List need not have the generated internal name or native field GUIDs.
5. Stop and read back the created List before further changes. Four example rows are expected. If the result is partial, inspect rather than create a second List.

## 2. Exact native field checklist

Target settings come from the physical manifest. Excel inference is not a schema guarantee. Text means single line; Note means multiple lines; URL means hyperlink; DateTime means date and time; Choice means a single choice. Enforce uniqueness on the two identity columns; record native field IDs and use actual internal names.

| Field | Native type | Required | Unique | Indexed | Default / choices |
| --- | --- | --- | --- | --- | --- |
| Title | Text | Yes | No | No | — |
| ParticipationID | Text | Yes | Yes | Yes | — |
| ParticipationKey | Text | Yes | Yes | Yes | — |
| RegistrySourceID | Text | Yes | No | Yes | — |
| DatasetID | Text | No | No | No | — |
| RegistryOperator | Text | No | No | No | — |
| RegistryWebsite | URL | No | No | No | — |
| ClinicalDomainCode | Text | No | No | Yes | — |
| RegistryScope | Choice | Yes | No | No | Default: unclassified; unclassified, anz, australia, new-zealand, state-territory, international, other |
| FacilityCode | Text | Yes | No | Yes | — |
| ServiceCode | Text | Yes | No | Yes | — |
| OwnerRole | Text | No | No | No | — |
| ParticipationStatus | Choice | Yes | No | Yes | Default: unconfirmed; unconfirmed, active, inactive, not-participating, not-applicable, ceased |
| EvidenceStatus | Choice | Yes | No | Yes | Default: unreviewed; unreviewed, no-evidence-found, positive-confirmed, negative-confirmed, conflicting, applicability-confirmed |
| EvidenceReference | Text | No | No | No | — |
| EvidenceURL | URL | No | No | No | — |
| LastVerifiedUTC | DateTime | No | No | No | — |
| JoiningPriority | Choice | Yes | No | Yes | Default: not-assessed; not-assessed, high, medium, low |
| JoiningDecision | Choice | Yes | No | No | Default: not-assessed; not-assessed, investigate, defer, approved, declined, not-required |
| DecisionReference | Text | No | No | No | — |
| EligiblePatients | Number | No | No | No | — |
| SubmittedPatients | Number | No | No | No | — |
| CapturePeriodStart | DateTime | No | No | No | — |
| CapturePeriodEnd | DateTime | No | No | No | — |
| DataQualityStatus | Choice | Yes | No | No | Default: not-assessed; not-assessed, adequate, gap, not-applicable |
| DataTimeliness | Choice | Yes | No | No | Default: not-assessed; not-assessed, current, overdue, not-applicable |
| ReportFrequency | Choice | Yes | No | No | Default: not-assessed; not-assessed, monthly, quarterly, six-monthly, annual, other, not-applicable |
| LatestReportDate | DateTime | No | No | No | — |
| BenchmarkStatus | Choice | Yes | No | No | Default: not-assessed; not-assessed, available, unavailable, not-applicable |
| OutcomeMeasures | Note | No | No | No | — |
| GovernanceStatus | Choice | Yes | No | No | Default: not-assessed; not-assessed, in-review, current, gap, not-applicable |
| GovernanceReference | Text | No | No | No | — |
| VariationStatus | Choice | Yes | No | No | Default: not-assessed; not-assessed, none-identified, under-review, warranted, unwarranted, closed-remeasured, not-applicable |
| ImprovementReference | Text | No | No | No | — |
| AssuranceStatus | Choice | Yes | No | Yes | Default: not-assessed; not-assessed, green, amber, red, not-applicable |
| AssuranceReference | Text | No | No | No | — |
| LastReviewDate | DateTime | No | No | No | — |
| NextReviewDate | DateTime | No | No | Yes | — |
| AnnualFeeAUD | Number | No | No | No | — |
| AnnualDataHours | Number | No | No | No | — |
| IntegrationMode | Choice | Yes | No | No | Default: not-assessed; not-assessed, manual, semi-automated, automated, not-applicable |
| Notes | Note | No | No | No | — |

## 3. Initial views

| View | Filter / columns |
| --- | --- |
| All registries | Title, FacilityCode, ServiceCode, ParticipationStatus, EvidenceStatus, AssuranceStatus, NextReviewDate |
| Active participation | ParticipationStatus = active |
| Evidence unconfirmed | ParticipationStatus = unconfirmed; show evidence reference and observation date |
| Joining pipeline | JoiningDecision = investigate or defer; show priority, decision and owner |
| Review due | Include a populated NextReviewDate on or before [Today]. Also include active participation with a blank NextReviewDate. |
| Assurance exceptions | Include amber or red AssuranceStatus. Also include active participation with AssuranceStatus = not-assessed. Show the evidence and next review. |
| Material variation | VariationStatus = under-review or unwarranted; show improvement reference |

Configure native views using the actual internal fields. Use a fictional active record with a blank review date and unassessed assurance to verify that both exception views display it. Preserve textual status labels even if coloured. Verify permissions separately.

## 4. Qualification and rollback

Test unique ID/key conflicts, default choices, date/time interpretation, fixture count, capture validation (counts nonnegative, same interval, denominator undefined when zero), owner review and evidence consistency, restricted permission denial, List version history, restore and stable-ID export. Cross-field business rules require accountable steward verification until a qualified validation route exists. Do not assert that native field types enforce all domain rules. Document local settings privately; do not put site URLs, user identities, native receipts or exports in source control.

If a create or configuration step fails, record the exact object and observed state. No destructive schema repair; do not delete/recreate or apply an incompatible Site Script to the Excel-created List. Withdraw an isolated pilot using the approved records route, only after owner decision.

## 5. Next release after acceptance

When preparing the membership baseline, retain the source, observation date, facility, service and contribution route. Leave participation unconfirmed when a published list omits the site. An indirect contribution through a state registry supports only the relationship documented by the source.

Catalogue Datasets/Resources/Assets and the registry remain separately selectable. Add views and grouped forms first, then optional Teams/Planner/standard flows only with owner consent and measurable benefit. Email delivery stays off. Source qualification and managed pre-push requirements remain separate.

## References

- [Microsoft Lists creation](https://support.microsoft.com/en-au/sharepoint/lists/create-a-list-from-the-lists-app)
- [Microsoft spreadsheet creation](https://support.microsoft.com/en-us/sharepoint/lists/data-and-lists/create-a-list-based-on-a-spreadsheet)
- [UI wireframes](wireframes/v1.0.0/README.md)
- [Mermaid workflows](workflows/v1.0.0/README.md)
- [Registry participation contract](../../portfolio/registry-participation.contract.v1.json)
- [Registry physical manifest](../../portfolio/registry-participation.sharepoint.v1.json)
