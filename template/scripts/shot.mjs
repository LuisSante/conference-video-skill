// usage: [SHOT_SIZE=1920x1080] node scripts/shot.mjs "<url>" <out.png> [wait_ms]   -> screenshot of a page (default 1600x900) with the saved logins
import { chromium } from 'playwright';
const [url, out, wait = 6000] = process.argv.slice(2);
const [width, height] = (process.env.SHOT_SIZE ?? '1600x900').split('x').map(Number);
const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width, height }, storageState: (await import('node:fs')).existsSync('clips/auth.json') ? 'clips/auth.json' : undefined });
const p = await ctx.newPage(); await p.goto(url); await p.waitForTimeout(+wait);
await p.screenshot({ path: out }); console.log(p.url()); await b.close();
