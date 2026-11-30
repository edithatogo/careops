/* Offline, opt-in schema-v2 evidence-shape validator. Caller assertions and
   unchanged snapshots do not prove HTTP execution or absence of transient side
   effects. This module is not wired into a live collector or writer. */
import {effectsDigest, effectsDigestV2, validateAssessmentEffects} from './assessment-effects.mjs';

export function validateAssessmentEffectsBracket(input) {
 const {binding, effects, socket, qualification: q, bracket, now = Date.now()} = input;
 if (!q || q.schemaVersion !== 2 || !bracket || bracket.schemaVersion !== 2)
  throw Error('STRICT_BRACKET_SCHEMA_REQUIRED');
 if (!binding?.list || bracket.site !== binding.site || bracket.listId !== binding.list.Id ||
     bracket.listTitle !== binding.list.Title || q.site !== binding.site ||
     q.listId !== binding.list.Id || q.listTitle !== binding.list.Title)
  throw Error('BRACKET_TARGET_MISMATCH');
 if (!effects || !Array.isArray(effects.subscriptions) || effects.subscriptions.length === 0)
  throw Error('STRICT_NONEMPTY_SUBSCRIPTIONS_REQUIRED');
 if (![1, 2].includes(bracket.digestVersion) || bracket.digestVersion !== (q.effectsDigestVersion ?? 1))
  throw Error('BRACKET_DIGEST_VERSION_MISMATCH');
 const digest = bracket.digestVersion === 2 ? effectsDigestV2 : effectsDigest;
 const events = bracket.events;
 if (!Array.isArray(events) || events.length !== 3 ||
     events[0]?.kind !== 'subscriptions-before' || events[1]?.kind !== 'socket' ||
     events[2]?.kind !== 'subscriptions-after') throw Error('BRACKET_SEQUENCE_REQUIRED');
 const times = events.map(e => typeof e.at === 'string' ? Date.parse(e.at) : NaN);
 const observed = Date.parse(q.observedAt);
 if (!Number.isFinite(now) || !times.every(Number.isFinite) || !Number.isFinite(observed) ||
     !(times[0] < times[1] && times[1] < times[2] && times[2] <= observed && observed <= now) ||
     now - times[0] > 3600000 || now - observed > 3600000)
  throw Error('BRACKET_TIME_INVALID');
 if (!Array.isArray(events[0].subscriptions) || !Array.isArray(events[2].subscriptions))
  throw Error('BRACKET_SUBSCRIPTIONS_REQUIRED');
 const before = digest(events[0].subscriptions), after = digest(events[2].subscriptions);
 if (events[0].sha256 !== before || events[2].sha256 !== after || before !== after ||
     before !== digest(effects.subscriptions)) throw Error('BRACKET_SUBSCRIPTION_DRIFT');
 if (!socket || typeof socket !== 'object' || events[1].sha256 !== digest(socket))
  throw Error('BRACKET_SOCKET_MISMATCH');
 // The legacy validator supplies its existing field, identity, expiry and effect
 // checks; changing the copy's schema version does not alter a v1 receipt.
 const legacy = validateAssessmentEffects({...input, qualification: {...q, schemaVersion: 1}});
 if (legacy.kind !== 'first-party-list-realtime') throw Error('STRICT_REALTIME_REQUIRED');
 return {schemaVersion: 2, evidenceShapeValid: true, nativeExecutionVerified: false,
  noTransientSideEffectsProven: false, writeAuthorized: false, emailAllowed: false};
}
