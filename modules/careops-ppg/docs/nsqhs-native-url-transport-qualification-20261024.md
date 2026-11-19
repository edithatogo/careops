# First native Standard URL transport proof — 24 October 2026

The isolated manual Power Automate experiment retrieved the selected May 2021
NSQHS PDF through the existing OneDrive for Business connection. Its single run
succeeded. An independent SharePoint download verified all **2,794,382 bytes** and
SHA256 `f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`.
The test flow is retained **Stopped**, with its actual owner failure-alert setting
false. The staged original, all earlier source copies and the native run evidence
are preserved. This proves the selected transport path; full FS-03/04 acceptance
remains open at the boundaries below.

## Observed execution

| Check | Actual result |
|---|---|
| Identity and existing connection | Existing qualified client/account and selected connected OneDrive reference matched; no new connection or consent. |
| Destination | New source-owned empty folder; existing versioning retained, no checkout/moderation requirement. Fresh rules/subscriptions were empty and the 13 existing receiver signatures matched the inspected first-party set. |
| File-trigger effects | 30 active flows inspected in the accessible Default personal/team scope; no matching file-trigger candidates. This is scoped evidence, not an all-tenant audit. |
| Save/readback | New manual flow saved Stopped; complete graph, existing reference and creator read back exactly. Prior run history was empty. |
| Owner failure alerts | Creation returned alerts On despite the requested false value. Native UI opt-out was applied only to this new flow; subsequent API reads proved false, unchanged graph/references and zero runs before invocation. |
| First run | Fixed source key submitted once through the web form. Initial metadata probe returned the expected 404. One create-only upload action succeeded with overwrite false; one completion poll was sufficient. |
| Content | Metadata-before, content and metadata-after actions succeeded. The evaluated report matched the signed native action bodies; all 33 action records were retained. |
| Independent verification | Separately downloaded stored bytes matched the connector/report bytes and pinned original hash. Native file identity, ETag, length and version were stable across the read. |
| Retained native history | Current file-history version 1.0; no earlier version rows at this new capture. The printed source edition and capture timestamp remain separate assertions. |
| Terminal state | Exactly one successful run; flow Stopped, owner alerts false, graph and references unchanged. No catalogue promotion or checkpoint advancement. |

## Corrected preflight and observed representations

The earlier source-private preflight required every alert registration to be
absent. The inspected root registration had the complete device/WNS/AAD/root/
generated-title/expiry signature of existing file-sync behavior; the ordinary
alert manager displayed no ordinary alerts. The resumed check recognised that
specific corroborated signature, preserving the existing registration and holding
any unidentified selected-library alert. Numeric delivery value alone was not
used as a mail-safety classification. Microsoft documents WNS as part of
[OneDrive sync](https://learn.microsoft.com/en-us/sharepoint/sync-process).

Two runtime representation details were retained explicitly. The saved action
definition uses retry-policy type `none`; the evaluated native input reports
`None`. Some JSON run-artifact endpoints omit a UTF-8 BOM counted by their native
content-size/MD5 metadata. The exact HTTP bytes were preserved; reconstructing
only that BOM matched both recorded size and MD5. This framing observation applies
to those JSON artifacts, never to PDF bytes. The original PDF SHA256 was computed
from unchanged independently downloaded bytes.

## Remaining acceptance

- Native SHA256 calculation and full representation/final-URL/redirect
  observability are unqualified; independent CLI verification supplies this proof.
- Durable cross-run claims, overlap, changed-source handling, unchanged replay and
  uncertain asynchronous-write recovery remain to be qualified. This graph's
  accepted experiment scope was one invocation; it was not submitted again.
- Catalogue publication/edition association, promotion and persistence belong to
  the agreed FS/EC consumer contract. The staging copy creates no publication
  identity, source-register update, clinical decision or accepted baseline.
- Selected HTML/RSS/sitemap operation, full cohort accounting and supported web
  recovery remain separate core tasks. No schedule or incoming-email adapter was
  enabled by this test.

Private originals, native definitions/bindings, intents, actual run/action records,
signed-artifact receipts, independent downloads and screenshot are retained under
`.local/url-acquisition-native-resume-20261024/`. The terminal combined receipt is
`native-transport-qualification.json`; the CLI-only byte receipt is
`independent-byte-verification.json`. Preserve their different evidence scopes.
