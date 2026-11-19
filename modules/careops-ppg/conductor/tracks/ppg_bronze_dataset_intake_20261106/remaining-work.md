# Remaining bronze intake implementation

Current checkpoint: 7 November 2026; 177 independent runtimes are qualified,
including all three PHIDU products. One active Conductor track covers this work;
dataset families are not separate combined importers. Every concrete dataset has
its own intake flow, storage namespace, watermark and acceptance.

## Completed phases

Phase 1 source-contract/runtime-route audit is complete with explicit unresolved
source dependencies. Phase 2 MYH0010 original, Parquet, full dedicated List,
recovery/replay and scheduled-worker acceptance is complete.

## Phase 3 — Ongoing intake and expansion

- Follow the live MYH0006 seed in its existing LaunchAgent. The prior
  cache-lock failure remains in evidence. Run 56 acknowledged 20,200 creates
  before exiting on SharePoint HTTP 429 and persisting its throttle hold.
  SharePoint returned 206,600 List items at 14:07 Brisbane on 8 November.
  Both capture controls were awaiting delivery. The existing LaunchAgent owns recovery. Preserve journals, rows, annotations
  and throttling state. Full reconciliation, replay and recurring acceptance
  remain pending.
- All nine IHACPA price-weight children passed native delivery, zero-create
  replay and natural acquisition. Their 1,363 source-grain List rows and
  workbook originals remain in their separate stores. All nine passed the
  8 November acquisition and Complete batch check. Directory evidence remains open.
- All 24 NHCDC tables passed independent native delivery, zero-create replay
  and natural acquisition across 115,588 source cells. All 24 passed the
  8 November acquisition and Complete batch check. For five IHACPA intakes
  across both groups, source acquisition and SharePoint completion were
  verified by matching batch IDs across separate records. Directory evidence
  remains open.
- Complete the selected ABS ERP, monthly LFS and Census age/occupation intakes.
  All four full API originals are captured (6,386,307 observations). LFS and both
  Census products have complete Parquet/key validation and real unchanged replay.
  ERP has a verified 125-part stage; its abandoned-lock release/checkpoint and
  fresh replay remain pending. All four now have separate provision/flow/worker
  and ongoing-driver code, with twelve reserved stores and private draft bindings.
  Monthly LFS passed provision and admission. Its full 434,496-row seed is
  active after recovery from a disk-full receipt failure and a subsequent
  SharePoint throttle hold. The dedicated List returned 55,300 items on
  8 November at 14:07 Brisbane. Full row reconciliation, read-only replay
  and recurring acceptance remain open. Census Age SA2 has dedicated stores,
  staged originals and a successful admission run. Its paced delivery worker reached 6,600 of 912,186 rows before stopping on HTTP 429. Census Occupation SA2 has
  its own verified stores and staged originals. Its first admission succeeded
  and delivery stopped on HTTP 429 at 500 of 894,300 rows. Census delivery, full replay
  and recurring acceptance remain pending. See [ABS commissioning](../../../docs/bronze-abs-native-intake.md).
  Quarterly EQ08 passed native delivery and zero-create replay across
  801,208 rows and 124 artifacts. Its first natural acquisition passed with
  HTTP 304 and exit code 0. The 8 November scheduled acquisition replayed
  the existing batch and finished Complete. Directory evidence remains open.
- Deploy MMM, DPA, DWS and selected ASGS/SA2/SA4/LGA products after their
  completed local original/GeoParquet preparation: 4,856 features, full ring/CRS
  fidelity, independent-reader readback and six real unchanged replays passed.
  Separate provision/flow/worker code and private bindings are prepared, with
  local recovery/guard checks passed. All six geography intakes have separate native stores, admission flows and
  worker schedules. All passed native completion and zero-create replay. All six have successful natural HTTP 304 runs and verified 8 November
  acquisition and SharePoint completion. DPA GP was verified by matching
  the batch ID across its source and completion records. Directory evidence
  remains open.
- Deploy the 23 locally qualified full-partition MyHospitals source intakes
  (1,410,497 observations). Originals, Parquet, full List payloads and cached
  source replay are ready. MYH0030 and MYH0032–MYH0034 completed native delivery
  and zero-create replay. Their independent schedules completed a second capture
  each without duplicate List creates. MYH0013 completed all 13,947 List rows,
  verified original and Parquet delivery and passed a zero-create replay.
  Its schedule acquired and completed a second capture with zero duplicate creates.
  A later invocation hit HTTP 429. The next-day acquisition witness remains open.
  MYH0020 and MYH0036 await paced recovery after SharePoint throttling.
  Read-only List snapshots on 8 November returned 1,900 of 21,623 rows
  for MYH0020 and 4,000 of 13,611 rows for MYH0036. Both retain verified
  originals and Parquet. MYH0036 has the smaller remaining List seed.
  MYH0007 and MYH0019 have verified original staging and separate successful
  admissions. Each has one capture awaiting its own delivery worker, with
  222,083 and 21,713 expected List rows respectively. Parquet delivery, full
  reconciliation, replay and schedules remain open. The other 14 measures
  await commissioning. MYH0037/MYH0038 currently
  publish no observations (full empty responses
  and no source registry datasets); keep their source gap explicit.
  All 23 now have separate delivery entry points, source-root pins and private
  bindings; MYH0021's two captures retain all originals while sharing one logical
  observation batch. Verify scheduled acquisition and subsequent native completion
  for each commissioned measure. See
  the [delivery runbook](../../../docs/bronze-aihw-partitioned-delivery.md).
- All 100 historical MET intakes passed original and Parquet delivery,
  read-only replay and independent schedule readback. All 100 now have at least
  one Complete acquisition receipt. Two additional publisher-listed workbook
  links return 404. Current MET dashboards and cubes
  have separate source availability checks.
- The three NHWDS summary intakes passed native completion, replay and
  post-release natural timer recovery. The next-day scheduled acquisition verified
  unchanged source and one Complete batch per dataset. Directory
  registration remains open. See [NHWDS acceptance](nhwds-acceptance.md).
- Qualify current NHWDS/MET unattended exports and HWQ open machine data.
  All 21 publisher-linked current MET production view CSV routes returned
  HTTP 404 `missing-view` on 7 November; retain the exact
  [source availability evidence](../../../docs/bronze-met-current-availability.md).
  Historical MET cannot substitute for current data. Keep unsupported/manual
  routes explicit rather than claiming automation.
- OSL 2026 state/Queensland ratings are not published: methodology page 17,
  footnote 22 confirms accepted state inputs cease publication from 2026. Keep
  this source gap explicit; historical state ratings need separate source/year
  qualification and cannot stand in for current ratings. Broader MBS/PBS
  geography/age/sex also remains separate from the selected state/item files.
- Witness natural daily-after-07:00 acquisition and isolated recurring failure/
  recovery for each applicable route; commissioning is not daily operation proof.

JSA IVI/TNV, selected national OSL and published employment-projection tables,
selected 34-resource MBS and PBS products, and the qualified Queensland/AIHW
products retain their existing evidence. Do not rerun unchanged acceptance.
PHIDU remains in scope under CC BY-NC-SA 3.0 AU, with attribution and its
non-commercial/share-alike limits retained in contracts and output manifests.

## Phase 4 — Operator handoff and closeout

- Register and verify remaining dataset/store/completed-batch directory links.
- Reconcile every requested family against original, Parquet, required full List
  and scheduled-intake evidence, keeping manual/access/scale limits visible.
- Complete concise operator resume/recovery instructions and retain licences,
  publisher history and private bindings/journals with their current owners.
- Run proportionate final source/package checks, preserve ordinary hooks and
  coordinate scoped integration into main without moving active runtime paths
  or overwriting another writer. Main integration is not yet complete.
- Close the track only after the required acceptance and handoff are satisfied.

All implementation remains bronze only: source parsing/preservation and intake
provenance. No HHS joins, harmonisation, computed summaries, forecasts, funding/
FTE models, silver/gold processing or notifications are commissioned.

The [plan](plan.md), [native PHIDU acceptance](phidu-acceptance.md) and
[contract audit](contracts-and-runtime.md) retain detailed evidence and limits.
