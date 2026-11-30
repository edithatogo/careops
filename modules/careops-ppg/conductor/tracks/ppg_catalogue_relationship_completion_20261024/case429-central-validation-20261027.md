# Case 429 central relationship validation — 27 October 2026

The partition 02 review for `Post Anaesthetic Care Unit (PACU) Capacity
Escalation Process - Cairns Hospital` contains two explicit retained-document
references. The central writer validated both candidate rows against the exact
13:22 UTC native catalogue and relationship snapshot, the reviewer’s source and
target byte/text pins, and the quoted passage offsets.

| Type | RelationshipKey | Target catalogue item | Result |
|---|---|---:|---|
| `governed_by` | `8887667bbfd54a1e49b0273943bf68ac4ca4753148a8ca0617e656bf45c06ea7` | 355 | Exact source and target identity, bytes, text and passage; key absent |
| `references` | `327a76ad4ce311ac45c5c19416ca33f3349ed91db7382a33f51b83ad8f8d1f20` | 502 | Exact source and target identity, bytes, text and passage; key absent |

Both remain `Proposed`. The packet preserves the exact target editions as
retained captures and does not assert that the source specified those editions,
that either target is current authority, or that the source complies with them.
Clinical acceptance remains null.

The 13:22 UTC read returned 987 catalogue rows and 48 unique Proposed
relationships. Both candidate keys are absent from that current list. Central
validation receipt:
`.local/relationship-assessment-delegation-20261025/central-case429-validation-20261027-r1/validation.json`
(SHA-256 `f5d48c74d18ee7387adead07c382e1e5dca5d22f1ea4963eb20ff987fff600b6`).
It records two byte-backed candidates, exact current endpoint identities and
zero native writes.

This is preflight evidence only. Neither relationship row nor either assessment
row was written. A fresh relationship-list effects qualification is required
immediately before a relationship write; the assessment list remains held
because its existing subscription is expired and its socket registration does
not match. No assessment completion transition or native navigation readback
has been produced for case 429.
