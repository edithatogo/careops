# Review Report: CLI identity, recovery and native effects continuation

This is a dated 28 October technical review; later owner-track evidence may supersede its state and no current operational acceptance is inferred. Its historical helper/test receipt does not qualify different current helper bytes.

## Summary

CLI identity/native recovery are requalified and a false effects-change blocker is fixed; the full thread goal remains active.

## Verification Checks

- [x] **Plan Compliance**: Partial — qualified CLI/native reads and effects fix delivered; remaining record/workflow/source tasks are not declared complete.
- [x] **Style Compliance**: Pass — same saved client/account/tenant, no browser use, no credential transfer, no new runtime or premium dependency.
- [x] **New Tests**: Yes — opt-in digest v2 tolerates only OData response identity churn, keeps native field changes held, and rejects unsupported versions.
- [x] **Test Coverage**: Partial — exact effects guard/library compatibility paths and target-native readback, not complete workflow acceptance.
- [x] **Test Results**: Passed — 16 affected Node tests; native first-party effects qualifier passes against the event list. The unchanged 204 Python accreditation tests are retained evidence, not rerun.

## Fixed blocker: volatile OData metadata

Two consecutive native subscription reads had identical subscription fields and differing `__metadata.id`/`__metadata.uri` response annotation values. V1's whole-response digest therefore reported SUBSCRIPTION_CHANGED/UNSTABLE even though native registration identity was stable.

`tools/review-intelligence/assessment-effects.mjs` now exports an opt-in `effectsDigestV2`. It excludes only those two volatile annotation properties. It retains subscription IDs, resource/client state, destination/token, expiration, all receiver properties, other metadata fields and all other response values. The validator accepts this only with `effectsDigestVersion=2`; v1 remains byte-for-byte compatible for existing writers and receipts. Real changes still raise EFFECTS_CHANGED_REQUALIFY. No writer's existing v1 configuration was silently repinned.

Native requalification uses v2 for the exact PPG Accreditation Request Events list. The result is `first-party-list-realtime`, emailAllowed=false, stable registration, one subscription, eleven exact native receivers, no rules and no alerts. It is bounded to this list and the inspected accessible automation scope; it does not grant unrelated write authority or a tenant-wide guarantee.

## CLI identity and recovery

A fresh supported silent SDK result matched account, principal, object ID, tenant and client pins and was unexpired. No auth reset or guard change occurred. The prior SDKPrincipalUnverified result remains a historical refused attempt, not a current general access blocker.

The GET-only selected recovery verifier then read the one expectation, one request and two events, compared expected values and exact lookup relationships, and passed unchanged replay with zero writes/new items. Its request remains open, mapping Proposed and assessment Unknown. Earlier 533-node/source-byte/history receipts retain their exact scopes.

## Accessible flow inspection

The installed CLI's current personal/team plus solution-flow inventory contains 93 flows. All 93 exact definitions were read through the same client's supported API mapping. One stopped freshness flow references the event list; no active SharePoint event trigger was found in this inventory. This is the current accessible Default environment scope, not all tenants/environments/principals.

The direct adapter initially used the API hostname as audience and received AADSTS500011. Installed Auth.js explicitly maps `https://api.flow.microsoft.com` to the Azure management audience. The corrected adapter uses that installed mapping, preserving the client/account and exact endpoint, and all definition reads passed. No consent, app ID or access grant was changed. The initial failure is not a native permission verdict.

The verbose GetAllRules result is nested under `d.GetAllRules.results`; the local read adapter now parses that observed collection rather than mistaking its shape for an empty result or service denial. Initial parse refusals remain preserved; no native item writes occurred.

## Current limitations and next operations

Parent request/expectation/narrative mutations require their own exact-target preimage/effects/permission qualification, one-send journal and native postimage. The event-list proof cannot be generalized to them. The fresh request-record read is retained for this next operation.

Continue the owner-only technical expectation/version and request/narrative workflow without inventing clinical review or real human accreditation decisions. Preserve original frozen case records/versions and distinguish synthetic technical proof. Stroke item lineage/catalogue bindings and PMAQ approval/status/source vocabulary remain unresolved. No new field or record should be minted to conceal those source gaps.

Recurring activation/digest qualification remains roadmap work; the saved flow stays Stopped. Optional Excel/Power BI/Planner/Teams enhancements still require a selected bounded output/target and operation-specific capability/entitlement evidence; installed command presence does not qualify a concrete enhancement.

Private evidence is under `.local/accreditation-cli-continuation-20261028-r1/`: identity diagnostic, recovery replay, current flow inventory/definitions, raw effects, annotation diagnostic, v2 native qualification and Node test log. No record/schema/ACL writes, flow activation, message or browser action occurred. The goal is not complete.
