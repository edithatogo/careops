# Specification: careops-interests declarations, management plans and committee recusal links

## Overview
Address the untracked `careops-interests` capability (`planned-capability`, `path: null`) for statements, declarations, management plans, periodic reviews, and recusals, reusing `careops-decisions` ("interests at meetings") and `clinical-hub-core` recusal workflows rather than building a duplicate register.

## Functional Requirements
- Resolve open terminology/scope question (COO vs executive delegate term) as a configurable label rather than hardcoding an organisation-specific title.
- Define minimal offline JSON schema and restricted SharePoint List contract for annual/ad-hoc declarations, management plans, and review dates.
- Integrate read-only recusal flags with `careops-decisions` meeting-interest records and `clinical-hub-core` committee sessions.

## Acceptance criteria
- Schema and restricted-list contract validated with positive/negative synthetic tests.
- Clean read-only recusal linkage to `careops-decisions` / `clinical-hub-core` without duplicating meeting registers.
- `portfolio/module-capabilities.json` updated once source module files are present.

## Non-Duplication & Out of Scope
- Reuses `careops-decisions` for in-meeting conflict/recusal capture and `clinical-hub-core` for forum packets.
- Out of scope: live tenant list provisioning, real personal declarations, or email notifications.
