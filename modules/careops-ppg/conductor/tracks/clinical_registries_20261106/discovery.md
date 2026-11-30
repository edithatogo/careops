# Canonical design and implementation discovery

Read-only review: 6 November 2026, Brisbane. This record supports [the specification](spec.md); it is not native setup or evidence of a complete institutional registry census.

## Local sources inspected

| Source | Location / revision | Finding |
| --- | --- | --- |
| CareOps | `<workspace>/GitHub/careops`, inspected HEAD `59790792356c57e9d9e1eb3ab76e4d13d9bab9eb` | README, module catalogue, module/source migration and solution reconciliation describe a modular source control plane, stable interfaces and separate native ownership. Uninitialised optional children are not installed runtimes. |
| PPG operational workbench | `<workspace>/Documents/CHHHS_PPG_Workbench_Conductor_Repository_v0.1.0/chhhs-ppg-workbench`, HEAD `d7695525bb146fafdb8354cd907562df49ad3fda`, with existing unrelated dirty work | Read AGENTS, Conductor product/stack/workflow/handoff/coordination, external-catalogue implementation/schema, standards registers, accreditation contract/foundation, selected scheme/recovery completion and Teams delivery. Existing source ownership and native journals were preserved. |
| Portable PPG | `<workspace>/Documents/careops-ppg` | Older local portable toolkit and privacy boundaries inspected. Do not treat its older README/runtime/licensing wording as current deployment truth. |
| Research | `<workspace>/GitHub/RIMS/chhhs-research-publications`, HEAD `cde439c0d0ee35676c05362b2ef9498dafbd4bcc` | Product, Publication Registry schema, DoRA Activity Registry, author-identity design and platform acceptance distinguish publications, activities, mentions and confirmed identities. Adopt source-qualified relationships, not schema conflation. |
| Clinical Hub | Current CareOps `modules/clinical-hub-core`; retained `<workspace>/GitHub/clinical-hub-core` and its external private workspace | Current parent MIGRATION and canonical-migration take precedence over older child-only wording. Meeting source and private native deployment records are separate. |
| Cross-project native reconciliation | Outlook `conductor/tracks/correspondence_setup_20261030/reconciliation.md` and Clinical Hub private `system-reconciliation-20261030` receipts | Exact solution export and admission limits below. No replay or shared authentication renewal. |

The shared checkout had active PPG source/assessment work. Only this draft lane was written. The app-managed tool rejected the selected PPG root outside the chat's allowed roots and then the chat's non-Git parent. An initial standard Git attempt on the internal disk failed for space. Standard Git fallback succeeded at `<workspace>/codex-worktrees/clinical-registries-spec-20261106`, branch `codex/clinical-registries-spec-20261106`, based on the PPG HEAD above. It is not app-managed. Private state was not copied from the shared checkout.

## GitHub sources inspected through the selected connector

- [CareOps architecture](https://github.com/edithatogo/careops/blob/main/README.md) and [module catalogue](https://github.com/edithatogo/careops/blob/main/portfolio/module-catalog.md).
- [Current PPG module README](https://github.com/edithatogo/careops/blob/main/modules/careops-ppg/README.md), returned blob `5c03e1a51fa4ff3478014e3c70111274925d6ec3`.
- [PPG accreditation identity contract](https://github.com/edithatogo/careops/blob/main/modules/careops-ppg/config/accreditation-contract-v1.json), blob `91cfc0b86a48ec1c50ff5587cf24058197b96762`.
- [External-publication schema](https://github.com/edithatogo/careops/blob/main/modules/careops-ppg/config/external-publication.schema.json), blob `079dc10aab79a44dd46bf6f4ed76d66110e608b1`.
- [Current Clinical Hub source direction](https://github.com/edithatogo/careops/blob/main/modules/clinical-hub-core/conductor/canonical-migration.md), blob `5451827399f86bb99fd65a976b489829b0391caa`; also compared the older standalone source.
- [RIMS reusable source](https://github.com/edithatogo/careops-rims/blob/main/README.md), blob `47ed4b9df9c24edff87f3ea15f0eaeab8a958e29`, and [publication list design](https://github.com/edithatogo/careops-rims/blob/main/docs/SHAREPOINT_LIST_REGISTRY.md), blob `a2c69a7f1923da2f6a5675e3701f45989bba5d33`.
- [Research-publications DoRA activity design](https://github.com/edithatogo/research-publications/blob/main/docs/DORA_ACTIVITY_REGISTRY.md) and repository README.

GitHub metadata reports `edithatogo/ppg-workbench` archived/private, and the former `careops-ppg` address resolves to archived/public `edithatogo/PPGWorkbench`. Some requested private documentation paths returned 404; local retained documentation was used and current portable contracts were independently read under CareOps. These are path/repository findings, not proof that the native workbench is absent.

Focused clinical-registry phrase searches across the four selected GitHub repositories did not find a CQR implementation; one research result was a trial-ID test. A separate CareOps CQR search returned no result. Search limitations, archived aliases and unindexed/private material prevent an absence claim. The reusable canonical design was located; an already implemented CHHHS CQR register was not established.

## Microsoft implementation: evidence levels

| Surface | Evidence inspected | What can be claimed |
| --- | --- | --- |
| SharePoint PPG workspace | Fresh internal-browser Start Here and Guides/Tools pages, 6 November | Published navigation to catalogue, cases, evidence/drafts and monthly reports renders. Guides preserve source/local/human decisions. Rendered source/status timestamps are stale; current automation health is unconfirmed. |
| Framework Editions | Fresh internal-browser Review register, 6 November | Visible entries include published NSQHS second edition, NSQHS third-edition draft, published Stroke June 2026 and an AMC bounded PGY1 example. This is a visible list observation, not a full API census or CQR absence test. |
| External Publications | Existing schema, exact native binding in retained export and owner documentation; fresh internal-browser list navigation attempted | Native list is documented and bound. Page navigation and subsequent browser inspection timed out. No current CQR-specific key/hash search was completed; do not claim new registration, absence or duplicate-free onboarding. No alternative client bypass was used. |
| Teams | PPG `docs/teams-workspace-delivery.md`, dated delivered/accepted scope | Existing Clinical Leadership / Policy (PPG) Management tabs expose Start Here, Review Queue, Catalogue and Evidence/Templates; monthly-workflow Loop navigation is recorded. Earlier desktop observation failure was explicitly waived by the user on 17 October. No new Teams live inspection, tab or permission change in this lane. |
| PPG Power Platform | Read actual private terminal receipt and export-membership JSON, 30 October | Isolated solution PPGProductInstall20261030 v1.0.0.0 contains 32 workflows, all Stopped at terminal readback; named reporting/status runs and export hash are recorded. This does not describe all original working-site automations or their current state. |
| Clinical Hub Power Platform | Actual private 30 October reconciliation receipt plus 2 November admission result | CHHHSClinicalDirectorsMeeting v1.0.0.0 exported with eight meeting workflows and one connection-reference root. Separate correspondence/Planner admission received 403 EnvironmentAccessDenied on the exact environment. That packaging blocker does not prove the live flows are absent or block an independent SharePoint register. |
| RIMS Microsoft platform | Private project schema/platform acceptance and current product scope; GitHub source compared | Existing publication/activity register and reporting patterns have dated native evidence. No fresh RIMS native inventory or new registry deployment in this lane. Reuse keys and owners; do not infer unattended intake health or clinical-registry coverage. |
| CareOps | Local/GitHub portfolio source | Modular design and module composition, not evidence of a single deployed CareOps runtime. |

The PPG package export SHA-256 is `62eaca1f3cebfa5da618699847c277c2a158d255a8d1dbad26a576ee5da28256`. The Clinical Hub export SHA-256 is `6ee3a33986b324616a7983aa57ea328616fc1dadd47cf52a9b77aa2bbc4666b5`. Private resource bindings, actor details and mutation journals remain in their owning stores. No sign-in, authentication renewal, native write, activation or email was performed here.

## Commission source capture

Official [CQR programme page](https://www.safetyandquality.gov.au/data-and-measurement/clinical-quality-registries) and [2024 framework resource](https://www.safetyandquality.gov.au/resources/australian-framework-national-clinical-quality-registries-2024) were inspected through the internal browser. The programme links the framework and two separate technical attachments; its visible last-update date was 30 April 2026.

The original framework PDF was downloaded using the browser's file-download route and retained in this worktree's ignored `.local/clinical-registries-20261106/sources/`. SHA-256: `63726b6afdf0088da4a3b9327b0d0058a24c7c3886c1a03458a27764ea8faf1a`. `pdftotext -layout` established title/ISBN/rights, contents, page-19 voluntary-standard statement and the four consolidated checklist sections on printed pages 57–60. Full visual source inspection, supporting-attachment captures, complete requirement enumeration and native catalogue upload/readback remain implementation work.

The retained capture is evidence of download and hash, not registration in SharePoint. No PublicationKey, EditionKey, CaptureKey or FrameworkKey has been minted or accepted for this source in the native register by this lane.

## Design conclusions and next bounded result

Reuse EC for source identity/retention and AC for scoped requirements/evidence/findings. Add only the missing Registry/Participation domain records and adapters, using existing Microsoft surfaces. Link RIMS research and Clinical Hub decisions by stable references. Keep voluntary-framework alignment, actual mandatory obligations, technical delivery and human assurance separate.

Next implementation result: an exact native catalogue reconciliation and original-source capture, source-bound requirement set, and a usable register demonstration with local/external participation and traceable evidence. Resolve only the selected operation's existing catalogue write hold, native schema and access gaps; do not create a new platform or requalify unrelated modules.
