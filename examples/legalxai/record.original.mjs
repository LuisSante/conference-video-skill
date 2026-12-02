// Record the interface tours of LegalAnalytics (LA) and LegalXplain (LX) with Playwright (headless, 1600x900 CSS px at 2x).
// Each session is one continuous video; actions fire at the narration cue times of its scenes (word timings from Sxx.words.json).
//   node scripts/record.mjs [session]          -> clips/<session>.mp4 + clips/<session>.json (scene starts, regions)
// Run from Video/ after `source env.sh`. Environment:
//   LA_CASE / LX_CASE  process numbers shown in LegalAnalytics / LegalXplain
//   LA_URL    LegalAnalytics analysis page               (default http://localhost:5173/processo/$CASE_ID/analise/)
//   LX_URL    LegalXplain home; the case is opened from its sample list (default http://localhost:5175/)
//   AUTH      Playwright storage state with both logins (default clips/auth.json, made by `node scripts/login.mjs`)
//   COMPOSE   composition folder with assets/voice       (default compose;   use compose_short for the short cut)
//   OUT       output folder                              (default clips;     clips_short for the short cut)
import { chromium } from 'playwright';
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';

const W = 1600, H = 900, Z = 2, LEAD = 0.35, TAIL = 0.65;
const COMPOSE = process.env.COMPOSE ?? 'compose', OUT = process.env.OUT ?? 'clips';
const VOICE = `${COMPOSE}/assets/voice`;
const EXTRA = {};                       // sid -> seconds held after the voice (keep in sync with build.py)
const LA_CASE = process.env.LA_CASE ?? '5013050-64.2019.8.13.0079';   // LegalAnalytics document (Tema 1134)
const LX_CASE = process.env.LX_CASE ?? '0503423-20.2016.4.05.8100';   // LegalXplain sample (preloaded, no LLM calls)
const LA_URL = process.env.LA_URL ?? `http://localhost:5173/processo/${LA_CASE}/analise/`;
const LX_URL = process.env.LX_URL ?? 'http://localhost:5175/';
// x1,y1,x2,y2 (CSS px, 1600x900) of the box drawn over an untagged paragraph in S10  (\"O acórdão contraria…\", page 3, after scrolling to the first Fato)
const LX_PARA = ['O acórdão contraria a Constituição', 'CF/88, art. 102, III'];   // paragraph boxed with Seleção (first and last line)
const LX_BOX = (process.env.LX_BOX ?? '580,636,1020,830').split(',').map(Number);
const AUTH = process.env.AUTH ?? `${OUT}/auth.json`;
const LA_THEME = process.env.LA_THEME ?? '1134';              // Case 1 top theme (Tema 1134)

const words = (sid) => { const w = JSON.parse(fs.readFileSync(`${VOICE}/${sid}.words.json`)); return w.words ?? w; };
const dur = (sid) => +(LEAD + words(sid).at(-1).end + TAIL + (EXTRA[sid] ?? 0)).toFixed(2);
// time of the nth word starting with tok (tok may be a list of alternatives, e.g. ['sixteen', '16'])
const cue = (sid, tok, nth = 1) => {
  for (const t of [].concat(tok)) {
    let n = 0;
    for (const w of words(sid)) if (w.text.toLowerCase().replace(/[.,;:!?"]/g, '').startsWith(t.toLowerCase()) && ++n === nth) return LEAD + w.start;
  }
  throw new Error(`cue ${sid}:${tok}`);
};

// timecode strip (12 bits of page time in 50 ms units, bottom-left, 8x8 device px per bit): the recorder's video
// drops/compresses time at 3200x1800, so scene starts are mapped from page time to video time after recording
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

// ---------------------------------------------------------------- sessions
// action: [time (s, scene-relative), fn(page, h)] ; helpers h.* in the runner. Coordinates for moveXY are CSS px of the
// 1600x900 layout. Selectors marked TODO must be checked with scripts/probe.mjs against the running app.
const SESSIONS = {
  // S08: LA ranks themes, explains the selected one with LIME, shades extracted paragraphs in blue
  la: {
    url: LA_URL,
    // the explanation view uses fixed/h-full panels; pin viewport-height boxes to the 900 px layout
    css: '.h-screen,.min-h-screen{height:900px !important}',
    scenes: () => [   // lazy: word timings are read only for the session being recorded
      ['S08', [
        [cue('S08', 'ranks'), (p, h) => h.moveTo('.ThemeCards', 0.8)],
        [cue('S08', 'selected'), (p, h) => h.click(`.ThemeCardContent:has-text("${LA_THEME}") >> text=Ver explicação`)],
        [cue('S08', 'extracted'), (p, h) => h.mark('text', '#parag1')],
        [cue('S08', 'extracted') + 0.2, (p, h) => h.smooth('#parag6', 1.4, 0.35)],
        [cue('S08', 'shaded') - 0.3, (p, h) => h.smooth('#parag20', 1.1)],
        [cue('S08', 'shaded') + 0.6, (p, h) => h.moveTo('#parag20', 0.7)],
        [cue('S08', 'shaded') + 1.0, (p, h) => h.mark('shaded', '#parag20')],
        [cue('S08', 'how') - 0.3, (p, h) => h.smooth('#parag87', 1.2)],
        [cue('S08', 'how') + 1.1, (p, h) => h.mark('trio', '#parag86', '#parag88')],
        [cue('S08', 'hard'), (p, h) => h.moveTo('#parag86', 0.6)],
        [cue('S08', 'apart'), (p, h) => h.moveTo('#parag87', 0.5)],
        [cue('S08', 'weight'), (p, h) => h.moveTo('#parag88', 0.5)],
        [cue('S08', 'role'), (p, h) => h.moveXY(1000, 300, 0.8)],
      ]],
    ],
  },
  // S10: LX keeps the original PDF, tags paragraphs (Fato/Argumento/Pedido), justification cards, on-demand
  // justification for a user-drawn box (Seleção -> drag -> Explicar), Deep Analysis ("Aprofundar a análise").
  // Selectors from legal/legalfrontend: pages/(reader)/processo, components/{highlight,explanation-card,reader-header}.
  lx: {
    url: LX_URL,
    zoomMouseFix: '.cursor-crosshair',   // Seleção box drawer (bounding-box-drawer) uses clientX - rect.left
    // the reader needs the PDF in its store, so open it from the home sample list before the take starts
    prepare: async (p) => { await p.locator(`text=${LX_CASE}`).first().click(); await p.waitForURL(/\/reader\//);
      await p.locator('[data-explanation-index]').first().waitFor({ timeout: 120000 }); },
    settle: 2500,
    scenes: () => {   // lazy: word timings are read only for the session being recorded
      const TAG = (name, n = 0) => `div.text-xs.font-medium:text-is("${name}") >> nth=${n}`;   // tags on the PDF / cards
      const CARD0 = '[data-explanation-index="0"]';                       // first justification (Argumento, page 3)
      const PEDIDO = '[data-explanation-index="22"]';                     // the only Pedido card
      // tags on the PDF margin (left of the page), so the one added by Selection can be found by difference
      let BEFORE = [], NEW = null;
      const tagBoxes = (p) => p.evaluate(() => { const out = [];          // one round trip: [name, nth among same-name tags, x, y] in window px
        for (const name of ['Fato', 'Argumento', 'Pedido']) [...document.querySelectorAll('div.text-xs.font-medium')].filter(e => e.textContent.trim() === name)
          .forEach((e, i) => { const r = e.getBoundingClientRect(); if (r.width && r.x < 1400 && r.y > 0 && r.y < 1800) out.push({ name, i, x: r.x, y: r.y }); });
        return out; });
      const newTag = async (p) => { const now = await tagBoxes(p);
        const t = now.find(a => !BEFORE.some(b => b.name === a.name && Math.abs(b.x - a.x) < 4 && Math.abs(b.y - a.y) < 4));
        return t && { tag: TAG(t.name, t.i), y: t.y }; };
      const nearestCard = async (p, y) => { await p.waitForTimeout(400); const k = await p.evaluate((y) => { let best = null;
        for (const e of document.querySelectorAll('[data-explanation-index]')) { const d = Math.abs(e.getBoundingClientRect().y - y); if (!best || d < best.d) best = { d, k: e.dataset.explanationIndex }; }
        return best?.k; }, y);
        return k != null && `[data-explanation-index="${k}"]`; };
      return [
      ['S10', [
        [cue('S10', 'original'), (p, h) => h.moveXY(800, 640, 0.9)],                              // page 1 of the PDF
        [cue('S10', 'selects'), (p, h) => h.scrollIntoView(TAG('Fato'), 'center')],              // page 3: Argumento, Fato, Argumento
        [cue('S10', 'tags'), (p, h) => h.moveTo(TAG('Argumento'), 0.6)],
        [cue('S10', 'tags') + 0.7, (p, h) => h.mark('tags', TAG('Argumento'), TAG('Argumento', 1))],
        [cue('S10', ['fato', 'fahtoo', 'fart', 'far']), (p, h) => h.moveTo(TAG('Fato'), 0.5)],
        [cue('S10', ['argument', 'argoomentoo']), (p, h) => h.moveTo(TAG('Argumento', 1), 0.5)],
        [cue('S10', ['pedido', 'pedjidoo', 'pegidou', 'pedi', 'peg']) - 0.6, (p, h) => h.scrollIntoView(PEDIDO, 'center')],   // right panel
        [cue('S10', ['pedido', 'pedjidoo', 'pegidou', 'pedi', 'peg']), (p, h) => h.moveTo(`${PEDIDO} >> text=Pedido`, 0.6)],
        [cue('S10', 'clicking'), (p, h) => h.click(TAG('Argumento'))],                           // aligns + blinks its card
        [cue('S10', 'short'), (p, h) => h.click(`${CARD0} >> text=... ver mais`)],                 // justification text
        [cue('S10', 'short') + 1.0, (p, h) => h.mark('card', CARD0)],
        [cue('S10', 'selection'), (p, h) => h.click('button:has-text("Seleção")')],
        [cue('S10', 'mark'), async (p, h) => {                                                       // one untagged paragraph, boxed from its own text lines
          const r = await p.evaluate(([a, z]) => { const sp = [...document.querySelectorAll('.textLayer span')];
            const i = sp.findIndex(s => s.textContent.startsWith(a)), j = sp.findIndex((s, k) => k >= i && s.textContent.includes(z));
            if (i < 0 || j < 0) return null; const q = sp.slice(i, j + 1).map(s => s.getBoundingClientRect());
            return [Math.min(...q.map(b => b.left)), Math.min(...q.map(b => b.top)), Math.max(...q.map(b => b.right)), Math.max(...q.map(b => b.bottom))]; }, LX_PARA);
          if (!r) { console.error('S10 paragraph not found, using LX_BOX'); return h.dragXY(...LX_BOX, 0.9); }
          const [l, t, rr, b] = r.map(v => v / 2);                                                  // window px -> 1600x900 layout
          console.error('S10 paragraph box', [l, t, rr, b].map(Math.round));
          await h.dragXY(l - 12, t - 7, rr + 12, b + 7, 0.9); }],                                   // padding: 12 px on the sides, 7 above and below
        [cue('S10', 'explanation') - 0.3, async (p, h) => { BEFORE = await tagBoxes(p); await h.click('button:has-text("Explicar")'); }],
        [cue('S10', 'reads'), (p, h) => h.moveXY(560, 700, 0.8)],                                     // wait near the selected paragraph
        [cue('S10', 'later'), async (p, h) => {                                              // the new tag of the selection
          await p.locator('text=Justificação solicitada com sucesso').first().waitFor({ timeout: 5000 }).catch(() => console.error('S10 justification toast not seen'));
          NEW = await newTag(p); if (!NEW) return console.error('S10 new tag not found');
          await h.click(NEW.tag); NEW.card = await nearestCard(p, NEW.y); console.error('S10 new tag', NEW.tag, NEW.card, new Date().toISOString().slice(17, 23)); }],
        [cue('S10', 'justified'), async (p, h) => { if (NEW?.card) await h.click(`${NEW.card} >> text=... ver mais`); }],
        [cue('S10', 'justified') + 0.9, async (p, h) => { if (NEW?.card) await h.mark('sel', NEW.card); }],
        [cue('S10', 'deep'), (p, h) => h.click('button:has-text("Leitura")')],
        [cue('S10', 'deep') + 0.9, (p, h) => h.click(`${CARD0} >> button:has-text("Aprofundar a análise")`)],
        [cue('S10', 'three'), (p, h) => h.moveTo(`${CARD0} >> text=Análise`, 0.7)],
        [cue('S10', 'three') + 0.8, (p, h) => h.mark('deep', CARD0)],
        [cue('S10', 'sources', 2), (p, h) => h.moveXY(1400, 520, 0.8)],
      ]],
      ];
    },
  },
};

// ---------------------------------------------------------------- runner
async function run(name) {
  const S = SESSIONS[name];
  if (!S) throw new Error(`unknown session ${name}; have ${Object.keys(SESSIONS)}`);
  const browser = await chromium.launch();
  // Playwright records CSS pixels only, so render 2x with CSS zoom on <body> in a 3200x1800 window
  const ctx = await browser.newContext({ storageState: fs.existsSync(AUTH) ? AUTH : undefined, viewport: { width: W * Z, height: H * Z }, deviceScaleFactor: 1,
    recordVideo: { dir: `${OUT}/raw`, size: { width: W * Z, height: H * Z } } });
  await ctx.addInitScript(`addEventListener('DOMContentLoaded', () => { document.body.style.zoom = '${Z}';
    const st = document.createElement('style'); st.textContent = ${JSON.stringify((S.css ?? '') + ' *:focus,*:focus-visible{outline:none !important}')}; document.head.appendChild(st); });`);
  await ctx.addInitScript(CURSOR); await ctx.addInitScript(TIMECODE); await ctx.addInitScript(HIDE_WIDGETS);
  // after CURSOR, so the drawn cursor keeps the real mouse position
  // apps that compute (clientX - rect.left) and then draw inside the zoomed <body> get coordinates 2x too far: undo the zoom for those targets
  if (S.zoomMouseFix) await ctx.addInitScript(`addEventListener('DOMContentLoaded', () => { for (const t of ['mousedown', 'mousemove', 'mouseup']) addEventListener(t, (e) => {
    const c = e.target?.closest?.(${JSON.stringify(S.zoomMouseFix)}); if (!c) return; const z = parseFloat(document.body.style.zoom) || 1; const r = c.getBoundingClientRect();
    const X = r.left + (e.clientX - r.left) / z, Y = r.top + (e.clientY - r.top) / z;
    Object.defineProperty(e, 'clientX', { get: () => X }); Object.defineProperty(e, 'clientY', { get: () => Y }); }, true); });`);
  const t0 = Date.now();
  const page = await ctx.newPage();
  await page.goto(S.url);
  if (S.prepare) await S.prepare(page);
  await page.waitForTimeout(S.settle ?? 6500);
  let mx = W * Z / 2, my = H * Z / 2, tStart = Date.now();
  await page.mouse.move(mx, my);
  const box = async (sel) => page.locator(sel).first().boundingBox();
  const glide = async (x, y, d) => { const x0 = mx, y0 = my, T = Date.now();      // wall-time paced, so a slow page drops steps instead of stretching the move
    for (;;) { const k = Math.min(1, (Date.now() - T) / (d * 1000)), e = k < .5 ? 2*k*k : 1 - Math.pow(-2*k+2, 2)/2; await page.mouse.move(x0 + (x - x0) * e, y0 + (y - y0) * e); if (k >= 1) break; await page.waitForTimeout(16); } mx = x; my = y; };
  const h = {
    moveXY: (x, y, d = 0.7) => glide(x * Z, y * Z, d),
    moveTo: async (sel, d = 0.7) => { const b = await box(sel); await glide(b.x + b.width / 2, b.y + b.height / 2, d); },
    click: async (sel) => { const b = await box(sel); await glide(b.x + b.width / 2, b.y + b.height / 2, 0.5); await page.waitForTimeout(120); await page.mouse.down(); await page.mouse.up(); },
    // smooth wheel scroll over the element (dy CSS px over d s)
    scrollIn: async (sel, dx, dy, d = 1.2) => { const b = await box(sel); await glide(b.x + b.width / 2, b.y + Math.min(b.height / 2, 200), 0.4);
      const n = Math.max(1, Math.round(d * 30)); for (let i = 0; i < n; i++) { await page.mouse.wheel(dx * Z / n, dy * Z / n); await page.waitForTimeout(1000 / 30); } },
    // animate the nearest scroll container so sel sits at frac of its height; returns at once (does not block later cues)
    smooth: async (sel, d = 1.0, frac = 0.5) => { await page.locator(sel).first().evaluate((e, [d, frac]) => {
      let s = e.parentElement; while (s && !(s.scrollHeight > s.clientHeight + 5 && /auto|scroll/.test(getComputedStyle(s).overflowY))) s = s.parentElement;
      s = s ?? document.scrollingElement;
      let top = 0, n = e; while (n && n !== s) { top += n.offsetTop; n = n.offsetParent; }
      const target = Math.max(0, Math.min(s.scrollHeight - s.clientHeight, top - (s.clientHeight * frac - e.offsetHeight / 2)));
      const from = s.scrollTop, T = performance.now();
      const step = () => { const k = Math.min(1, (performance.now() - T) / (d * 1000)), q = k < .5 ? 2*k*k : 1 - Math.pow(-2*k+2, 2)/2;
        s.scrollTop = from + (target - from) * q; if (k < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step); }, [d, frac]); },
    scrollIntoView: async (sel, block = 'center') => { await page.locator(sel).first().evaluate((e, block) => e.scrollIntoView({ behavior: 'smooth', block }), block); },
    scrollPage: async (dy, d = 1.2) => { const n = Math.max(1, Math.round(d * 30)); for (let i = 0; i < n; i++) { await page.mouse.wheel(0, dy * Z / n); await page.waitForTimeout(1000 / 30); } },
    // remember the CSS-px box (1600x900 layout) spanning sel..sel2 and its scene time, for zooms in the composition
    mark: async (name, sel, sel2) => { const a = await box(sel), z = sel2 ? await box(sel2) : a; const t = (Date.now() - sceneT0) / 1000;
      const x = Math.min(a.x, z.x) / Z, y = Math.min(a.y, z.y) / Z, r = Math.max(a.x + a.width, z.x + z.width) / Z, btm = Math.max(a.y + a.height, z.y + z.height) / Z;
      manifest.marks[name] = { scene: curScene, t: +t.toFixed(2), box: [x, y, r - x, btm - y].map(v => +v.toFixed(1)) }; },
    dragXY: async (x1, y1, x2, y2, d) => { await glide(x1 * Z, y1 * Z, 0.4); await page.mouse.down(); await glide(x2 * Z, y2 * Z, d); await page.mouse.up(); },
  };
  const ready = (Date.now() - t0) / 1000;
  const regions = await page.evaluate(() => Object.fromEntries([...document.querySelectorAll('[data-region]')].map(e => { const b = e.getBoundingClientRect(); return [e.dataset.region, [b.x / 2, b.y / 2, b.width / 2, b.height / 2]]; })));
  const manifest = { session: name, ready, scenes: {}, regions, viewport: [W, H], marks: {} };
  let curScene = null, sceneT0 = 0;
  let offset = 0; tStart = Date.now();
  for (const [sid, actions] of S.scenes()) {
    const d = S.fixedDuration?.[sid] ?? dur(sid);
    const pt = (await page.evaluate(() => performance.now())) / 1000 + (offset * 1000 - (Date.now() - tStart)) / 1000;  // page time of the scene start
    curScene = sid; sceneT0 = tStart + offset * 1000;
    manifest.scenes[sid] = { mediaStart: +(ready + offset).toFixed(2), duration: d, pageStart: +pt.toFixed(3) };
    for (const [t, fn] of actions) {
      const wait = (offset + t) * 1000 - (Date.now() - tStart);
      if (wait > 0) await page.waitForTimeout(wait);
      try { await fn(page, h); } catch (e) { console.error(sid, 'action failed:', e.message.split('\n')[0]); }
    }
    offset += d;
    const rest = offset * 1000 - (Date.now() - tStart); if (rest > 0) await page.waitForTimeout(rest);
  }
  const video = page.video(); await ctx.close(); await browser.close();
  const src = await video.path(); fs.mkdirSync(OUT, { recursive: true });
  const raw = `${OUT}/${name}.raw.mp4`, tc = `${OUT}/${name}.tc.json`;
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', src, '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '16', raw]); fs.rmSync(src);
  // map each scene's page-time start to video time from the timecode strip, then paint the strip over
  fs.writeFileSync(tc, execFileSync('python3', ['scripts/timecode.py', raw]));
  execFileSync('python3', ['scripts/retime.py', raw, tc, `${OUT}/${name}.mp4`], { stdio: 'inherit' }); fs.rmSync(raw);
  for (const sc of Object.values(manifest.scenes)) sc.mediaStart = sc.pageStart;   // clip timeline == page time after retiming
  fs.writeFileSync(`${OUT}/${name}.json`, JSON.stringify(manifest, null, 1));
  console.log(name, 'ready', ready.toFixed(2), Object.keys(manifest.scenes));
}

const which = process.argv[2] ? [process.argv[2]] : Object.keys(SESSIONS);
for (const n of which) await run(n);
