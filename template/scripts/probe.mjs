// usage: node scripts/probe.mjs "<url>" [wait_ms]  -> JSON of visible buttons, labelled elements, ids and data-* hooks
// (1600x900 layout), used to pick selectors for record.mjs. Uses the logins saved by scripts/login.mjs.
import { chromium } from 'playwright';
import fs from 'node:fs';
const [url, wait = 6000] = process.argv.slice(2);
const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1600, height: 900 }, storageState: fs.existsSync(process.env.AUTH ?? 'clips/auth.json') ? (process.env.AUTH ?? 'clips/auth.json') : undefined });
const p = await ctx.newPage(); await p.goto(url); await p.waitForTimeout(+wait);
const info = await p.evaluate(() => {
  const r = el => { const b = el.getBoundingClientRect(); return [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height)]; };
  const vis = e => e.offsetParent || e.tagName === 'svg';
  const buttons = [...document.querySelectorAll('button,a,[role=button]')].filter(vis).map(e => [e.textContent.trim().slice(0, 40), r(e)]).filter(x => x[0]).slice(0, 80);
  const labelled = [...document.querySelectorAll('[aria-label],[title]')].filter(vis).map(e => [e.tagName, (e.getAttribute('aria-label') || e.getAttribute('title')).slice(0, 50), r(e)]).slice(0, 80);
  const ids = [...document.querySelectorAll('[id]')].filter(vis).map(e => [e.id, r(e)]).slice(0, 80);
  const data = [...document.querySelectorAll('*')].filter(e => vis(e) && [...e.attributes].some(a => a.name.startsWith('data-')))
    .map(e => [e.tagName, [...e.attributes].filter(a => a.name.startsWith('data-')).map(a => `${a.name}=${a.value.slice(0, 30)}`).join(' '), r(e)]).slice(0, 80);
  return { title: document.title, buttons, labelled, ids, data };
});
console.log(JSON.stringify(info, null, 1));
await p.screenshot({ path: 'clips/probe.png' }).catch(() => {});
await b.close();
