# Word metadata drift and revision requalification

SharePoint can change a DOCX's package metadata while its displayed native version
label remains the same. The retained A/B fictional documents demonstrated this
after an empty `RequirementRegisterLink` field was added to the library metadata.
Their whole-file hashes and opaque tokens changed; the document/control/layout
parts and existing human metadata were preserved. The earlier receipts therefore
remained historical evidence, rather than qualifying the changed bytes.

Use the maintained offline comparison from the repository root:

```sh
.venv/bin/python -m scripts.ppg_word_metadata_requalification \
  --before retained-original.docx \
  --after independently-downloaded-current.docx \
  --output new-private-metadata-proof.json
```

Use actual repo-local Python 3.15.1. The output is create-only with private file
permissions. This command performs no native operation, upload, notification,
generation, approval or qualification-receipt update.

The comparison permits only an empty added metadata property with its matching
schema definition, known schema version stamps, datastore identity and package
modified time. It checks every other package part byte-for-byte, retains existing
human metadata values including spaces, and refuses custom XML bindings in any
Word part. Content, layout, control, nonempty metadata, unknown schema, removed
part and unexpected added-part changes require a separate document review.
An accepted metadata comparison does not establish native admission or authority.

## Native continuation

1. Read exact current identity, tokens, versions, bytes, locks and target effects.
   Preserve the previous bytes, receipt and complete histories. Hold a locked,
   changed or unsupported target; do not take over another person's checkout.
2. Give the changed fictional file a distinct native revision using an existing
   supported route. Check out/check in is available through the documented
   [SharePoint REST file operations](https://learn.microsoft.com/en-us/sharepoint/dev/sp-add-ins/working-with-folders-and-files-with-rest).
   Use one-send journals and independent readback. Do not overwrite or delete
   earlier versions or treat a technical check-in as controlled policy issue.
3. Download the new revision with stable before/after metadata. Compare its whole
   bytes to the qualified current snapshot, retain every named control and saved
   edit, and qualify create-only retry refusal without modifying the file.
4. Store a distinct version-keyed technical receipt and verify its actual bytes.
   Keep the original generation job, input/template pins and generated-output
   revision as provenance, separate from the requalification job/revision and
   new native file version. Reuse earlier visual/edit proof only for explicitly
   unchanged parts; do not describe it as a new rendering observation.
5. Execute native preparation first/replay and collect every action page and
   exact output. Establish new-scope consultation, readiness, purpose assertions
   and publication evidence; older decisions do not transfer to changed hashes
   or tokens. Bind actual issued-byte proof before recording publication.

The A/B continuation used native version **4.0** and separate technical receipt
revision **2**, retaining the original generation revision **1** in provenance.
Its first/replay preparation proof contains four successful runs, 936 action
records and all six writers skipped in each run. Later lifecycle stages have
their own acceptance requirements; preparation does not close LC-RV07.

All operations remain CLI/API first under existing permissions, with standard
SharePoint operations only. Native UI is reserved for an exact missing invocation
capability or required rendering proof. No premium connector, licence, Copilot,
AI provider, schedule, email or message is introduced by this recovery route.

## Raw recovery and template distinction

The continuation also stored six opaque raw-byte copies in its existing isolated
native evidence library: original/current A draft, B draft and template. Separate
native downloads matched each retained hash and length exactly. Both recovered
draft comparisons pass the maintained comparator. The original/current template
comparison correctly refuses an additional `ma:indexed=true` schema attribute on
`PPGCurrency`; both template snapshots remain distinct. No template equivalence,
new generation, restored original Word history or recreated audit is claimed.
