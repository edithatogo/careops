# careops-sim composition track

- [Specification](spec.md)
- [Plan](plan.md)
- [Metadata](metadata.json)
- [Suite order](../../suite-delivery.md#module-carryover-order--18-october-2026)

20 October 2026: pending simulation composition and offline fiscal exchange
requirements are incorporated in the specification and SIM3.3–SIM3.4. No
implementation acceptance or source pin promotion is recorded.

Planning validation at base `afc476ca0d8619fe4a71f96621d5901b73daacc9`:
`pwsh -NoProfile -File harness/Test-Harness.ps1`,
`pwsh -NoProfile -File portfolio-scripts/Test-Portfolio.ps1`, and
`python3 portfolio-scripts/validate_public_source.py` passed.
These checks verify source/planning boundaries, not module runtime or deployment.
