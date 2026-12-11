# Review-cycle specification

## Outcome

Keep one existing clinical registry portfolio current through an annual minor review and an expanded major review every three years. An annual request may cover multiple registries and sites belonging to the same responsible area. A separate question confirms the people using, maintaining and owning the register system.

## Functional requirements

1. The minor review records participation and site changes, the available latest report or its absence, local contact changes, and proposed additional or replacement contacts. It explains the register's purpose, relevant roles and links to the existing records.
2. The major review includes the minor review and checks scope, benefit, agreements, applicable governance, data quality, reporting and information security. Due dates use separately recorded actual completion dates. Unknown dates remain unknown.
3. A response may be no change, changed or unknown. No response is not a completed review. Preserve prior evidence and capture the date, source and reviewer of an actual response.
4. Group by responsible area and registry/site, deduplicate recipients, and keep national registry contacts distinct from local recipients. A proposed contact does not assign formal ownership or grant SharePoint access. No owner or recipient lookup blocks independent local work.
5. Use the existing SharePoint and CareOps authorities; do not replicate project or trial records from RIMS. Link approved records by stable identifiers and preserve source-specific access.
6. Build and inspect flow assets locally through CLI tools and the relevant skills first. Use standard connectors for the core where qualified. Preserve exact native bindings and one writer per target.

## Review state and dates

Treat each registry-site relationship and review type as a separate subject. Record the review type (`minor` or `major`), actual completion date, evidence reference and reviewer's supplied identity. A major review contains the minor questions; count it as a minor completion only when that completion is explicitly recorded too. Derive the next minor date from its last completed minor review plus one calendar year and the next major date from its last completed major review plus three calendar years. For a 29 February completion, use the last day of February in a non-leap target year. Unknown completion dates remain unknown; a response, a sent request or a planned date alone is not a completion. Reject future completion dates in a due-work preview. Interpret calendar dates in Australia/Brisbane.

The saved pilot has generic `LastReviewDate` and `NextReviewDate` fields, but its existing data does not establish which review type they represent. Do not reinterpret or overwrite them as minor or major dates. A later implementation must select and qualify additive fields or a separate review-history list, retain old data, and map and test the exact saved target. This specification does not provision either option.

## Responses, areas and contacts

An issued request and each registry-site response have separate state. A response is `no_change`, `changed` or `unknown`; a request awaiting a response is not complete, and `no_response` may be recorded only after the selected response date passes. Preserve actual response time, source, reviewer, referenced report or an explicit indication that it is unavailable, and prior responses. An unknown, missing or inaccessible report is not evidence that no report exists.

Group a preview by an explicitly supplied responsible area and the exact set of supplied local contact references, deduplicating each set while retaining every registry and site relationship. Do not combine records with different recipient sets: sharing an area does not establish authority to see every registry in it. Later native use still requires independently qualified access and recipient scope. Missing area or contact is an exception for later triage, not a default or inferred owner. Registry-wide ARCR contacts are source contacts, not local routing identities. Record suggested additions or replacements as nominations; they neither assign an owner nor grant access. Ask about users, maintainers and system ownership separately from the individual registry review, without blocking local preparation on a named person. All example identities used in local tests must be fictional.

## Boundaries

This is source and task preparation, not a deployed or active flow. The standing user email restriction prohibits sends and mailbox drafts; the planned email route cannot be activated unless that instruction is explicitly revised. Do not send test messages, invite users, change permissions, enable recurrence, or make native writes during local preparation. Reporting, research and incident obligations outside this cycle are unchanged.
