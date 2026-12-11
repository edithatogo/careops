// SPDX-License-Identifier: Apache-2.0
// Optional source-only media qualification helpers. No tenant, storage or auth operations.
const FORMATS = ['audio/ogg','audio/mp4','audio/3gpp'];
// Match CD-01 containers, and keep the actual codec for the native playback matrix.
const QUALIFIED_MIME = new Map([
  ['audio/ogg','audio/ogg'],['audio/ogg;codecs=opus','audio/ogg'],
  ['audio/mp4','audio/mp4'],['audio/mp4;codecs=mp4a.40.2','audio/mp4'],
  ['audio/3gpp','audio/3gpp'],['audio/3gpp;codecs=mp4a.40.2','audio/3gpp']
]);
export function selectRecordingType(supported) {
  if (typeof supported !== 'function') return null;
  try { return FORMATS.find(mime=>supported(mime)===true)??null; } catch { return null; }
}
export function seekTarget(position,duration,delta) {
  if (![position,duration,delta].every(Number.isFinite) || duration<=0 || position<0 || position>duration) return null;
  return Math.max(0,Math.min(duration,position+delta));
}
export function transportAction(e) {
  if (!e || e.focused!==true || e.repeat!==false || e.modified!==false || e.composing!==false) return null;
  return new Map([['Space','toggle'],['ArrowLeft','back'],['ArrowRight','forward']]).get(e.code)??null;
}
const FEATURES = ['pause-resume','seek-rewind','speed','foot-pedal','headset','insert-overwrite','long-dictation','accessibility'];
const RESULTS = ['pass','fail','unknown'];
export function assessGap(gap) {
  if (!gap || !FEATURES.includes(gap.feature) || typeof gap.required!=='boolean' || typeof gap.approved!=='boolean' ||
      !['native','candidate','absence','rollback'].every(k=>RESULTS.includes(gap[k]))) throw new TypeError('invalid gap evidence');
  const hold=gap.required?'hold-baseline':'defer';
  if (gap.native==='pass') return {decision:'native',reason:'native-pass'};
  if (gap.native==='unknown') return {decision:hold,reason:'native-unverified'};
  if (gap.candidate==='pass' && gap.absence==='pass' && gap.rollback==='pass' && gap.approved) return {decision:'eligible-extension',reason:'owner-decision-required'};
  return {decision:hold,reason:'extension-unqualified'};
}
// Source preflight only; not a media decoder, cryptographic receipt or server permission check.
export function acceptedRecording(clip,limits) {
  if (!clip || !limits || !Number.isSafeInteger(limits.maxBytes) || limits.maxBytes<12 || !Number.isFinite(limits.maxSeconds) || limits.maxSeconds<=0 ||
      clip.complete!==true || clip.interrupted!==false || !Number.isSafeInteger(clip.bytes) || clip.bytes<12 || clip.bytes>limits.maxBytes ||
      !Number.isFinite(clip.seconds) || clip.seconds<=0 || clip.seconds>limits.maxSeconds) return null;
  return QUALIFIED_MIME.get(clip.mime)??null;
}
