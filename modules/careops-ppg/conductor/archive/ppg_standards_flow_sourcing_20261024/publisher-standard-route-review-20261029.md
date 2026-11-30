# Publisher source and Standard connector investigation — 29 October 2026

## Publisher evidence

The Australian Commission's [publication page](https://www.safetyandquality.gov.au/resources/national-safety-and-quality-health-service-standards-second-edition)
describes the second edition updated in May 2021. Its 2021 download link still
points to the pilot's exact double-slash PDF URL. The separate November 2017
download is a different publisher document, not a replacement for this pilot.
This page/link observation was made using a web retrieval service; it does not
establish that the flow or the local CLI can fetch the page.

A bounded local Python 3.15.1 read around 00:52 UTC on 29 October of the
[separately indexed 2021 PDF URL](https://www.safetyandquality.gov.au/sites/default/files/2021-05/national_safety_and_quality_health_service_nsqhs_standards_second_edition_-_updated_may_2021.pdf)
returned HTTP 301. Redirects were disabled; its Location identified the
[single-slash publisher path](https://www.safetyandquality.gov.au/sites/default/files/resources/additional/national_safety_and_quality_health_service_nsqhs_standards_second_edition_-_updated_may_2021.pdf).
A separate one-send read of that target returned HTTP 200, `application/pdf`,
valid PDF magic, 2,794,382 bytes
and SHA-256 `f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`,
matching the retained selected Capture bytes. The stream was bounded to 10 MB,
hashed locally and not saved or uploaded. This is a byte-parity observation for
one alternate publisher URL at this time; it does not establish redirect or
URL identity within Power Automate, change the user-selected double-slash URL,
authenticate a new source edition, or establish sitemap/page acquisition.

## Connector evidence and hold

The existing environment's FlowAgent operation metadata was searched with
`from URL`, `web resource`, `retrieve URL` and `get file from URL`; each returned
the requested 100-result cap, so the search is not exhaustive. The existing
OneDrive for Business `CopyFile` remains a Standard URL-upload action, with
earlier exact native failures retained. A separately surfaced Content Manager
Power Connect `GetFileFromUrl` requires a Content Manager ServiceAPI plugin
and is **Premium for Power Automate**, even though Microsoft's table lists it
as Standard for Logic Apps. It is not an eligible Power Automate Standard route.
The existing Standard Plumsail attachment operation remains unconnected and its
public publisher URL support remains unqualified. See Microsoft's [Content
Manager connector documentation](https://learn.microsoft.com/en-us/connectors/contentmanagerpowerc/).

No newly eligible connected Standard action was identified for fetching the
actual publisher page, selected PDF and sitemap children into the SharePoint
workflow. The alternate PDF is a candidate for future operation-specific route
qualification, not permission to substitute its URL in the existing flow or to
retry an unchanged failed action. The previous page anti-bot response remains
a separate source-content hold. No native object, connection, flow, file,
licence, setting or notification changed and no native flow was run.

FS-01 route capability and FS-03.3/FS-04.3/FS-06.3 remain partial. A next test
requires an eligible Standard route, exact-source and destination/effects
preflight, native content and final-URL readback, and safe recovery; retained
prior files/editions and the SharePoint destination remain unchanged.
