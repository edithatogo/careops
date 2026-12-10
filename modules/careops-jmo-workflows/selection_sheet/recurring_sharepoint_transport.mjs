// SPDX-License-Identifier: Apache-2.0
// Candidate SharePoint REST MERGE transport. Not a native qualification receipt.
const guid = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;
const statuses = new Set(['Received', 'Outstanding', 'Needs review']);
const fail = () => { throw Error('INVALID_CONDITIONAL_REQUEST'); };

export function buildConditionalRequest({site, listId, itemId, itemEtag, entityType, digest, patch}) {
  let u; try { u = new URL(site); } catch { fail(); }
  if (u.protocol !== 'https:' || !u.hostname.endsWith('.sharepoint.com') || u.username || u.password || u.port || u.search || u.hash ||
      !u.pathname.replaceAll('/', '') || !guid.test(listId ?? '') || !Number.isSafeInteger(itemId) || itemId <= 0 ||
      typeof itemEtag !== 'string' || !itemEtag.trim() || itemEtag === '*' || /[\r\n]/.test(itemEtag) ||
      !/^SP\.Data\.[A-Za-z0-9_]+ListItem$/.test(entityType ?? '') || typeof digest !== 'string' || !digest || /[\r\n]/.test(digest) ||
      !patch || Object.keys(patch).sort().join('|') !== 'SourceStatus|SourceVersion' || !statuses.has(patch.SourceStatus) ||
      typeof patch.SourceVersion !== 'string' || !patch.SourceVersion || patch.SourceVersion === '*') fail();
  const url = `${site}/_api/web/lists(guid'${listId}')/items(${itemId})`;
  const body = JSON.stringify({__metadata: {type: entityType}, ...patch});
  return {method: 'POST', url, data: body, maxRedirects: 0, timeout: 30000, headers: {
    accept: 'application/json;odata=verbose', 'content-type': 'application/json;odata=verbose',
    'IF-MATCH': itemEtag, 'X-HTTP-Method': 'MERGE', 'X-RequestDigest': digest,
  }};
}

/** Compare the outgoing configuration at the transport boundary and prohibit retries. */
export function guardConditionalRequest(config, expected, state) {
  if (state.attempts++ !== 0 || config.method?.toUpperCase() !== expected.method || config.url !== expected.url ||
      config.data !== expected.data || config.params || config.auth) fail();
  for (const [name, value] of Object.entries(expected.headers)) {
    const actual = Object.entries(config.headers ?? {}).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
    if (actual !== value) fail();
  }
  config.maxRedirects = 0; config.timeout = 30000;
  return config;
}

/** The injected request must install guardConditionalRequest on its actual transport. */
export async function conditionalUpdateOnce(input, request) {
  if (typeof request !== 'function') fail();
  const config = buildConditionalRequest(input), state = {attempts: 0};
  const response = await request(config, state, guardConditionalRequest);
  if (state.attempts !== 1 || !Number.isInteger(response?.status)) fail();
  return {status: response.status};
}
