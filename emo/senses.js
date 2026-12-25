// senses.js — camera, microphone and the on-device vision models.
// Everything runs locally in the browser: no server, no API key, no network calls after the files load.

import { FilesetResolver, FaceLandmarker, HandLandmarker } from './lib/tasks-vision/vision_bundle.mjs';

export const senses = {
  cam: false,          // camera stream live
  mic: false,          // microphone stream live
  faceModel: false,    // face model loaded
  handModel: false,    // hand model loaded
  face: null,          // {x, y, size, blink, at}  x/y normalised 0..1 in *mirrored* space
  other: null,         // a second face in the frame, same shape, no identity
  faces: 0,            // how many faces the last pass found
  whisper: 0,          // quiet, close, voiced sound
  rhythm: 0,           // regular beats in the room
  hand: null,          // {x, y, size, gun, at}
  level: 0,            // mic loudness 0..1
  blow: 0,             // blow confidence 0..1
  loud: 0,             // sudden loud sound 0..1
  lastFaceAt: 0
};

let video = null, camStream = null, micStream = null;
let audioCtx = null, analyser = null, freq = null, timeBuf = null;
let faceLM = null, handLM = null;
let lastFaceRun = 0, lastHandRun = 0, faceInterval = 60, handInterval = 150;
let lastFaceCount = -1, lastFaceErr = '', lastHandCount = -1, faceSets = 0, faceNulls = 0, lastSetAt = 0;
let blowStreak = 0, loudStreak = 0, whisperStreak = 0;
let energyAvg = 0, lastOnset = 0, onsetTimes = [];
let audioSmooth = 0;

const WASM_DIR = new URL('./lib/tasks-vision/wasm', import.meta.url).href;
const FACE_MODEL = new URL('./models/face_landmarker.task', import.meta.url).href;
const HAND_MODEL = new URL('./models/hand_landmarker.task', import.meta.url).href;

export function hasCamera() {
  return !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
}

export async function startCamera() {
  if (!hasCamera()) throw new Error('no-getusermedia');
  if (camStream) return camStream;
  video = document.getElementById('cam');
  camStream = await navigator.mediaDevices.getUserMedia({
    video: { facingMode: 'user', width: { ideal: 640 }, height: { ideal: 480 } },
    audio: false
  });
  video.srcObject = camStream;
  video.setAttribute('playsinline', '');
  try { await video.play(); } catch (e) { /* autoplay blocked; the stream is still there */ }
  senses.cam = true;
  return camStream;
}

export function stopCamera() {
  if (camStream) { camStream.getTracks().forEach(t => t.stop()); camStream = null; }
  senses.cam = false;
  senses.face = null;
}

export async function startMic() {
  if (!hasCamera()) throw new Error('no-getusermedia');
  if (micStream) return micStream;
  micStream = await navigator.mediaDevices.getUserMedia({
    audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false }
  });
  const AC = window.AudioContext || window.webkitAudioContext;
  audioCtx = new AC();
  if (audioCtx.state === 'suspended') { try { await audioCtx.resume(); } catch (e) {} }
  const src = audioCtx.createMediaStreamSource(micStream);
  analyser = audioCtx.createAnalyser();
  analyser.fftSize = 1024;
  analyser.smoothingTimeConstant = 0.35;
  src.connect(analyser);
  freq = new Uint8Array(analyser.frequencyBinCount);
  timeBuf = new Uint8Array(analyser.fftSize);
  senses.mic = true;
  return micStream;
}

export function stopMic() {
  if (micStream) { micStream.getTracks().forEach(t => t.stop()); micStream = null; }
  if (audioCtx) { try { audioCtx.close(); } catch (e) {} audioCtx = null; analyser = null; }
  senses.mic = false; senses.level = 0; senses.blow = 0; senses.loud = 0;
}

function simdOk() {
  try {
    // eslint-disable-next-line no-new-func
    return WebAssembly.validate(new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0, 1, 5, 1, 96, 0, 1, 123, 3, 2, 1, 0, 10, 10, 1, 8, 0, 65, 0, 253, 15, 253, 98, 11]));
  } catch (e) { return false; }
}

export async function loadFaceModel() {
  if (faceLM) return faceLM;
  if (!simdOk()) throw new Error('no-wasm-simd');
  const fileset = await FilesetResolver.forVisionTasks(WASM_DIR);
  const forceCpu = /(?:^|[?&])delegate=cpu/.test(location.search);
  const opts = (delegate) => ({
    baseOptions: { modelAssetPath: FACE_MODEL, delegate },
    runningMode: 'VIDEO',
    numFaces: 2,
    outputFaceBlendshapes: true,
    outputFacialTransformationMatrixes: false
  });
  try {
    faceLM = await FaceLandmarker.createFromOptions(fileset, opts(forceCpu ? 'CPU' : 'GPU'));
  } catch (e) {
    faceLM = await FaceLandmarker.createFromOptions(fileset, opts('CPU'));
  }
  senses.faceModel = true;
  return faceLM;
}

export async function loadHandModel() {
  if (handLM) return handLM;
  if (!simdOk()) throw new Error('no-wasm-simd');
  const fileset = await FilesetResolver.forVisionTasks(WASM_DIR);
  const opts = (delegate) => ({
    baseOptions: { modelAssetPath: HAND_MODEL, delegate },
    runningMode: 'VIDEO',
    numHands: 1
  });
  try {
    handLM = await HandLandmarker.createFromOptions(fileset, opts('GPU'));
  } catch (e) {
    handLM = await HandLandmarker.createFromOptions(fileset, opts('CPU'));
  }
  senses.handModel = true;
  return handLM;
}

// ---- microphone analysis -------------------------------------------------

function analyseAudio() {
  if (!analyser) { senses.level = 0; senses.blow = 0; senses.loud = 0; return; }
  analyser.getByteFrequencyData(freq);
  analyser.getByteTimeDomainData(timeBuf);

  let sum = 0;
  for (let i = 0; i < timeBuf.length; i++) {
    const v = (timeBuf[i] - 128) / 128;
    sum += v * v;
  }
  const rms = Math.sqrt(sum / timeBuf.length);

  // Spectral flatness over the low/mid band separates broadband noise (a breath)
  // from voiced sound (speech, music), which is harmonic and therefore peaky.
  let logSum = 0, linSum = 0, n = 0;
  for (let i = 2; i < 96; i++) {
    const m = freq[i] / 255;
    linSum += m;
    logSum += Math.log(m + 1e-4);
    n++;
  }
  const flat = Math.exp(logSum / n) / (linSum / n + 1e-6);

  audioSmooth += (rms - audioSmooth) * 0.35;
  senses.level = Math.min(1, audioSmooth * 3.2);

  const isBlow = rms > 0.085 && flat > 0.42;
  const isLoud = rms > 0.42;

  blowStreak = isBlow ? blowStreak + 1 : Math.max(0, blowStreak - 2);
  loudStreak = isLoud ? loudStreak + 1 : Math.max(0, loudStreak - 2);

  senses.blow = Math.min(1, blowStreak / 4);
  senses.loud = Math.min(1, loudStreak / 3);

  const isWhisper = rms > 0.012 && rms < 0.075 && flat < 0.36;
  whisperStreak = isWhisper ? whisperStreak + 1 : Math.max(0, whisperStreak - 1);
  senses.whisper = Math.min(1, whisperStreak / 12);

  // a steady beat: onsets that keep coming at a regular interval
  const t = performance.now();
  if (rms > energyAvg * 1.7 + 0.02 && t - lastOnset > 170) {
    lastOnset = t;
    onsetTimes.push(t);
    if (onsetTimes.length > 14) onsetTimes.shift();
  }
  energyAvg += (rms - energyAvg) * 0.06;
  if (onsetTimes.length >= 5) {
    const r = onsetTimes.slice(-5);
    const d = [];
    for (let i = 1; i < r.length; i++) d.push(r[i] - r[i - 1]);
    const m = d.reduce((a, b) => a + b, 0) / d.length;
    const v = d.reduce((a, b) => a + (b - m) * (b - m), 0) / d.length;
    const cv = m ? Math.sqrt(v) / m : 9;
    senses.rhythm = (cv < 0.32 && m > 240 && m < 1200 && t - r[r.length - 1] < 1400) ? 1 : 0;
  } else senses.rhythm = 0;
}

// ---- vision --------------------------------------------------------------

function bboxOf(lm) {
  let minX = 1, maxX = 0, minY = 1, maxY = 0;
  for (let i = 0; i < lm.length; i++) {
    const p = lm[i];
    if (p.x < minX) minX = p.x;
    if (p.x > maxX) maxX = p.x;
    if (p.y < minY) minY = p.y;
    if (p.y > maxY) maxY = p.y;
  }
  return { minX, maxX, minY, maxY, w: maxX - minX };
}

function readFace(result) {
  const lms = result.faceLandmarks || [];
  senses.faces = lms.length;
  if (!lms.length) { senses.face = null; senses.other = null; return; }

  const boxes = lms.map((lm, i) => ({ i, b: bboxOf(lm) }));

  // keep following the same person between passes: nearest to where the first face was
  let primary = null;
  if (senses.face) {
    let bestD = 1e9;
    for (const c of boxes) {
      const cx = 1 - (c.b.minX + c.b.maxX) / 2;
      const cy = (c.b.minY + c.b.maxY) / 2;
      const d = Math.hypot(cx - senses.face.x, cy - senses.face.y);
      if (d < bestD) { bestD = d; primary = c; }
    }
    if (bestD > 0.35) primary = null;
  }
  if (!primary) primary = boxes.reduce((a, b) => (b.b.w > a.b.w ? b : a));

  const rest = boxes.filter(c => c !== primary);
  if (rest.length) {
    const o = rest.reduce((a, b) => (b.b.w > a.b.w ? b : a));
    senses.other = {
      x: 1 - (o.b.minX + o.b.maxX) / 2,
      y: (o.b.minY + o.b.maxY) / 2,
      size: o.b.w
    };
  } else senses.other = null;

  let blink = 0, jaw = 0, smile = 0;
  const bs = result.faceBlendshapes && result.faceBlendshapes[primary.i];
  if (bs && bs.categories) {
    let l = 0, r = 0, sl = 0, sr = 0;
    for (const c of bs.categories) {
      if (c.categoryName === 'eyeBlinkLeft') l = c.score;
      else if (c.categoryName === 'eyeBlinkRight') r = c.score;
      else if (c.categoryName === 'jawOpen') jaw = c.score;
      else if (c.categoryName === 'mouthSmileLeft') sl = c.score;
      else if (c.categoryName === 'mouthSmileRight') sr = c.score;
    }
    blink = Math.max(l, r);
    smile = (sl + sr) / 2;
  }

  senses.face = {
    x: 1 - (primary.b.minX + primary.b.maxX) / 2,   // mirrored: the preview is a mirror
    y: (primary.b.minY + primary.b.maxY) / 2,
    size: primary.b.w,
    blink,
    jaw,
    smile,
    at: performance.now()
  };
  senses.lastFaceAt = performance.now();
  faceSets++; lastSetAt = performance.now();
}

function angleAt(a, b, c) {
  const v1x = a.x - b.x, v1y = a.y - b.y;
  const v2x = c.x - b.x, v2y = c.y - b.y;
  const d1 = Math.hypot(v1x, v1y), d2 = Math.hypot(v2x, v2y);
  if (!d1 || !d2) return 0;
  let cos = (v1x * v2x + v1y * v2y) / (d1 * d2);
  cos = Math.max(-1, Math.min(1, cos));
  return Math.acos(cos) * 180 / Math.PI;
}

function isExtended(lm, mcp, pip, tip) {
  return angleAt(lm[mcp], lm[pip], lm[tip]) > 150;
}

// A finger gun, as seen from the phone: index out, the other three folded in.
function looksLikeGun(lm) {
  const index = isExtended(lm, 5, 6, 8);
  const middle = isExtended(lm, 9, 10, 12);
  const ring = isExtended(lm, 13, 14, 16);
  const pinky = isExtended(lm, 17, 18, 20);
  const palm = Math.hypot(lm[0].x - lm[9].x, lm[0].y - lm[9].y);
  return index && !middle && !ring && !pinky && palm > 0.055;
}

function readHand(result) {
  const lm = result.landmarks && result.landmarks[0];
  if (!lm || !lm.length) { senses.hand = null; return; }
  let cx = 0, cy = 0;
  for (const p of lm) { cx += p.x; cy += p.y; }
  cx /= lm.length; cy /= lm.length;
  let minX = 1, maxX = 0, minY = 1, maxY = 0;
  for (const p of lm) {
    if (p.x < minX) minX = p.x;
    if (p.x > maxX) maxX = p.x;
    if (p.y < minY) minY = p.y;
    if (p.y > maxY) maxY = p.y;
  }
  senses.hand = {
    x: 1 - cx,
    y: cy,
    size: Math.max(maxX - minX, maxY - minY),
    gun: looksLikeGun(lm),
    at: performance.now()
  };
}

export function tick(now) {
  analyseAudio();

  if (video && video.readyState >= 2 && camStream) {
    if (faceLM && now - lastFaceRun > faceInterval) {
      lastFaceRun = now;
      const t0 = performance.now();
      try {
        const r = faceLM.detectForVideo(video, now);
        lastFaceCount = (r.faceLandmarks || []).length;
        lastFaceErr = '';
        readFace(r);
      } catch (e) { lastFaceErr = String(e).slice(0, 160); }
      // a slow phone gets fewer passes, and a face counts as present for longer
      const dur = performance.now() - t0;
      faceInterval = Math.min(250, Math.max(50, dur * 1.1));
    }
    if (handLM && now - lastHandRun > handInterval) {
      lastHandRun = now;
      const t0 = performance.now();
      try {
        const rh = handLM.detectForVideo(video, now);
        lastHandCount = (rh.landmarks || []).length;
        readHand(rh);
      } catch (e) { /* a dropped frame is not fatal */ }
      const dur = performance.now() - t0;
      handInterval = Math.min(600, Math.max(140, dur * 2));
    }
  } else if (!camStream) {
    senses.face = null;
    senses.hand = null;
  }

  // a face we have not seen for a moment is a face that left
  if (senses.face && performance.now() - senses.face.at > Math.max(1500, faceInterval * 5)) { senses.face = null; senses.other = null; faceNulls++; }
  if (senses.hand && performance.now() - senses.hand.at > Math.max(900, handInterval * 4)) senses.hand = null;
}

// ---- diagnostics (used by the build check, harmless in the app) ---------

export function debug() {
  return {
    readyState: video ? video.readyState : -1,
    vw: video ? video.videoWidth : 0,
    vh: video ? video.videoHeight : 0,
    ct: video ? +video.currentTime.toFixed(2) : -1,
    paused: video ? video.paused : null,
    faceLM: !!faceLM,
    handLM: !!handLM,
    lastFaceRun: Math.round(lastFaceRun),
    faceInterval: Math.round(faceInterval),
    lastFaceCount,
    faceSets, faceNulls, sinceSet: lastSetAt ? Math.round(performance.now() - lastSetAt) : -1,
    lastFaceErr,
    lastHandCount,
    handInterval: Math.round(handInterval),
    faceAge: senses.face ? Math.round(performance.now() - senses.face.at) : -1,
    audioState: audioCtx ? audioCtx.state : null,
    audioTime: audioCtx ? +audioCtx.currentTime.toFixed(1) : -1,
    micTracks: micStream ? micStream.getAudioTracks().length : 0
  };
}

export function frameShot() {
  if (!video || !video.videoWidth) return null;
  const c = document.createElement('canvas');
  c.width = video.videoWidth; c.height = video.videoHeight;
  c.getContext('2d').drawImage(video, 0, 0);
  return c.toDataURL('image/jpeg', 0.7);
}

export function probe() {
  if (!faceLM || !video) return { error: 'not ready' };
  try {
    const r = faceLM.detectForVideo(video, performance.now());
    return { faces: (r.faceLandmarks || []).length, pts: (r.faceLandmarks && r.faceLandmarks[0] || []).length };
  } catch (e) { return { error: String(e) }; }
}
