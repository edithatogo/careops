# Case 838 proposed relationship publication and replay — 27 October 2026

Assessment item 838, `Achieving haemostasis post cardiac catheter procedure`,
UID `PRIVATE-NATIVE-BINDING-0100`, explicitly lists the local
`Recognising and responding to acute deterioration` procedure under
Procedures/Guidelines. The central writer verified live catalogue identities,
capture metadata, stable file metadata, full original-byte hashes and extracted
text hashes for source capture 4085 and target capture 3712. Both endpoint source
IDs have exact register identity. The source passage is on page 17; the target
passage is on page 1. The versioned key is
`fd42bb05acd214d21765236bd967757a45b066e509fcd4ff4efc0363ec47e3e6`.

The assessment packet also records other named local procedure/order/form cues
whose exact endpoints remain held. This publication therefore records one
verified proposed link only; item 838 and target assessment 331 remain incomplete.
The other cues stay unresolved. No clinical acceptance, current-authority claim,
or workflow-performance claim was made.

## Native writes and replay

The exact relationship-list and assessment-list effects were freshly qualified
at 11:35:23 UTC and checked again immediately before each mutation. The
relationship list had one current subscription, 11 event receivers, no rules,
two alerts targeting other lists, and the published on-demand relationship flow
in the 65-definition accessible Default-environment inventory (32 active). No
relevant non-manual trigger was found. The assessment-list qualification found
no assessment-list flow references or relevant non-manual triggers. These checks
are scoped to the accessible environment, not tenant-wide; email remained
unavailable to this writer.

The guarded writer created relationship item 46 in `Proposed` state, then
conditionally updated only count and evidence-manifest relationship membership
for assessment items 838 and 331. Exact after-images confirmed outgoing count 1
for 838 and incoming count 3 for 331; both assessment states remained
`Needs relationship review`, incomplete, and `CurrentAuthorityVerified=false`.
All other relationship rows and the catalogue rows were unchanged. The writer
sent three native writes total.

A separate two-pass, read-only replay found the candidate key exactly once in
both passes, 46 unique relationship keys, and stable relationship and catalogue
digests. Both endpoint UIDs remained uniquely navigable in the 987-row catalogue.
Both assessment manifests contain the candidate once and agree with their counts.
No duplicate or replay write occurred. The private endpoint readbacks, effect
qualifications, conditional-write intents/readbacks, and replay receipt are under
`.local/relationship-assessment-central-case838-20261027-r1/` and
`.local/relationship-candidate-publish-20261027-case838/`.

## Coverage after publication

The fresh native reconciliation at 11:37:13 UTC returned 987 catalogue rows,
987 assessment rows, and 46 unique Proposed relationships. Catalogue membership
remains 987/987; zero authority flags are true. Assessment coverage remains 33
complete (10 candidate, 23 scoped no-finding), 832 needing relationship review,
100 needing evidence and 22 source or extraction holds. The candidate publication
did not complete case 838 or 331. All 2,160 retrieval leads and the 100 text or
identity gaps and 22 edition holds remain open. Native relationship publication,
assessment completion, recovery and clinical acceptance remain separate gates.
