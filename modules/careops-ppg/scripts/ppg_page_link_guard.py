"""Build a bounded WDL guard for the selected NSQHS page link.

This is an offline candidate component. It authenticates neither the native page
download nor the catalogue owner's choice of requested URL.
"""
from __future__ import annotations

import copy
import re
from urllib.parse import urlsplit


PAGE_URL = (
    'https://www.safetyandquality.gov.au/resources/'
    'national-safety-and-quality-health-service-standards-second-edition'
)
# The flow guard uses a substring; the discovery parser requires an exact H1.
PAGE_TITLE = 'National Safety and Quality Health Service Standards'
PAGE_EXACT_HEADING = PAGE_TITLE + ' (second edition)'
PAGE_ORIGIN = 'https://www.safetyandquality.gov.au'
MAX_PAGE_BYTES = 3 * 1024 * 1024
ONEDRIVE_API = '/providers/Microsoft.PowerApps/apis/shared_onedriveforbusiness'
PAGE_BYTES = 324072
PAGE_SHA256 = '667f2fa21a0f5086fc6c276a31859cadabf8518e51b90b9f4375679b7e19e024'
LINKED_DOCUMENT_URL = (
    'https://www.safetyandquality.gov.au/sites/default/files/resources/additional//'
    'national_safety_and_quality_health_service_nsqhs_standards_second_edition_-_updated_may_2021.pdf'
)
DOCUMENT_BYTES = 2794382
DOCUMENT_SHA256 = 'f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97'
PAGE_KEYS = {'pageURL', 'linkedDocumentURL', 'expectedPageBytes', 'expectedPageSHA256',
             'selectedDocumentBytes', 'selectedDocumentSHA256'}


def parse_selected_publication(data: bytes) -> dict:
    """Parse supplied bytes for the selected page; no fetch or authentication."""
    from scripts.ppg_source_discovery import parse_publication

    return parse_publication(data, PAGE_URL, [PAGE_ORIGIN], PAGE_EXACT_HEADING)


def selected_page_profile() -> dict:
    """Return the retained exact page/PDF byte profile for the selected edition."""
    return {'pageURL': PAGE_URL, 'linkedDocumentURL': LINKED_DOCUMENT_URL,
            'expectedPageBytes': PAGE_BYTES, 'expectedPageSHA256': PAGE_SHA256,
            'selectedDocumentBytes': DOCUMENT_BYTES,
            'selectedDocumentSHA256': DOCUMENT_SHA256}


def _selected_page(page: object) -> dict:
    if not isinstance(page, dict) or set(page) != PAGE_KEYS:
        raise ValueError('Exact selected-page profile required')
    expected = selected_page_profile()
    if page != expected:
        raise ValueError('Selected page/document pins differ from the retained exact profile')
    _url(page['pageURL'], page=True)
    _url(page['linkedDocumentURL'])
    return page


def _url(value: object, *, page: bool = False) -> str:
    if (not isinstance(value, str) or not value or len(value) > 2048
            or any(ord(c) < 32 or ord(c) == 127 or c.isspace() for c in value)
            or '\\' in value or value.startswith('@') or '@{' in value):
        raise ValueError('Exact literal HTTPS URL required')
    try:
        parsed = urlsplit(value)
        valid = (parsed.scheme == 'https' and parsed.hostname == 'www.safetyandquality.gov.au'
                 and parsed.username is None and parsed.password is None
                 and parsed.port in (None, 443) and not parsed.query and not parsed.fragment)
    except ValueError as exc:
        raise ValueError('Exact literal HTTPS URL required') from exc
    if not valid or (page and value != PAGE_URL):
        raise ValueError('URL is outside the selected NSQHS source binding')
    return value


def _literal(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def page_copy_action(page: object, destination: str, connection_name: str,
                     run_after: dict | None = None) -> dict:
    """Build a no-overwrite standard OneDrive URL-copy action for the page.

    This prepares one action only; it does not qualify remote transfer, polling,
    content readback, byte integrity, or native flow execution.
    """
    _selected_page(page)
    page_url = page['pageURL']
    if (not isinstance(destination, str) or len(destination) > 500
            or not destination.startswith('/') or destination.endswith('/')
            or any(ord(c) < 32 or ord(c) == 127 for c in destination)
            or any(c in destination for c in ('\\', '%', '?', '#', '@{', "'"))
            or any(part in ('', '.', '..') for part in destination.split('/')[1:])
            or not destination.lower().endswith('.html')):
        raise ValueError('Literal owned HTML destination path required')
    if (not isinstance(connection_name, str)
            or not re.fullmatch(r'[A-Za-z0-9_-]{1,160}', connection_name)):
        raise ValueError('Existing literal OneDrive connection name required')
    if run_after is None:
        dependencies = {}
    elif (isinstance(run_after, dict) and len(run_after) == 1
          and re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,79}', next(iter(run_after), ''))
          and run_after[next(iter(run_after))] == ['Succeeded']):
        dependencies = copy.deepcopy(run_after)
    else:
        raise ValueError('One succeeded predecessor action required')
    return {
        'type': 'OpenApiConnection',
        'runAfter': dependencies,
        'inputs': {
            'host': {
                'apiId': ONEDRIVE_API,
                'connectionName': connection_name,
                'connectionReferenceName': connection_name,
                'operationId': 'CopyFile',
            },
            'parameters': {
                'source': page_url,
                'destination': destination,
                'overwrite': False,
            },
            'retryPolicy': {'type': 'none'},
        },
    }


def validate_page_binding(page: object, flow_profile: object, capture_record: object) -> dict:
    """Validate separate observed-link, catalogue and requested URL fields.

    The result deliberately reports URL inequality instead of normalizing it.
    """
    _selected_page(page)
    if not isinstance(flow_profile, dict) or not isinstance(flow_profile.get('sourceURL'), str):
        raise ValueError('Existing fixed-source profile required')
    if not isinstance(capture_record, dict) or not isinstance(capture_record.get('data'), dict):
        raise ValueError('Current native Capture record required')

    page_url = page['pageURL']
    linked_url = page['linkedDocumentURL']
    if not urlsplit(linked_url).path.lower().endswith('.pdf'):
        raise ValueError('Selected linked representation must be a PDF URL')
    requested_url = _url(flow_profile['sourceURL'])
    catalogue_url = _url(capture_record['data'].get('sourceURL'))
    if linked_url != catalogue_url:
        raise ValueError('Page href differs from the current catalogue source URL')
    if (not isinstance(page['selectedDocumentSHA256'], str)
            or not re.fullmatch(r'[0-9a-f]{64}', page['selectedDocumentSHA256'])):
        raise ValueError('Selected document SHA-256 required')
    if (type(page['selectedDocumentBytes']) is not int or page['selectedDocumentBytes'] <= 0
            or capture_record['data'].get('bytes') != page['selectedDocumentBytes']
            or capture_record['data'].get('sha256') != page['selectedDocumentSHA256']):
        raise ValueError('Selected document bytes/digest differ from native Capture')
    if type(page['expectedPageBytes']) is not int or not 1 <= page['expectedPageBytes'] <= MAX_PAGE_BYTES:
        raise ValueError('Bounded selected-page byte count required')
    if not isinstance(page['expectedPageSHA256'], str) or not re.fullmatch(r'[0-9a-f]{64}', page['expectedPageSHA256']):
        raise ValueError('Selected-page SHA-256 required')
    return {
        'pageURL': page_url,
        'linkedDocumentURL': linked_url,
        'catalogueSourceURL': catalogue_url,
        'existingRequestedSourceURL': requested_url,
        'requestedURLMatchesLinkedDocument': requested_url == linked_url,
        'ownerDecisionRequired': requested_url != linked_url,
        'pageExpectedBytes': page['expectedPageBytes'],
        'pageExpectedSHA256': page['expectedPageSHA256'],
        'selectedDocumentBytes': page['selectedDocumentBytes'],
        'selectedDocumentSHA256': page['selectedDocumentSHA256'],
    }


def page_link_guard_expression(page: object, *, html_action: str = 'Page_html',
                               hash_action: str = 'Page_hash_result') -> str:
    """Return an offline WDL predicate over named HTML/hash Compose actions.

    The predicate checks the exact selected HTML byte pin, expected publisher
    markers, and one double-quoted href occurrence. It does not follow redirects
    or treat a different requested URL as equivalent.
    """
    _selected_page(page)
    for name in (html_action, hash_action):
        if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,79}', name):
            raise ValueError('Literal Power Automate action name required')
    _url(page['pageURL'], page=True)
    linked_url = _url(page['linkedDocumentURL'])
    if not urlsplit(linked_url).path.lower().endswith('.pdf'):
        raise ValueError('Selected linked representation must be a PDF URL')
    if type(page['expectedPageBytes']) is not int or not 1 <= page['expectedPageBytes'] <= MAX_PAGE_BYTES:
        raise ValueError('Bounded selected-page byte count required')
    digest = page['expectedPageSHA256']
    if not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest):
        raise ValueError('Selected-page SHA-256 required')
    if (not isinstance(page['selectedDocumentSHA256'], str)
            or not re.fullmatch(r'[0-9a-f]{64}', page['selectedDocumentSHA256'])):
        raise ValueError('Selected document SHA-256 required')

    html = "outputs('" + html_action + "')"
    result = "outputs('" + hash_action + "')"
    href = "concat('href=\"'," + _literal(linked_url) + ", '\"')"
    return '@and(' + ','.join((
        "equals(" + result + "?['kind'],'ppg-supplied-byte-hash-result-v1')",
        "equals(" + result + "?['actualBytes']," + str(page['expectedPageBytes']) + ')',
        "equals(" + result + "?['actualSHA256']," + _literal(digest) + ')',
        "equals(" + result + "?['expectedSHA256']," + _literal(digest) + ')',
        "equals(" + result + "?['integrityMatches'],true)",
        "equals(" + result + "?['sourceProvenanceAuthenticated'],false)",
        "equals(" + result + "?['nativeAcquisitionQualified'],false)",
        "contains(" + html + ",'<main')",
        "contains(" + html + ",'<h1')",
        'contains(' + html + ',' + _literal(PAGE_TITLE) + ')',
        'equals(length(split(' + html + ',' + _literal(linked_url) + ')),2)',
        'equals(length(split(' + html + ',' + href + ')),2)',
    )) + ')'
