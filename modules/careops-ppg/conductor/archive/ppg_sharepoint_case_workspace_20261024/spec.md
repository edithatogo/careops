# Specification

## Outcome and authority
User commissioned 24 October 2026: connected case page, simplified native form and complete index/schema checks using CLI, existing permissions and Standard connectors. The user authorised the logged-in browser for CW-05 on 25 October 2026. No Copilot, premium connectors, new consent, access changes, email, purchases or feature activation. Preserve existing owners and in-flight work. Apache-2.0 applies only to new project-owned code; external documents and private evidence retain their terms.

## Functional requirements
- A separate modern companion page connects the existing case List to case-bound evidence and history Lists with native dynamic filtering on exact CaseUID. Keep existing Start Here, views, drafts and records intact. Show explicit selection/empty-state guidance; an empty history never means approval or no findings. Document any library field mismatch rather than guessing a join.
- Simplify the existing native case form through supported layout/help text and contextual navigation. Preserve all fields, human edits, requiredness and unresolved values; no new mandatory business decision. Inspect current formatter before applying a reversible conditional update. Conditional hiding is optional only where actual schema and outcome justify it; it is not security.
- Verify every declared field type, requiredness, uniqueness, index, choice/default/validation property in the selected contracts, with list versioning and selected view query/field/paging checks. Reject duplicate/missing fields and malformed/incomplete exports. Report drift separately from repair. Do not edit another owner's active catalogue implementation.
- CLI mutations use the qualified saved client, exact target, preimages, bounded single attempts, conditional updates where supported and reconciliation after uncertain results. Preserve private account/native IDs and full receipts outside Git.

## Acceptance
- Exact native account/target permissions and dependency metadata read back; effects/ownership checked before writes.
- Saved page properties, web-part bindings, joins and selected view IDs read back. Real server queries for at least two case contexts and empty/unknown context return correct isolated results; compare with unfiltered source data.
- Native form full formatter/fields read back; configuration replay makes no writes and can restore its exact preimage without overwriting later changes.
- Fault tests reject schema/index/choice/default/validation drift and truncated inventories. Actual selected native schemas checked; any gaps explicitly retained.
- Records/drafts/unrelated controls unchanged by owned changes; replay is no-op. Server configuration/query proof is distinct from interactive dynamic-filter rendering, form rendering/accessibility and another user's access. CLI-only limitations remain open, never marked passed.

## Refinements and exclusions
Prefer one case selector and several directly connected history panels, avoiding chained/multi-hop filters. Keep output/library matching only on existing qualified case identity. Preserve source edition, native version and output revision as distinct values. Do not introduce Document Sets, custom apps, a common framework, immutable-record claims or approval workflows. Native validation cannot establish clinical judgement or source currency. No document generation or Python migration is introduced; repo-local Python 3.15.1 is verified before use.
