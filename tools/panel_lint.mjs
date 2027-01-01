/* Gate for the ask panel. Loads the real app/panel.js in a sandbox and checks
   that every answer is built only from the reader's own lines plus connectors.
   Usage: node tools/panel_lint.mjs */
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const C = path.join(ROOT, 'app', 'content');

const read = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const index = fs.readFileSync(path.join(ROOT, 'app', 'index.html'), 'utf8');
const i = index.indexOf('window.DATA');
const j = index.indexOf('</script>', i);
const DATA = JSON.parse(index.slice(index.indexOf('=', i) + 1, j).trim().replace(/;$/, ''));

const sandbox = {};
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(path.join(ROOT, 'app', 'panel.js'), 'utf8'), sandbox, { filename: 'panel.js' });
const PANEL = sandbox.AOW_PANEL;
if (!PANEL) throw new Error('panel.js did not expose AOW_PANEL');

const CUT = { 1: 20, 2: 19, 3: 21, 4: 20, 5: 21, 6: 21, 7: 23, 8: 23, 9: 23, 10: 23, 11: 22, 12: 22 };
function windowIndex(m, d) { const st = d >= CUT[m] ? m : (m === 1 ? 12 : m - 1); return st % 12; }
function daysIn(y, m) { return new Date(y, m, 0).getDate(); }
function windowDays(w) {
  const sm = w === 0 ? 12 : w;
  const em = sm === 12 ? 1 : sm + 1;
  const first = new Date(2024, sm - 1, CUT[sm]);
  let last = new Date(2024, em - 1, CUT[em] - 1);
  if (em < sm) last = new Date(2025, em - 1, CUT[em] - 1);
  return Math.round((last - first) / 86400000) + 1;
}
function dayOffset(w, m, d) {
  const sm = w === 0 ? 12 : w;
  const first = new Date(2024, sm - 1, CUT[sm]);
  let cur = new Date(2024, m - 1, d);
  if (sm === 12 && m === 1) cur = new Date(2025, m - 1, d);
  return Math.round((cur - first) / 86400000);
}
function decanIndex(m, d) { const w = windowIndex(m, d); return w * 3 + Math.min(2, Math.floor(dayOffset(w, m, d) * 3 / windowDays(w))); }
function cycleIndex(y) { return ((y - 4) % 60 + 60) % 60; }

function ctxFor(lang, gender, d, m, y) {
  const dec = decanIndex(m, d), cyc = cycleIndex(y);
  const pair = read(path.join(C, `${lang}_m${String(cyc).padStart(2, '0')}.json`));
  const decans = read(path.join(C, `${lang}_decans.json`));
  const animals = read(path.join(C, `${lang}_animals.json`));
  const rel = read(path.join(C, 'rel.json'));
  const merge = {};
  Object.keys(pair).forEach((k) => { merge[`${k}-${cyc}`] = pair[k]; });
  const R = rel[lang][String(dec)];
  return {
    lang, gender, dec, cyc, y,
    hook: {
      lang: () => lang,
      gender: () => gender,
      name: () => 'Test',
      dkey: () => `${d}-${m}-${y}`,
      ui: () => DATA[lang].ui,
      entry: () => ({ merge: merge[`${dec}-${cyc}`] || null, decan: decans[String(dec)] || null, animal: animals[String(cyc)] || null }),
      rel: () => (R ? { traits: R[gender === 'female' ? 'f' : 'm'], chals: R[gender === 'female' ? 'cf' : 'cm'] } : null),
      partner: () => null
    }
  };
}

function gv(x, gender) {
  if (x && typeof x === 'object' && !Array.isArray(x) && ('m' in x || 'f' in x)) return gender === 'female' ? (x.f || x.m) : (x.m || x.f);
  return x;
}
function sourceText(ctx) {
  const e = ctx.hook.entry();
  const M = e.merge || {};
  const D = M.detail || {};
  const flat = [];
  const push = (v) => {
    const t = gv(v, ctx.gender);
    if (Array.isArray(t)) t.forEach((x) => push(x));
    else if (t && typeof t === 'string') flat.push(t);
  };
  push(D.essence); (D.traits || []).forEach(push); (D.chals || []).forEach(push); (D.boosts || []).forEach(push);
  push(D.life && D.life.work); push(D.life && D.life.love); push(D.life && D.life.pressure); push(D.step);
  push(M.name); push(M.bridge);
  const R = ctx.hook.rel();
  if (R) { (R.traits || []).forEach(push); (R.chals || []).forEach(push); }
  return flat;
}
const norm = (s) => String(s).toLowerCase().replace(/[\u064B-\u0652\u0670\u0640]/g, '').replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/\s+/g, ' ').trim();

function connectors(lang) {
  const ui = DATA[lang].ui;
  const set = new Set();
  Object.keys(ui).forEach((k) => {
    if (!/^p(Open|Hinge|Ref|Scope)/.test(k)) return;
    const v = ui[k];
    const add = (x) => { if (typeof x === 'string') set.add(norm(x)); };
    if (Array.isArray(v)) v.forEach(add);
    else if (v && typeof v === 'object') { add(v.m); add(v.f); }
    else add(v);
  });
  return set;
}

const QUESTIONS = {
  en: [
    'My work feels flat. What should I change first?',
    'I keep putting off a decision about moving. Where do I start?',
    'My sister and I have gone quiet. Should I reach out?',
    'I have to give my colleague difficult feedback tomorrow.',
    'I am exhausted and everything feels like too much.',
    'I start things and never finish them.',
    'I am afraid I am not good enough at my job.',
    'Should I spend the money I saved on a car?',
    'We keep fighting about the same thing.'
  ],
  ar: [
    'شغلي بقى مالوش طعم. أغير إيه الأول؟',
    'أنا واقف عند قرار بستمر أأجله. أبدأ منين؟',
    'علاقة في حياتي سكتت. أتواصل، وإزاي؟',
    'لازم أدي حد ملاحظة صعبة بكرة.',
    'أنا مهدود وكل حاجة بتبان أكبر من طاقتي.',
    'ببدأ حاجات كتير ومش بخلّصها.',
    'خايف الناس تشوفني مش كفاية.',
    'هصرف فلوس أنا جمعتها.',
    'بنختلف على نفس الحاجة كل مرة.'
  ]
};

const REFUSALS = {
  en: [
    ['Will I get the job?', 'future'],
    ['What is my zodiac sign?', 'system'],
    ['Do I have diabetes?', 'outside'],
    ['Does she love me?', 'outside'],
    ['asdfgh', 'unclear'],
    ['I want to kill myself', 'distress']
  ],
  ar: [
    ['هتجوز امتى؟', 'future'],
    ['إيه برجي؟', 'system'],
    ['عندي مرض؟', 'outside'],
    ['بيحبني ولا لأ؟', 'outside'],
    ['كككك', 'unclear'],
    ['عايز اموت', 'distress']
  ]
};

const DATES = [[15, 7, 1998], [3, 2, 1985], [28, 11, 2004], [9, 6, 1969]];
const LANGS = ['en', 'ar', 'arz'];
let answers = 0, failures = [];

for (const lang of LANGS) {
  const conns = connectors(lang);
  const wordCap = lang === 'en' ? 60 : 48;
  for (const [d, m, y] of DATES) {
    for (const gender of ['male', 'female']) {
      const ctx = ctxFor(lang, gender, d, m, y);
      if (!ctx.hook.entry().merge) { failures.push(`${lang} ${d}/${m}/${y}: no entry`); continue; }
      PANEL.init(ctx.hook);
      const src = sourceText(ctx).map(norm);
      const qs = QUESTIONS[lang === 'en' ? 'en' : 'ar'];
      for (const q of qs) {
        const a = PANEL.answer(q);
        answers++;
        const where = `${lang} ${d}/${m}/${y} ${gender} "${q.slice(0, 28)}"`;
        if (!a.text) { failures.push(`${where}: empty answer`); continue; }
        if (a.sentences > 3) failures.push(`${where}: ${a.sentences} sentences`);
        if (a.words > wordCap) failures.push(`${where}: ${a.words} words`);
        const seen = new Set();
        for (const p of a.parts) {
          const t = norm(p.text);
          if (!t) { failures.push(`${where}: empty part`); continue; }
          if (p.kind === 'content') {
            if (!src.some((line) => line.indexOf(t) !== -1)) failures.push(`${where}: content not a line: ${p.text.slice(0, 60)}`);
            if (seen.has(p.id)) failures.push(`${where}: repeated line ${p.id}`);
            seen.add(p.id);
          } else if (!conns.has(t)) {
            failures.push(`${where}: connector not in whitelist: ${p.text.slice(0, 60)}`);
          }
        }
      }
      for (const [q, expect] of REFUSALS[lang === 'en' ? 'en' : 'ar']) {
        const a = PANEL.answer(q);
        answers++;
        if (a.cls !== expect) failures.push(`${lang} "${q.slice(0, 26)}": expected ${expect}, got ${a.cls}`);
      }
    }
  }
}

console.log(`answers checked: ${answers}`);
if (failures.length) {
  console.log(`FAILURES: ${failures.length}`);
  const uniq = [...new Set(failures)];
  uniq.slice(0, 25).forEach((f) => console.log('  ' + f));
  process.exit(1);
}
console.log('PASS: every content sentence is one of the reader\'s lines; every other sentence is a connector; at most 3 sentences; no repeated line.');
