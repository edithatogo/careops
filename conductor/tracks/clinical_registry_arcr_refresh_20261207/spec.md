# ARCR refresh specification

## Outcome

Detect and prepare source-qualified updates to the 15 ARCR columns for existing registry records, preserving local participation, site, service, review and governance decisions. Use a locally prepared Power Automate design to process staged source observations through an existing SharePoint register when the exact route is qualified.

## Requirements

1. Retain the complete source record, its original text and links, source attribution and observation time. Treat the published information as source-reported; it does not establish local participation, primary/secondary designation, a local contact or site authorisation.
2. Reuse the external registry ID and update all existing site relationships for that registry consistently. A missing or newly published source row is an exception or discovery candidate, never an automatic creation, withdrawal or deletion of local participation.
3. Compare incoming source values to the last captured source record and current list fields. Preserve locally edited values, flag conflicts and hold the affected registry as a unit. Do not use wildcard concurrency checks. A changed source site list is a review lead, not a local site decision.
4. Treat a general website or local contact as independently maintained unless its source ownership is expressly qualified. A missing ARCR URL must not erase a local link. Never update service codes, role assignments, review dates, approvals or RIMS identities from a source match.
5. Capture immutable private inputs, source and target versions, proposed field changes, exceptions and a repeatable no-change outcome. A partial/error response, changed schema, duplicate source IDs or unknown baseline must not become an authoritative empty feed.
6. Prepare and inspect CLI-built flow source and focused fictional tests locally first. The standard SharePoint connector may process an authorised staged observation; no supported standard action has yet been established to fetch this external HTML page directly. No premium, custom connector, paid runtime or hosted runner is implied.
7. Establish actual connector operations, permissions, conditional update behaviour, version history, idempotence and recovery against an isolated target before selecting native use. Keep a manually staged source as the fallback.
8. Link to existing RIMS DoRA and ANZCTR identities only when separately verified. A topic match, shared HREC or research reference does not itself prove local registry approval.

## Current scope and limits

The saved pilot extends the earlier 42-field source manifest and allows site-level rows without a service code. Those differences require a versioned source/native reconciliation; do not silently replace the original contract. The user has stated that internal reuse is permitted under the source terms. Retain the Commission attribution and terms; do not publish source content or expand its audience from this source track. No local owner appointment is required for source work. The preview must not contact a tenant or send messages.
