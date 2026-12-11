// SPDX-License-Identifier: Apache-2.0
// Fictional-media device/codec probe only. Never takes a microphone, file, URL or patient input.
import { acceptedRecording, selectRecordingType, seekTarget, transportAction } from './media.mjs';
const $=id=>document.getElementById(id);
const player=$('player'), transport=$('transport');
let objectURL=null, generation=0;
const enabled=value=>{for(const id of ['clear','back','forward','rate']) $(id).disabled=!value;};
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function eventOnce(target,type,timeout=3000) {
  return new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>{target.removeEventListener(type,handler);reject(Error(`timeout:${type}`));},timeout);
    function handler(event){clearTimeout(timer);resolve(event);}
    target.addEventListener(type,handler,{once:true});
  });
}
function clear() {
  generation++;player.pause();player.removeAttribute('src');player.load();
  if(objectURL) URL.revokeObjectURL(objectURL);
  objectURL=null;enabled(false);$('rate').value='1';player.playbackRate=1;
}
function seek(delta) {
  if(!objectURL) return;
  const next=seekTarget(player.currentTime,player.duration,delta);
  if(next!==null) player.currentTime=next;
}
async function toggle() {
  if(!objectURL) return;
  const token=generation;
  if(!player.paused){generation++;player.pause();return;}
  try { await player.play(); if(token!==generation) player.pause(); }
  catch { $('status').textContent='Playback unavailable; use qualified baseline.'; }
}
function pause() { generation++;player.pause(); }
transport.addEventListener('keydown',e=>{
  const action=transportAction({code:e.code,focused:document.activeElement===transport && e.target===transport,repeat:e.repeat,modified:e.altKey||e.ctrlKey||e.metaKey||e.shiftKey,composing:e.isComposing});
  if(!action || !objectURL) return;
  e.preventDefault();if(action==='toggle') void toggle();else seek(action==='back'?-5:5);
});
transport.addEventListener('blur',pause);window.addEventListener('blur',pause);
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause();});
window.addEventListener('pagehide',clear);
$('back').onclick=()=>seek(-5);$('forward').onclick=()=>seek(5);
$('rate').onchange=()=>{if(objectURL) player.playbackRate=Number($('rate').value);};
$('clear').onclick=()=>{clear();$('status').textContent='Cleared.';};
$('run').onclick=async()=>{
  clear();$('run').disabled=true;$('status').textContent='Running synthetic probe…';$('result').textContent='';
  let context,source,stream,recorder;let interrupted=false,phase='capability';
  const chunks=[];const events=[];
  try {
    const types=['audio/ogg','audio/ogg;codecs=opus','audio/mp4','audio/mp4;codecs=mp4a.40.2','audio/mp4;codecs=opus','audio/3gpp','audio/webm;codecs=opus'];
    const support=Object.fromEntries(types.map(t=>[t,MediaRecorder.isTypeSupported(t)]));
    const mime=selectRecordingType(t=>MediaRecorder.isTypeSupported(t));
    if(!mime) throw Error('no baseline container');
    context=new AudioContext();await context.resume();
    const dest=context.createMediaStreamDestination();stream=dest.stream;
    source=context.createOscillator();source.frequency.value=440;const gain=context.createGain();gain.gain.value=0.1;
    source.connect(gain).connect(dest);source.start();
    stream.getTracks().forEach(t=>{t.addEventListener('ended',()=>{interrupted=true;});t.addEventListener('mute',()=>{interrupted=true;});});
    recorder=new MediaRecorder(stream,{mimeType:mime});
    recorder.addEventListener('dataavailable',e=>{if(e.data.size) chunks.push(e.data);});
    recorder.addEventListener('error',()=>{interrupted=true;});
    for(const event of ['start','pause','resume','stop']) recorder.addEventListener(event,()=>events.push(event));
    phase='start';let ready=eventOnce(recorder,'start');recorder.start();await ready;
    await wait(500);phase='pause';ready=eventOnce(recorder,'pause');recorder.pause();await ready;
    if(recorder.state!=='paused')throw Error('not paused');
    source.frequency.value=1200;await wait(450);source.frequency.value=660;
    phase='resume';ready=eventOnce(recorder,'resume');recorder.resume();await ready;
    if(recorder.state!=='recording')throw Error('not recording');await wait(500);
    phase='stop';ready=eventOnce(recorder,'stop');recorder.stop();await ready;
    const actual=recorder.mimeType;const clip=new Blob(chunks,{type:actual});
    if(interrupted||clip.size<12)throw Error('invalid synthetic capture');
    phase='decode';const decoded=await context.decodeAudioData(await clip.arrayBuffer());
    // Known synthetic tones: detect that both recorded sections remain and the
    // tone emitted only during pause is not materially present. Not speech QA.
    const samples=decoded.getChannelData(0), rate=decoded.sampleRate;
    function peakAmplitude(hz) {
      const window=Math.floor(rate/20);let peak=0;
      for(let i=0;i+window<=samples.length;i+=window){
        let re=0,im=0;
        for(let n=0;n<window;n++){const a=2*Math.PI*hz*n/rate;re+=samples[i+n]*Math.cos(a);im+=samples[i+n]*Math.sin(a);}
        peak=Math.max(peak,2*Math.hypot(re,im)/window);
      }
      return peak;
    }
    const tones={recordedBefore:peakAmplitude(440),pausedOnly:peakAmplitude(1200),recordedAfter:peakAmplitude(660)};
    objectURL=URL.createObjectURL(clip);const loaded=eventOnce(player,'loadedmetadata');player.src=objectURL;await loaded;
    // Diagnostic only; even a passing probe never submits audio or opens G6.
    const acceptedMime=acceptedRecording({mime:actual,bytes:clip.size,seconds:decoded.duration,complete:true,interrupted},{maxBytes:200000,maxSeconds:5});
    const result={support,requestedMime:mime,actualMime:actual,events,bytes:clip.size,decodedSeconds:decoded.duration,tones,playerDuration:Number.isFinite(player.duration)?player.duration:null,acceptedMime,syntheticOnly:true};
    $('result').textContent=JSON.stringify(result,null,2);enabled(true);$('status').textContent='Probe finished. Native qualification still required.';
  } catch {clear();$('status').textContent=`Probe held at ${phase}. Use qualified baseline.`;}
  finally {
    if(recorder && recorder.state!=='inactive') recorder.stop();
    if(source)source.stop();if(stream)stream.getTracks().forEach(t=>t.stop());if(context)await context.close();$('run').disabled=false;
  }
};
