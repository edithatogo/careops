# Shared CI/CD contract

The [Conductor programme](../conductor/tracks/suite_ci_delivery_20261018/index.md)
and [rollout matrix](../portfolio/ci-rollout.json) retain the full suite scope.
Module-specific tests and independently usable source remain mandatory. Shared CI
is a source-delivery dependency, not a runtime service or native acceptance claim.

## Immutable adoption

Call `.github/workflows/reusable-source-security.yml` from this public repository
at an exact qualified commit. Supply the same commit in `policy-revision` so the
hash-locked policy tools come from that reviewed revision. The job validates the
input against GitHub's called-workflow identity before checkout, refusing mismatches
or missing identity. It reads the documented job identity through JSON to remain
compatible with actionlint's older context type definitions; no audit is suppressed.
This route targets GitHub.com, not GitHub Enterprise Server. The workflow scans the
caller's full Git history, requires immutable action/workflow references and runs
checksum-verified actionlint and hash-locked zizmor. It has contents-read permission,
no inherited secrets, no private submodule checkout and no deployment action.
Callers with requirements-ci.txt must commit a matching requirements-ci.lock; the shared job rejects stale exact declarations before installing policy tools. Callers without this declaration format retain their own dependency gates.
Keep existing native/source tests; this workflow does not replace them. Qualify
the shared revision in each consumer before making its named check required.

The parent qualifies an immutable candidate commit through its own caller.
Cross-repository consumers must pin both references to the accepted policy SHA.
The new GitHub `$/` self-reference syntax is not yet accepted by actionlint 1.7.12;
use an immutable remote commit while retaining both linters, rather than suppressing
a check.
Use one dependency updater per ecosystem; keep action commits immutable as new
versions advance. Resolve annotated tags through their commit objects first.
A different tag-object ID is not a different source commit.

## Lock generation and promotion

`Regenerate CI lock candidate` automatically resolves the declared exact CI pins,
regenerates the hash lock and inventory, installs/tests it and uploads the lock,
inventory, patch and exact-version/digest receipt. It is read-only: the existing
source owner applies the generated patch to the update PR; the declared-versus-lock
regression stays required. This works on untrusted PRs without granting write
permissions or executing PR code in `pull_request_target`. Successful regeneration
is not promotion; every current-head check must pass after the generated changes
are committed, before normal protected merge. Automation of proposal application
must retain this boundary and is tracked separately in the programme.

The reproducible local equivalent uses the verified repo-local Python 3.15.1
environment and qualified uv 0.13.1:

```bash
.local/ci-env/bin/python portfolio-scripts/ci_delivery.py lock --output requirements-ci.lock --receipt .local/ci-lock.json
.local/ci-env/bin/python portfolio-scripts/inventory_dependencies.py --root . > portfolio/dependency-inventory.json
```

## Development canaries

The scheduled/manual development workflow resolves newest compatible CI tools,
allowing prereleases, into a separate hashed candidate lock and records every
resolved version. It installs that candidate and runs affected tests, lint and
audit under the verified repo-local Python 3.15.1 environment. The Clinical Hub
dependency candidate follows the same exact Python pin. Dynamic CPython preview
discovery and execution were removed; changing the project runtime now requires
an explicit pin, lock, CI and setup-instruction update with its own qualification.
Runtime-preview receipt parsers and synthetic version cases remain test fixtures,
not active runtime jobs. No working lock, native object, connection or credential
is changed. Schedule/manual tool candidates stay separate from required release
checks. Promotion is an explicit source PR with exact versions, affected tests
and rollback to the previous qualified lock.

## Hosted outcomes

Use `ci_delivery.py classify --input <private-run-receipt.json> --output .local/run-outcome.json` with the exact
run, jobs and annotations obtained from GitHub. Retain run/head identity in the
private receipt; do not echo account-related annotations or job names into public logs. Pending,
passed, executed failure, billing-blocked, cancelled, skipped and unverified states
are distinct. Mixed executed failures and billing annotations remain visible.
A billing refusal before execution is not a tested failure or a pass; a local
result cannot substitute for hosted checks. A green generic job does not prove
that a module's domain tests, native operation or operational acceptance occurred.

## Protected merge verification

Use one private receipt for the current PR head, base, tested tree and links
to all successful required checks. Before confirming a squash merge, inspect
its final title, body and generated attribution trailers against the publication
policy; a PR scan cannot cover a commit message that does not exist yet. After
merging, add the merged commit, parent and tree to the receipt.

Reuse tree-bound results when the tested and merged trees match and the other
check inputs agree. Rerun checks for changed inputs. Run checks that depend on
the new commit or its history on the actual merged range. Add post-merge
GitHub outcomes to the receipt using `ci_delivery.py classify`.

## Compatibility and release requirements

Cross-module tests must exercise actual selected optional interfaces: provider
absence and version incompatibility, source-qualified identity, stale/missing
input, duplicate retry and preservation of owner edits. Do not assert integration
from a catalogue row or invent a shared authoritative business table. No tenant
writes are needed for fictional contract tests.

For real independently useful release packages, build once from a qualified SHA,
record file/package digests, emit an SBOM matching those actual contents and attach
GitHub build/SBOM attestations using job-scoped federated permissions. Download and
verify the artifact and attestation against expected repository/workflow identity.
Private contents and evidence stay private. Retain existing managed Power Platform
build/check steps where applicable and qualify deployment separately. Templates
or an attestation-producing workflow alone do not close a release gate.

Before adding private-repository attestation jobs, verify repository ownership and
service eligibility. GitHub private artifact attestations require Enterprise
Cloud; enterprise repositories are organization-owned. Private personal-account
repositories cannot qualify this route under current ownership. Actions billing
recovery is independent and does not enable private signing. Keep actual package
hashes/SBOMs and source tests useful while recording signing as unavailable; they
do not substitute for signatures. A supported alternative or organization transfer
requires separate selection. No purchase, transfer, visibility change, public
transparency submission or new signing credentials are implied by this contract.
See [attestation availability](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)
and [enterprise ownership](https://docs.github.com/en/enterprise-cloud@latest/admin/concepts/enterprise-fundamentals/enterprise-accounts).

## Safe rollout and recovery

Keep stronger existing controls. Establish exact check names through successful
current-head runs before enforcing them. Do not weaken checks or use admin bypass
to get a green merge. Revert the adopter's shared-workflow/tooling reference and
lock as one reviewed change if an update fails. The programme records every
module's adopted revision, tests, canary, package/attestation and protection
readback; absent evidence remains incomplete. Do not change billing, consent,
licensing or tenant settings to obtain CI success.

## Incidents standalone source package

`Attested standalone source release` builds the integrated Incidents module once
from reviewed files in the committed public inventory, including its licence and
standalone instructions. It does not package private history, data, working-tree
edits or untracked exports. Tar/gzip metadata and SPDX timestamps derive from the
source commit so repeated builds of that commit are reproducible. Existing output
files are refused. This is a source release, not a managed deployment or native
Power BI acceptance.

The build emits a package, SPDX 2.3 SBOM with per-file SHA256/SHA1 and the package
verification code, SHA256SUMS and a source receipt. The official SPDX schema is
frozen by upstream commit and SHA256. SHA1 is used only for SPDX's specified
verification algorithm; release integrity uses SHA256. All package bytes and SBOM
content are tested together. No third-party runtime library is distributed in
this standard-library staging module; PowerShell/Power BI remain prerequisites.

Only the canonical protected main branch can attest the package. Job-scoped
GitHub OIDC produces build and SBOM attestations; there is no tenant credential,
registry push or environment deployment. Verification binds the package to the
repository, source ref and signer workflow and rejects self-hosted signing.
The candidate artifact retains package/SBOM/digests and any completed attestation
proof even when a qualification step fails. A retained candidate is verified only
when its exact workflow and verification receipts pass. Downloaded artifacts must
be independently verified again; a successful upload alone is not release proof.

The SPDX2.3 attestation predicate is `https://spdx.dev/Document/v2.3`; the
unversioned Document URI does not match the SDK's signed payload. Verification
also binds both source and signer commit digests to the exact build SHA. Preserve
bundles before verification so failed verification remains independently auditable.

Required source CI also compares exact declared tool versions with the committed
lock. Automatic regeneration retains repair artifacts but refuses uncommitted
lock/inventory changes. A generated working-tree install cannot qualify a stale
source commit. The parent security workflow now calls the common baseline once;
duplicate secret/workflow jobs and the separate caller are removed. Existing
required context `security / Shared source security` is preserved. The Security
gate still refuses any failed, skipped or cancelled required child.

## ZIP-family artifact inventories

`portfolio-scripts/artifact_sbom.py` inventories the actual managed solution ZIP,
wheel or other ZIP-family package without extracting or executing it. Supply the
qualified source commit and its recorded commit timestamp; preserve an existing
SBOM by choosing a new output revision. The SPDX 2.3 inventory includes every file's
SHA256 and SHA1, the archive SHA256 and package verification code. It refuses
duplicate identities, traversal/absolute paths, links, encryption and oversized or
empty archives. Binary content is included. Licence fields remain NOASSERTION
unless independently established. Unbundled resolved dependencies require their
own lock-derived inventory; this helper does not claim native acceptance. Sign
and independently verify the exact package/SBOM pair through the release workflow.

A historical release manifest and receipt remain an immutable pair. A newer
optional source gitlink requires its own exact reviewed publication and
compatibility pins; it does not rewrite the prior release. For Approve, the
public runtime qualification verifies all three release-facing schemas against
the historical source bytes and recorded SHA256s, then exercises the actual
Process consumer. That qualifies this source boundary, while the disabled
Approve emitter and native integration remain unqualified.


## Dependency and distribution failures

Distinguish an unavailable release from a distribution manifest that has not yet
listed its existing asset. Clinical Hub PR23 qualified uv0.13.5 through its official
Linux x86_64 release after setup-uv's default mirror manifest omitted that version.
An alternative installer must retain the selected exact version, expected platform,
reviewed archive digest, bounded selected binaries and executable-version check.
Verify the digest before extraction/execution; a matching version label alone is
insufficient. Do not turn a missing manifest entry into an unverified installer,
a floating download or a silent downgrade. Keep the normal review/check gates and
record which route actually ran. This is a source-tool distribution remedy, not
an authentication-provider fallback or a new native deployment route.

A greatest-version canary can also be blocked by an unused direct dependency's
peer constraints. Costing PR9 removed an unimported React-through-18 dependency;
its retained dependency identities did not change, both baseline builds/audits
passed, and the new candidate graphs then resolved, audited and built. Establish
actual usage and lock impact before pruning. Do not use force/legacy peer bypasses
to label an incompatible graph qualified. Preserve old failure receipts and exact
new candidate hashes. Install/audit/build qualification remains separate from
browser behaviour and promotion. The current baseline's native-config-loader
builds also verify the ESM alias change without suppressing Vite warnings.


When adding a custom updater to a repository that already uses Dependabot,
restrict Renovate's enabledManagers to the intended custom manager unless an
explicit ecosystem handover is selected. A new customManagers entry does not
disable default managers. PPG retains Dependabot for Actions and uses Renovate
only for its uv-version regex. Check actual extraction with a credential-free
local run: exactly the intended manager/dependency must remain. Release lookup
may require authenticated hosted execution; extraction alone is not a successful
lookup or update proposal. Preserve pinned digest verification and disabled
auto-merge when proposals change only the version.


CareOps parent ownership is likewise explicit: Dependabot owns GitHub Actions and
parent Python requirements, retaining exclusions for optional child repositories.
Renovate disables only github-actions and pip_requirements; other discovery
managers and the immutable development preset stay available. The isolated daily
candidate workflow remains the development-version qualification route. No
updater can promote its candidate automatically. Before handing an ecosystem to
another bot, verify extraction, child exclusions and the locked dependency path;
do not leave two bots proposing the same update or disable unrelated discovery.

### Installed CI dependency inventory

The parent `Installed CI dependency inventory` workflow submits the actual
hash-locked CI environment only from `main`, using a job-scoped repository token.
It verifies the selected repository-local interpreter and complete installed
package/version set before preparing a sanitized dependency snapshot. Raw
`pip inspect` data, which includes local installation paths, is not retained as
an artifact or submitted. Submission performs no automatic retry; a successful
server receipt followed by incomplete graph readback requires reconciliation of
that accepted submission before another write.

The retained API receipt identifies the submitted source revision. The current
SBOM readback must contain every submitted package URL and version; it does not
prove historical per-commit graph storage, selected extras, transitive edges or
runtime scope. Those properties remain outside this installed-tooling inventory
contract. Existing frozen-graph consumers keep their separate qualification gate.
No repository security settings, credentials or notification preferences change.

## Source package verification and private candidate retention

Process, Approve, PPG, Finance, Costing and Decisions use their existing read-only
package build and verification jobs on PRs and on public main. Run summaries retain
source-bound digests or byte-verification receipts, not candidate archives. Public
main does not request write permissions for private retention or attestation jobs,
upload packages, or prove signed release or native deployment qualification.

The private path remains limited to the canonical repository, its protected main
branch and a push or explicit workflow dispatch. Both the event metadata and the live
repository check must confirm private visibility before a candidate is retained.
That path builds once and retains only the declared assets as a private draft.
Candidate identifiers include the immutable source, run and attempt; existing assets
are never overwritten. No new private destination is configured; a different target
requires separate approval and qualification. Actions artifact quota refusal is
a retention failure, never a successful upload.

The signing job downloads that run's candidate through the declared job output,
independently compares actual archive/file hashes with the source-bound inventory,
and verifies build and inventory attestations against exact main/source/workflow
identities. It retains attempt-specific signature/verification evidence beside
the candidate, including partial evidence after failure. A draft candidate is not
a published or verified release until all of its qualification receipts pass.
No release publication, tenant operation, activation or email send is implied.

Small synthetic M365 source-parity receipts and cross-module compatibility results
are retained in run summaries; the corresponding source remains committed and
rebuildable. This replaces quota-dependent receipt transport, not their meaningful
tests or a native deployment gate. Other module delivery contracts are unchanged.

## Private source-candidate and signed-release qualification

On 6 November 2026, GitHub rejected native attestation creation for this user-owned
private repository. Private draft retention, native asset digests, independent
archive/file inventory checks and source-bound records are available and qualified.
These establish source-candidate byte acceptance. They do not provide a signature
or satisfy formal signed-release qualification.

Automatic delivery on eligible private main builds the package once, downloads
it independently, compares every archive/file hash and source identity, checks native release-asset
digests, and retains an explicit byte-verification receipt. That receipt records
nativeAttestationExecuted=false, signedReleaseQualified=false and
nativeDeploymentQualified=false. Drafts remain private and unpublished.

The original signing and exact source/workflow signature verification remain in
the explicit main-only native-attestation qualification path, requested through
workflow_dispatch. Its default is Off. Formal signed-release qualification stays
blocked until the service supports the private target and that complete gate
actually passes. A source migration or successful byte receipt cannot waive it.
No visibility change, purchase, alternate signing service or public metadata
upload is authorised by this separation.


## EF-00 source-only executed-step verification (11 November 2026)

`portfolio-scripts/frontier_ci_evidence.py` validates a **locally supplied**, sanitized JSON snapshot of the exact head, required check names, check outcomes, job steps and optional annotations. It requires evidence of executed successful steps and refuses missing, duplicated, skipped, stale, billing-blocked or partially executed required checks. Annotation text and test logs are **never** reproduced in the output. A success classification is `passed-executed`, not a merge permission.

Use `python portfolio-scripts/frontier_ci_evidence.py --input .local/current-ci-snapshot.json` in an approved local runtime. A separate read-only collector must obtain the facts from GitHub and prove their provenance; synthetic fixture JSON does not qualify a real check. Native branch protection, approved review, candidate/base SHA, exact hosted check runs and receiving-main checks remain controlling. The related `engineering_frontier.py checks` compatibility entrypoint also requires evidence of actual executed steps and retains its timestamp requirement. See [EF-00 Conductor programme](../conductor/tracks/engineering_frontier_20261111/index.md).

The local classifier was exercised with 11 synthetic cases on Python 3.13.5, not the required release-runtime pin. No normal merge gate, private-host billing restriction, signed-release or Power Platform native qualification is changed by this source addition.
