# QW3 Registry-only reconciliation

Production accepted on 2 November 2026. The 2 November 2026 readback identified 982 workbook-managed records, five retained source absences and 11 independently registered records (988–998), totalling 998. The previous successful checkpoint's 987-row count remains historical. The current workbook contains the same 982 source identities. A later extraction failed on a stale acknowledgement for the five absences, before the Registry guard.

Follow the archived [safe source sync](archive/qw3_safe_source_sync_20261013/plan.md) and [identity triage](archive/ppg_identity_triage_20261015/plan.md) procedures. Use the version-1 private registration manifest for confirmed extra rows. Each entry pins the existing documentUID, itemId, printedIdentifier and evidenceRef. Verify all four against the source and live record before deployment.

Compile the installation-specific definition with the qualified interpreter and `scripts/ppg_registry_only.py definition.json manifest.json candidate.json`. The installation template has an empty manifest. For workbook adoption, use the accepted identity application and authorise the existing registered UID as new to the workbook ledger. The importer requires the original item to exist. Commit moves the identity to workbook management. Registry-only identities, retained absences and uncertain source identifiers are accounted for separately.

Keep a private before-state for the definition, checkpoint, catalogue and files. Compare the changed-workbook result and an unchanged replay. Verify the 11 PDF hashes through their Registry views, all existing file associations, the 826 → 896 duplicate decision and separate identities 812 and 837. Native qualification completed. The genuine non-owner staff upload remains a separate operational check.

## Production verification

The first run wrote 982 source summaries, then rejected a volatile SharePoint response metadata ID during readback. The corrected definition compares the item fields and ETag while excluding that response-only ID. The subsequent changed-workbook run succeeded with 982 source writes. Both it and the full unchanged replay accounted for 982 workbook entries, five retained absences and 11 Registry-only entries. All 11 PDFs opened through their Registry views and matched their original SHA-256 hashes. Existing file associations and the accepted record decisions survived both runs. Replay attempted zero catalogue writes. QW3 returned to its original hourly recurrence with qualification flags off and the original connections.

Changed run: `PRIVATE-NATIVE-RUN-0032`.

Replay run: `PRIVATE-NATIVE-RUN-0033`.
