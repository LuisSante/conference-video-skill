// Record the interface tours of the systems shown in the video with Playwright (headless, 1600x900 CSS px at 2x).
// Each session is one continuous take; its actions fire at the narration cue times of its scenes
// (word timings from compose/assets/voice/Sxx.words.json), so the recording is in sync with the voice.
//
//   node scripts/record.mjs [session ...]   -> clips/<session>.mp4 + clips/<session>.json (scene starts + zoom marks)
//
// Run from Videos/ after `source env.sh` and `node scripts/login.mjs`. What to record lives in sessions.mjs
// (paper-specific); this file is the generic engine. Environment:
//   SESSIONS  sessions file   (default sessions.mjs)      AUTH  Playwright storage state (default clips/auth.json)
//   COMPOSE   composition dir (default compose)           OUT   output dir                (default clips)
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';

const W = 1600, H = 900, Z = 2;
const COMPOSE = process.env.COMPOSE ?? 'compose', OUT = process.env.OUT ?? 'clips';
const VOICE = `${COMPOSE}/assets/voice`;
const AUTH = process.env.AUTH ?? `${OUT}/auth.json`;
const T = JSON.parse(fs.readFileSync('timing.json'));            // shared with compose/build.py
const LEAD = T.LEAD, TAIL = T.TAIL, EXTRA = T.EXTRA ?? {};

export const words = (sid) => { const w = JSON.parse(fs.readFileSync(`${VOICE}/${sid}.words.json`)); return w.words ?? w; };
const dur = (sid) => +(LEAD + words(sid).at(-1).end + TAIL + (EXTRA[sid] ?? 0)).toFixed(2);
// scene time of the nth spoken word starting with tok. Use the words as Parakeet transcribed them, with alternatives:
// cue('S05', ['numpy', 'num']), cue('S12', ['fifteen', '15']).
export const cue = (sid, tok, nth = 1) => {
  for (const t of [].concat(tok)) {
    let n = 0;
    for (const w of words(sid)) if (w.text.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '').startsWith(t.toLowerCase()) && ++n === nth) return LEAD + w.start;
  }
  throw new Error(`cue ${sid}:${tok} not found; spoken words: ${words(sid).map(w => w.text).join(' ')}`);
};

// timecode strip (12 bits of page time in 50 ms units, bottom-left, 8x8 device px per bit): the recorder's video
// drops/compresses time at 3200x1800, so the take is re-paced to page time after recording (timecode.py + retime.py)
const TIMECODE = `
  addEventListener('DOMContentLoaded', () => {
    const t = document.createElement('div'); t.id = '__tc';
    t.style.cssText = 'position:fixed;left:0;bottom:0;height:8px;display:flex;z-index:2147483647;pointer-events:none';
    const bits = []; for (let i = 0; i < 12; i++) { const b = document.createElement('div'); b.style.cssText = 'width:8px;height:8px'; t.appendChild(b); bits.push(b); }
    document.documentElement.appendChild(t);
    const tick = () => { const v = Math.floor(performance.now() / 50) & 4095; bits.forEach((b, i) => b.style.background = (v >> (11 - i)) & 1 ? '#fff' : '#000'); requestAnimationFrame(tick); };
    tick();
  });`;

// hide floating widgets (Feedback buttons, chat/avatar bubbles) that are not part of the interfaces being shown
const HIDE_WIDGETS = `
  setInterval(() => {
    for (const e of document.querySelectorAll('body *')) {
      if (e.id === '__cur' || e.id === '__tc' || e.dataset.hfHidden) continue;
      const cs = getComputedStyle(e); if (cs.position !== 'fixed') continue;
      const r = e.getBoundingClientRect(), W = innerWidth, H = innerHeight;
      const corner = r.left > W * 0.85 && r.width < W * 0.15 && (r.top > H * 0.8 || r.bottom < H * 0.15);
      if (corner || /^\\s*(feedback)\\s*$/i.test(e.textContent)) { e.style.visibility = 'hidden'; e.dataset.hfHidden = 1; }
    }
  }, 300);`;

// standard system arrow (black, white outline) and a soft grey click pulse, injected in every page
const CURSOR = `
  addEventListener('DOMContentLoaded', () => {
    const c = document.createElement('div'); c.id = '__cur';
    c.style.cssText = 'position:fixed;left:0;top:0;width:40px;height:52px;background-size:40px 52px !important;z-index:2147483647;pointer-events:none;' +
      'background:url("data:image/svg+xml;utf8,<svg xmlns=%27http://www.w3.org/2000/svg%27 width=%2720%27 height=%2726%27 viewBox=%27-1 -1 15 21%27><path d=%27M0 0 L0 17 L4.4 12.9 L7.4 19.4 L10.2 18.1 L7.3 11.8 L12.8 11.8 Z%27 fill=%27black%27 stroke=%27white%27 stroke-width=%271.1%27 stroke-linejoin=%27round%27/></svg>") no-repeat';
    document.documentElement.appendChild(c);
    addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    addEventListener('mousedown', e => {
      const r = document.createElement('div');
      r.style.cssText = 'position:fixed;z-index:2147483646;pointer-events:none;width:20px;height:20px;border-radius:50%;background:rgba(0,0,0,.22);left:' + (e.clientX-10) + 'px;top:' + (e.clientY-10) + 'px;transition:all .35s ease-out;';
      document.documentElement.appendChild(r); requestAnimationFrame(() => { r.style.width = r.style.height = '60px'; r.style.left = (e.clientX-30)+'px'; r.style.top = (e.clientY-30)+'px'; r.style.opacity = '0'; });
      setTimeout(() => r.remove(), 450);
    }, true);
  });`;

// ---------------------------------------------------------------- runner
async function run(name, S) {
  const browser = await chromium.launch();
  // Playwright records CSS pixels only, so render 2x with CSS zoom on <body> in a 3200x1800 window
  const ctx = await browser.newContext({ storageState: fs.existsSync(AUTH) ? AUTH : undefined, viewport: { width: W * Z, height: H * Z }, deviceScaleFactor: 1,
    recordVideo: { dir: `${OUT}/raw`, size: { width: W * Z, height: H * Z } } });
  await ctx.addInitScript(`addEventListener('DOMContentLoaded', () => { document.body.style.zoom = '${Z}';
    const st = document.createElement('style'); st.textContent = ${JSON.stringify((S.css ?? '') + ' *:focus,*:focus-visible{outline:none !important}')}; document.head.appendChild(st); });`);
  await ctx.addInitScript(CURSOR); await ctx.addInitScript(TIMECODE); if (S.hideWidgets !== false) await ctx.addInitScript(HIDE_WIDGETS);
  // after CURSOR, so the drawn cursor keeps the real mouse position
  // apps that compute (clientX - rect.left) and draw inside the zoomed <body> land 2x too far (e.g. a box-selection tool):
  // for targets inside S.zoomMouseFix (a CSS selector), report mouse coordinates as if the page were not zoomed
  if (S.zoomMouseFix) await ctx.addInitScript(`addEventListener('DOMContentLoaded', () => { for (const t of ['mousedown', 'mousemove', 'mouseup']) addEventListener(t, (e) => {
    const c = e.target?.closest?.(${JSON.stringify(S.zoomMouseFix)}); if (!c) return; const z = parseFloat(document.body.style.zoom) || 1; const r = c.getBoundingClientRect();
    const X = r.left + (e.clientX - r.left) / z, Y = r.top + (e.clientY - r.top) / z;
    Object.defineProperty(e, 'clientX', { get: () => X }); Object.defineProperty(e, 'clientY', { get: () => Y }); }, true); });`);
  const t0 = Date.now();
  const page = await ctx.newPage();
  await page.goto(S.url);
  if (S.prepare) await S.prepare(page);
  await page.waitForTimeout(S.settle ?? 4000);
  let mx = W * Z / 2, my = H * Z / 2, tStart = Date.now();
  await page.mouse.move(mx, my);
  const box = async (sel) => { const b = await page.locator(sel).first().boundingBox(); if (!b) throw new Error(`not visible: ${sel}`); return b; };
  const glide = async (x, y, d) => { const x0 = mx, y0 = my, T0 = Date.now();      // wall-time paced: a slow page drops steps instead of stretching the move
    for (;;) { const k = Math.min(1, (Date.now() - T0) / (d * 1000)), e = k < .5 ? 2*k*k : 1 - Math.pow(-2*k+2, 2)/2; await page.mouse.move(x0 + (x - x0) * e, y0 + (y - y0) * e); if (k >= 1) break; await page.waitForTimeout(16); } mx = x; my = y; };
  const manifest = { session: name, ready: 0, scenes: {}, viewport: [W, H], marks: {} };
  let curScene = null, sceneT0 = 0;
  // helpers passed to every action. Coordinates are CSS px of the 1600x900 layout.
  const h = {
    moveXY: (x, y, d = 0.7) => glide(x * Z, y * Z, d),
    moveTo: async (sel, d = 0.7) => { const b = await box(sel); await glide(b.x + b.width / 2, b.y + b.height / 2, d); },
    click: async (sel) => { const b = await box(sel); await glide(b.x + b.width / 2, b.y + b.height / 2, 0.5); await page.waitForTimeout(120); await page.mouse.down(); await page.mouse.up(); },
    // animate the nearest scroll container so sel sits at frac of its height; returns at once, so it never delays later
    // cues (wheel loops do). Do not start a second scroll on the same container before the first one ends.
    smooth: async (sel, d = 1.0, frac = 0.5) => { await page.locator(sel).first().evaluate((e, [d, frac]) => {
      let s = e.parentElement; while (s && !(s.scrollHeight > s.clientHeight + 5 && /auto|scroll/.test(getComputedStyle(s).overflowY))) s = s.parentElement;
      s = s ?? document.scrollingElement;
      let top = 0, n = e; while (n && n !== s) { top += n.offsetTop; n = n.offsetParent; }
      const target = Math.max(0, Math.min(s.scrollHeight - s.clientHeight, top - (s.clientHeight * frac - e.offsetHeight / 2)));
      const from = s.scrollTop, T0 = performance.now();
      const step = () => { const k = Math.min(1, (performance.now() - T0) / (d * 1000)), q = k < .5 ? 2*k*k : 1 - Math.pow(-2*k+2, 2)/2;
        s.scrollTop = from + (target - from) * q; if (k < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step); }, [d, frac]); },
    scrollIntoView: async (sel, block = 'center') => { await page.locator(sel).first().evaluate((e, block) => e.scrollIntoView({ behavior: 'smooth', block }), block); },
    dragXY: async (x1, y1, x2, y2, d = 0.9) => { await glide(x1 * Z, y1 * Z, 0.4); await page.mouse.down(); await glide(x2 * Z, y2 * Z, d); await page.mouse.up(); },
    type: async (sel, text, perChar = 0.05) => { await h.click(sel); await page.keyboard.type(text, { delay: perChar * 1000 }); },
    // remember the CSS-px box spanning sel..sel2 and its scene time: compose/build.py zooms the camera to it
    mark: async (mname, sel, sel2) => { const a = await box(sel), z = sel2 ? await box(sel2) : a; const t = (Date.now() - sceneT0) / 1000;
      const x = Math.min(a.x, z.x) / Z, y = Math.min(a.y, z.y) / Z, r = Math.max(a.x + a.width, z.x + z.width) / Z, btm = Math.max(a.y + a.height, z.y + z.height) / Z;
      manifest.marks[mname] = { scene: curScene, t: +t.toFixed(2), box: [x, y, r - x, btm - y].map(v => +v.toFixed(1)) }; },
    wait: (s) => page.waitForTimeout(s * 1000),
  };
  manifest.ready = (Date.now() - t0) / 1000;
  let offset = 0; tStart = Date.now();
  for (const [sid, actions] of S.scenes()) {
    const d = S.fixedDuration?.[sid] ?? dur(sid);
    const pt = (await page.evaluate(() => performance.now())) / 1000 + (offset * 1000 - (Date.now() - tStart)) / 1000;  // page time of the scene start
    curScene = sid; sceneT0 = tStart + offset * 1000;
    manifest.scenes[sid] = { mediaStart: +(manifest.ready + offset).toFixed(2), duration: d, pageStart: +pt.toFixed(3) };
    for (const [t, fn] of [...actions].sort((a, b) => a[0] - b[0])) {
      const wait = (offset + t) * 1000 - (Date.now() - tStart);
      if (wait > 0) await page.waitForTimeout(wait);
      else if (wait < -400) console.error(`${sid} action at ${t.toFixed(2)}s runs ${(-wait / 1000).toFixed(2)}s late (an earlier action blocked)`);
      try { await fn(page, h); } catch (e) { console.error(sid, 'action failed:', e.message.split('\n')[0]); }
    }
    offset += d;
    const rest = offset * 1000 - (Date.now() - tStart); if (rest > 0) await page.waitForTimeout(rest);
  }
  const video = page.video(); await ctx.close(); await browser.close();
  const src = await video.path(); fs.mkdirSync(OUT, { recursive: true });
  const raw = `${OUT}/${name}.raw.mp4`, tc = `${OUT}/${name}.tc.json`;
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', src, '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '16', raw]); fs.rmSync(src);
  // map page time to video time from the timecode strip, re-pace the take and paint the strip over
  fs.writeFileSync(tc, execFileSync('python3', ['scripts/timecode.py', raw]));
  execFileSync('python3', ['scripts/retime.py', raw, tc, `${OUT}/${name}.mp4`], { stdio: 'inherit' }); fs.rmSync(raw);
  for (const sc of Object.values(manifest.scenes)) sc.mediaStart = sc.pageStart;   // clip timeline == page time after retiming
  fs.writeFileSync(`${OUT}/${name}.json`, JSON.stringify(manifest, null, 1));
  console.log(name, 'ready', manifest.ready.toFixed(2), 'scenes', Object.keys(manifest.scenes).join(','), 'marks', Object.keys(manifest.marks).join(','));
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const mod = await import(pathToFileURL(path.resolve(process.env.SESSIONS ?? 'sessions.mjs')).href);
  const { sessions } = mod.default({ cue, words, env: process.env });
  const which = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(sessions);
  for (const n of which) {
    if (!sessions[n]) throw new Error(`unknown session ${n}; sessions.mjs has ${Object.keys(sessions)}`);
    await run(n, sessions[n]);
  }
}
