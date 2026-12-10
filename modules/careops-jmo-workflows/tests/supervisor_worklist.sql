-- Read-only worklist prototype for a fictional intake rehearsal database.
WITH requests AS (
    SELECT
        task.key,
        json_extract(task.data, '$.ApplicationId') AS application_id,
        json_extract(task.data, '$.Service') AS service,
        json_extract(task.data, '$.Term') AS term,
        json_extract(task.data, '$.NextStep') AS next_step,
        json_extract(task.data, '$.CampaignKey') AS recorded_campaign,
        json_extract(task.data, '$.CampaignRevision') AS recorded_revision
    FROM items AS task
    WHERE task.list = 'SupervisorTasks'
      AND json_extract(task.data, '$.Service') = :service
),
sources AS (
    SELECT
        requests.*,
        CASE WHEN key LIKE 'supervisor/forms/%' THEN 'Forms' ELSE 'Campaign' END AS source,
        CASE WHEN key LIKE 'supervisor/campaign/%/pref/%' THEN
            substr(key, length('supervisor/') + 1, instr(key, '/pref/') - length('supervisor/') - 1)
        END AS campaign_key
    FROM requests
    WHERE key LIKE 'supervisor/campaign/%/pref/%' OR key LIKE 'supervisor/forms/%'
),
current_requests AS (
    SELECT
        application.id,
        json_extract(application.data, '$.CaseReference') AS case_reference,
        sources.service,
        sources.term,
        sources.next_step,
        sources.source AS source
    FROM sources
    JOIN items AS application ON application.list = 'Applications' AND application.id = sources.application_id
    WHERE json_extract(application.data, '$.RecordState') = 'Open'
      AND (
          (sources.source = 'Forms'
              AND sources.key = 'supervisor/' || application.key
              AND sources.recorded_campaign IS NULL
              AND sources.recorded_revision IS NULL)
          OR EXISTS (
              SELECT 1
              FROM items AS campaign
              CROSS JOIN json_each(json_extract(campaign.data, '$.CurrentPreferences')) AS preference
              WHERE campaign.list = 'CampaignRecords'
                AND campaign.key = sources.campaign_key
                AND json_extract(campaign.data, '$.ApplicationId') = application.id
                AND json_extract(campaign.data, '$.CanonicalKey') = application.key
                AND json_extract(campaign.data, '$.CampaignState') = 'active'
                AND sources.key = 'supervisor/' || campaign.key || '/pref/' || json_extract(preference.value, '$.id')
                    || CASE json_extract(campaign.data, '$.CurrentRevision')
                        WHEN 1 THEN '' ELSE '/r/' || json_extract(campaign.data, '$.CurrentRevision')
                    END
                AND (
                    (sources.recorded_campaign = campaign.key
                        AND sources.recorded_revision = json_extract(campaign.data, '$.CurrentRevision'))
                    OR (sources.recorded_campaign IS NULL AND sources.recorded_revision IS NULL
                        AND json_extract(campaign.data, '$.CurrentRevision') = 1)
                )
                AND json_extract(preference.value, '$.service') = sources.service
                AND json_extract(preference.value, '$.term') = sources.term
                AND json_extract(preference.value, '$.supervision') = 'requested'
          )
      )
)
SELECT
    case_reference,
    service,
    term,
    CASE
        WHEN count(DISTINCT source) = 2 THEN 'Forms and campaign'
        ELSE min(source)
    END AS sources,
    next_step
FROM current_requests
GROUP BY id, case_reference, service, term, next_step
ORDER BY service, term, case_reference, next_step;
