# Complete retained-edition sample and resumable batches — 24 October 2026

One **real retained-edition technical assessment** now has a validated packet,
native save/readback, zero-write replay and working native navigation in an
explicitly isolated sample list. Production catalogue completion remains **0/987**.
The track remains in progress; the isolated result does not satisfy that gate.

## Reconciliation and ownership

Fresh complete CLI reads matched all 987 catalogue identities, 987 production
assessment rows, 18 relationships and 17 annotations. The source workbook still
matches its retained version/identity/length/timestamp pins. Final reads after the
sample work prove those original item payloads unchanged. Existing annotations,
Proposed links, human state, source membership and native histories were preserved.

Reuse the latest evidence partition: 865 cases await assessment, 100 lack qualified
text/resolved identity and 22 are edition-held. Those are evidence states, not
completed assessments. The existing writer retains production assessment and
relationship objects, native updates and the importer-owned membership alias.

Both production and the earlier recovery assessment list have an existing webhook
subscription and its receivers. Their guards remain closed; no subscription was
disabled and no existing row was changed. Microsoft's [webhook overview](https://learn.microsoft.com/en-us/sharepoint/dev/apis/webhooks/overview-sharepoint-webhooks)
explains that client state is opaque and notifications can drive downstream
processing; its hostname/label alone does not establish this subscription's effects.

The new, uniquely named sample list uses the **existing assessment schema and
writers**. Empty subscriptions, receivers and rules plus native versioning were
verified before its writes. It contains one copied existing subject identity,
labelled `ISOLATED SAMPLE`, rather than a new catalogue identity. Other writers'
lists, flows, bindings, journals and prior recovery targets were untouched.

## Completed sample

The full two-page source was read in extracted text and visually checked against
both original PDF pages. Original/text hashes, retained edition, reference section,
operative instructions, governance/handoffs and possible contradictions were
recorded. The complete catalogue/relationship snapshots were pinned. Related
same-topic documents were inspected for scope/route differences rather than
joined merely because their titles overlap.

No local PPG-to-PPG relationship was identified within this recorded scope. External
bibliography and a generic standards heading were retained as limitations, without
inventing external or local endpoints. This is a scoped source/relationship result,
not a clinical-content review, proof of current authority or universal absence of
dependencies. Historical review/validity assertions remain separate.

The existing `ppg_completed_relationship_assessment` validator accepted the packet.
It was recompiled against the exact isolated native preimage and saved through
`complete-assessment-cli.mjs`: one ETag-bound merge, full after-image readback, then
zero mutation sends on replay. The original production packet stays prepared and
unapplied. No email, schedule, flow or clinical status was activated.

Native web verification showed `Assessed with no finding`, completion Yes and
current authority No. Its links opened the exact existing catalogue identity and
the retained original PDF. An independent native download matched all 129,322
original bytes and their hash with stable file metadata. Access proof is for the
actual existing operator account only.

## Resumable expansion

`scripts/ppg_relationship_assessment_batch.py` wraps the existing validator; it
cannot generate a review, select documents, save native records or infer clinical
acceptance. Each invocation accepts one to 25 **explicitly supplied reviewed
packets** and preserves every comparison-catalogue identity in its output.

It binds source bytes, text bytes, the native preimage, review packet and both
comparison snapshots. An unchanged prepared case is reused. Changed snapshots,
preimages, reviewed bytes or altered transition checkpoints refuse resume.
Incomplete review stays blocked. Its preparation counts never become native
completion counts; unselected identities remain pending. Fresh native preimage,
ETag, effects/readback and the existing completion writer are still required.

| Preparation state | Batch 1 | Batch 2 |
|---|---:|---:|
| Prepared | 1 | 1 |
| Blocked among selected cases | 0 | 2 |
| Not yet in a prepared/blocked batch | 986 | 984 |
| Accounted identities | 987 | 987 |
| Production native completions | 0 | 0 |

Batch 2 retains the completed preparation and adds two attributable partial
source readings. Shortened named local citations and an incoming reference found
in a related document were absent from the literal scanner's output. Those cases
remain blocked for exact endpoint/edition review and saved findings. They are not
no-finding results. Both batch preparation replays reproduced their outputs
exactly. The 984 pending batch identities include independent source/edition holds;
this table does not replace the 865/100/22 evidence partition.

Run with actual repo-local Python 3.15.1:

```sh
.venv/bin/python -m scripts.ppg_relationship_assessment_batch \
  --catalogue PRIVATE_CATALOGUE.json --relationships PRIVATE_RELATIONSHIPS.json \
  --cases PRIVATE_EXPLICIT_CASE_PATHS.json --previous PRIVATE_PRIOR_BATCH.json \
  --output NEW_PRIVATE_BATCH.json
```

Omit `--previous` for the first batch. Each cases entry names `base`, `packet`,
`original` and `text` paths. Output is exclusive and mode 0600 from creation. Keep
all inputs/outputs private. Unselected cached preparations are dated checkpoints,
not fresh verification of source bytes; reselect/revalidate before native use.

## Replay, recovery and limits

Two native business versions of the isolated sample were downloaded and compared
field by field: its progress preimage and completed after-image. A local recovery
ZIP of those downloaded records/history, packet, snapshots, source and inspection
text was reopened with exact membership/hash checks. Reconstruction reproduced the
validated transition exactly. This is **local reconstruction**, not a new native
restore or recreated original audit stamps. The earlier full native-history
reconstruction remains separately qualified under [CR-07](relationship-maintenance-recovery.md).

Private evidence root: `.local/relationship-complete-batch-20261024/`; terminal
`final-proof.json`, native sample `sample-save/` and `sample-replay/`,
`source-native-proof.json`, `sample-history-download.json`, `sample-recovery.zip`,
`batch-01.json`, `batch-02.json`, and final production snapshots retain the details.
The sample navigation screenshot is `native-sample.png`.

Four new batch tests plus ten existing completion-validator tests pass on actual
Python 3.15.1. Existing native-writer tests separately exercise conditional save,
replay, human-edit refusal and uncertain-response recovery; no native mutation was
retried through a test runner. Required next work remains production effects
reconciliation, endpoint/edition resolution, genuine corpus assessments and
assigned native population. Broader source currency and clinical acceptance remain
unperformed; this increment does not close CR-03/04/05/08.
