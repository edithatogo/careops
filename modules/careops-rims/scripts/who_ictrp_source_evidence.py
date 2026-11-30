# SPDX-License-Identifier: Apache-2.0
"""Reconcile bounded public WHO CSV and bridge evidence without canonical merges.

Offline only. Raw portal pages, CSV and related-record details remain in private
storage. A representative CSV row is never silently counted as every registration.
"""
from __future__ import annotations

import csv
import copy
import hashlib
import io
import json
import re
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit


def prepare_query_contract(flow, query, *, expected_sha256):
    """Prepare a stopped native candidate with explicit saved-query provenance.

    Management Button bodies previously lost custom input. Bind the selected query
    in the definition instead; refuse any conflicting input rather than falling
    back silently. No save, activation, invocation or source request is performed.
    """
    digest = hashlib.sha256(json.dumps(flow, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    if digest != expected_sha256:
        raise ValueError('Exact WHO native preimage required')
    if (not isinstance(query, str) or query != query.strip() or not 2 <= len(query) <= 128
            or any(x in query for x in '*\r\n<>') or query.startswith('@')):
        raise ValueError('Bounded literal selected WHO query required')
    p = flow['properties']; d = p['definition']; a = d['actions']
    if p.get('state') != 'Stopped' or len(d['triggers']) != 1 or next(iter(d['triggers'].values()))['type'] != 'Request':
        raise ValueError('Stopped manual WHO collector required')
    if a['Query']['inputs'] != "@trim(coalesce(triggerBody()?['query'],'Cairns'))" or 'Result_label' in a or 'ICTRPQuery' in d['parameters']:
        raise ValueError('Unexpected WHO query contract; reconcile before preparation')
    expected = {'Query', 'Guard_query', 'Search', 'Guard_results', 'Registration_count',
                'Trial_count', 'Guard_count', 'Manifest', 'Save_CSV', 'Verify_CSV'}
    if not expected <= a.keys() or a['Guard_results']['runAfter'] != {'Search': ['Succeeded']}:
        raise ValueError('Complete accepted WHO action contract required')
    candidate = copy.deepcopy(flow); target = candidate['properties']['definition']; a = target['actions']
    target['parameters']['ICTRPQuery'] = {'type': 'String', 'defaultValue': query}
    a['Query']['inputs'] = "@trim(parameters('ICTRPQuery'))"
    guard = a['Guard_query']['inputs']
    if ',true,json(' not in guard:
        raise ValueError('Expected fail-closed query guard required')
    a['Guard_query']['inputs'] = guard.replace('@if(', '@if(and(', 1).replace(
        ',true,json(', ",or(empty(triggerBody()?['query']),equals(triggerBody()?['query'],outputs('Query')))),true,json(", 1)
    a['Result_label'] = {'type': 'Compose', 'runAfter': {'Search': ['Succeeded']},
        'inputs': "@trim(last(split(first(split(first(split(last(split(string(body('Search')),'id=\"Label3\"')),'</span>')),'</font>')),'>')))"}
    a['Guard_results']['runAfter'] = {'Result_label': ['Succeeded']}
    condition = ("and(equals(outputs('Search')?['statusCode'],200),less(length(string(body('Search'))),2000000),"
                 "equals(length(split(string(body('Search')),'id=\"Label3\"')),2),"
                 "or(contains(outputs('Result_label'),' trial found for: '),contains(outputs('Result_label'),' trials found for: ')),"
                 "endsWith(outputs('Result_label'),concat(' found for: ',outputs('Query'))),"
                 "contains(string(body('Search')),'name=\"Button7\"'),contains(string(body('Search')),'id=\"__VIEWSTATE\" value=\"'),"
                 "not(contains(string(body('Search')),'User Unauthorised')))")
    a['Guard_results']['inputs'] = "@if("+condition+",true,json('ICTRP_EXPORT_REJECTED'))"
    a['Registration_count']['inputs'] = ("@if(contains(outputs('Result_label'),' records for '),"
        "int(first(split(outputs('Result_label'),' records for '))),"
        "if(contains(outputs('Result_label'),' record for '),int(first(split(outputs('Result_label'),' record for '))),null))")
    a['Trial_count']['inputs'] = "@int(last(split(first(split(outputs('Result_label'),' trial')),' ')))"
    a['Guard_count']['inputs'] = ("@if(and(greater(outputs('Trial_count'),0),lessOrEquals(outputs('Trial_count'),1000),"
        "greaterOrEquals(coalesce(outputs('Registration_count'),outputs('Trial_count')),outputs('Trial_count'))),true,json('ICTRP_EXPORT_REJECTED'))")
    a['Manifest']['inputs']['query_binding'] = 'explicit saved ICTRPQuery parameter; conflicting trigger input refused'
    return {'kind': 'who_explicit_query_contract_source_v1', 'preimage_sha256': digest,
            'query': query, 'candidate': candidate, 'inverse': copy.deepcopy(flow),
            'native_saved': False, 'native_query_forwarding_qualified': False}


class Page(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.summary = []
        self.text = []
        self.links = set()
        self.depth = 0
        self.feed(raw.decode('utf-8-sig'))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if self.depth and tag not in {'br', 'hr', 'img', 'input', 'meta', 'link', 'wbr'}:
            self.depth += 1
        elif tag == 'span' and attrs.get('id') == 'Label3':
            self.depth = 1
        if tag == 'a':
            u = urlsplit(attrs.get('href', ''))
            if (not u.netloc or u.netloc == 'trialsearch.who.int') and u.path.rsplit('/', 1)[-1] == 'Trial2.aspx':
                ids = parse_qs(u.query).get('TrialID', [])
                if len(ids) != 1 or not re.fullmatch(r'[A-Za-z0-9_-]{4,80}', ids[0]):
                    raise ValueError('Malformed WHO registration link')
                self.links.add(ids[0])

    def handle_startendtag(self, tag, attrs):
        # Void elements do not change the Label3 scope.
        pass

    def handle_endtag(self, tag):
        if self.depth:
            self.depth -= 1

    def handle_data(self, text):
        self.text.append(text)
        if self.depth:
            self.summary.append(text)


def summary(raw, query):
    page = Page(raw)
    label = ' '.join(' '.join(page.summary).split())
    match = re.fullmatch(r'(?:(\d+) records? for )?(\d+) trials? found for:\s*(.+)', label)
    if not match or match[3] != query:
        raise ValueError('Exact submitted query must match the portal result label')
    trials = int(match[2])
    registrations = int(match[1]) if match[1] is not None else None
    if not 1 <= trials <= 1000 or registrations is not None and registrations < trials:
        raise ValueError('Invalid or out-of-bound WHO counts')
    return {'query': query, 'trials': trials, 'registrations': registrations,
            'visible_registration_ids': sorted(page.links)}


def reconcile(raw_csv, search_html, query, *, expected_columns, bridge_search=None,
              bridge_query=None, child_details=None):
    """Account for a complete selected CSV and an explicit one-trial bridge view.

    Count completeness is only for these observed query results, never a global
    census, institutional hedge, canonical identity decision or current-state SLA.
    """
    result = summary(search_html, query)
    reader = csv.DictReader(io.StringIO(raw_csv.decode('utf-8-sig'), newline=''))
    if reader.fieldnames != expected_columns or len(set(expected_columns)) != len(expected_columns):
        raise ValueError('WHO CSV differs from exact accepted column contract')
    rows = list(reader)
    if any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError('Truncated or overwide WHO CSV')
    ids = [r['TrialID'].strip() for r in rows]
    if len(ids) != result['trials'] or len(set(ids)) != len(ids) or any(not x for x in ids):
        raise ValueError('CSV primary membership does not reconcile to portal trials')
    bridges = []
    consumed = {'csv': hashlib.sha256(raw_csv).hexdigest(),
                'query_result_html': hashlib.sha256(search_html).hexdigest()}
    if bridge_search is not None:
        if bridge_query not in ids:
            raise ValueError('Bridge query must name an exact CSV primary representative')
        parent = next(r for r in rows if r['TrialID'].strip() == bridge_query)
        if parent['other records'].strip() != 'Yes' or parent['Bridging flag truefalse'].strip() != 'True':
            raise ValueError('CSV does not mark this representative as bridged')
        view = summary(bridge_search, bridge_query)
        if view['trials'] != 1 or bridge_query not in view['visible_registration_ids']:
            raise ValueError('Exact parent registration missing from single-trial bridge view')
        details = child_details or {}
        children = set(view['visible_registration_ids']) - {bridge_query}
        if not children or children != set(details) or children & set(ids):
            raise ValueError('Complete distinct child detail evidence required')
        for child in sorted(children):
            raw = details[child]
            text = ' '.join(' '.join(Page(raw).text).split())
            if not re.search(r'\bMain ID:\s*' + re.escape(child) + r'\b', text):
                raise ValueError('WHO child detail identifies another registration')
            secondary = re.search(r'Secondary ID\(s\)\s*(.*?)\s*Source\(s\) of Monetary Support', text)
            if not secondary or not re.search(r'\b' + re.escape(bridge_query) + r'\b', secondary[1]):
                raise ValueError('Child detail lacks reciprocal exact primary identifier')
            refreshed = re.search(r'Last refreshed on:\s*(.*?)\s*Main ID:', text)
            if not refreshed or not refreshed[1]:
                raise ValueError('WHO processing date must be preserved')
            digest = hashlib.sha256(raw).hexdigest()
            bridges.append({'parent_registration_id': bridge_query, 'child_registration_id': child,
                            'source_assertion': 'WHO portal group and reciprocal secondary identifier',
                            'child_source_refreshed_as_displayed': refreshed[1],
                            'child_detail_sha256': digest, 'canonical_relationship_confirmed': False})
            consumed['child_detail:' + child] = digest
        consumed['bridge_result_html'] = hashlib.sha256(bridge_search).hexdigest()
    observed = sorted(set(ids) | {b['child_registration_id'] for b in bridges})
    total = result['registrations']
    flagged = {r['TrialID'].strip() for r in rows
               if r['other records'].strip() == 'Yes' or r['Bridging flag truefalse'].strip() == 'True'}
    accounted_parents = {b['parent_registration_id'] for b in bridges}
    if total is not None and len(observed) > total:
        raise ValueError('Observed registrations exceed portal count')
    return {'kind': 'who_public_query_registration_evidence_v1', 'query': query,
            'portal_trial_count': result['trials'], 'portal_registration_count': total,
            'csv_representatives': len(ids), 'csv_columns': len(expected_columns),
            'primary_ids': sorted(ids), 'observed_registration_ids': observed,
            'registration_identities_accounted_for': (total is not None and len(observed) == total
                                                      and flagged <= accounted_parents),
            'bridges': bridges, 'source_hashes': consumed,
            'coverage': 'observed_query_only', 'native_query_forwarding_qualified': False,
            'canonical_admission': False}
