## Background completion — user direction, 7 November 2026

The user explicitly selected background paced collection and independent downstream
implementation. A single worker now runs in this chat's isolated cache copy,
private/ops/semantic-background-20261107/cache; the original accepted cache and
native owner/journals are unchanged. It reuses all retained responses and requests
only missing exact identifiers:10-second successful-request spacing; HTTP429
backoff15,30,60,60minutes with at most four retries per lookup; longer Retry-After
honoured. First request returned429; verified live process is cooling down.
PID/session/next-request timestamp are in the ignored launch-receipt.json.
This supersedes the earlier no-retry hold for this specifically authorised worker.

Three collector tests and four staging tests pass. Existing typed-source/native
partial generation remains accepted; no need to reacquire or republish its records.
Complete-generation staging, field/key reconciliation and actual native promotion
still require new lookup results and current target preimages. Existing stager
rejects unexplained deferred records by default; no complete generation is claimed.
No native continuation or automatic model import/refresh is running. Email,
notification and scheduled verification work stays in the final track.
Resume by inspecting this same process/session, progress and terminal marker;
never launch a second worker or treat a saved lock/cooldown as liveness proof.
The worker is finite: once the retry budget is exhausted it writes final coverage
and exits. No recurring polling job or external message was created.

# T6 Semantic Scholar deferred completion — 6 November 2026

T6 selects completion of 45 deferred exact-identifier lookups, then typed
generation/model/flow promotion and reconciliation. Existing cache and provider
client are reused; no new worker, API identity or retry policy is selected.

The retained coverage binds 1,344 canonical records: 1,266 matched, two ambiguous,
19 no-match, 12 missing identifiers and 45 deferred. Those are historical cache
counts, not the later 1,351-record promoted publication model. Original cache,
continuation journals and locks remain unchanged. A frozen 45-item manifest is
retained in this lane's private T6 directory.

The explicit T6 assignment authorises a bounded revisit. One exact deferred PMID
request using the existing anonymous single-paper route returned HTTP 429. One
attempt, zero retries, full response body/headers/hash retained privately. No
remaining queue request or native promotion followed. All 45 remain deferred.
The full selected generation cannot be promoted as complete from partial cache.

Private evidence: private/ops/t6-semantic-scholar-20261106/retained-queue.json,
probe-receipt.json and provider-body.bin. This chat owns T6 reconciliation in
<workspace>/GitHub/RIMS/flow-conductor-reconciliation-20261105. T5 remains
held on its separate source/browser conditions; this reassignment does not
progress it. No operation is in flight. Resume provider calls only after relevant
quota/access/input change or an explicit new bounded access investigation.
Existing schedules preserved; **RMD-05 pending 1 December**.

## Offline retained-evidence readiness

The complete retained observation map was checked without network calls: 1,265
observation objects resolve to existing archives with exact projected JSON and
valid retained HTTP/body-hash evidence where wrapped. Zero missing archives and
zero mismatches. All 19 no-match manifest records have the exact single-identifier
scope, HTTP 404, verified body SHA-256 and explicit not-found evidence. Record
counts and observation-object counts are distinct because identifiers may share
canonical bindings. Private cache-integrity-audit.json records this check.

The staging implementation rejects deferred coverage unless its explicit partial
quota-bootstrap option is selected. That option is not selected by T6 completion.
The frozen 1,344-key cache also differs from the current 1,351-publication model;
promotion must reconcile its exact key/generation binding rather than overwrite
current model inputs with the old frozen keyset. These preparations do not close
the 45 provider lookups or qualify native promotion. No provider retry, source
mutation or schedule change occurred; RMD-05 pending 1 December.

## Frozen-to-promoted key reconciliation prepared

The accepted G4a complete Publication readback contains 1,351 unique canonical
keys; all 1,344 Semantic Scholar frozen manifest keys remain present and exactly
seven additions are outside that generation. No removed key exists. The seven
additions' exact DOI/PMID lookup identities and cache-presence dispositions are
retained in generation-key-reconciliation.json; none is silently marked deferred,
matched or covered by the old manifest. The original 45-item deferred queue stays
separate. This uses accepted G4a readback rather than another native refresh.
Promotion readiness remains false while the provider hold and generation-scope
reconciliation are unresolved. No network or native write occurred; schedules
and RMD-05 pending 1 December preserved.
