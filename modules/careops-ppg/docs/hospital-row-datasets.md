# Hospital current-row datasets

The three destination contracts are in `config/hospital-datasets.json`.
Facilities and current metrics use the exact text FacilityCode; trends use
FacilityCode, DayOfWeekNo and TimeBandNumber. Preserve leading zeros and the
publisher's text-valued metrics and timestamp strings. Do not infer timezones,
units, missing values or clinical meaning.

Create versioned generic SharePoint lists with indexed FacilityCode and, for
trends, DayOfWeekNo. Add a unique indexed Text SourceKey, Boolean SourcePresent,
Note CapturePath and SourceLink, DateTime ObservedAt, Text Attribution and Note
Notes. Map `_id` to SourceRecordId; it is not the logical key. Title is the
facility name where available, otherwise the source key. Long alert messages
use plain multiline text. Tenant IDs and captures stay private.

`ppg_dataset_rows.reconcile` prepares source-owned changes in groups of twenty.
It requires complete source and destination reads; incomplete responses and
duplicate/missing keys fail before returning mutations. Native adapters must
read and reconcile uncertain effects before resuming, inspect each batch child
status, use conditional updates, and preserve Notes and other human fields.
Missing records are marked absent, not deleted. Unchanged rows keep their prior
capture reference. SharePoint ObservedAt readback has whole-second precision;
retain the original full timestamp in the immutable capture index/payload.

Daily refresh is implemented in the existing collector and enabled at 07:00 Brisbane.
Both the hospital and Public Health newsletter flows are adopted into the existing
PPG solution with connection references and environment-variable bindings.
The newsletter manual run succeeded and its normal arrival trigger is enabled.

The bounded recovery run succeeded against the retained complete source capture.
Exact readback verified Facilities 40, Current Metrics 40 and Busyness Trends 6,720
against each declared total: 54,960 source-field values, stable IDs, source links
and preserved human annotations. All three capture checkpoints are Synchronised.
Only 860 remaining trend rows needed reconciliation; unchanged rows kept their
existing provenance. Earlier failed/throttled runs and captures remain historical.

The final daily definition is enabled at 07:00 Brisbane with concurrency one,
batches of twenty and ten-second pacing. Failed/uncertain batches stop subsequent
writes; outer and multipart child Retry-After delays are honoured before independent
work continues. Full row readback precedes checkpointing. The final enabled flow
and solution export are verified. The added multipart cooldown path is validated
locally and saved natively; no intentional throttling/fault injection was performed.
Existing fresh-source capture and newsletter runtime evidence were reused; no
natural scheduled run or incoming message was awaited. Private receipts are in
`.local/hospital-integration-20261030/`. Source PR82 merged after required checks.
Cross-tenant recovery remains deferred; publisher/access limitations are unchanged.
