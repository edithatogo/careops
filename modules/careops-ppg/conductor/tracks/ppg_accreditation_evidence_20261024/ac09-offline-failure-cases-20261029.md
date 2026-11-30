# AC-09 offline recovery failure cases — 29 October 2026

Completed with the unchanged existing reconstruction script on Python 3.15.1,
using separate disposable copies of packaged manifests, receipts and bytes.
No original record/package was modified; no authentication or native operation occurred.

| Case | Result |
|---|---|
| Clean positive control | Exit 0; reconstruction and success receipt created |
| Required packaged file removed | Nonzero exit; missing path named in assertion; no reconstruction/success output |
| Content blob corrupted by one byte | Nonzero exit at content-hash assertion; no reconstruction/success output |
| Final extension prior-manifest hash broken | Nonzero exit at chain assertion; no reconstruction/success output |

All three failures occurred before the reconstructed directory was created.
Every case used the identical script bytes and assertions enabled. A before/after
SHA-256 inventory of all 152 files in the preserved clean-reconstruction directory
was identical. The original package and successful reconstruction remain intact.

Private evidence: `<workspace>/PPG-private/ac09-failure-cases-20261029/`.
It retains the disposable case copies, stdout/stderr, exact injected paths and
verification receipt with original package fingerprints. Receipt SHA-256:
`508f00424b573487fb06bb893733fe38d71b248486fa7483d72ea4141184cfb8`.

Failures are explicit assertion tracebacks rather than friendly validation messages;
the harness records the injected path and verifies the specific failure check.
The verifier relies on Python assertions: do not invoke it with optimization
(`-O` or `PYTHONOPTIMIZE`). These three fault cases do not establish rejection of
every possible corrupt input. Native restore, current access and complete history
remain outside this local proof. The enclosing track remains archived unfinished.
