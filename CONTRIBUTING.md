# Contributing

## Setup and development

Clone this repository and follow the Python virtual-environment and
dependency installation commands in [README.md](README.md#installation-and-development).
Use a focused branch with a short descriptive name such as
`feat/community-bootstrap` or `fix/issue-form-validation`. Read
[AGENTS.md](AGENTS.md) and the relevant [Conductor track](conductor/tracks.md)
before changing a policy contract.

Keep authoritative declarations in `profiles/`; put executable policy logic in
`scripts/`, behavioral fixtures in `tests/`, and adoption guidance in `docs/`.
Preserve existing formatting and local repository extensions. Describe an
observable counterexample before changing validation logic, then add the
smallest useful test proving the intended behavior.

## Validation

Run the repository's checks from its root:

```sh
python -m unittest discover -s tests -v
```

For community/bootstrap changes, validate both local overrides and public
account inheritance using the [snapshot audit](docs/community-bootstrap-standard.md#snapshot-audit-and-evidence).
Record the input commits only for clean, exact snapshots; edited candidates
must be labelled as candidates. A structural audit does not prove hosted
automation or provider activation.

## Pull requests and review

Explain the problem, resulting behavior, related issue, test evidence and any
compatibility or rollout risk. Update documentation when a contract changes.
Keep changes scoped, reconcile a moving base before integration, and preserve
work owned by concurrent pull requests.

Human approval is not required for this solo-maintainer estate. Required
automated checks, applicable security findings and independently reviewed
behavioral concerns must be resolved before merging. Do not add CODEOWNERS
approval requirements or introduce a second-maintainer dependency. A passing
test on an earlier commit does not qualify a changed head.

Lifecycle, licence, publication and canonicalisation decisions remain
`review_required` until supported by evidence. Opening or merging a source
pull request does not complete estate deployment.

## Security and community conduct

Use the private reporting route in [SECURITY.md](SECURITY.md) for vulnerabilities.
Use [SUPPORT.md](SUPPORT.md) for help, and follow
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) in project spaces.
