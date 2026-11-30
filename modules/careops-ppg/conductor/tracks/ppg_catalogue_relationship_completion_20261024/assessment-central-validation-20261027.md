# Central assessment validation — 27 October 2026

## Scope

This note records an offline central validation of one agent-prepared, real-source assessment packet against the retained R20 native snapshot. It does not authorize a native write, establish current source authority, or constitute clinical acceptance.

## Case 915

- Native assessment item: `PRIVATE-NATIVE-ROW-0001`; identity `cr-assessment:6f251a2cfed2748dc1932f0fa06217216f0b5a5009408f87a123799c0981a416`.
- Source identity: `PRIVATE-NATIVE-BINDING-0025`; retained edition `CBH-CoC-WPP-IWHU-2.8a-V5-07/26`.
- The full-text review packet records no exact local relationship within its stated scope. It explicitly limits the conclusion: this does not establish current authority, clinical applicability, compliance, or clinical acceptance.
- Source bytes and extracted text matched the packet pins: PDF SHA-256 `502c16a4ee82957cf03fdb72a75a5bde3e48359f6aadc49f1b2ce5237934f20c`; text SHA-256 `4aa413f38b879af39aa7747e3f4b9fdabc87865710e114e097dc72da9b2af42c`.
- Current catalogue and relationship rows were projected through the validator's canonical snapshot functions. Their digests matched the packet's complete comparison scope: catalogue `5ee17422d75c64c61340423116cceeb2fe444b5409a861b280104b360689a345`; relationships `b15bbe6e0bf5391dd16f2a510341ac05c5beb6a92137dafe77817b466b7d5b10`.
- Offline validator result: `validated=true`, proposed assessment state `Assessed with no finding`, `fictionalQualification=false`, `nativeWrites=0`. Prepared transition SHA-256: `7afae357bc6c06970548e765332342f645442e43e44df9dbaf15eb3ce817386d`.

## Native publication gate

This is a validated conditional transition, not a native assessment update. The assessment-list webhook/effects subscription was previously observed expired, so its exact effects are not currently qualified. Keep assessment-row publication on hold until the existing webhook's target, trigger scope, effects, and current subscription are established through a supported exact-target read. Before a future write, re-read item 915 and validate its exact preimage; then require native readback and duplicate-free replay. Do not infer or change `CurrentAuthorityVerified`.

The retained R20 snapshot is `.local/relationship-current-native-reconciliation-20261027-r20/native-lists.json`. Case packet, exact preimage, source bytes/text, canonical comparison rows and prepared transition are retained under `.local/central-assessment-validation-20261027-r1/`; these working evidence files are not a substitute for native publication proof.
