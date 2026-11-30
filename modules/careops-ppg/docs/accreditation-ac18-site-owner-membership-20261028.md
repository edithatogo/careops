# AC-18 SharePoint site-owner membership check — 28 October 2026

## Result

A dated 28 October read of the selected workbench site owner group found a
nested group and system account. The nested group contained nine members, three
with owner roles; the signed-in account was one of those owners at that time.
Exact site and group identities remain in private receipts.

This proves site-group membership only. It does not assign a person as owner
of the Stroke Clinical Care Standard catalogue record, identify an authorized
owner for a new indicator-definition list, or establish operation-specific
permission to create/populate a replacement target. No target, schema,
permission, record, or version was changed. Continue to hold AC-18 native
population until the assigned catalogue/native-object owner and exact capture
identities are established.

## Evidence

- The installed CLI documented `m365 spo group member list` and
  `m365 entra group member list`; both were read-only.
- The SharePoint group's exact target read returned the nested group principal
  and system account. Private receipt:
  `.local/accreditation-ac18-preflight-20261028/site-owner-group-membership-20261028.json`
  (mode 0600; SHA-256
  `d82e3888646d604bd69ada9f95d3543e49be348abf2337df4fce1c875598d862`).
- The nested Entra group's exact membership read returned 9 members, of whom 3
  have the Owner role. Private receipt:
  `.local/accreditation-ac18-preflight-20261028/site-owner-entra-membership-20261028.json`
  (mode 0600; SHA-256
  `7496f2121f5cf0e18110f87cb439353f7ee067358b294c12cb12d485c813689d`).
- Membership names and addresses are retained only in those private receipts.
