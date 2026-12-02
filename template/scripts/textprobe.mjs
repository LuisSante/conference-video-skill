// usage: node scripts/textprobe.mjs "<url>" "<css selector to dump>" [click selector]...
// clicks each selector in turn, dumps the text of the target element and saves a screenshot to clips/probe.png
import { chromium } from 'playwright';
import fs from 'node:fs';
const [url, target = 'body', ...clicks] = process.argv.slice(2);
const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1600, height: 900 }, storageState: fs.existsSync(process.env.AUTH ?? 'clips/auth.json') ? (process.env.AUTH ?? 'clips/auth.json') : undefined });
const p = await ctx.newPage(); await p.goto(url); await p.waitForTimeout(6500);
for (const c of clicks) { try { await p.locator(c).first().click({ timeout: 4000 }); await p.waitForTimeout(2500); } catch (e) { console.log('click failed', c); } }
console.log((await p.locator(target).first().innerText()).slice(0, 3000));
fs.mkdirSync('clips', { recursive: true }); await p.screenshot({ path: 'clips/probe.png' });
await b.close();
