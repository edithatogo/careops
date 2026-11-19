# Review Report: Saved-draft navigation fallback

## Summary
The offline fallback preserves pinned saved edits while adding explicit same-site links to a separate copy; native navigation and lifecycle admission remain unqualified.

## Verification Checks
- [x] **Plan Compliance**: Partial — addresses the concrete working-link preparation gap; no native output, case selection, readiness, publication or full-cycle acceptance claimed.
- [x] **Style Compliance**: Pass — existing Python 3.15.1, standard library only, Apache-2.0 project-owned code, private source bindings excluded.
- [x] **New Tests**: Yes — eleven focused unittest cases covering preservation, exact replay, changed-output/source refusal, site boundaries, relationship identities, Word namespace removal and tracked section history.
- [x] **Test Coverage**: Partial — offline package/content invariants covered; actual Word rendering, target access, saved native history and conditional native upload require their own proof.
- [x] **Test Results**: Passed — `.venv/bin/python -m unittest -q tests.test_prepared_navigation_links` on actual Python 3.15.1.

## Findings

### Medium — Word drops unused relationship namespace (fixed)
- **File**: `tools/lifecycle/add_prepared_navigation_links.py`
- **Context**: The first real saved Word output lacked a root relationship namespace, although synthetic fixtures retained it. The first qualification attempt refused before producing a document.
- **Resolution**: Each appended hyperlink declares its own relationship namespace. Existing document header, body and saved control text remain unchanged.

### Medium — Tracked section history must not receive appended paragraphs (fixed)
- **File**: `tools/lifecycle/add_prepared_navigation_links.py`
- **Context**: A last-text-match insertion could select a historical nested section-property element rather than the direct final section. This would place paragraphs inside section metadata.
- **Resolution**: Use parser byte offsets for the direct body section or explicit body closing tag. Preserve raw original XML around the append; a tracked-history/Unicode regression proves section ordering and preservation.

### Medium — Hyperlink run-property order violated the Open XML schema (fixed)
- **File**: `tools/lifecycle/add_prepared_navigation_links.py`
- **Context**: The existing Office2013 validator found two new errors in each initial candidate: colour followed underline, contrary to schema order. Those original candidates remain private and superseded; they were never uploaded by this lane.
- **Resolution**: Emit colour before underline and assert that order in the focused regression. Revised r2 copies reproduce with zero-write replay. Source-versus-derived validation using the existing qualified .NET 10.0.402 host is identical: each retains one pre-existing `rsids` source error and introduces zero new errors. Whole-document schema validity is explicitly false; no inherited source part was repaired or rewritten.

### Medium — Newer manually linked drafts could receive duplicate targets (fixed)
- **File**: `tools/lifecycle/add_prepared_navigation_links.py`
- **Context**: The native owner has now added a source link manually. A future fallback on that newer source must preserve the link rather than append another copy of the same target.
- **Resolution**: Refuse targets already present in hyperlink relationships, and refuse duplicate requested targets after conservative URL path decoding. The caller must request only missing links. Existing unrelated hyperlinks remain byte-preserved. Eleven tests pass; both earlier r2 candidates reproduce byte-exactly with zero-write replay, so their unchanged relative schema evidence is reused without a redundant validation run.

## Use and preservation contract

The preferred native structured route was evaluated by the existing owner; its
qualified scalar cover does not satisfy this draft's repeating/optional shape.
The maintained-template manual output is already saved and edited in Word. This
helper is a narrow contingency for the disabled native Link command, not a new
generator, template migration or native writer. The active owner retains its UI
link path and all native objects.

Use `tools/lifecycle/add_prepared_navigation_links.py` only with an exact saved
source hash and explicit links. The private JSON contract has exactly
`sourceSHA256`, `siteUrl` and `links`; each link has exactly `label` and `url`.
Targets must remain under the supplied exact HTTPS site. Output is a separate
create-only file. Identical replay makes no write; changed output refuses and is
preserved. Never use a stale local copy to replace a newer native revision.

```sh
.venv/bin/python tools/lifecycle/add_prepared_navigation_links.py \
  --source PRIVATE_CURRENT_SAVED.docx --output PRIVATE_SEPARATE_COPY.docx \
  --contract PRIVATE_EXACT_LINK_CONTRACT.json
```

Only `word/document.xml` and its relationships part change. Existing document XML
is retained byte-for-byte around the appended navigation, with all other package
members and the ZIP comment preserved. Existing controls and saved edits are not
regenerated. Duplicate relationship IDs, an already-derived source, bad CRC,
changed source hash, encrypted/oversized packages and unsafe link targets refuse.
The helper performs no network, SharePoint, flow, email or template operation.

Two separate copies of the earlier A/B saved drafts were built and independently
checked: both retain all 39 named controls, other member bytes and explicit link
relationships. They are private contingency artifacts, not deployable current
native revisions: the owner subsequently added a native link to A. Any native
use must freshly download/pin the newest draft, preserve its edits/history,
inspect the exact delta, use the existing guarded owner route and verify actual
navigation, appearance, save/reopen and link access. No automatic native retry.

Private local evidence: `.local/lifecycle-completion-audit-20261024/navigation-offline-qualification.json`.
No active owner file, browser, native draft, case, source or template changed.
The full lifecycle track remains in progress with its original scope intact.

## Schema-review correction and native-use boundary

The earlier `navigation-{A,B}-copy.docx` artifacts are superseded and retained,
not silently replaced. Revised local files are `navigation-{A,B}-copy-r2.docx`;
source-versus-derived schema results and current helper hash are pinned in
`.local/lifecycle-completion-audit-20261024/navigation-schema-review-r2.json`.
Both candidates remain based on earlier saved edits, so neither is a current
native revision. The owner was informed before any native use. A fresh native
source pin, reviewed delta and actual render/edit/navigation/recovery proof are
still required. Do not treat zero additional validator errors as full schema
validity, native output qualification or lifecycle admission.

Current duplicate-link guard proof: `.local/lifecycle-completion-audit-20261024/navigation-duplicate-review.json`.
No native link access or completion state was promoted by this offline guard.
