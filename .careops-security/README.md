# Privacy protection

## Approved public destination and guarded CLI route

The owner confirmed public CareOps hosting on 3 December 2026. The separate
`destination-policy.json` binds the approved repository, host and visibility.
The legacy destination fields in `presidio-policy.json` are retained solely
to preserve the exact detector-policy bytes and existing finding/rejection
bindings; runtime destination authorisation reads the separate control and
checks its identity against that detector policy. Missing or inconsistent
destination metadata refuses the scan or transfer.

Local transfers still require the installed managed pre-push guard. After
receiving this change, use the existing managed installer to update its
immutable snapshot; do not alter the hook path. The local installer and CI
retain the same detectors, model fingerprint, limits and exact reviews.

Use the CLI for repository work, as specified in [AGENTS.md](../AGENTS.md).
Review exact bytes, file paths, base and destination before transfer. Do not
use direct API or connector writes to avoid a refused local guard. Use normal
protected PR checks; the hosted privacy job runs on a disposable GitHub runner.

On a protected public `main` push, the host can recognize one narrow form of
attribution. It verifies the exact GitHub-signed single-parent squash message
and the merged PR, then checks that the email is both a GitHub no-reply address
for an associated public author and that author's exact email in the public PR
commits. Only that email span in the final `Co-authored-by:` block is accepted;
the rest of the message and every other selected object remain subject to the
scanner. This proof is constructed in memory from unauthenticated, read-only
GitHub metadata; the workflow gets no new token permissions.
Missing or inconsistent proof leaves the finding in place. Local pushes, PR
checks, manual scans, and source files do not receive this treatment.
Repository access and disclosure remain subject to the owner's current policy.


The legacy privacy gate uses Python 3.15.1 standard library and Gitleaks 8.30.1.
The managed pre-push chain also requires the locked offline Presidio runtime and
the exact qualified model. A scan never downloads a model or calls a PII service.
CI uses read-only permissions, SHA-pinned actions, a hash-verified scanner and no
cross-repository credentials. It uploads no scan reports or source artifacts.
The dependency gate selects active lockfiles and hash-locked requirements text
files, and refuses incomplete scans or a failed vulnerability positive control.

Create a separate local environment with
`uv venv --python 3.15.1 .venv-careops-privacy`, verify its actual version with
`.venv-careops-privacy/bin/python --version`, then run
`sh .careops-security/install.sh` for a standalone setup. An already registered
managed checkout updates its existing chain with the qualified repo-local
`.venv-careops-privacy-hooks/bin/python -I .careops-security/install_managed.py`;
the installer refuses unknown ownership or non-additive legacy reviews. Keep
the required CI check `Privacy and secrets` alongside the pre-transfer gate.
The pre-push hook audits exact outgoing commit ranges and their content;
a new remote ref includes its full ancestry.
Outgoing text is selected across every relevant commit and scanned in bounded
batches using the existing per-batch size and item limits. Every distinct
selected identity must pass; an oversized item, missing model, failed batch or
incomplete selection still blocks the whole push. The legacy hook and document
and binary reviews run after the complete text scan, as before. Before transfer,
the guard rechecks the approved visibility, URL rewriting and the advertised tips
whose already-remote history was excluded from the scan.
The retained legacy audit has a bounded two-hour timeout; a timeout blocks the
push and is never treated as a completed scan.
Legacy findings deliberately block pushing until resolved or specifically reviewed.
The pre-push scan and CI share `gitleaks-reviewed.ignore`: exact historical
commit/path/rule/line fingerprints only; inline exemptions remain disabled.

For the standalone pre-commit hook, `gitleaks-reviewed-staged.json` records only
individually inspected staged findings. The entire staged diff is still scanned
with the qualified Gitleaks version, the exact staged configuration and inline
exemptions disabled. A review matches a specific file-content SHA-256, rule and
complete line/column span. Changed bytes or scanner configuration, an additional
finding, an incomplete scan or an index change block the commit. The control is
read from the staged bytes; unstaged edits cannot approve a finding. Staged
reviews do not approve historical commits for pre-push or CI.
For a registered checkout of the qualified managed chain, the installer can
enable this staged check with `--enable-staged-reviews`. It verifies and preserves
the existing dispatcher, prior hooks and historical scans, records the scoped
checkout and hashes, and refuses unknown or concurrently changed installations.
Other registered checkouts retain their existing staged scan until explicitly
enabled. Reinstall after changing a reviewed staged blob or its review control.

Pre-commit inspects staged bytes, preserving partial staging. CI scans changed
files and intermediate commit blobs against the PR/push base, validates the entire tracked-file inventory and
scans full Git history for secrets. Manual dispatch audits all tracked content.
Run the full local privacy audit with
`.venv-careops-privacy/bin/python -I .careops-security/check.py --all`.
Submodules require their own gate; gitlinks are not recursively inspected.

`PUBLIC_SOURCE_FILES.json` remains authoritative where present. Otherwise
`inventory.json` records the initial tracked paths as a continuity baseline,
not a privacy approval of legacy content. Add/remove exact paths when changing
source; review inventory changes with the code. Staging an inventory update
cannot approve sensitive text or credential files.

The scanner rejects organisation health email addresses, private workstation
paths, labelled numeric clinical record identifiers, private keys and common credential
filenames. Private export/auth/cache directories are refused even when their paths
are added to the inventory. It requires review for documents, archives, images and other binary
files, and refuses files above 5 MiB. It logs rules and escaped paths only.
These patterns do not identify every name, person, health record or confidential
fact. Fictional text and structured CSV/JSON still require ordinary review.

Before adding a document or binary, inspect its contents and metadata locally,
including comments, tracked edits, hidden sheets and embedded objects. Record an
exact path, SHA-256 and substantive review reason under `reviewedArtifacts` in
`policy.json`. A changed byte requires renewed review. No legacy artifacts are
automatically approved. Large files need a separately reviewed policy change.
No document parsers execute on untrusted attachments in this baseline.

For a solo developer, require passing CI without a mandatory second reviewer;
keep force pushes/deletion blocked and an owner recovery route. Prefer passkeys
or hardware-backed MFA, narrowly scoped expiring tokens, OIDC for supported CI
deployments, and short artifact retention. Review collaborator/app access and
workflow changes. Keep real exports, auth state and private receipts outside Git.
An exposed credential needs revocation/rotation; private visibility and history
cleanup cannot retract copies already downloaded.

The directory-local Git attributes retain LF for text and detect binaries, so
Windows checkout preserves the exact qualified helper bytes and checksums.

The profile-path guard also checks Windows drive paths, including spaced names, bare roots and JSON-escaped forms. Use portable/private-home placeholders in reusable documentation. Fictional regression cases verify both rejection and ordinary system-path acceptance.

The offline Presidio gate reads fixed exact-review files:
`presidio-reviewed-findings.json`, `presidio-reviewed-costing.json` and
`presidio-reviewed-decisions.json`, `presidio-reviewed-rims.json` and
`presidio-reviewed-observatory.json` and `presidio-reviewed-registry.json`.
Each of the last two files has one additional bounded file's storage for exact
receipts. The original files retain their combined storage limit. These partitions keep each control below the
unchanged file-size limit; their names grant no module-wide exemption. Every
approval retains its policy, source identity, content hash, entity, span and value
hash. Missing or malformed controls fail closed. Free-text review explanations
remain scanned; source context and any private evidence must be reviewed before
adding an exact approval.

Within those fully validated controls, a long PERSON span may join fixed
digest keys, their opaque 64-character digests and typed offsets across commas
and whitespace.
That typed metadata is handled structurally. It cannot cross into a review
explanation, reviewer text, another object, an escaped string or another path;
other entity types retain their existing checks. The model and detector policy
are unchanged. A bounded cache reuses only identical control text and policy.

`presidio-rejected-source.json` binds confirmed private source preimages to exact
identities and content hashes. These retired blobs are refused even if an older
technical finding had an allowance. The source and prior review records remain
in private recovery evidence; this control never approves a replacement blob.
