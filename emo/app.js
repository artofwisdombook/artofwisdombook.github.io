// app.js — the face, the mood and the voice.
// Two eyes on a black screen. They follow his face, blink with him, flinch when he blows
// or points a finger at them. It does not talk: it chirps, coos and grumbles, like EMO does.

import { senses, startCamera, startMic, loadFaceModel, loadHandModel, tick, hasCamera, debug as sensesDebug, probe, frameShot } from './senses.js';

const cv = document.getElementById('face');
const ctx = cv.getContext('2d', { alpha: false });
const hintEl = document.getElementById('hint');
const chipsEl = document.getElementById('chips');
const chipCam = document.getElementById('chip-cam');
const chipMic = document.getElementById('chip-mic');

let W = 0, H = 0, DPR = 1;

function resize() {
  DPR = Math.min(window.devicePixelRatio || 1, 2.5);
  W = window.innerWidth;
  H = window.innerHeight;
  cv.width = Math.round(W * DPR);
  cv.height = Math.round(H * DPR);
  cv.style.width = W + 'px';
  cv.style.height = H + 'px';
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
}
addEventListener('resize', resize);
addEventListener('orientationchange', () => setTimeout(resize, 200));

// ---- sound --------------------------------------------------------------
// Everything is synthesised here, so there is nothing to download and nothing to license.

let actx = null, master = null;
function audio() {
  if (!actx) {
    const AC = window.AudioContext || window.webkitAudioContext;
    actx = new AC();
    master = actx.createGain();
    master.gain.value = 0.55;
    master.connect(actx.destination);
  }
  if (actx.state === 'suspended') actx.resume().catch(() => {});
  return actx;
}

function blip(o) {
  const a = audio();
  const dur = o.dur || 0.12;
  const t0 = a.currentTime + (o.delay || 0);
  const osc = a.createOscillator();
  const g = a.createGain();
  osc.type = o.type || 'sine';
  osc.frequency.setValueAtTime(o.f0, t0);
  if (o.f1) osc.frequency.exponentialRampToValueAtTime(Math.max(40, o.f1), t0 + dur);
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.linearRampToValueAtTime(o.gain || 0.14, t0 + 0.012);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  osc.connect(g).connect(master);
  osc.start(t0);
  osc.stop(t0 + dur + 0.03);
}

function noise(o) {
  const a = audio();
  const dur = o.dur || 0.2;
  const t0 = a.currentTime + (o.delay || 0);
  const len = Math.max(1, Math.floor(a.sampleRate * dur));
  const buf = a.createBuffer(1, len, a.sampleRate);
  const d = buf.getChannelData(0);
  for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len);
  const src = a.createBufferSource();
  src.buffer = buf;
  const f = a.createBiquadFilter();
  f.type = 'bandpass';
  f.frequency.setValueAtTime(o.f0 || 1200, t0);
  f.frequency.exponentialRampToValueAtTime(Math.max(80, o.f1 || 300), t0 + dur);
  f.Q.value = 1.1;
  const g = a.createGain();
  g.gain.setValueAtTime(o.gain || 0.10, t0);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  src.connect(f).connect(g).connect(master);
  src.start(t0);
}

let lastSfx = 0;
function sfx(name) {
  const now = performance.now();
  if (now - lastSfx < 120) return;   // never two sounds on top of each other
  lastSfx = now;
  switch (name) {
    case 'greet':                       // a rising three-note chirp
      blip({ f0: 520, f1: 760, dur: 0.09, type: 'sine', gain: 0.13 });
      blip({ f0: 780, f1: 1040, dur: 0.10, delay: 0.10, gain: 0.13 });
      blip({ f0: 1050, f1: 1200, dur: 0.10, delay: 0.21, gain: 0.11 });
      break;
    case 'warm':                        // the one it remembers: a trill
      for (let i = 0; i < 5; i++) blip({ f0: 900 + i * 90, f1: 1000 + i * 95, dur: 0.055, delay: i * 0.055, gain: 0.10 });
      break;
    case 'happy':                       // being petted
      blip({ f0: 880, f1: 1240, dur: 0.075, gain: 0.12 });
      blip({ f0: 1240, f1: 980, dur: 0.09, delay: 0.08, gain: 0.10 });
      break;
    case 'trill':                       // delighted
      for (let i = 0; i < 4; i++) blip({ f0: 1100 + (i % 2) * 220, f1: 1250 + (i % 2) * 200, dur: 0.05, delay: i * 0.052, gain: 0.09 });
      break;
    case 'coo':                         // content, half asleep
      blip({ f0: 300, f1: 430, dur: 0.28, type: 'sine', gain: 0.10 });
      blip({ f0: 430, f1: 330, dur: 0.34, delay: 0.26, gain: 0.09 });
      break;
    case 'grumble':                     // complaining after the blow
      blip({ f0: 130, f1: 92, dur: 0.34, type: 'sawtooth', gain: 0.10 });
      blip({ f0: 138, f1: 96, dur: 0.34, type: 'sawtooth', gain: 0.08, delay: 0.01 });
      noise({ dur: 0.3, f0: 500, f1: 180, gain: 0.05, delay: 0.02 });
      break;
    case 'squeak':                      // the finger gun
      blip({ f0: 1400, f1: 420, dur: 0.20, type: 'sine', gain: 0.13 });
      blip({ f0: 900, f1: 300, dur: 0.16, delay: 0.14, gain: 0.08 });
      break;
    case 'startle':                     // a loud bang in the room
      noise({ dur: 0.12, f0: 2400, f1: 600, gain: 0.13 });
      blip({ f0: 760, f1: 300, dur: 0.16, delay: 0.02, type: 'triangle', gain: 0.11 });
      break;
    case 'sigh':                        // bored
      noise({ dur: 0.55, f0: 900, f1: 260, gain: 0.055 });
      blip({ f0: 400, f1: 240, dur: 0.5, type: 'sine', gain: 0.06, delay: 0.03 });
      break;
    case 'hmm':                         // thinking / looking around
      blip({ f0: 620, f1: 540, dur: 0.09, gain: 0.09 });
      blip({ f0: 560, f1: 470, dur: 0.13, delay: 0.11, gain: 0.08 });
      break;
    case 'boop':                        // a tap
      blip({ f0: 980, f1: 780, dur: 0.07, type: 'triangle', gain: 0.10 });
      break;
  }
}

// ---- pose ---------------------------------------------------------------

const BASE = { open: 1, wide: 0, squint: 0, tilt: 0, ox: 0, oy: 0, scale: 1, glow: 1 };
const P = Object.assign({ gx: 0, gy: 0 }, BASE);   // what is drawn
const T = Object.assign({ gx: 0, gy: 0 }, BASE);   // what it is easing towards

const RATE = { open: 0.26, wide: 0.11, squint: 0.16, tilt: 0.10, ox: 0.085, oy: 0.085, scale: 0.085, glow: 0.10, gx: 0.16, gy: 0.16 };

let poseToken = 0;
function pose(p, holdMs, after) {
  const token = ++poseToken;
  Object.assign(T, p);
  setTimeout(() => {
    if (token !== poseToken) return;
    Object.assign(T, BASE);
    if (after) after();
  }, holdMs);
}

// ---- blinking -----------------------------------------------------------

let blinkStart = -1, blinkDur = 150, nextBlinkAt = 1200, doubleBlinkAt = -1;
let sensedBlink = 0;

function scheduleBlink(now) { nextBlinkAt = now + 2400 + Math.random() * 4200; }
function startBlink(now) {
  blinkStart = now;
  blinkDur = 120 + Math.random() * 60;
  if (Math.random() < 0.22) doubleBlinkAt = now + blinkDur + 190;
}

// ---- memory of him ------------------------------------------------------
// Cheap, local, and only ever on this device: how many times it has seen him.

const MEM_KEY = 'emo.visits.v1';
let mem = { visits: 0, last: 0 };
try { mem = Object.assign(mem, JSON.parse(localStorage.getItem(MEM_KEY) || '{}')); } catch (e) {}

function rememberVisit() {
  const now = Date.now();
  const backSoon = mem.visits > 0 && now - (mem.last || 0) < 1000 * 60 * 60 * 24 * 7;
  mem = { visits: (mem.visits || 0) + 1, last: now, backSoon };
  try { localStorage.setItem(MEM_KEY, JSON.stringify(mem)); } catch (e) {}
  return backSoon;
}

// ---- reactions ----------------------------------------------------------

let lastBlowAt = 0, lastLoudAt = 0, lastGunAt = 0, gunSince = 0;
let lastOtherAt = 0, sulkUntil = 0;
let lastInteractAt = 0, lastSeenQuip = 0, leftAt = 0;

function happy(ms) {
  pose({ squint: 0.92, open: 1, oy: -3, scale: 1.03, glow: 1.15 }, ms || 700);
}

function greet(now, warm) {
  pose({ open: 1.1, wide: 0.6, scale: 1.05, glow: 1.25, oy: -4 }, 620, () => {
    happy(520);
    if (warm) { doubleBlinkAt = performance.now() + 300; }
  });
  sfx(warm ? 'warm' : 'greet');
  lastSeenQuip = now;
}

function reactBlow(now) {
  lastBlowAt = now;
  lastInteractAt = now;
  const dir = Math.random() < 0.5 ? -1 : 1;
  // leans away like something hit it in the face, then complains
  pose({ ox: dir * W * 0.15, oy: H * 0.05, tilt: dir * 0.10, scale: 0.89, squint: 0.6, wide: 0.45, glow: 0.85 }, 950, () => {
    pose({ ox: dir * W * 0.03, squint: 0.25, scale: 1.0 }, 420, () => {
      pose({ squint: 0.95, open: 0.8 }, 520);
      sfx(Math.random() < 0.55 ? 'grumble' : 'trill');
    });
  });
  sfx('squeak');
  buzz(18);
}

function reactLoud(now) {
  lastLoudAt = now;
  pose({ wide: 1, open: 1.15, oy: -10, scale: 1.06, glow: 1.35 }, 480, () => {
    pose({ gx: Math.random() < 0.5 ? -0.8 : 0.8, wide: 0.35 }, 500);
  });
  sfx('startle');
}

function reactGun(now, handX) {
  lastGunAt = now;
  lastInteractAt = now;
  const away = handX > 0.5 ? -1 : 1;
  // ducks and shuts its eyes, the way EMO does
  pose({ ox: away * W * 0.17, oy: H * 0.055, tilt: away * 0.12, scale: 0.87, wide: 1, open: 0.18, squint: 1, glow: 1.2 }, 700, () => {
    pose({ ox: away * W * 0.06, open: 1.05, squint: 0.2, scale: 0.95 }, 420, () => {
      pose({ squint: 0.8, open: 0.9 }, 380, () => sfx('grumble'));
    });
  });
  sfx('squeak');
  buzz([12, 40, 12]);
}

function reactOther(now, other) {
  lastOtherAt = now;
  sulkUntil = now + 6500;
  const side = other.x > 0.5 ? 1 : -1;
  // looks at whoever just walked in
  pose({ gx: clamp((other.x - 0.5) * 2.4, -1, 1), gy: clamp((other.y - 0.5) * 2.4, -1, 1) * 0.6,
         open: 1.06, wide: 0.4, tilt: side * 0.04 }, 850, () => {
    // then turns its back on him and sulks
    pose({ gx: -side * 0.9, gy: 0.3, tilt: -side * 0.10, squint: 0.5, open: 0.92, scale: 0.97, glow: 0.75 }, 2400, () => sfx('coo'));
  });
  sfx('hmm');
}

function buzz(pattern) {
  try { if (navigator.vibrate) navigator.vibrate(pattern); } catch (e) {}
}

// ---- drawing ------------------------------------------------------------

function roundedPath(x, y, w, h, r) {
  const [tl, tr, br, bl] = r;
  ctx.beginPath();
  ctx.moveTo(x + tl, y);
  ctx.lineTo(x + w - tr, y);
  if (tr) ctx.quadraticCurveTo(x + w, y, x + w, y + tr); else ctx.lineTo(x + w, y);
  ctx.lineTo(x + w, y + h - br);
  if (br) ctx.quadraticCurveTo(x + w, y + h, x + w - br, y + h); else ctx.lineTo(x + w, y + h);
  ctx.lineTo(x + bl, y + h);
  if (bl) ctx.quadraticCurveTo(x, y + h, x, y + h - bl); else ctx.lineTo(x, y + h);
  ctx.lineTo(x, y + tl);
  if (tl) ctx.quadraticCurveTo(x, y, x + tl, y); else ctx.lineTo(x, y);
  ctx.closePath();
}

function drawEye(cx, cy, w, h, dome, gx, gy, glow) {
  const r = Math.min(w, h) * 0.36;
  const top = Math.min(r, h * 0.5);
  const bottom = dome ? 0 : Math.min(r, h * 0.5);

  ctx.save();
  ctx.shadowColor = 'rgba(70,220,255,' + (0.55 * glow) + ')';
  ctx.shadowBlur = 34 * glow;
  const g = ctx.createLinearGradient(cx, cy - h / 2, cx, cy + h / 2);
  g.addColorStop(0, '#ffffff');
  g.addColorStop(0.28, '#a9f6ff');
  g.addColorStop(0.72, '#46d9f7');
  g.addColorStop(1, '#0f93c6');
  ctx.fillStyle = g;
  roundedPath(cx - w / 2, cy - h / 2, w, h, [top, top, bottom, bottom]);
  ctx.fill();
  ctx.restore();

  ctx.save();
  roundedPath(cx - w / 2, cy - h / 2, w, h, [top, top, bottom, bottom]);
  ctx.clip();
  const px = cx + gx * w * 0.20;
  const py = cy + gy * h * 0.16;
  ctx.beginPath();
  ctx.ellipse(px, py, w * 0.175, Math.max(1, h * 0.20), 0, 0, Math.PI * 2);
  ctx.fillStyle = 'rgba(3,10,15,0.90)';
  ctx.fill();
  ctx.beginPath();
  ctx.arc(px - w * 0.065, py - h * 0.085, Math.max(0.6, w * 0.05), 0, Math.PI * 2);
  ctx.fillStyle = 'rgba(255,255,255,0.9)';
  ctx.fill();
  ctx.restore();
}

function render(now) {
  for (const k in RATE) P[k] += (T[k] - P[k]) * RATE[k];

  let ownBlink = 0;
  if (blinkStart > 0) {
    const t = (now - blinkStart) / blinkDur;
    if (t >= 1) blinkStart = -1;
    else ownBlink = Math.sin(Math.PI * Math.min(1, t));
  }
  if (doubleBlinkAt > 0 && now >= doubleBlinkAt) { doubleBlinkAt = -1; startBlink(now); }
  if (now > nextBlinkAt && blinkStart < 0) { startBlink(now); scheduleBlink(now); }
  const blink = Math.max(ownBlink, sensedBlink * 0.85);

  const breath = Math.sin(now * 0.0011) * 2.2;
  const sway = Math.sin(now * 0.00047) * 3.2;

  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  ctx.fillStyle = '#000000';
  ctx.fillRect(0, 0, W, H);

  const cx = W / 2 + P.ox + sway;
  const cy = H * 0.46 + P.oy + breath;

  const glowR = Math.max(W, H) * 0.62;
  const rg = ctx.createRadialGradient(cx, cy, 0, cx, cy, glowR);
  rg.addColorStop(0, 'rgba(26,96,124,0.30)');
  rg.addColorStop(0.45, 'rgba(10,40,54,0.14)');
  rg.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = rg;
  ctx.fillRect(0, 0, W, H);

  const u = Math.min(W * 0.86, H * 0.60);
  const ew = u * 0.33;
  const gap = ew * 0.66;
  const openRaw = P.open * (1 - blink) * (1 - P.squint * 0.58) + P.wide * 0.12;
  const open = Math.max(0.045, Math.min(1.2, openRaw));
  const eh = ew * open;
  const wEye = ew * (1 + P.wide * 0.05);
  const dome = P.squint > 0.55;

  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(P.tilt);
  ctx.scale(P.scale, P.scale);
  const off = gap / 2 + wEye / 2;
  drawEye(-off, 0, wEye, eh, dome, P.gx, P.gy, P.glow);
  drawEye(off, 0, wEye, eh, dome, P.gx, P.gy, P.glow);
  ctx.restore();

  const vg = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.30, W / 2, H / 2, Math.max(W, H) * 0.78);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.62)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);

  const gl = ctx.createLinearGradient(0, 0, W, H);
  gl.addColorStop(0, 'rgba(255,255,255,0.035)');
  gl.addColorStop(0.35, 'rgba(255,255,255,0.00)');
  gl.addColorStop(1, 'rgba(255,255,255,0.015)');
  ctx.fillStyle = gl;
  ctx.fillRect(0, 0, W, H);
}

// ---- mind ---------------------------------------------------------------

let nextWander = 0, nextIdleAt = 0, idleIndex = 0;
let dragging = false, dragStart = 0, dragMoved = 0, dragTimer = null;
let metOnce = false;

function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

function mind(now) {
  const f = senses.face;
  const hand = senses.hand;

  if (senses.faces >= 2 && senses.other && now - lastOtherAt > 15000) reactOther(now, senses.other);

  if (!dragging && now > sulkUntil) {
    if (f) {
      T.gx = clamp((f.x - 0.5) * 2.4, -1, 1) * 0.85;
      T.gy = clamp((f.y - 0.5) * 2.4, -1, 1) * 0.7;
      sensedBlink += (f.blink - sensedBlink) * 0.5;
      if (!metOnce) { metOnce = true; greet(now, !!mem.backSoon); }
      leftAt = 0;
    } else if (hand) {
      T.gx = clamp((hand.x - 0.5) * 2.4, -1, 1) * 0.75;
      T.gy = clamp((hand.y - 0.5) * 2.4, -1, 1) * 0.55;
      sensedBlink *= 0.9;
    } else {
      sensedBlink *= 0.9;
      if (now > nextWander) {
        T.gx = (Math.random() - 0.5) * 1.1;
        T.gy = (Math.random() - 0.5) * 0.7;
        nextWander = now + 2200 + Math.random() * 3600;
      }
    }
  }

  // it noticed he left
  if (senses.cam && senses.faceModel && !f) {
    if (!leftAt) leftAt = now;
    else if (now - leftAt > 14000 && now - lastSeenQuip > 30000) {
      // looks around for him, a little put out
      pose({ gx: -0.9, tilt: -0.05 }, 700, () => pose({ gx: 0.9, tilt: 0.05 }, 700, () => sfx('coo')));
      lastSeenQuip = now;
    }
  } else leftAt = 0;

  if (senses.blow > 0.9 && now - lastBlowAt > 2600) reactBlow(now);
  if (senses.loud > 0.9 && now - lastLoudAt > 5000) reactLoud(now);

  if (hand && hand.gun) {
    if (!gunSince) gunSince = now;
    if (now - gunSince > 240 && now - lastGunAt > 5200) { reactGun(now, hand.x); gunSince = 0; }
  } else gunSince = 0;

  // never frozen: small things it does on its own
  if (now > nextIdleAt) {
    nextIdleAt = now + 9000 + Math.random() * 16000;
    if (!dragging && now - lastInteractAt > 6000) {
      const r = idleIndex++ % 5;
      if (r === 0) { pose({ gx: Math.random() < 0.5 ? -1 : 1, tilt: (Math.random() - 0.5) * 0.06 }, 900, () => sfx('hmm')); }
      else if (r === 1) { doubleBlinkAt = now + 120; }
      else if (r === 2) { pose({ open: 0.25, squint: 0.6, oy: 4 }, 700, () => sfx('coo')); }
      else if (r === 3) { pose({ wide: 0.7, open: 1.1, scale: 1.04 }, 450, () => happy(400)); }
      else { sfx('sigh'); pose({ open: 0.6, oy: 6, tilt: 0.05 }, 900); }
    }
  }
}

// ---- input --------------------------------------------------------------

let started = false, startedAt = 0;

function setChip(el, state) {
  el.classList.remove('on', 'no');
  if (state === 'on') el.classList.add('on');
  else if (state === 'no') el.classList.add('no');
}

async function tryCamera() {
  if (!hasCamera()) return false;
  try {
    await startCamera();
    setChip(chipCam, 'on');
    hintEl.lastChild.textContent = 'المس الشاشة عشان أسمعك';
    loadFaceModel().catch(() => {});
    setTimeout(() => { if (senses.cam) loadHandModel().catch(() => {}); }, 1200);
    return true;
  } catch (e) {
    setChip(chipCam, 'no');
    hintEl.lastChild.textContent = 'مش شايف. المس عشان أحاول تاني';
    return false;
  }
}

async function begin() {
  if (started) return;
  started = true;
  startedAt = performance.now();
  hintEl.classList.add('gone');
  chipsEl.classList.add('live');
  audio();
  rememberVisit();

  try {
    if (!matchMedia('(display-mode: standalone)').matches && document.documentElement.requestFullscreen) {
      await document.documentElement.requestFullscreen().catch(() => {});
    }
  } catch (e) {}

  wakeLock();

  if (!hasCamera()) return;

  // a second try, now that there has been a tap
  if (!senses.cam) await tryCamera();

  try {
    await startMic();
    setChip(chipMic, 'on');
  } catch (e) {
    setChip(chipMic, 'no');
  }

  if (!senses.cam) { pose({ squint: 0.8, open: 0.85 }, 900, () => sfx('coo')); }
}

// the eyes go looking for him as soon as the page opens, without waiting for a tap
setTimeout(() => { if (!started) tryCamera(); }, 400);

let wakeLockRef = null;
async function wakeLock() {
  try {
    if ('wakeLock' in navigator && !wakeLockRef) {
      wakeLockRef = await navigator.wakeLock.request('screen');
      wakeLockRef.addEventListener('release', () => { wakeLockRef = null; });
    }
  } catch (e) {}
}

document.addEventListener('visibilitychange', () => {
  if (!document.hidden && started && !wakeLockRef) wakeLock();
});

cv.addEventListener('pointerdown', (e) => {
  lastInteractAt = performance.now();
  if (!started) { begin(); }
  // the eyes go to the finger straight away
  T.gx = clamp((e.clientX / W - 0.5) * 2.4, -1, 1);
  T.gy = clamp((e.clientY / H - 0.5) * 2.4, -1, 1);
  dragging = true;
  dragStart = performance.now();
  dragMoved = 0;
  clearTimeout(dragTimer);
  dragTimer = setTimeout(() => {
    if (dragging && dragMoved < 14) {
      // held down: being petted
      pose({ squint: 1, open: 0.5, scale: 1.05, glow: 1.25 }, 1100);
      sfx('trill');
      buzz(10);
    }
  }, 620);
  try { cv.setPointerCapture(e.pointerId); } catch (err) {}
}, { passive: true });

cv.addEventListener('pointermove', (e) => {
  if (!dragging) return;
  lastInteractAt = performance.now();
  dragMoved += Math.abs(e.movementX || 0) + Math.abs(e.movementY || 0);
  T.gx = clamp((e.clientX / W - 0.5) * 2.4, -1, 1);
  T.gy = clamp((e.clientY / H - 0.5) * 2.4, -1, 1);
  T.ox = clamp((e.clientX - W / 2) * 0.05, -W * 0.06, W * 0.06);
}, { passive: true });

cv.addEventListener('pointerup', () => {
  clearTimeout(dragTimer);
  const quick = performance.now() - dragStart < 260 && dragMoved < 14;
  dragging = false;
  T.ox = 0; T.oy = 0;
  if (quick && started) {
    pose({ squint: 0.9, oy: -4, scale: 1.04, glow: 1.15 }, 620);
    sfx('boop');
    if (Math.random() < 0.5) setTimeout(() => sfx('happy'), 140);
  }
}, { passive: true });

cv.addEventListener('pointercancel', () => { dragging = false; clearTimeout(dragTimer); }, { passive: true });

// ---- loop ---------------------------------------------------------------

let lastFrame = 0;
function frame(now) {
  requestAnimationFrame(frame);
  const dt = lastFrame ? now - lastFrame : 16;
  lastFrame = now;
  if (dt > 120) return;
  tick(now);
  if (started) mind(now);
  render(now);
}

resize();
scheduleBlink(0);
if ('serviceWorker' in navigator) {
  addEventListener('load', () => { navigator.serviceWorker.register('./sw.js').catch(() => {}); });
}
requestAnimationFrame(frame);

// a small hook so the build can be checked from outside without touching the page
window.__emo = { senses, P, T, sfx, mem, debug: sensesDebug, probe, frameShot };
