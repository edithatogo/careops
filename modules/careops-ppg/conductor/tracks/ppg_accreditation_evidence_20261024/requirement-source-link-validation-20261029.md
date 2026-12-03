# Bounded requirement source-link validation — 29 October 2026

Source commit 17cc6c9e adds standalone comparison helpers and two focused regression tests. The source comparison checks the complete captured original URL and description, selected current values and requirement identity, then the recovered page locator. A changed original URL with an unchanged page fragment is refused. Target replay requires exact selected values and both link descriptions, preserving human changes. The helpers perform no native calls.

The owner reported both focused tests passing. This integration reuses that unchanged evidence and the previously completed exact-source review; it does not repeat authentication, native recovery or review checks. Native driver code and private bindings/journals remain with the existing owner; this source module alone does not prove the live driver's behavior.

The frozen checkpoint in source commit 41c947c7 records a stricter full-link recheck of the first 15 restored requirements with zero sends, followed by ten additional creates with individual readback and zero-write replay. That checkpoint accounts for 25 of 533 planned records, with 508 remaining at that observation. Later active batches are separate and must not be inferred complete from this report.

This is technical recovery evidence only. Whole-corpus restoration, history, relationship and recovery verification, AC-09, AC-14 and track acceptance remain open. No permission, sharing, flow setting, notification or publication clearance is implied. Detailed native receipts and earlier source history remain with their existing owner outside this integration packet.

## Frozen source binding and later checkpoint

The owner added a guard that requires the source snapshot bytes to match the plan SHA-256 and the snapshot and plan to contain the same unique requirement keys before restoration. The focused validator suite passed three tests in the owner lane; this integration reuses that result. Private plans, journals and native driver remain with the owner. The local helper does not establish native behavior by itself.

At the retained 265-record checkpoint, eight later ten-row batches had individual readbacks and zero-write replays. A current effects inspection was recorded for the exact target and accessible flow scope; it is dated evidence, not an ongoing permission or notification guarantee. Of 533 planned records, 268 remained at that checkpoint. Later in-flight batches, source history, relationship verification, workflow recovery and AC-14 remain separate.
