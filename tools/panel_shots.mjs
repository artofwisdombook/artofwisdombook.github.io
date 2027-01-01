/* Drive the built app in headless Chrome over CDP, ask a question in each
   language, and save a screenshot of the panel. Usage: node tools/panel_shots.mjs */
import fs from 'node:fs';
import { spawn } from 'node:child_process';

const OUT = '/workspace/aos-build/shots';
fs.mkdirSync(OUT, { recursive: true });
const PORT = 9333;
const chrome = spawn('google-chrome', [
  '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
  '--remote-debugging-port=' + PORT, '--user-data-dir=/tmp/cdp-prof-' + Date.now(),
  '--window-size=390,900', 'about:blank'
], { stdio: 'ignore' });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function wsUrl() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/version`);
      const j = await r.json();
      if (j.webSocketDebuggerUrl) return j.webSocketDebuggerUrl;
    } catch (e) {}
    await sleep(300);
  }
  throw new Error('chrome did not open a debugging port');
}

class CDP {
  constructor(ws) { this.ws = ws; this.id = 0; this.waiting = new Map(); }
  static async open(url) {
    const ws = new WebSocket(url);
    await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
    const c = new CDP(ws);
    ws.onmessage = (ev) => {
      const m = JSON.parse(ev.data);
      if (m.id && c.waiting.has(m.id)) { c.waiting.get(m.id)(m); c.waiting.delete(m.id); }
    };
    return c;
  }
  send(method, params, sessionId) {
    const id = ++this.id;
    return new Promise((res) => {
      this.waiting.set(id, res);
      this.ws.send(JSON.stringify({ id, method, params: params || {}, sessionId }));
    });
  }
}

const errs = [];

async function shoot(cdp, sessionId, lang, day, month, year, gender, question, tag) {
  await cdp.send('Page.navigate', { url: `http://127.0.0.1:8765/index.html?v=${Date.now()}&l=${lang}` }, sessionId);
  await sleep(1200);
  /* force the language, then fill the form and walk the flow */
  const drive = `(async () => {
    const wait = (ms) => new Promise(r => setTimeout(r, ms));
    const seen = [];
    try { localStorage.setItem('aow_lang', '${lang}'); } catch (e) {}
    location.reload();
    return 'reload';
  })()`;
  await cdp.send('Runtime.evaluate', { expression: drive, awaitPromise: true }, sessionId);
  await sleep(1500);
  const script = `(async () => {
    const wait = (ms) => new Promise(r => setTimeout(r, ms));
    const $ = (id) => document.getElementById(id);
    const out = { lang: document.documentElement.lang, steps: 0 };
    $('name').value = 'Test';
    $('day').value = '${day}';
    $('year').value = '${year}';
    const sel = $('month');
    sel.value = '${month}';
    sel.dispatchEvent(new Event('change'));
    $('${gender === 'female' ? 'pickF' : 'pickM'}').click();
    $('form').requestSubmit();
    for (let i = 0; i < 80; i++) { await wait(150); if ($('card') && $('card').querySelector('h2')) break; }
    let prev = '';
    for (let i = 0; i < 40; i++) {
      if ($('pQ')) break;
      const html = $('card').innerHTML;
      if (html === prev) { await wait(200); if ($('card').innerHTML === prev) { out.stuck = true; break; } }
      prev = html;
      if ($('noBtn')) { $('noBtn').click(); } else if ($('nextBtn') && !$('nextBtn').hidden) { $('nextBtn').click(); } else { break; }
      out.steps++;
      await wait(220);
    }
    if (!$('pQ')) return { ok: false, why: 'ask card never appeared', steps: out.steps, card: ($('card')||{}).innerText ? $('card').innerText.slice(0,120) : '' };
    $('pQ').value = ${JSON.stringify(question)};
    $('pSend').click();
    await wait(250);
    const ans = document.querySelector('.pa');
    return { ok: !!ans, lang: document.documentElement.lang, dir: document.documentElement.dir, steps: out.steps,
             chips: [...document.querySelectorAll('.qbtn')].map(b => b.textContent),
             question: $('pQ') ? $('pQ').value : '', answer: ans ? ans.innerText : '',
             mic: !!$('pMic'), title: document.querySelector('#card h2') ? document.querySelector('#card h2').innerText : '' };
  })()`;
  const r = await cdp.send('Runtime.evaluate', { expression: script, awaitPromise: true, returnByValue: true }, sessionId);
  const val = r.result && r.result.result && r.result.result.value;
  await sleep(200);
  const shot = await cdp.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true }, sessionId);
  if (shot.result && shot.result.data) {
    fs.writeFileSync(`${OUT}/${tag}.png`, Buffer.from(shot.result.data, 'base64'));
  }
  return val;
}

const CASES = [
  ['arz', 15, 7, 1998, 'male', 'شغلي بقى مالوش طعم. أغير إيه الأول؟', 'arz-1998'],
  ['ar', 3, 2, 1985, 'female', 'علاقة في حياتي سكتت. أتواصل، وإزاي؟', 'ar-1985'],
  ['en', 28, 11, 2004, 'female', 'My sister and I have gone quiet. Should I reach out?', 'en-2004']
];

const main = async () => {
  const browser = await CDP.open(await wsUrl());
  const results = [];
  for (const [lang, d, m, y, g, q, tag] of CASES) {
    const t = await browser.send('Target.createTarget', { url: 'about:blank' });
    const targetId = t.result.targetId;
    const att = await browser.send('Target.attachToTarget', { targetId, flatten: true });
    const sessionId = att.result.sessionId;
    await browser.send('Page.enable', {}, sessionId);
    await browser.send('Runtime.enable', {}, sessionId);
    try {
      const v = await shoot(browser, sessionId, lang, d, m, y, g, q, tag);
      results.push({ tag, ...v });
    } catch (e) {
      results.push({ tag, error: String(e).slice(0, 200) });
    }
    await browser.send('Target.closeTarget', { targetId });
  }
  fs.writeFileSync(`${OUT}/results.json`, JSON.stringify(results, null, 1));
  console.log(JSON.stringify(results, null, 1));
  chrome.kill();
  process.exit(0);
};
main().catch((e) => { console.error('FAIL', e); chrome.kill(); process.exit(1); });
