// app.js — the face, the mood and the voice. v2.
// Eyes and a mouth on a black screen, driven by one expression state.
// It does not talk: it chirps, coos, grumbles and hums.

import { senses, startCamera, startMic, loadFaceModel, loadHandModel, tick, hasCamera, debug as sensesDebug, probe, frameShot } from './senses.js';

const cv = document.getElementById('face');
const ctx = cv.getContext('2d', { alpha: false });
const hintEl = document.getElementById('hint');
const chipsEl = document.getElementById('chips');
const chipCam = document.getElementById('chip-cam');
const chipMic = document.getElementById('chip-mic');

let W = 0, H = 0, DPR = 1;
const eyeScreen = { l: null, r: null };
let standX = 0, standTargetX = 0;
let walkAmp = 0, walkPhase = 0, lastRenderAt = 0;
let yaw = 0, yawTarget = 0;
let faceOrigin = { cx: 0, cy: 0, scale: 1, rot: 0 };
function resize() {
  DPR = Math.min(window.devicePixelRatio || 1, 2.5);
  W = window.innerWidth; H = window.innerHeight;
  cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR);
  cv.style.width = W + 'px'; cv.style.height = H + 'px';
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
}
addEventListener('resize', resize);
addEventListener('orientationchange', () => setTimeout(resize, 200));

// ---- sound: everything is synthesised here ------------------------------

let actx = null, master = null;
function audio() {
  if (!actx) {
    const AC = window.AudioContext || window.webkitAudioContext;
    actx = new AC();
    master = actx.createGain();
    master.gain.value = 1.6;
    master.connect(actx.destination);
  }
  if (actx.state === 'suspended') actx.resume().catch(() => {});
  return actx;
}
function blip(o) {
  const a = audio(), dur = o.dur || 0.10, t0 = a.currentTime + (o.delay || 0);
  const osc = a.createOscillator(), g = a.createGain();
  osc.type = o.type || 'sine';
  const f0 = o.f0, f1 = o.f1 || o.f0;
  osc.frequency.setValueAtTime(f0, t0);
  if (f1 !== f0) osc.frequency.exponentialRampToValueAtTime(Math.max(60, f1), t0 + dur * 0.92);
  const peak = o.gain || 0.12;
  const cut = o.cut || 0.012;
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.linearRampToValueAtTime(peak, t0 + 0.006);
  g.gain.setValueAtTime(peak, Math.max(t0 + 0.008, t0 + dur - cut));
  g.gain.exponentialRampToValueAtTime(0.0002, t0 + dur);
  const lp = a.createBiquadFilter();
  lp.type = 'lowpass';
  lp.frequency.value = Math.min(9000, Math.max(2400, f1 * 2.8));
  osc.connect(lp).connect(g).connect(master);
  osc.start(t0); osc.stop(t0 + dur + 0.02);
}
function noise(o) {
  const a = audio(), dur = o.dur || 0.12, t0 = a.currentTime + (o.delay || 0);
  const len = Math.max(1, Math.floor(a.sampleRate * dur));
  const buf = a.createBuffer(1, len, a.sampleRate), d = buf.getChannelData(0);
  for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1);
  const src = a.createBufferSource(); src.buffer = buf;
  const f = a.createBiquadFilter();
  f.type = 'bandpass';
  f.frequency.setValueAtTime(o.f0 || 1800, t0);
  f.frequency.exponentialRampToValueAtTime(Math.max(120, o.f1 || 600), t0 + dur);
  f.Q.value = o.q || 1.4;
  const g = a.createGain();
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.linearRampToValueAtTime(o.gain || 0.09, t0 + 0.005);
  g.gain.setValueAtTime(o.gain || 0.09, Math.max(t0 + 0.006, t0 + dur - 0.012));
  g.gain.exponentialRampToValueAtTime(0.0002, t0 + dur);
  src.connect(f).connect(g).connect(master);
  src.start(t0);
}
let lastSfx = 0;
// The voice: short, high, swept, and cut off hard. Nothing here sits in the
// speaking range and nothing fades out slowly - each sound stops dead.
const VOX = {
  greet:   [[1450, 2100, 0.10, 0.00, 0.12], [1800, 2500, 0.10, 0.13, 0.11], [2350, 2350, 0.08, 0.26, 0.09]],
  warm:    [[1150, 1320, 0.16, 0.00, 0.10]],
  happy:   [[1350, 2350, 0.12, 0.00, 0.12], [2350, 2600, 0.07, 0.13, 0.09]],
  trill:   [[1900, 2400, 0.055, 0.00, 0.10], [2100, 2600, 0.055, 0.07, 0.10], [1900, 2400, 0.055, 0.14, 0.10], [2100, 2600, 0.055, 0.21, 0.10]],
  giggle:  [[2200, 2600, 0.05, 0.00, 0.09], [2050, 2450, 0.05, 0.07, 0.09], [2200, 2600, 0.05, 0.14, 0.09], [2050, 2450, 0.05, 0.21, 0.09], [2200, 2600, 0.05, 0.28, 0.08], [2000, 2300, 0.06, 0.35, 0.07]],
  coo:     [[1050, 1280, 0.22, 0.00, 0.09], [1280, 1150, 0.13, 0.21, 0.07]],
  grumble: [[430, 300, 0.17, 0.00, 0.10, 'sawtooth'], [380, 270, 0.13, 0.16, 0.07, 'sawtooth']],
  squeak:  [[2500, 1150, 0.14, 0.00, 0.12], [1700, 900, 0.10, 0.11, 0.08]],
  startle: [[2600, 2600, 0.06, 0.00, 0.13], [2400, 1900, 0.09, 0.09, 0.10]],
  gasp:    [[1600, 2500, 0.14, 0.00, 0.11]],
  ow:      [[2300, 1200, 0.16, 0.00, 0.13], [1400, 950, 0.12, 0.15, 0.09]],
  pop:     [[1800, 2600, 0.06, 0.00, 0.11]],
  boop:    [[1500, 1560, 0.07, 0.00, 0.11]],
  cheer:   [[1600, 2600, 0.11, 0.00, 0.12], [2600, 2900, 0.09, 0.12, 0.10], [2400, 2800, 0.08, 0.23, 0.09]],
  kiss:    [[2100, 2600, 0.09, 0.00, 0.10], [2600, 2000, 0.10, 0.10, 0.09]],
  hum:     [[980, 1150, 0.26, 0.00, 0.08]],
  hiccup:  [[2200, 1500, 0.07, 0.00, 0.11]],
  beat:    [[1250, 1250, 0.05, 0.00, 0.09]],
  whistle: [[1700, 2300, 0.16, 0.00, 0.09], [2300, 1900, 0.12, 0.16, 0.08]],
  sneeze:  [[2600, 1500, 0.10, 0.00, 0.12], [2000, 1200, 0.12, 0.10, 0.10]],
  snore:   [[520, 380, 0.28, 0.00, 0.07, 'triangle']],
  sigh:    [[1000, 700, 0.26, 0.00, 0.08]],
  hmm:     [[900, 1120, 0.14, 0.00, 0.08]],
  chomp:   [[700, 520, 0.07, 0.00, 0.10, 'square']],
  nibble:  [[1100, 900, 0.05, 0.00, 0.08]]
};
function sfx(name) {
  const now = performance.now();
  if (now - lastSfx < 110) return;
  lastSfx = now;
  if (name === 'scratch') {
    for (let i = 0; i < 4; i++) noise({ dur: 0.05, f0: 2400, f1: 1200, gain: 0.085, delay: i * 0.06 });
    return;
  }
  if (name === 'shake') {
    for (let i = 0; i < 5; i++) noise({ dur: 0.045, f0: 2600 + i * 220, f1: 1400, gain: 0.09, delay: i * 0.055 });
    return;
  }
  if (name === 'thud') {
    noise({ dur: 0.09, f0: 320, f1: 140, gain: 0.13 });
    blip({ f0: 220, f1: 120, dur: 0.13, gain: 0.11, type: 'triangle' });
    return;
  }
  const seq = VOX[name];
  if (!seq) return;
  for (const st of seq) blip({ f0: st[0], f1: st[1], dur: st[2], delay: st[3], gain: st[4], type: st[5] });
}

// ---- the expression state ----------------------------------------------
// Eyes and mouth are one system: every behaviour sets both together.

const BASE = {
  open: 1, wide: 0, squint: 0, tilt: 0, ox: 0, oy: 0, scale: 1, glow: 1,
  mOpen: 0.10, mCurve: 0.45, mW: 1, tongue: 0, wavy: 0,
  winkL: 0, winkR: 0, armUp: 0, squash: 0, lean: 0, sit: 0, lid: 0, eyeStyle: 'square'
};
const P = Object.assign({ gx: 0, gy: 0 }, BASE);
const T = Object.assign({ gx: 0, gy: 0 }, BASE);
const RATE = {
  open: 0.30, wide: 0.14, squint: 0.18, tilt: 0.10, ox: 0.09, oy: 0.09, scale: 0.09, glow: 0.10,
  gx: 0.16, gy: 0.16, mOpen: 0.34, mCurve: 0.16, mW: 0.20, tongue: 0.20, wavy: 0.20,
  winkL: 0.30, winkR: 0.30, armUp: 0.16, squash: 0.12, lean: 0.10, sit: 0.20, lid: 0.20
};

let poseToken = 0, actUntil = 0;

// how the creature stands when nothing is happening: the mood has to be visible
// in the posture before it does anything at all
function baseFor(m) {
  const b = Object.assign({}, BASE);
  if (m === 'bored') { b.oy = 7; b.squash = 0.38; b.open = 0.9; b.mCurve = 0.02; b.tilt = 0.035; b.glow = 0.8; b.eyeStyle = 'line'; }
  else if (m === 'sleepy') { b.oy = 9; b.squash = 0.52; b.open = 0.75; b.mCurve = 0.14; b.glow = 0.7; b.tilt = 0.05; b.lid = 0.55; }
  else if (m === 'excited') { b.oy = -7; b.squash = -0.26; b.open = 1.18; b.wide = 0.35; b.mCurve = 0.8; b.glow = 1.3; b.lid = 0; }
  else if (m === 'playful') { b.oy = -2; b.squash = -0.10; b.mCurve = 0.75; b.squint = 0.22; b.glow = 1.1; b.lid = 0; }
  else if (m === 'annoyed') { b.oy = 3; b.squash = 0.12; b.open = 0.95; b.mCurve = -0.25; b.glow = 1.05; b.tilt = -0.02; b.eyeStyle = 'line'; }
  else { b.oy = 0; b.squash = 0.02; b.mCurve = 0.52; b.lid = 0; }
  return b;
}

function act(steps, tail) {
  const token = ++poseToken;
  let t = 0;
  for (const s of steps) {
    setTimeout(() => { if (token !== poseToken) return; Object.assign(T, baseFor(mood), s.p); }, t);
    t += s.d || 0;
  }
  actUntil = performance.now() + t + (tail || 0);
  setTimeout(() => { if (token !== poseToken) return; Object.assign(T, baseFor(mood)); }, t + (tail || 0));
}

// ---- mood ---------------------------------------------------------------

const MOODS = ['bored', 'content', 'playful', 'sleepy', 'annoyed', 'excited'];
const COL = {
  content: ['#ffffff', '#a9f6ff', '#46d9f7', '#0f93c6'],
  playful: ['#ffffff', '#b6ffe8', '#35e0b8', '#0f9c78'],
  excited: ['#ffffff', '#d8f8ff', '#7fe4ff', '#2fa8e0'],
  sleepy: ['#eef8ff', '#c2e2f2', '#6fa5c0', '#2e5f7a'],
  annoyed: ['#fff4de', '#ffd9a1', '#ffab4a', '#c2701a'],
  bored: ['#eef7fa', '#b6d8e4', '#6f9fb2', '#3a6478']
};
let mood = 'content';
let moodUntil = performance.now() + 40000;
const moodBias = { bored: 0, content: 0, playful: 0, sleepy: 0, annoyed: 0, excited: 0 };

function clockMood() {
  const h = new Date().getHours();
  if (h >= 23 || h < 6) return 'sleepy';
  if (h < 10) return 'content';
  if (h >= 18 && h < 23) return 'playful';
  return 'content';
}
function setMood(m, ms, quiet) {
  if (m === mood) return;
  mood = m;
  moodUntil = performance.now() + (ms || 45000);
  if (quiet) return;
  if (m === 'playful' || m === 'excited') sfx('trill');
  else if (m === 'annoyed') sfx('grumble');
  else if (m === 'sleepy') sfx('coo');
}
function nudge(m, by) { moodBias[m] = (moodBias[m] || 0) + (by || 1); }

// ---- fx state -----------------------------------------------------------

let fall = 0, fallTarget = 0, fallDir = 1, fallen = false;
let devTilt = 0, devGx = 0, motionSeen = false, shakeEnergy = 0, lastShakeAt = 0;
let gestureShakeAt = 0, swipeDir = 0, swipeFlipAt = 0, swipeFlips = 0;

const fx = {
  candles: null,      // {lit:n, at:time}
  glyph: null,        // {kind, until, prog}
  sparkles: [],
  dark: 0,            // 0..1 curtain for peekaboo
  squash: 0           // dance bounce
};

function sparkle(n) {
  for (let i = 0; i < n; i++) {
    fx.sparkles.push({
      x: (Math.random() - 0.5) * W * 0.6, y: (Math.random() - 0.5) * H * 0.3,
      vx: (Math.random() - 0.5) * 40, vy: -30 - Math.random() * 60,
      life: 1, r: 1.5 + Math.random() * 2.5
    });
  }
}
function showGlyph(kind, ms) { fx.glyph = { kind, until: performance.now() + (ms || 2600), prog: 0 }; }

// ---- blinking -----------------------------------------------------------

let blinkStart = -1, blinkDur = 150, nextBlinkAt = 1200, doubleBlinkAt = -1;
let sensedBlink = 0, forcedBlink = 0;
function scheduleBlink(now) { nextBlinkAt = now + 2400 + Math.random() * 4200; }
function startBlink(now) {
  blinkStart = now;
  blinkDur = 120 + Math.random() * 60;
  if (Math.random() < 0.22) doubleBlinkAt = now + blinkDur + 190;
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

function drawEye(cx, cy, w, h, style, gx, gy, glow, col, lid) {
  ctx.save();
  ctx.shadowColor = 'rgba(90,235,235,' + (0.55 * glow) + ')';
  ctx.shadowBlur = 18 * glow;
  const g = ctx.createLinearGradient(cx, cy - h * 0.6, cx, cy + h * 0.6);
  g.addColorStop(0, '#a5fdf6');
  g.addColorStop(0.45, '#4fe6e6');
  g.addColorStop(1, '#27b8d2');
  ctx.fillStyle = g;
  if (style === 'heart') { heartPath(cx + gx * w * 0.10, cy, w * 0.78); ctx.fill(); }
  else if (style === 'sparkle') { sparklePath(cx + gx * w * 0.10, cy, w * 0.80); ctx.fill(); }
  else if (style === 'line') {
    roundedPath(cx - w / 2, cy - w * 0.075, w, w * 0.15, [w * 0.075, w * 0.075, w * 0.075, w * 0.075]);
    ctx.fill();
  } else if (style === 'arc') {
    ctx.strokeStyle = g;
    ctx.lineWidth = Math.max(2.5, w * 0.19);
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.arc(cx, cy - h * 0.55, w * 0.66, Math.PI * 0.20, Math.PI * 0.80);
    ctx.stroke();
  } else {
    const sm = Math.min(w, h);
    roundedPath(cx - w / 2 + gx * w * 0.06, cy - h / 2 + (gy || 0) * h * 0.20, w, h, [sm * 0.46, sm * 0.46, sm * 0.46, sm * 0.46]);
    ctx.fill();
  }
  ctx.restore();
  if (lid > 0.02 && (!style || style === 'square')) {
    ctx.save();
    const sm2 = Math.min(w, h);
    roundedPath(cx - w / 2, cy - h / 2, w, h, [sm2 * 0.46, sm2 * 0.46, sm2 * 0.46, sm2 * 0.46]);
    ctx.clip();
    ctx.fillStyle = '#050508';
    ctx.fillRect(cx - w / 2, cy - h / 2, w, h * (0.12 + lid * 0.9));
    ctx.restore();
  }
}

function drawMouth(halfW, open, curve, tongue, wavy, glow, col) {
  const h = Math.max(2.6, open * halfW * 1.55);
  const N = 18;
  const edge = (u) => curve * halfW * 0.36 * (1 - u * u) + wavy * halfW * 0.18 * Math.sin(u * Math.PI * 2.4);
  ctx.save();
  ctx.shadowColor = 'rgba(90,220,255,' + (0.42 * glow) + ')';
  ctx.shadowBlur = 22 * glow;
  ctx.beginPath();
  for (let i = 0; i <= N; i++) {
    const u = -1 + (2 * i) / N;
    const y = edge(u);
    if (i === 0) ctx.moveTo(u * halfW, y); else ctx.lineTo(u * halfW, y);
  }
  for (let i = N; i >= 0; i--) {
    const u = -1 + (2 * i) / N;
    ctx.lineTo(u * halfW, edge(u) + h * (1 - u * u * 0.55));
  }
  ctx.closePath();
  const g = ctx.createLinearGradient(0, -halfW * 0.2, 0, h + halfW * 0.2);
  g.addColorStop(0, col[1]); g.addColorStop(1, col[3]);
  ctx.fillStyle = g;
  ctx.fill();
  ctx.restore();

  if (open > 0.22) {
    ctx.save();
    ctx.beginPath();
    ctx.ellipse(0, edge(0) * 0.45 + h * 0.52, halfW * 0.66, Math.max(1.5, h * 0.40), 0, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(2,8,12,0.88)';
    ctx.fill();
    ctx.restore();
  }
  if (tongue > 0.03) {
    ctx.save();
    ctx.beginPath();
    ctx.ellipse(0, h * 0.62 + curve * halfW * 0.1, halfW * 0.30 * tongue, h * 0.34 * tongue, 0, 0, Math.PI * 2);
    ctx.fillStyle = '#ff8fa8';
    ctx.fill();
    ctx.restore();
  }
}

function drawGlyph(kind, a, prog) {
  ctx.save();
  ctx.globalAlpha = a;
  ctx.strokeStyle = '#9fe9ff';
  ctx.fillStyle = '#9fe9ff';
  ctx.lineWidth = Math.max(2, W * 0.008);
  ctx.lineCap = 'round';
  const s = Math.min(W, H) * 0.045;
  if (kind === 'fist') {
    roundedPath(-s * 0.5, -s * 0.42, s, s * 0.84, [s * 0.22, s * 0.22, s * 0.22, s * 0.22]);
    ctx.fill();
  } else if (kind === 'flat') {
    roundedPath(-s * 0.45, -s * 0.5, s * 0.9, s, [s * 0.2, s * 0.2, s * 0.2, s * 0.2]);
    ctx.stroke();
    for (let i = -1; i <= 1; i++) { ctx.beginPath(); ctx.moveTo(i * s * 0.22, -s * 0.5); ctx.lineTo(i * s * 0.22, -s * 0.15); ctx.stroke(); }
  } else if (kind === 'v') {
    ctx.beginPath(); ctx.moveTo(-s * 0.3, s * 0.4); ctx.lineTo(-s * 0.1, -s * 0.45); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(s * 0.3, s * 0.4); ctx.lineTo(s * 0.1, -s * 0.45); ctx.stroke();
  } else if (kind === 'squiggle') {
    ctx.beginPath();
    const n = 40, lim = Math.max(1, Math.floor(n * prog));
    for (let i = 0; i <= lim; i++) {
      const t = i / n, x = -s + 2 * s * t, y = Math.sin(t * Math.PI * 3) * s * 0.42;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();
  } else if (kind === 'heart') {
    ctx.beginPath();
    ctx.moveTo(0, s * 0.45);
    ctx.bezierCurveTo(-s * 0.9, -s * 0.15, -s * 0.35, -s * 0.75, 0, -s * 0.25);
    ctx.bezierCurveTo(s * 0.35, -s * 0.75, s * 0.9, -s * 0.15, 0, s * 0.45);
    ctx.fill();
  } else if (kind === 'note') {
    ctx.beginPath(); ctx.ellipse(-s * 0.2, s * 0.3, s * 0.22, s * 0.17, -0.4, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(0, s * 0.3); ctx.lineTo(0, -s * 0.5); ctx.lineTo(s * 0.4, -s * 0.35); ctx.stroke();
  } else if (kind === 'star') {
    ctx.beginPath();
    for (let i = 0; i < 10; i++) {
      const r = i % 2 ? s * 0.24 : s * 0.55;
      const th = -Math.PI / 2 + i * Math.PI / 5;
      const x = Math.cos(th) * r, y = Math.sin(th) * r;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.closePath(); ctx.fill();
  }
  ctx.restore();
}

function bodyShape(bw, bh, r) {
  roundedPath(-bw / 2, -bh * 0.38, bw, bh, [r, r, r * 0.9, r * 0.9]);
}

function limb(x1, y1, x2, y2, w, col) {
  ctx.save();
  ctx.strokeStyle = col;
  ctx.lineWidth = w;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.stroke();
  ctx.restore();
}

function heartPath(cx, cy, r) {
  ctx.beginPath();
  ctx.moveTo(cx, cy + r * 0.78);
  ctx.bezierCurveTo(cx - r * 1.55, cy - r * 0.30, cx - r * 0.60, cy - r * 1.35, cx, cy - r * 0.42);
  ctx.bezierCurveTo(cx + r * 0.60, cy - r * 1.35, cx + r * 1.55, cy - r * 0.30, cx, cy + r * 0.78);
  ctx.closePath();
}

function sparklePath(cx, cy, r) {
  ctx.beginPath();
  for (let i = 0; i < 8; i++) {
    const rr = i % 2 ? r * 0.26 : r;
    const th = -Math.PI / 2 + i * Math.PI / 4;
    const x = cx + Math.cos(th) * rr, y = cy + Math.sin(th) * rr;
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  }
  ctx.closePath();
}

// The creature: a rounded-square charcoal head with a thick silver bezel,
// a black screen, headphones over the top, two legs with a joint, and wide
// platform feet. No torso, no arms.
function drawCreature(now, ew, blink, col) {
  const sq = P.squash;
  const hs = ew * 1.55 * (1 + sq * 0.05);
  const bez = ew * 0.30;
  const scr = hs - bez;
  const rad = hs * 0.34;
  const bob = Math.sin(now * 0.0016) * ew * 0.02;
  const lift = Math.sin(now * 0.0016 + 1.2) * ew * 0.02;
  const sit = P.sit;
  const topY = -hs, botY = hs;

  // contact shadow on the table
  ctx.save();
  const g = ctx.createRadialGradient(0, botY + ew * 1.8, 0, 0, botY + ew * 1.8, hs * 1.5);
  g.addColorStop(0, 'rgba(90,80,160,0.30)');
  g.addColorStop(0.6, 'rgba(60,50,120,0.10)');
  g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.ellipse(0, botY + ew * 1.8, hs * 1.25, ew * 0.24, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // legs: thick, with a joint band at the top and a pin on the shin
  const legW = ew * 0.66;
  const legTop = botY - ew * 0.04;
  const legBot = botY + ew * 1.66;
  const legX = hs * 0.40;
  const kneeY = legTop + (legBot - legTop) * 0.46;
  if (sit < 0.5) {
    for (const side of [-1, 1]) {
      const ph = walkPhase + (side < 0 ? 0 : Math.PI);
      const stepX = Math.sin(ph) * ew * 0.46 * walkAmp;
      const stepUp = Math.max(0, Math.sin(ph)) * ew * 0.22 * walkAmp;
      const endY = legBot + (side < 0 ? lift : -lift) - stepUp;
      const lg = ctx.createLinearGradient(side * legX - legW * 0.6, 0, side * legX + legW * 0.6, 0);
      lg.addColorStop(0, '#fbfbfc');
      lg.addColorStop(0.45, '#e2e2e7');
      lg.addColorStop(1, '#bcbcc4');
      limb(side * legX, legTop, side * legX * 1.02 + stepX, endY, legW, lg);
      ctx.save();
      ctx.fillStyle = '#eeeef2';
      roundedPath(side * legX * 1.01 - legW * 0.62, kneeY - ew * 0.17, legW * 1.24, ew * 0.34, [ew * 0.12, ew * 0.12, ew * 0.12, ew * 0.12]);
      ctx.fill();
      ctx.fillStyle = 'rgba(90,90,110,0.30)';
      roundedPath(side * legX * 1.01 - legW * 0.62, kneeY + ew * 0.10, legW * 1.24, ew * 0.06, [2, 2, 2, 2]);
      ctx.fill();
      ctx.restore();
      ctx.save();
      ctx.fillStyle = '#dcdce2';
      roundedPath(side * legX - legW * 0.60, legTop - ew * 0.06, legW * 1.20, ew * 0.26, [ew * 0.09, ew * 0.09, ew * 0.09, ew * 0.09]);
      ctx.fill();
      ctx.restore();
      ctx.save();
      ctx.fillStyle = 'rgba(150,140,255,0.75)';
      roundedPath(side * legX * 1.01 - ew * 0.04, kneeY + ew * 0.34, ew * 0.08, ew * 0.22, [ew * 0.04, ew * 0.04, ew * 0.04, ew * 0.04]);
      ctx.fill();
      ctx.restore();
    }
  } else {
    for (const side of [-1, 1]) {
      limb(side * legX, legTop, side * legX * 1.55, legTop + ew * 0.18, legW, '#e4e4e9');
    }
  }

  // feet: wide splayed platform plates
  for (const side of [-1, 1]) {
    const ph = walkPhase + (side < 0 ? 0 : Math.PI);
    const stepX = Math.sin(ph) * ew * 0.46 * walkAmp;
    const stepUp = Math.max(0, Math.sin(ph)) * ew * 0.22 * walkAmp;
    const fx = side * (hs * 0.50 + sit * hs * 0.22) + stepX;
    const fy = botY + ew * 1.66 - sit * ew * 1.24 - stepUp + (side < 0 ? lift : -lift) * (1 - sit) * (1 - walkAmp);
    ctx.save();
    ctx.translate(fx, fy);
    ctx.rotate(side * 0.10 - sit * 0.42 + Math.sin(ph) * 0.10 * walkAmp);
    ctx.fillStyle = '#c3c3cb';
    roundedPath(-ew * 0.70, ew * 0.10, ew * 1.40, ew * 0.62, [ew * 0.10, ew * 0.10, ew * 0.16, ew * 0.16]);
    ctx.fill();
    const fg = ctx.createLinearGradient(0, -ew * 0.26, 0, ew * 0.22);
    fg.addColorStop(0, '#6a58d8');
    fg.addColorStop(0.55, '#4b3aa8');
    fg.addColorStop(1, '#2a2266');
    ctx.fillStyle = fg;
    roundedPath(-ew * 0.70, -ew * 0.26, ew * 1.40, ew * 0.50, [ew * 0.16, ew * 0.16, ew * 0.10, ew * 0.10]);
    ctx.fill();
    ctx.fillStyle = 'rgba(190,175,255,0.55)';
    roundedPath(-ew * 0.62, ew * 0.18, ew * 1.24, ew * 0.06, [3, 3, 3, 3]);
    ctx.fill();
    ctx.restore();
  }

  // headphone band, arcing clear above the head
  // headphone band: a thin strap arcing clear above the head, cup to cup
  ctx.save();
  ctx.lineCap = 'round';
  ctx.strokeStyle = '#4b3da0';
  ctx.lineWidth = ew * 0.16;
  ctx.beginPath();
  ctx.arc(0, -hs * 0.02, hs * 1.07, Math.PI * 1.02, Math.PI * 1.98);
  ctx.stroke();
  ctx.strokeStyle = 'rgba(150,138,255,0.50)';
  ctx.lineWidth = ew * 0.04;
  ctx.beginPath();
  ctx.arc(0, -hs * 0.02, hs * 1.115, Math.PI * 1.05, Math.PI * 1.95);
  ctx.stroke();
  ctx.restore();

  // the head shell: charcoal, rounded square
  ctx.save();
  ctx.shadowColor = 'rgba(120,130,170,0.30)';
  ctx.shadowBlur = 18;
  const sg = ctx.createLinearGradient(0, topY, 0, botY);
  sg.addColorStop(0, '#ffffff');
  sg.addColorStop(0.42, '#ececf0');
  sg.addColorStop(1, '#c6c6ce');
  ctx.fillStyle = sg;
  roundedPath(-hs, topY, hs * 2, hs * 2, [rad, rad, rad, rad]);
  ctx.fill();
  ctx.restore();

  const back = Math.abs(yaw) > Math.PI / 2 - 0.06;

  // the silver bezel
  if (!back) {
  ctx.save();
  const bgr = ctx.createLinearGradient(0, topY, 0, botY);
  bgr.addColorStop(0, '#f4f4f7');
  bgr.addColorStop(0.42, '#d2d2d9');
  bgr.addColorStop(1, '#a6a6b0');
  ctx.fillStyle = bgr;
  roundedPath(-scr - bez * 0.55, -scr - bez * 0.55, (scr + bez * 0.55) * 2, (scr + bez * 0.55) * 2, [rad * 0.88, rad * 0.88, rad * 0.88, rad * 0.88]);
  ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.55)';
  ctx.lineWidth = Math.max(1, ew * 0.022);
  roundedPath(-scr - bez * 0.55, -scr - bez * 0.55, (scr + bez * 0.55) * 2, (scr + bez * 0.55) * 2, [rad * 0.88, rad * 0.88, rad * 0.88, rad * 0.88]);
  ctx.stroke();
  ctx.restore();

  // the black screen
  ctx.save();
  ctx.fillStyle = '#050508';
  roundedPath(-scr, -scr, scr * 2, scr * 2, [rad * 0.78, rad * 0.78, rad * 0.78, rad * 0.78]);
  ctx.fill();
  ctx.restore();

  // the camera dot on the bezel above the screen
  ctx.save();
  ctx.fillStyle = '#0b0b12';
  ctx.beginPath();
  ctx.arc(0, -scr - bez * 0.30, ew * 0.09, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
  } else {
    // the back plate: plain charcoal, a seam down the middle, no screen
    ctx.save();
    const pg = ctx.createLinearGradient(0, topY, 0, botY);
    pg.addColorStop(0, '#f2f2f5');
    pg.addColorStop(0.5, '#dcdce2');
    pg.addColorStop(1, '#bcbcc4');
    ctx.fillStyle = pg;
    roundedPath(-hs * 0.90, topY + hs * 0.06, hs * 1.80, hs * 1.88, [rad * 0.86, rad * 0.86, rad * 0.86, rad * 0.86]);
    ctx.fill();
    ctx.fillStyle = 'rgba(110,110,130,0.22)';
    roundedPath(-hs * 0.012, topY + hs * 0.20, hs * 0.024, hs * 1.55, [2, 2, 2, 2]);
    ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.65)';
    roundedPath(-hs * 0.34, topY + hs * 1.42, hs * 0.68, hs * 0.12, [hs * 0.06, hs * 0.06, hs * 0.06, hs * 0.06]);
    ctx.fill();
    ctx.restore();
  }

  // headphone cups (drawn before the shell so the shell overlaps them)
  for (const side of [-1, 1]) {
    const cxh = side * (hs + ew * 0.20);
    const cyh = ew * 0.06;
    ctx.save();
    ctx.shadowColor = 'rgba(90,70,220,0.55)';
    ctx.shadowBlur = 16;
    const hg = ctx.createLinearGradient(cxh - ew * 0.30, cyh - ew * 0.36, cxh + ew * 0.30, cyh + ew * 0.36);
    hg.addColorStop(0, '#9a8bf5');
    hg.addColorStop(0.45, '#6a58d0');
    hg.addColorStop(1, '#2f2568');
    ctx.fillStyle = hg;
    ctx.beginPath();
    ctx.ellipse(cxh, cyh, ew * 0.42, ew * 0.58, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
    ctx.save();
    ctx.fillStyle = '#14121f';
    ctx.beginPath();
    ctx.ellipse(cxh + side * ew * 0.05, cyh, ew * 0.24, ew * 0.38, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
    ctx.save();
    ctx.strokeStyle = 'rgba(110,235,225,0.85)';
    ctx.lineWidth = ew * 0.055;
    ctx.beginPath();
    ctx.ellipse(cxh + side * ew * 0.05, cyh, ew * 0.165, ew * 0.28, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  return { bw: hs * 2, bh: hs * 2, topY, botY, scr, bez, hs };
}

function drawArms(ew, bw, botY, col) {
  const up = P.armUp;
  const armW = ew * 0.26;
  const armCol = '#0c2b37';
  const sx = bw * 0.47, sy = botY - ew * 1.15;
  const a = 0.55 - up * 2.1;
  const len = ew * 1.20;
  for (const side of [-1, 1]) {
    const ex = side * (sx + Math.cos(a) * len * 0.55);
    const ey = sy + Math.sin(a) * len + up * (side * 0);
    limb(side * sx, sy, ex, ey, armW, armCol);
    ctx.save();
    ctx.fillStyle = armCol;
    ctx.beginPath();
    ctx.arc(ex, ey, armW * 0.62, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
}

function drawLedge(ledgeY) {
  const g = ctx.createLinearGradient(0, ledgeY, 0, H);
  g.addColorStop(0, '#0d2430');
  g.addColorStop(0.35, '#061520');
  g.addColorStop(1, '#01060a');
  ctx.fillStyle = g;
  ctx.fillRect(0, ledgeY, W, H - ledgeY);
  // the lit top edge of the table
  const e = ctx.createLinearGradient(0, ledgeY - 3, 0, ledgeY + 6);
  e.addColorStop(0, 'rgba(140,235,255,0.35)');
  e.addColorStop(1, 'rgba(140,235,255,0)');
  ctx.fillStyle = e;
  ctx.fillRect(0, ledgeY - 3, W, 9);
  ctx.fillStyle = 'rgba(150,240,255,0.55)';
  ctx.fillRect(0, ledgeY - 1, W, 1.6);
}

function render(now) {
  if (now > actUntil && !frozen) Object.assign(T, baseFor(mood));
  for (const k in RATE) P[k] += (T[k] - P[k]) * RATE[k];
  P.eyeStyle = T.eyeStyle;

  let ownBlink = 0;
  if (blinkStart > 0) {
    const t = (now - blinkStart) / blinkDur;
    if (t >= 1) blinkStart = -1; else ownBlink = Math.sin(Math.PI * Math.min(1, t));
  }
  if (doubleBlinkAt > 0 && now >= doubleBlinkAt) { doubleBlinkAt = -1; startBlink(now); }
  if (now > nextBlinkAt && blinkStart < 0) { startBlink(now); scheduleBlink(now); }
  const blink = Math.max(ownBlink, sensedBlink * 0.85, forcedBlink);

  const breath = Math.sin(now * 0.0011) * 2.2 + Math.sin(now * 0.011) * fx.squash * 8;
  const sway = Math.sin(now * 0.00047) * 3.2;
  const col = COL[mood] || COL.content;

  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, W, H);

  const ledgeY = H * 0.80;
  const u0 = Math.min(W * 0.86, H * 0.46);
  const ew0 = u0 * 0.205;
  const feetH = ew0 * 3.93;
  const dtR = lastRenderAt ? Math.min(60, now - lastRenderAt) : 16;
  lastRenderAt = now;
  const dxStand = standTargetX - standX;
  const wantWalk = Math.abs(dxStand) > 2.5 && !P.sit && !frozen;
  walkAmp += ((wantWalk ? 1 : 0) - walkAmp) * 0.08;
  if (wantWalk) {
    const step = Math.min(Math.abs(dxStand), 54 * dtR / 1000);
    standX += Math.sign(dxStand) * step;
    walkPhase += (dtR / 1000) * 9.2;
  } else {
    standX += dxStand * Math.min(1, dtR / 240);
  }
  yaw += (yawTarget - yaw) * Math.min(1, dtR / 110);
  const yawScale = Math.max(0.07, Math.abs(Math.cos(yaw)));

  const walkBob = Math.abs(Math.sin(walkPhase)) * ew0 * 0.10 * walkAmp;
  const walkShift = Math.sin(walkPhase) * ew0 * 0.16 * walkAmp;
  const cx = W / 2 + P.ox + sway + standX + walkShift;
  const cy = ledgeY - feetH + P.oy + breath - walkBob;
  const glowR = Math.max(W, H) * 0.62;
  const rg = ctx.createRadialGradient(cx, cy, 0, cx, cy, glowR);
  rg.addColorStop(0, 'rgba(26,96,124,0.30)');
  rg.addColorStop(0.45, 'rgba(10,40,54,0.14)');
  rg.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = rg;
  ctx.fillRect(0, 0, W, H);

  drawLedge(ledgeY);

  const u = Math.min(W * 0.86, H * 0.46);
  const ew = u * 0.205;
  const gap = ew * 0.40;
  const openRaw = P.open * (1 - blink) * (1 - P.squint * 0.58) + P.wide * 0.12;
  const open = Math.max(0.045, Math.min(1.2, openRaw));
  const eh = ew * 0.40 * open;
  const wEye = ew * 0.78 * (1 + P.wide * 0.06);
  const dome = P.squint > 0.55;

  fall += (fallTarget - fall) * 0.10;
  if (fall < 0.002) fall = fallTarget ? fall : 0;

  ctx.save();
  ctx.translate(cx, cy);
  if (fall > 0.002) {
    const fs = 1 - fall * 0.32;
    ctx.translate(-fallDir * fall * W * 0.33, 0);
    ctx.translate(fallDir * ew * 0.92, ew * 3.95);
    ctx.rotate(fall * 1.28 * fallDir);
    ctx.scale(fs, fs);
    ctx.translate(-fallDir * ew * 0.92, -ew * 3.95);
  }
  ctx.rotate(P.tilt + P.lean * 0.12 + devTilt);
  ctx.scale(P.scale * yawScale, P.scale);
  const geom = drawCreature(now, ew, blink, col);
  const off = gap / 2 + wEye / 2;
  const ehL = eh * (1 - P.winkL);
  const ehR = eh * (1 - P.winkR);
  const faceOn = Math.abs(yaw) < Math.PI / 2 - 0.06;
  if (faceOn) {
  drawEye(-off, -ew * 0.10, wEye, Math.max(2, ehL), P.eyeStyle, P.gx + devGx, P.gy, P.glow, col, P.lid);
  drawEye(off, -ew * 0.10, wEye, Math.max(2, ehR), P.eyeStyle, P.gx + devGx, P.gy, P.glow, col, P.lid);
  }
  eyeScreen.l = { x: -off, y: -ew * 0.10, r: wEye * 0.6 };
  eyeScreen.r = { x: off, y: -ew * 0.10, r: wEye * 0.6 };
  faceOrigin = { cx, cy, scale: P.scale, rot: P.tilt + P.lean * 0.12 + devTilt };

  // the mouth lives under the eyes and moves with them
  if (faceOn) {
    ctx.save();
    ctx.translate(0, ew * 0.62);
    drawMouth(ew * 0.21 * P.mW, P.mOpen, P.mCurve, P.tongue, P.wavy, P.glow, col);
    ctx.restore();
  }

  // candles for the birthday
  if (fx.candles) {
    const n = 3, gapC = ew * 0.30;
    for (let i = 0; i < n; i++) {
      const x = (i - 1) * gapC;
      const lit = i < fx.candles.lit;
      const yTop = ew * 1.05;
      ctx.fillStyle = lit ? '#ffe9b8' : '#5a6a72';
      roundedPath(x - ew * 0.035, yTop, ew * 0.07, ew * 0.30, [2, 2, 2, 2]);
      ctx.fill();
      if (lit) {
        const fl = 0.8 + Math.sin(now * 0.02 + i) * 0.2;
        ctx.beginPath();
        ctx.ellipse(x, yTop - ew * 0.06 * fl, ew * 0.035, ew * 0.075 * fl, 0, 0, Math.PI * 2);
        ctx.fillStyle = '#ffd36e';
        ctx.shadowColor = '#ffb347';
        ctx.shadowBlur = 18;
        ctx.fill();
        ctx.shadowBlur = 0;
      }
    }
  }

  if (fx.glyph) {
    if (now > fx.glyph.until) fx.glyph = null;
    else {
      const left = fx.glyph.until - now;
      const a = Math.min(1, left / 400);
      ctx.save();
      ctx.translate(0, ew * 0.78);
      drawGlyph(fx.glyph.kind, a, fx.glyph.prog);
      ctx.restore();
    }
  }
  ctx.restore();

  // sparkles
  for (let i = fx.sparkles.length - 1; i >= 0; i--) {
    const s = fx.sparkles[i];
    s.x += s.vx * 0.016; s.y += s.vy * 0.016; s.life -= 0.012;
    if (s.life <= 0) { fx.sparkles.splice(i, 1); continue; }
    ctx.globalAlpha = Math.max(0, s.life);
    ctx.fillStyle = '#bff3ff';
    ctx.beginPath();
    ctx.arc(cx + s.x, cy + s.y, s.r, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;

  const vg = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.30, W / 2, H / 2, Math.max(W, H) * 0.78);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.62)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);

  if (fx.dark > 0.01) {
    ctx.fillStyle = 'rgba(0,0,0,' + fx.dark + ')';
    ctx.fillRect(0, 0, W, H);
  }
}

// ---- expressions --------------------------------------------------------

const EX = {
  smile:  { mOpen: 0.12, mCurve: 0.75, squint: 0.35, open: 0.92 },
  grin:   { mOpen: 0.34, mCurve: 0.95, squint: 0.55, open: 0.85, glow: 1.15 },
  love:   { mOpen: 0.20, mCurve: 0.90, squint: 0.40, open: 0.95, glow: 1.2, eyeStyle: 'heart' },
  star:   { mOpen: 0.30, mCurve: 0.90, squint: 0.30, open: 1.0, glow: 1.3, eyeStyle: 'sparkle' },
  laugh:  { mOpen: 0.55, mCurve: 0.90, squint: 0.80, open: 0.50, oy: -4 },
  oh:     { mOpen: 0.62, mW: 0.55, mCurve: 0.00, wide: 1, open: 1.10 },
  flat:   { mOpen: 0.06, mCurve: 0.00, squint: 0.15, open: 0.85 },
  wavy:   { mOpen: 0.10, mCurve: 0.00, wavy: 0.85, squint: 0.10 },
  yawn:   { mOpen: 0.95, mW: 0.75, mCurve: 0.10, open: 0.08, oy: 3 },
  tongue: { mOpen: 0.45, mCurve: 0.60, tongue: 1, squint: 0.50, open: 0.75 },
  nibble: { mOpen: 0.26, mW: 0.50, mCurve: 0.30, open: 0.80, oy: -2 },
  blow:   { mOpen: 0.30, mW: 0.45, mCurve: 0.00 },
  sad:    { mOpen: 0.10, mCurve: -0.60, squint: 0.30, open: 0.80, oy: 4, eyeStyle: 'arc' },
  shy:    { mOpen: 0.15, mCurve: 0.50, squint: 0.60, open: 0.70, gx: -0.5 },
  sleep:  { mOpen: 0.08, mCurve: 0.15, open: 0.30, oy: 5 },
  peek:   { mOpen: 0.55, mCurve: 0.80, open: 0.60, wide: 0.4 }
};
const S = (a, b) => Object.assign({}, a, b);

// ---- the behaviour library ---------------------------------------------

const B = {};
function beh(id, def) { B[id] = Object.assign({ id, w: 1, moods: null, cd: 9000, idle: true, run: null }, def); }

// idle behaviours
beh('look_around', { w: 1.2, cd: 6000, moods: { bored: 1.6, content: 1, playful: 1, sleepy: 0.5, annoyed: 0.8, excited: 0.8 },
  run: () => { sfx('hmm'); act([{ p: S(EX.smile, { gx: -1, tilt: -0.05 }), d: 700 }, { p: S(EX.smile, { gx: 1, tilt: 0.05 }), d: 700 }, { p: S(EX.wavy, { gx: 0.2 }), d: 500 }]); } });

beh('stretch', { w: 1, cd: 20000, moods: { sleepy: 2.4, content: 2, bored: 1.2 },
  run: () => { act([{ p: S(EX.sleep, { oy: 4 }), d: 500 }, { p: { open: 1.15, wide: 0.6, mOpen: 0.55, mCurve: 0.2, oy: -6 }, d: 600 }, { p: EX.smile, d: 500 }]); sfx('coo'); } });

beh('yawn', { w: 1.1, cd: 24000, moods: { sleepy: 3.2, bored: 1.2 },
  run: () => { act([{ p: EX.yawn, d: 1100 }, { p: S(EX.sleep, {}), d: 500 }, { p: EX.smile, d: 400 }]); sfx('sigh'); } });

beh('doze', { w: 1, cd: 30000, moods: { sleepy: 3 },
  run: () => { act([{ p: S(EX.sleep, { oy: 6 }), d: 1600 }, { p: EX.smile, d: 400 }]); sfx('snore'); } });

beh('dance', { w: 1.2, cd: 18000, moods: { playful: 3, excited: 3 },
  run: () => {
    let i = 0;
    const iv = setInterval(() => {
      fx.squash = i % 2 ? 1 : -1;
      Object.assign(T, S(EX.grin, { tilt: i % 2 ? 0.10 : -0.10, oy: i % 2 ? -8 : 2, gx: i % 2 ? 0.4 : -0.4 }));
      sfx('beat');
      if (++i > 7) { clearInterval(iv); fx.squash = 0; Object.assign(T, baseFor(mood)); sfx('trill'); }
    }, 300);
  } });

beh('draw', { w: 1, cd: 26000, moods: { content: 2.2, bored: 2, playful: 1.2 },
  run: () => {
    showGlyph('squiggle', 3000); sfx('scratch');
    const iv = setInterval(() => { if (fx.glyph) fx.glyph.prog = Math.min(1, fx.glyph.prog + 0.06); else clearInterval(iv); }, 90);
    act([{ p: S(EX.smile, { gx: -0.7, oy: 3 }), d: 900 }, { p: S(EX.smile, { gx: 0.7, oy: 3 }), d: 900 }, { p: S(EX.grin, { gx: 0, oy: -2 }), d: 800 }], 300);
    setTimeout(() => sfx('trill'), 2100);
  } });

beh('rps', { w: 1.1, cd: 20000, moods: { playful: 3, excited: 2 },
  run: () => {
    const pick = ['fist', 'flat', 'v'][Math.floor(Math.random() * 3)];
    showGlyph('fist', 300); sfx('beat');
    setTimeout(() => { showGlyph('flat', 300); sfx('beat'); }, 320);
    setTimeout(() => { showGlyph('v', 300); sfx('beat'); }, 640);
    setTimeout(() => { showGlyph(pick, 2200); sfx(Math.random() < 0.5 ? 'cheer' : 'grumble'); }, 960);
    act([{ p: EX.wavy, d: 600 }, { p: S(EX.grin, { oy: -4 }), d: 700 }, { p: EX.smile, d: 500 }]);
  } });

beh('tease', { w: 1.2, cd: 16000, moods: { playful: 3.2, excited: 1.5 },
  run: () => { sfx('pop'); act([{ p: S(EX.tongue, { scale: 1.14, oy: -6 }), d: 260 }, { p: S(EX.tongue, { scale: 0.95 }), d: 500 }, { p: EX.grin, d: 500 }]); } });

beh('sneeze', { w: 0.8, cd: 28000, moods: { sleepy: 1, content: 1, bored: 1, playful: 1, annoyed: 1, excited: 1 },
  run: () => {
    act([{ p: S(EX.wavy, { oy: -3 }), d: 400 }, { p: S(EX.wavy, { oy: -6 }), d: 400 }, { p: S(EX.oh, { oy: 6, scale: 0.94 }), d: 500 }, { p: EX.smile, d: 400 }]);
    sfx('hmm'); setTimeout(() => sfx('sneeze'), 800);
  } });

beh('hum', { w: 0.9, cd: 24000, moods: { content: 2.4, sleepy: 1.2 },
  run: () => { sfx('hum'); act([{ p: S(EX.smile, { gx: -0.4, tilt: -0.04 }), d: 800 }, { p: S(EX.smile, { gx: 0.4, tilt: 0.04 }), d: 800 }], 300); } });

beh('hiccup', { w: 0.7, cd: 22000, moods: { content: 1, bored: 1, playful: 1, sleepy: 1, annoyed: 1, excited: 1 },
  run: () => { sfx('hiccup'); act([{ p: S(EX.oh, { oy: -8, scale: 1.03 }), d: 140 }, { p: EX.smile, d: 260 }]); } });

beh('kiss', { w: 0.9, cd: 20000, moods: { content: 2, playful: 1.6 },
  run: () => { showGlyph('heart', 2000); sfx('kiss'); act([{ p: S(EX.love, { oy: -3 }), d: 800 }, { p: S(EX.grin, { eyeStyle: 'heart' }), d: 600 }, { p: EX.smile, d: 400 }]); } });

beh('cheer', { w: 1, cd: 20000, moods: { excited: 3.2, playful: 2 },
  run: () => { sfx('cheer'); sparkle(26); act([{ p: S(EX.star, { oy: -10, scale: 1.06, wide: 0.6 }), d: 700 }, { p: S(EX.star, { oy: 2, scale: 0.98 }), d: 400 }, { p: EX.grin, d: 500 }]); } });

beh('peekaboo', { w: 1.1, cd: 24000, moods: { playful: 3, excited: 1.4 },
  run: () => {
    forcedBlink = 1;
    act([{ p: S(EX.sleep, { oy: 2 }), d: 900 }]);
    setTimeout(() => { fx.dark = 0.85; }, 200);
    setTimeout(() => { fx.dark = 0; forcedBlink = 0; sfx('pop'); sparkle(10); Object.assign(T, S(EX.peek, { oy: -6, scale: 1.05 })); }, 1500);
    setTimeout(() => { Object.assign(T, baseFor(mood)); sfx('giggle'); }, 2300);
  } });

beh('grumble', { w: 1, cd: 14000, moods: { annoyed: 3.4, bored: 1.2 },
  run: () => { sfx('grumble'); act([{ p: S(EX.flat, { tilt: -0.06 }), d: 700 }, { p: S(EX.flat, { tilt: 0.06 }), d: 700 }]); } });

beh('nod_off', { w: 0.9, cd: 32000, moods: { sleepy: 3, bored: 1.2 },
  run: () => {
    act([{ p: S(EX.sleep, {}), d: 1800 }]);
    sfx('snore');
    setTimeout(() => { sfx('startle'); Object.assign(T, S(EX.oh, { oy: -8 })); }, 1900);
    setTimeout(() => { Object.assign(T, EX.smile); }, 2500);
  } });

beh('whistle', { w: 0.8, cd: 26000, moods: { content: 2, bored: 1.4 },
  run: () => { showGlyph('note', 1800); sfx('whistle'); act([{ p: S(EX.smile, { gx: 0.6, tilt: 0.05 }), d: 900 }, { p: EX.smile, d: 500 }]); } });

beh('curious', { w: 1.2, cd: 12000, moods: { bored: 1.4, content: 1.2, playful: 1, excited: 1, sleepy: 0.6, annoyed: 0.7 },
  run: () => { act([{ p: S(EX.oh, { gx: 0.8, gy: -0.7, oy: -4 }), d: 700 }, { p: S(EX.smile, { gx: 0.2 }), d: 400 }]); sfx('hmm'); } });

beh('shiver', { w: 0.7, cd: 22000, moods: { sleepy: 1.4, annoyed: 1.2, bored: 0.8 },
  run: () => {
    let i = 0; sfx('squeak');
    const iv = setInterval(() => { Object.assign(T, S(EX.wavy, { tilt: i % 2 ? 0.09 : -0.09, ox: i % 2 ? 4 : -4 })); if (++i > 5) { clearInterval(iv); Object.assign(T, baseFor(mood)); } }, 70);
  } });

beh('proud', { w: 0.9, cd: 24000, moods: { content: 2, excited: 1.4 },
  run: () => { act([{ p: S(EX.grin, { scale: 1.05, oy: -5, glow: 1.25 }), d: 900 }, { p: EX.smile, d: 500 }]); sfx('trill'); } });

// Manner: the small things it does on its own, and how it handles being
// interrupted. These sit on top of the behaviour library, not beside it.

function glanceUp() {
  act([{ p: S(EX.smile, { gy: -0.95, oy: -5, tilt: 0.04, open: 1.08, wide: 0.35, mCurve: 0.6 }), d: 720 },
       { p: S(EX.smile, { gy: -0.65, oy: -2 }), d: 480 },
       { p: EX.smile, d: 380 }], 150);
}

beh('glance_up', { w: 1.5, cd: 10000, moods: { content: 1.9, bored: 1.7, playful: 1.2, sleepy: 0.8, annoyed: 1, excited: 1 },
  run: () => { glanceUp(); sfx('hmm'); } });

beh('check_seen', { w: 1.3, cd: 14000, moods: { content: 1.6, playful: 2, excited: 1.8, bored: 1, annoyed: 0.8, sleepy: 0.6 },
  run: () => {
    sfx('pop');
    act([{ p: S(EX.grin, { oy: -5, scale: 1.03, glow: 1.2 }), d: 520 },
         { p: S(EX.oh, { gx: 0.75, wide: 0.55, mOpen: 0.30, oy: -3 }), d: 640 },
         { p: S(EX.smile, { gx: 0.3 }), d: 420 }], 120);
  } });

beh('sulk_peek', { w: 1.2, cd: 19000, moods: { annoyed: 3, bored: 1.6, content: 1.2, playful: 1.4, sleepy: 0.8, excited: 0.8 },
  run: () => {
    yawTarget = Math.PI * 0.94;
    act([{ p: S(EX.flat, { tilt: 0.05 }), d: 1000 }]);
    setTimeout(() => { yawTarget = Math.PI * 0.42; }, 1150);
    setTimeout(() => { act([{ p: S(EX.peek, { gx: -0.7 }), d: 700 }]); }, 1200);
    setTimeout(() => { yawTarget = Math.PI * 0.94; }, 2050);
    setTimeout(() => { yawTarget = 0; }, 2750);
    setTimeout(() => { sfx('hmm'); }, 2800);
  } });

beh('turn_about', { w: 1.1, cd: 21000, moods: { content: 1.4, playful: 1.8, bored: 1.2, excited: 1.3 },
  run: () => {
    yawTarget = Math.PI;
    walkPhase += 0.9;
    sfx('hmm');
    act([{ p: S(EX.smile, { tilt: 0.05, oy: -2 }), d: 400 }, { p: S(EX.smile, { tilt: -0.03 }), d: 900 }], 600);
    setTimeout(() => { yawTarget = 0; }, 1700);
    setTimeout(() => { sfx('trill'); }, 2200);
  } });

beh('walk_over', { w: 1.3, cd: 13000, moods: { content: 1.6, playful: 2, bored: 1.2, excited: 1.4 },
  run: () => {
    const span = W * 0.30;
    let t = standTargetX + (Math.random() < 0.5 ? -span : span);
    if (Math.abs(t) > W * 0.40) t = -t;
    standTargetX = t;
    act([{ p: S(EX.smile, { tilt: 0.03, oy: -1 }), d: 600 }, { p: EX.smile, d: 600 }], 400);
  } });

beh('edge_slip', { w: 1.1, cd: 15000, moods: { playful: 2.4, excited: 2, content: 1.2, bored: 1 },
  run: () => {
    const dir = standX >= 0 ? 1 : -1;
    standTargetX = dir * W * 0.42;
    act([{ p: { lean: dir * 1.6, tilt: dir * 0.14, armUp: 1, open: 1.15, wide: 0.9, mOpen: 0.55, mW: 0.6, mCurve: 0 }, d: 500 },
         { p: { lean: -dir * 0.8, tilt: -dir * 0.06, armUp: 0.8, open: 1.1, wide: 0.5 }, d: 420 },
         { p: S(EX.grin, { armUp: 0.2, oy: -3 }), d: 600 }], 200);
    sfx('gasp'); setTimeout(() => sfx('trill'), 900);
  } });

beh('dangle', { w: 1, cd: 24000, moods: { playful: 2.6, excited: 2, content: 1 },
  run: () => {
    const dir = standX >= 0 ? 1 : -1;
    standTargetX = dir * W * 0.40;
    act([{ p: { oy: H * 0.16, tilt: dir * 0.2, lean: dir * 1.2, armUp: 1, open: 0.9, wide: 0.7, mOpen: 0.5, mW: 0.6, mCurve: -0.3 }, d: 900 },
         { p: { oy: H * 0.20, tilt: dir * 0.24, armUp: 1, wide: 1, open: 1.1, mOpen: 0.62, mW: 0.55, mCurve: 0 }, d: 800 },
         { p: { oy: H * 0.05, tilt: 0, armUp: 0.9, open: 1.05, mOpen: 0.3, mCurve: 0.3 }, d: 500 },
         { p: S(EX.grin, { armUp: 0.2 }), d: 500 }], 300);
    sfx('squeak'); setTimeout(() => sfx('squeak'), 900); setTimeout(() => sfx('cheer'), 2200);
  } });

beh('peer', { w: 1.2, cd: 16000, moods: { bored: 2.2, content: 1.6, sleepy: 1.4, playful: 1.4 },
  run: () => {
    standTargetX = (Math.random() - 0.5) * W * 0.5;
    act([{ p: { oy: 8, tilt: 0.06, gy: 1, open: 0.85, squint: 0.25, mOpen: 0.22, mW: 0.5, mCurve: 0.1 }, d: 1100 },
         { p: { oy: 2, gy: 0.8, open: 1.05, wide: 0.5, mOpen: 0.45, mW: 0.55, mCurve: 0 }, d: 600 },
         { p: S(EX.smile, { gy: 0.2 }), d: 500 }], 200);
    sfx('hmm'); setTimeout(() => sfx('gasp'), 1200);
  } });

beh('side_peek', { w: 1.1, cd: 18000, moods: { playful: 3, excited: 1.6, content: 1.2 },
  run: () => {
    const dir = Math.random() < 0.5 ? -1 : 1;
    standTargetX = dir * W * 0.46;
    act([{ p: { tilt: -dir * 0.16, lean: -dir * 0.8, gx: -dir * 0.9, open: 0.95, mOpen: 0.18, mCurve: 0.5, armUp: 0.3 }, d: 1000 },
         { p: { tilt: -dir * 0.05, gx: -dir * 0.4, mOpen: 0.35, mCurve: 0.8, squint: 0.5 }, d: 900 }], 600);
    sfx('pop'); setTimeout(() => sfx('giggle'), 1100);
  } });

beh('sit_down', { w: 1.4, cd: 26000, moods: { sleepy: 3.4, bored: 2, content: 1 },
  run: () => {
    standTargetX = (Math.random() - 0.5) * W * 0.3;
    act([{ p: { sit: 1, oy: 4, open: 0.62, squint: 0.3, mOpen: 0.10, mCurve: 0.25, armUp: -0.1, glow: 0.85 }, d: 1400 }], 2200);
    sfx('coo');
    setTimeout(() => sfx('snore'), 1600);
  } });

beh('startle_back', { idle: false, cd: 4000,
  run: () => {
    const away = standX >= 0 ? 1 : -1;
    standTargetX = away * W * 0.44;
    sfx('startle');
    act([{ p: { lean: away * 1.4, tilt: away * 0.10, oy: 6, open: 1.15, wide: 1, mOpen: 0.6, mW: 0.55, mCurve: 0, armUp: 0.9 }, d: 500 },
         { p: { lean: away * 0.6, oy: 2, wide: 0.5, open: 1.05, mOpen: 0.3, mCurve: -0.2 }, d: 600 },
         { p: S(EX.sad, {}), d: 500 }], 200);
  } });

// triggered behaviours
beh('gun_duck', { idle: false, cd: 4000,
  run: (now, x) => { const away = x > 0.5 ? -1 : 1; sfx('squeak'); buzz([12, 40, 12]); act([{ p: { ox: away * W * 0.17, oy: H * 0.05, tilt: away * 0.12, scale: 0.87, open: 0.15, squint: 1, wide: 0.9, mOpen: 0.05, mCurve: -0.5, glow: 1.2 }, d: 700 }, { p: S(EX.oh, { ox: away * W * 0.06, scale: 0.95 }), d: 450 }, { p: EX.sad, d: 500 }], 200); setTimeout(() => sfx('grumble'), 1200); } });

beh('gun_stand', { idle: false, cd: 4000,
  run: () => { sfx('pop'); act([{ p: S(EX.flat, { wide: 0.3, scale: 1.04 }), d: 500 }, { p: S(EX.grin, { tongue: 0.6, oy: -4 }), d: 600 }, { p: EX.smile, d: 400 }], 100); setTimeout(() => sfx('giggle'), 900); } });

beh('gun_sulk', { idle: false, cd: 4000,
  run: () => { sfx('grumble'); act([{ p: S(EX.flat, { gx: -0.9, tilt: -0.08 }), d: 900 }, { p: S(EX.sad, { gx: -0.6 }), d: 700 }], 200); } });

beh('blow_back', { idle: false, cd: 3000,
  run: () => {
    const dir = Math.random() < 0.5 ? -1 : 1;
    sfx('squeak'); buzz(18);
    act([{ p: { ox: dir * W * 0.15, oy: H * 0.05, tilt: dir * 0.10, scale: 0.89, open: 0.35, squint: 0.6, mOpen: 0.10, mCurve: -0.5, glow: 0.85 }, d: 700 }, { p: S(EX.oh, { ox: dir * W * 0.03 }), d: 450 }, { p: S(EX.flat, {}), d: 500 }], 200);
    setTimeout(() => sfx(Math.random() < 0.55 ? 'grumble' : 'trill'), 1300);
  } });

beh('blow_lean_in', { idle: false, cd: 3000,
  run: () => { sfx('trill'); act([{ p: S(EX.grin, { scale: 1.05, oy: -4 }), d: 600 }, { p: S(EX.laugh, {}), d: 500 }], 200); } });

beh('cake', { idle: false, cd: 90000,
  run: () => {
    fx.candles = { lit: 3 }; lastTrig.candle = performance.now(); sfx('cheer'); sparkle(18);
    act([{ p: S(EX.grin, { oy: -6, glow: 1.3 }), d: 900 }, { p: S(EX.smile, { oy: -2 }), d: 1200 }], 9000);
  } });

beh('tap_happy', { idle: false, cd: 1200,
  run: () => { sfx('boop'); act([{ p: S(EX.grin, { oy: -4, scale: 1.04, glow: 1.15 }), d: 500 }], 150); setTimeout(() => sfx('happy'), 160); } });

beh('pet_hold', { idle: false, cd: 1500,
  run: () => { sfx('trill'); buzz(10); act([{ p: S(EX.laugh, { open: 0.45, squint: 1, scale: 1.05, glow: 1.25 }), d: 1200 }], 200); } });

beh('pet_away', { idle: false, cd: 2000,
  run: () => { sfx('grumble'); act([{ p: S(EX.flat, { ox: W * 0.05, tilt: 0.07 }), d: 800 }, { p: S(EX.sad, {}), d: 500 }]); } });

beh('startle_loud', { idle: false, cd: 4000,
  run: () => { sfx('startle'); act([{ p: S(EX.oh, { oy: -10, scale: 1.06, glow: 1.35 }), d: 450 }, { p: S(EX.oh, { gx: Math.random() < 0.5 ? -0.9 : 0.9, wide: 0.4 }), d: 600 }, { p: EX.smile, d: 400 }]); } });

beh('whisper_lean', { idle: false, cd: 6000,
  run: () => { sfx('coo'); act([{ p: S(EX.shy, { scale: 1.08, oy: -5, glow: 1.2 }), d: 1100 }, { p: EX.smile, d: 500 }]); } });

beh('laugh_along', { idle: false, cd: 5000,
  run: () => { sfx('giggle'); act([{ p: S(EX.laugh, { oy: -5, scale: 1.04 }), d: 260 }, { p: S(EX.laugh, { oy: 2 }), d: 260 }, { p: S(EX.laugh, { oy: -4 }), d: 260 }, { p: EX.grin, d: 500 }]); } });

beh('surprise_mouth', { idle: false, cd: 6000,
  run: () => { sfx('gasp'); act([{ p: S(EX.oh, { oy: -8, scale: 1.05, wide: 1 }), d: 800 }, { p: EX.smile, d: 500 }]); } });

beh('food_nuzzle', { idle: false, cd: 8000,
  run: () => {
    sfx('nibble');
    act([{ p: S(EX.nibble, { oy: -3, scale: 1.05 }), d: 400 }, { p: S(EX.nibble, { oy: 0, scale: 1.02 }), d: 400 }, { p: S(EX.tongue, { oy: -2 }), d: 500 }, { p: EX.grin, d: 500 }], 200);
    setTimeout(() => sfx('chomp'), 1000);
  } });

beh('lean_near', { idle: false, cd: 12000,
  run: () => { sfx('coo'); act([{ p: S(EX.shy, { scale: 1.10, oy: -6, glow: 1.2 }), d: 900 }, { p: EX.smile, d: 500 }]); } });

beh('look_for_him', { idle: false, cd: 14000,
  run: () => { act([{ p: S(EX.sad, { gx: -0.9, tilt: -0.05 }), d: 700 }, { p: S(EX.sad, { gx: 0.9, tilt: 0.05 }), d: 700 }], 200); sfx('coo'); } });

beh('other_face_sulk', { idle: false, cd: 15000,
  run: (now, x) => {
    const side = x > 0.5 ? 1 : -1;
    sfx('hmm');
    act([{ p: S(EX.oh, { gx: side, oy: -4 }), d: 850 }, { p: S(EX.sad, { gx: -side * 0.9, tilt: -side * 0.10, oy: 3 }), d: 2200 }], 400);
    setTimeout(() => sfx('coo'), 2400);
  } });

beh('poke_back', { idle: false, cd: 2500,
  run: () => { sfx('pop'); act([{ p: S(EX.tongue, { scale: 1.12, oy: -5 }), d: 240 }, { p: S(EX.grin, {}), d: 500 }]); } });

beh('wake_up', { idle: false, cd: 3000,
  run: () => { sfx('startle'); act([{ p: S(EX.oh, { oy: -9, scale: 1.06 }), d: 400 }, { p: S(EX.smile, { oy: 0 }), d: 600 }]); } });

// ---- the scheduler ------------------------------------------------------

const hist = [];
const lastRun = {};
function fire(id, now, arg) {
  const b = B[id];
  if (!b || !b.run) return false;
  if (hist.length && hist[hist.length - 1] === id && now - (lastRun[id] || 0) < 2500) return false;
  lastRun[id] = now;
  hist.push(id);
  if (hist.length > 14) hist.shift();
  b.run(now, arg);
  return true;
}
function pickIdle(now) {
  const pool = [];
  let total = 0;
  const recent = hist.slice(-5);
  for (const id in B) {
    const b = B[id];
    if (!b.idle) continue;
    if (lastRun[id] && now - lastRun[id] < b.cd) continue;
    if (recent.indexOf(id) >= 0) continue;
    let w = b.w;
    if (b.moods) w *= (b.moods[mood] != null ? b.moods[mood] : 0.06);
    if (w <= 0) continue;
    pool.push([id, w]); total += w;
  }
  if (!pool.length) return null;
  let r = Math.random() * total;
  for (const e of pool) { r -= e[1]; if (r <= 0) return e[0]; }
  return pool[pool.length - 1][0];
}

function buzz(p) { try { if (navigator.vibrate) navigator.vibrate(p); } catch (e) {} }
function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

// ---- memory of him ------------------------------------------------------

const MEM_KEY = 'emo.visits.v2';
let mem = { visits: 0, last: 0 };
try { mem = Object.assign(mem, JSON.parse(localStorage.getItem(MEM_KEY) || '{}')); } catch (e) {}
function rememberVisit() {
  const now = Date.now();
  const backSoon = mem.visits > 0 && now - (mem.last || 0) < 6048e5;
  mem = { visits: (mem.visits || 0) + 1, last: now, backSoon };
  try { localStorage.setItem(MEM_KEY, JSON.stringify(mem)); } catch (e) {}
  return backSoon;
}

// ---- the mind -----------------------------------------------------------

let asleep = false, nextIdleAt = 0, nextWander = 0, lastInteractAt = 0, startedAt = 0;
let gunSince = 0, lastTapAt = 0, tapCount = 0;
const lastTrig = {};

function wake() {
  if (!asleep) return;
  asleep = false; forcedBlink = 0;
  fire('wake_up', performance.now());
  setMood('content', 30000);
}

function extinguish() {
  if (!fx.candles || fx.candles.lit <= 0) return;
  fx.candles.lit--;
  sfx('pop');
  if (fx.candles.lit === 0) {
    setTimeout(() => { sfx('cheer'); sparkle(40); fire('cheer', performance.now()); }, 200);
    setTimeout(() => { fx.candles = null; }, 6000);
  }
}

function onBlow(now) {
  if (fx.candles && fx.candles.lit > 0) { extinguish(); return; }
  if (mood === 'playful' || mood === 'excited') { fire('blow_lean_in', now); nudge('playful', 1); }
  else { fire('blow_back', now); nudge('annoyed', 1.4); setMood('annoyed', 22000, true); }
}

function onGun(now, x) {
  if (mood === 'playful' || mood === 'excited') { fire('gun_stand', now); nudge('playful', 0.6); }
  else if (mood === 'annoyed') { fire('gun_sulk', now); }
  else { fire('gun_duck', now, x); nudge('annoyed', 1.2); setMood('annoyed', 18000, true); }
}

function mind(now) {
  const f = senses.face, hand = senses.hand;

  // asleep: only a touch or a loud noise brings it back
  if (!asleep && mood === 'sleepy' && now - lastInteractAt > 45000) {
    asleep = true; forcedBlink = 0.92; sfx('snore');
    act([{ p: S(EX.sleep, { oy: 6 }), d: 3000 }], 0);
  }
  if (asleep && (senses.loud > 0.6 || senses.blow > 0.6)) wake();

  if (!dragging && !asleep) {
    if (f) {
      T.gx = clamp((f.x - 0.5) * 2.4, -1, 1) * 0.85;
      T.gy = clamp((f.y - 0.5) * 2.4, -1, 1) * 0.7;
      sensedBlink += (f.blink - sensedBlink) * 0.5;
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
        if (Math.random() < 0.5) standTargetX = (Math.random() - 0.5) * W * 0.55;
      }
    }
  }

  if (!asleep) {
    if (senses.blow > 0.9 && now - (lastTrig.blow || 0) > 2600) { lastTrig.blow = now; lastInteractAt = now; onBlow(now); }
    if (senses.loud > 0.9 && now - (lastTrig.loud || 0) > 5000) { lastTrig.loud = now; lastInteractAt = now; fire('startle_back', now); nudge('annoyed', 0.8); }
    if (senses.whisper > 0.9 && now - (lastTrig.whisper || 0) > 9000) { lastTrig.whisper = now; lastInteractAt = now; fire('whisper_lean', now); nudge('content', 1); }
    if (senses.rhythm && mood !== 'sleepy' && now - (lastTrig.dance || 0) > 22000) { lastTrig.dance = now; fire('dance', now); }
    if (hand && hand.gun) {
      if (!gunSince) gunSince = now;
      if (now - gunSince > 200 && now - (lastTrig.gun || 0) > 5000) { lastTrig.gun = now; gunSince = 0; onGun(now, hand.x); }
    } else gunSince = 0;
    if (f) {
      if (f.jaw > 0.62 && f.smile > 0.55 && now - (lastTrig.laugh || 0) > 11000) {
        lastTrig.laugh = now; fire('laugh_along', now); nudge('playful', 1); setMood('playful', 25000, true);
      } else if (f.jaw > 0.62 && f.smile < 0.32 && now - (lastTrig.surprise || 0) > 7000) {
        lastTrig.surprise = now; fire('surprise_mouth', now);
      }
      if (f.size > 0.52 && now - (lastTrig.near || 0) > 14000) { lastTrig.near = now; fire('lean_near', now); }
      if (f.size < 0.10 && now - (lastTrig.far || 0) > 16000) { lastTrig.far = now; fire('look_for_him', now); }
    }
    if (hand && hand.size > 0.40 && !hand.gun && now - (lastTrig.food || 0) > 9000) {
      lastTrig.food = now; fire('food_nuzzle', now); nudge('content', 1.2);
    }
    if (senses.faces >= 2 && senses.other && now - (lastTrig.other || 0) > 15000) {
      lastTrig.other = now; fire('other_face_sulk', now, senses.other.x);
    }
  }

  // something of its own, often enough that it is never still
  if (now > nextIdleAt) {
    const gap = asleep ? 15000
      : mood === 'sleepy' ? 11000 + Math.random() * 12000
      : (mood === 'excited' || mood === 'playful') ? 3200 + Math.random() * 2800
      : 5000 + Math.random() * 5500;
    nextIdleAt = now + gap;
    if (!asleep && now - lastInteractAt > 2500) {
      const id = pickIdle(now);
      if (id) fire(id, now);
    }
  }

  // mood drifts, and the clock has a say
  if (now > moodUntil) {
    const base = clockMood();
    const score = {};
    for (const m of MOODS) score[m] = (m === base ? 2.2 : 0.6) + (moodBias[m] || 0) + Math.random() * 1.3;
    score[mood] = (score[mood] || 0) + 1.4;
    let best = mood;
    for (const m of MOODS) if (score[m] > score[best]) best = m;
    for (const m of MOODS) moodBias[m] = (moodBias[m] || 0) * 0.35;
    setMood(best, 28000 + Math.random() * 32000, true);
  }

  if (fx.candles) {
    if (now - (lastTrig.candle || 0) > 25000) { fx.candles = null; }
    if (senses.blow > 0.75) extinguish();
  }
}

// ---- input --------------------------------------------------------------

let started = false, dragging = false, dragStart = 0, dragMoved = 0, dragTimer = null;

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
  askMotion();
  rememberVisit();
  lastInteractAt = performance.now();
  nextIdleAt = performance.now() + 3000;

  try {
    if (!matchMedia('(display-mode: standalone)').matches && document.documentElement.requestFullscreen) {
      await document.documentElement.requestFullscreen().catch(() => {});
    }
  } catch (e) {}
  wakeLock();

  if (!hasCamera()) return;
  if (!senses.cam) await tryCamera();
  try { await startMic(); setChip(chipMic, 'on'); } catch (e) { setChip(chipMic, 'no'); }
  if (!senses.cam) { act([{ p: S(EX.sad, {}), d: 900 }, { p: EX.smile, d: 500 }]); sfx('coo'); }
}

let wakeLockRef = null;
async function wakeLock() {
  try {
    if ('wakeLock' in navigator && !wakeLockRef) {
      wakeLockRef = await navigator.wakeLock.request('screen');
      wakeLockRef.addEventListener('release', () => { wakeLockRef = null; });
    }
  } catch (e) {}
}
document.addEventListener('visibilitychange', () => { if (!document.hidden && started && !wakeLockRef) wakeLock(); });

cv.addEventListener('pointerdown', (e) => {
  lastInteractAt = performance.now();
  lastPtrX = touchStartX = e.clientX;
  if (!started) begin();
  if (asleep) wake();
  dragging = true; dragStart = performance.now(); dragMoved = 0;
  touchEye = eyeHit(e.clientX, e.clientY); touchAt = performance.now();
  if (started && !touchEye) interruptOffended();
  T.gx = clamp((e.clientX / W - 0.5) * 2.4, -1, 1);
  T.gy = clamp((e.clientY / H - 0.5) * 2.4, -1, 1);
  clearTimeout(dragTimer);
  dragTimer = setTimeout(() => {
    if (dragging && dragMoved < 14) {
      fire('pet_hold', performance.now());
      nudge('content', 1.5); setMood('content', 40000, true);
    }
  }, 600);
  try { cv.setPointerCapture(e.pointerId); } catch (err) {}
}, { passive: true });

cv.addEventListener('pointermove', (e) => {
  if (!dragging) return;
  lastInteractAt = performance.now();
  lastPtrX = e.clientX;
  dragMoved += Math.abs(e.movementX || 0) + Math.abs(e.movementY || 0);
  T.gx = clamp((e.clientX / W - 0.5) * 2.4, -1, 1);
  T.gy = clamp((e.clientY / H - 0.5) * 2.4, -1, 1);
  T.ox = clamp((e.clientX - W / 2) * 0.05, -W * 0.06, W * 0.06);
}, { passive: true });

cv.addEventListener('pointerup', () => {
  clearTimeout(dragTimer);
  const upAt = performance.now();
  const quick = upAt - dragStart < 260 && dragMoved < 14;
  const dur = upAt - touchAt;
  dragging = false; T.ox = 0; T.oy = 0;

  // a finger shake is the fallback when the phone gives us no motion events
  if (quick && !motionSeen && started) {
    const dxs = lastPtrX - touchStartX;
    if (Math.abs(dxs) > 26) {
      const d = dxs > 0 ? 1 : -1;
      if (d !== swipeDir) {
        swipeDir = d;
        if (upAt - swipeFlipAt < 700) { if (++swipeFlips >= 2) { swipeFlips = 0; gotShaken(); } }
        else swipeFlips = 0;
        swipeFlipAt = upAt;
      }
    }
  }

  if (touchEye && started && !fallen) {
    const hard = dur < 130;
    const repeat = lastPokeEye === touchEye && upAt - lastPokeAt < 2400;
    pokeCount = repeat ? pokeCount + 1 : 1;
    lastPokeEye = touchEye; lastPokeAt = upAt;
    const side = touchEye;
    touchEye = null;
    if (hard || pokeCount >= 3) knockOver(side === 'l' ? -1 : 1);
    else hurtEye(side);
    return;
  }
  touchEye = null;

  if (quick && started) {
    const now = performance.now();
    tapCount = now - lastTapAt < 420 ? tapCount + 1 : 1;
    lastTapAt = now;
    if (upAt - interruptedAt < 500) { fire('pet_away', now); }
    else if (tapCount >= 3) { tapCount = 0; fire('poke_back', now); }
    else if (mood === 'annoyed' || mood === 'sleepy') fire('pet_away', now);
    else { fire('tap_happy', now); nudge('content', 0.6); }
  }
}, { passive: true });

cv.addEventListener('pointercancel', () => { dragging = false; clearTimeout(dragTimer); }, { passive: true });

// ---- touch on one eye ---------------------------------------------------
// A gentle tap on an eye hurts that eye only: it shuts, the body flinches away
// and the other eye glares. A fast hit, or the same eye poked again quickly,
// knocks the whole thing over. There is no pressure on a phone screen, so the
// split is speed and repetition, never force.

let touchEye = null, touchAt = 0, lastPokeEye = null, lastPokeAt = 0, pokeCount = 0;
let touchStartX = 0, lastPtrX = 0;

function eyeHit(x, y) {
  if (!faceOrigin) return null;
  const dx = (x - faceOrigin.cx) / faceOrigin.scale;
  const dy = (y - faceOrigin.cy) / faceOrigin.scale;
  const c = Math.cos(-faceOrigin.rot), sn = Math.sin(-faceOrigin.rot);
  const lx = dx * c - dy * sn, ly = dx * sn + dy * c;
  for (const k of ['l', 'r']) {
    const e = eyeScreen[k];
    if (e && Math.abs(lx - e.x) < e.r * 2.0 && Math.abs(ly - e.y) < e.r * 2.2) return k;
  }
  return null;
}

function hurtEye(side) {
  const w = side === 'l' ? 'winkL' : 'winkR';
  const o = side === 'l' ? 'winkR' : 'winkL';
  const away = side === 'l' ? 1 : -1;
  sfx('ow');
  act([
    { p: { [w]: 1, [o]: 0.30, open: 0.75, squint: 0.50, mOpen: 0.40, mCurve: -0.55, oy: 6, tilt: away * 0.10, ox: away * W * 0.045, scale: 0.95, squash: 0.35 }, d: 150 },
    { p: { [w]: 1, [o]: 0.10, open: 0.95, squint: 0.78, mCurve: -0.78, oy: 7, tilt: away * 0.13, ox: away * W * 0.02, scale: 0.98 }, d: 2000 },
    { p: { [w]: 0.40, [o]: 0.05, open: 1, squint: 0.22, mCurve: -0.10, oy: 2 }, d: 900 },
    { p: EX.smile, d: 500 }
  ]);
  nudge('annoyed', 2.4);
}

function shakeOff() {
  sfx('shake');
  actUntil = performance.now() + 1100;
  const seq = [0.13, -0.13, 0.10, -0.10, 0.06, -0.06, 0.03, 0];
  seq.forEach((t, i) => setTimeout(() => {
    if (frozen) return;
    Object.assign(T, S(EX.wavy, { tilt: t, oy: -2, squint: 0.15 }));
    if (i === seq.length - 1) { Object.assign(T, baseFor(mood)); actUntil = performance.now() + 60; }
  }, i * 95));
}

function knockOver(dir) {
  if (fallen) return;
  fallen = true;
  fallDir = dir || (Math.random() < 0.5 ? -1 : 1);
  sfx('ow');
  act([{ p: S(EX.oh, { oy: -14, scale: 1.06, wide: 1 }), d: 150 }]);
  setTimeout(() => { fallTarget = 1; sfx('thud'); }, 130);
  setTimeout(() => { if (!frozen) act([{ p: S(EX.flat, { open: 0.40, oy: 3, squint: 0.5 }), d: 900 }]); }, 700);
  setTimeout(() => { fallTarget = 0; sfx('hmm'); }, 2700);
  setTimeout(() => { fallen = false; shakeOff(); }, 3500);
}

// ---- shaken, and tilted -------------------------------------------------

let interruptedAt = 0;
function interruptOffended() {
  const now = performance.now();
  if (actUntil < now + 260) return false;
  act([{ p: S(EX.flat, { oy: 4, tilt: 0.08, squint: 0.45, mCurve: -0.45, mOpen: 0.14 }), d: 850 },
       { p: S(EX.smile, { tilt: 0.03 }), d: 420 }]);
  sfx('grumble');
  nudge('annoyed', 1.7);
  interruptedAt = now;
  return true;
}

function gotShaken() {
  if (fallen) return;
  sfx('ow');
  act([
    { p: S(EX.oh, { oy: -18, scale: 1.10, wide: 1.5, glow: 1.4 }), d: 170 },
    { p: S(EX.oh, { oy: -3, scale: 0.94, wide: 0.9, squash: 0.45, tilt: 0.06, glow: 1.2 }), d: 520 },
    { p: S(EX.wavy, { oy: 3, tilt: -0.07, squash: 0.2 }), d: 620 },
    { p: EX.smile, d: 500 }
  ], 200);
  nudge('excited', 1.2);
}

let lastRightAt = 0, tiltLatch = false;
function rightItself() {
  const now = performance.now();
  if (now - lastRightAt < 5000 || fallen) return;
  lastRightAt = now;
  const away = devTilt > 0 ? -1 : 1;
  act([
    { p: S(EX.smile, { tilt: away * 0.10, oy: -3, scale: 1.02 }), d: 260 },
    { p: S(EX.smile, { tilt: away * 0.03, oy: 2 }), d: 320 },
    { p: EX.smile, d: 200 }
  ]);
  sfx('hmm');
}

function onMotion(e) {
  const a = e.accelerationIncludingGravity || e.acceleration;
  if (!a) return;
  motionSeen = true;
  const x = a.x || 0, y = a.y || 0, z = a.z || 0;
  const mag = Math.hypot(x, y, z);
  shakeEnergy = shakeEnergy * 0.82 + Math.abs(mag - 9.8) * 0.18;
  const now = performance.now();
  if (shakeEnergy > 7.5 && now - lastShakeAt > 2600) { lastShakeAt = now; gotShaken(); }
  const tx = clamp(x / 9.8, -1, 1);
  const ty = clamp(y / 9.8, -1, 1);
  devTilt += (tx * 0.17 - devTilt) * 0.10;
  devGx += (clamp(tx * 1.3, -1, 1) - devGx) * 0.10;
  if (Math.abs(devTilt) < 0.06) tiltLatch = false;
  else if (Math.abs(devTilt) > 0.12 && !tiltLatch) { tiltLatch = true; rightItself(); }
}

function onOrient(e) {
  if (motionSeen) return;
  const g = e.gamma;
  if (typeof g !== 'number') return;
  const tx = clamp(g / 35, -1, 1);
  devTilt += (tx * 0.17 - devTilt) * 0.10;
  devGx += (clamp(tx * 1.3, -1, 1) - devGx) * 0.10;
  if (Math.abs(devTilt) < 0.06) tiltLatch = false;
  else if (Math.abs(devTilt) > 0.12 && !tiltLatch) { tiltLatch = true; rightItself(); }
}

async function askMotion() {
  try {
    if (typeof DeviceMotionEvent !== 'undefined' && typeof DeviceMotionEvent.requestPermission === 'function') {
      const r = await DeviceMotionEvent.requestPermission();
      if (r !== 'granted') return false;
    }
    if (typeof DeviceOrientationEvent !== 'undefined' && typeof DeviceOrientationEvent.requestPermission === 'function') {
      try { await DeviceOrientationEvent.requestPermission(); } catch (err) {}
    }
  } catch (err) { return false; }
  addEventListener('devicemotion', onMotion, { passive: true });
  addEventListener('deviceorientation', onOrient, { passive: true });
  return true;
}

// ---- loop ---------------------------------------------------------------

let lastFrame = 0;
let frozen = false;
function frame(now) {
  requestAnimationFrame(frame);
  const dt = lastFrame ? now - lastFrame : 16;
  lastFrame = now;
  if (dt > 120) return;
  if (!frozen) { tick(now); if (started) mind(now); }
  render(now);
}

resize();
scheduleBlink(0);
if ('serviceWorker' in navigator) {
  addEventListener('load', () => { navigator.serviceWorker.register('./sw.js').catch(() => {}); });
}
requestAnimationFrame(frame);
setTimeout(() => { if (!started) tryCamera(); }, 400);

window.__emo = {
  senses, P, T, sfx, mem, B, debug: sensesDebug, probe, frameShot,
  mood: () => mood, hist: () => hist.slice(), fire: (id) => fire(id, performance.now()),
  setMood: (m) => { mood = m; moodUntil = performance.now() + 600000; },
  state: () => ({ mood, asleep, forcedBlink: +forcedBlink.toFixed(2), sensedBlink: +sensedBlink.toFixed(2), blinkStart: Math.round(blinkStart), open: +P.open.toFixed(2), Topen: +T.open.toFixed(2), squint: +P.squint.toFixed(2), mOpen: +P.mOpen.toFixed(2) }),
  count: () => Object.keys(B).length,
  freeze: (v) => { frozen = !!v; },
  eyes: () => ({ faceOrigin, eyeScreen }),
  motion: (x, y, z) => onMotion({ accelerationIncludingGravity: { x, y, z } }),
  fall: () => ({ fall, fallTarget, fallen }),
  shakeIt: () => gotShaken(),
  wav: async (names) => {
    const AC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    const sr = 44100, gap = Math.floor(sr * 0.22);
    const chunks = [];
    for (const n of names) {
      const oc = new AC(1, Math.floor(sr * 0.8), sr);
      const om = oc.createGain(); om.gain.value = 1.6; om.connect(oc.destination);
      const pa = actx, pm = master;
      actx = oc; master = om; lastSfx = 0;
      sfx(n);
      const buf = await oc.startRendering();
      actx = pa; master = pm;
      let last = 0; const d = buf.getChannelData(0);
      for (let i = 0; i < d.length; i++) if (Math.abs(d[i]) > 0.004) last = i;
      chunks.push(d.subarray(0, Math.min(d.length, last + Math.floor(sr * 0.06))));
    }
    const total = chunks.reduce((a, c) => a + c.length + gap, 0);
    const out = new Float32Array(total);
    let o = 0;
    for (const c of chunks) { out.set(c, o); o += c.length + gap; }
    const dv = new DataView(new ArrayBuffer(44 + out.length * 2));
    const ws = (off, str) => { for (let i = 0; i < str.length; i++) dv.setUint8(off + i, str.charCodeAt(i)); };
    ws(0, 'RIFF'); dv.setUint32(4, 36 + out.length * 2, true); ws(8, 'WAVE'); ws(12, 'fmt ');
    dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, 1, true);
    dv.setUint32(24, sr, true); dv.setUint32(28, sr * 2, true); dv.setUint16(32, 2, true); dv.setUint16(34, 16, true);
    ws(36, 'data'); dv.setUint32(40, out.length * 2, true);
    for (let i = 0; i < out.length; i++) dv.setInt16(44 + i * 2, Math.max(-1, Math.min(1, out[i])) * 32767, true);
    const bytes = new Uint8Array(dv.buffer);
    let bin = '';
    for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
    return btoa(bin);
  },
  offline: async (name) => {
    const AC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    const oc = new AC(1, Math.floor(44100 * 0.8), 44100);
    const om = oc.createGain(); om.gain.value = 1.6; om.connect(oc.destination);
    const pa = actx, pm = master;
    actx = oc; master = om; lastSfx = 0;
    sfx(name);
    const buf = await oc.startRendering();
    actx = pa; master = pm;
    const d = buf.getChannelData(0);
    let peak = 0, last = 0, prev = 0, cross = 0;
    for (let i = 0; i < d.length; i++) {
      const v = Math.abs(d[i]); if (v > peak) peak = v;
      if (v > 0.003) last = i;
      if ((d[i] > 0) !== (prev > 0)) cross++;
      prev = d[i];
    }
    const secs = Math.max(0.001, last / 44100);
    return { peak: +peak.toFixed(3), ms: Math.round(last / 44.1), hz: Math.round(cross / secs / 2) };
  },
  walk: (x) => { standTargetX = x; },
  turn: (a) => { yawTarget = a; },
  yaw: () => ({ yaw, walkAmp, walkPhase, standX }),
  pose: (o) => { Object.assign(T, baseFor(mood), o || {}); Object.assign(P, T); }
};
