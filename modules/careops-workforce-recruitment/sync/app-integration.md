# App integration and alternative ways of working

Source inspected: managed `JMORecruitmentBootstrap` 0.11.0.0, app unique name `jmow_Workforce`, sitemap `jmow_Workforce`, area `area_jmo`, existing recruitment group `group_recruitment`. Its `WebResources/jmow_commands.js` attaches a post-save handler to `jmow_intake`, `jmow_batch`, and `jmow_request`. Explicit save with `jmow_submit=submit` calls the matching transactional API and expects a receipt. Preserve this code, the security roles, field security and app commands. Do not use `jmow_key` on existing Dataverse rows as a general local ID or bypass commands via list CRUD.

## Phase 1: use native Lists, no model-driven licence prerequisite for users of Lists

Pin the restricted JMW site / Lists in the approved Teams workspace and provide links from a local SharePoint landing page. Use native list forms, grid edit, personal saved views, and selected calendar or gallery views. Use the original operational Lists for names and authorised routine data. Configure views for department, upcoming starters, pending pre-employment checks, offers to prepare, onboarding and term allocation. View filters are convenience only; separate access by site/list when the audience differs. A single logical source list can support many views; do not create separate independently editable copies per officer or department.

## Phase 2: integrate navigation into the existing model-driven app

The supplied package is managed and its source project is unavailable. Request the original unmanaged solution project or the source owner's approved development solution. Do not hand-edit or re-zip the managed export. In the development app designer for `jmow_Workforce`, add a new group under `area_jmo` titled **Lists and local work**. Add Navigation link pages pointing to approved full SharePoint URLs for:

- Recruitment tracker (editable Lists, only while Lists authoritative for that cohort)
- Migration review queue (restricted integration/review users)
- Dataverse case views, allocations and workforce tasks (only after mirror qualification)
- Local work queue (local annotation/owner/due date; not authoritative)

Use a role-appropriate separate admin navigation entry for the control and receipts list if required, or leave these out of the general app. SharePoint permissions must still enforce access. Model-driven app navigation URLs open in a new browser tab. Do not use unsafe embedding, impersonation, unsupported UI hacks or deploy a second unmanaged layer on production. Keep the existing Recruitment group and current forms, views and actions. Save/publish only in development and export through normal managed ALM after testing. If the managed app cannot be customised, use a separate Teams/SharePoint link hub until the source owner releases the update.

## Phase 3: personalisation without source mutation

When Dataverse owns the case, the mirrors are read-only data. Configure a least-privilege SharePoint permission level that permits viewing items and, if approved and supported, **Manage Personal Views** without adding/updating/deleting source records or managing the list. Default Read permission may not include Manage Personal Views; default Edit is too permissive. Test effective permissions (including direct REST, grid edit and inherited group access) as an ordinary user. If custom permission is not approved, site owners publish role-appropriate views and users use transient filters. Users can use a separate authorised local work list for annotations, ownership and tasks. Local work list keys link to the source projection; authoring cannot change authoritative state, FTE, decisions, offer contents or eligibility. Do not assume local notes can be private simply by filtering on a person.

Mirror columns deliberately use an opaque record GUID rather than the Dataverse title, because the title may be identifying. Initially provide links to the authoritative record in the app (where normal Dataverse permissions apply); a meaningful display label or name can be added only after explicitly approving the audience and data classification. Admin can format the GUID column as a link using the actual approved organisation URL, model-driven app ID, table logical name and record GUID. Test direct link access for permitted and denied users. Do not infer identity or include contact data in the link. Authorised local work users must have equivalent access to the linked records.

Official references:
- https://learn.microsoft.com/power-apps/maker/model-driven-apps/app-navigation
- https://support.microsoft.com/en-us/sharepoint/lists/data-and-lists/create-change-or-delete-a-view-of-a-list-or-library
- https://learn.microsoft.com/en-us/sharepoint/understanding-permission-levels
