"""Apache-2.0. Exact official metadata origins for portable and deployment sources."""
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit

OFFICIAL_HOSTS = frozenset({'www.safetyandquality.gov.au', 'www.ahpra.gov.au',
                            'www.medicalboard.gov.au', 'meteor.aihw.gov.au'})
PROFILE_ENV = 'PPG_OFFICIAL_SOURCE_PROFILE'
DNS_HOST = re.compile(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}')


def source_profile():
    path = os.environ.get(PROFILE_ENV)
    if not path:
        return {}
    profile = json.loads(Path(path).read_bytes())
    if (not isinstance(profile, dict) or profile.get('schemaVersion') != 1
            or set(profile) - {'schemaVersion', 'officialHosts', 'policyDirectoryUrl'}):
        raise ValueError('Version 1 official source profile required')
    hosts = profile.get('officialHosts')
    if (not isinstance(hosts, list) or not hosts or len(hosts) > 64
            or any(not isinstance(host, str) or len(host) > 253 or not DNS_HOST.fullmatch(host)
                   for host in hosts) or len(set(hosts)) != len(hosts)):
        raise ValueError('Exact unique DNS hosts required in the official source profile')
    return profile


def https_source(value):
    if (not isinstance(value, str) or '\\' in value or '#' in value
            or any(ord(c) <= 32 or ord(c) == 127 for c in value)
            or value != value.strip()):
        raise ValueError('Official HTTPS source URL required')
    parsed = urlsplit(value)
    if (parsed.scheme != 'https' or not DNS_HOST.fullmatch(parsed.hostname or '')
            or '@' in parsed.netloc or parsed.port not in (None, 443)):
        raise ValueError('Official HTTPS source URL required')
    return parsed


def official_source_url(value):
    parsed = https_source(value)
    if parsed.hostname not in OFFICIAL_HOSTS.union(source_profile().get('officialHosts', ())):
        raise ValueError('Official HTTPS source URL required')
    return value


def policy_directory_url(value=None):
    if value is None:
        value = source_profile().get('policyDirectoryUrl')
        official_source_url(value)
    parsed = https_source(value)
    if not parsed.path or parsed.path.endswith('/') or '?' in value:
        raise ValueError('Exact policy directory URL required')
    return value
