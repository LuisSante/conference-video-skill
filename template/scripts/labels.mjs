// usage: node scripts/labels.mjs "<url>" "<regex>"  -> aria-labels / titles / ids matching the regex
import { chromium } from 'playwright';
import fs from 'node:fs';
const [url, pat = '.'] = process.argv.slice(2);
const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1600, height: 900 }, storageState: fs.existsSync(process.env.AUTH ?? 'clips/auth.json') ? (process.env.AUTH ?? 'clips/auth.json') : undefined });
const p = await ctx.newPage(); await p.goto(url); await p.waitForTimeout(6000);
console.log(JSON.stringify(await p.evaluate((pat) => [...document.querySelectorAll('[aria-label],[title],[id]')]
  .map(e => e.getAttribute('aria-label') || e.getAttribute('title') || '#' + e.id).filter(l => new RegExp(pat, 'i').test(l)), pat)));
await b.close();
