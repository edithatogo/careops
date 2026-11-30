# Working Microsoft authentication routes

Reconciled with RIMS and the canonical Clinical Hub module on 25 October 2026.
Use the shared `microsoft-365-auth` skill's
[workload recovery recipes](<workspace>/.codex/skills/microsoft-365-auth/references/vscode-workload-recovery.md)
before starting login. They contain the extension PAC command, M365 callback
correction, current help/version observations and retained cross-repository proof.
This page maps those recipes to PPG's existing private evidence and limitations.

## Existing PPG route

SharePoint/Graph and qualified Flow management reads use the saved **M365 CLI
Agents Toolkit client**, browser auth, with account/app/tenant/connection pins
from existing private bindings. The app is the Toolkit public client
`7ea7c24c-b1f6-4a20-9d11-9ae12e9e7ac0`, not the generic VS Code Microsoft provider.
No VS Code/browser credential store is read or copied into the CLI.

The initial qualified method and result are
`.local/autofill/login-msal-interactive.mjs` and
`.local/autofill/toolkit-msal-auth-success.json`. The installed CLI's own MSAL
client performed authorization-code/PKCE login with `responseMode: 'form_post'`;
the saved connection and exact SharePoint read succeeded. RIMS subsequently
reused this callback correction for its personal-site resource. Stock browser
AADSTS70007 and device-code failures did not invalidate this supported method.

For expiry, reuse the existing guarded resource-specific renewal adapter:

- Default Graph: `.local/expanded-source-import-20261023/renewal-graph-default/renew.mjs`.
- SharePoint: `.local/cloud-observation-20261024/renewal-20261025/renew.mjs`.
- Identity checking: maintained pure helper
  [`validate_renewal_identity.mjs`](../tools/lifecycle/validate_renewal_identity.mjs).

These are evidence pointers, not instructions to rerun an old private operation.
Resolve current binding, renewal ownership and an unused private evidence path;
never reuse an old sign-in URL. Keep the saved client and resource, initialize
the quiet request logger before SDK use, require a nonempty unexpired result and
exact identity, and let normal `Auth.ensureAccessToken` persist it. A missing
logger previously became an empty400; null SDK account metadata needs validated
SDK ID claims, not invented identity. Do not edit installed SDK or cache files.

Prefer eligible same-client silent acquisition before interaction. The CLI
`status` command ensures default Graph: a timeout or Graph expiry is separate
from a successful exact SharePoint or Flow read. After renewal, verify the
originally affected exact target. Preserve the full mutation preflight/recovery
requirements when resuming work; authentication alone does not clear them.

## PAC and VS Code

For PAC workloads use the Power Platform extension's bundled executable and
ordinary interactive `auth create --environment <saved-exact-environment>
--name <recorded-recovery-profile>`, followed by exact `org who`. RIMS retained
successful extension and direct-terminal receipts. Native VS Code window control
is optional; running unrelated login commands inside its terminal is insufficient.
Preserve shared profile selection and don't force device code or use password
arguments. PAC does not authenticate FlowAgent or the M365 CLI.

## Correct scope of the 25 October blocker

The Azure CLI device-code attempt used by FlowAgent was denied with AADSTS53003;
the response also reported an unregistered device. This does not establish that
all clients are denied or that registering the device is the only remedy. The
same increment already retained successful same-client SharePoint principal and
exact Flow management GETs. See [continuation evidence](lifecycle-continuation-20261025.md).

FlowAgent's configured Azure/MSAL provider does not support a token bridge from
VS Code. Keep its failed attempt closed. Use an independently qualified supported
route within its recorded scope; do not cycle app IDs to defeat the denied
operation. Management GET success does not prove Logic Flows connector discovery,
API Hub invocation or native Run access. The retained Default connector-metadata
HTTP401 and earlier client/resource AADSTS65002 remain separate runtime holds.
No new runtime URL, invocation, consent or native write is qualified by this
documentation. Full lifecycle acceptance remains incomplete.

## Runtime use of the verified route — 25 October

The lifecycle continuation reused this saved client's supported silent acquisition
and SDK identity validation. Exact SharePoint and Flow management reads returned
HTTP200, with no interactive login or profile/cache reset. The authenticated
in-app browser then submitted the A fictional consultation request first/replay;
both terminal runs and independent event/action readbacks qualified. The isolated
flow was restored and stopped after a later browser interaction failure. See
[the scoped qualification checkpoint](lifecycle-continuation-20261025.md#verified-client-resumption-and-a-request-qualification).
This is evidence for those operations; it does not qualify the separate denied
FlowAgent provider, Logic Flows discovery or API Hub invocation.
