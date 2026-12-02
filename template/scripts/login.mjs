// Save the logins of every system shown in the video to clips/auth.json (cookies + localStorage), which record.mjs and
// the probe scripts load. The apps and how to log into each are defined in sessions.mjs (`apps`).
//   APP1_USER=… APP1_PASS=… node scripts/login.mjs   -> headless, fills each login form (<KEY>_USER / <KEY>_PASS, KEY = app key in upper case)
//   node scripts/login.mjs                            -> visible browser, one tab per app: log in by hand, then press Enter
// Sessions expire: log in again right before recording (an HTTP 401 or a timeout in `prepare` usually means this).
// Credentials are only read from the environment; never write them in a file.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import readline from 'node:readline/promises';
import { cue, words } from './record.mjs';

const out = process.env.AUTH ?? 'clips/auth.json';
const mod = await import(pathToFileURL(path.resolve(process.env.SESSIONS ?? 'sessions.mjs')).href);
const { apps = {} } = mod.default({ cue, words, env: process.env });
const keys = Object.keys(apps).filter(k => apps[k].loginUrl);
if (!keys.length) { console.log('sessions.mjs defines no apps with a loginUrl: nothing to do'); process.exit(0); }
const cred = (k) => [process.env[`${k.toUpperCase()}_USER`], process.env[`${k.toUpperCase()}_PASS`]];
const auto = keys.every(k => cred(k).every(Boolean));
const b = await chromium.launch({ headless: auto });
const ctx = await b.newContext({ viewport: { width: 1600, height: 900 } });
for (const k of keys) {
  const p = await ctx.newPage(); await p.goto(apps[k].loginUrl);
  if (auto) {
    const [u, pw] = cred(k);
    await apps[k].login(p, u, pw);
    if (apps[k].loggedIn) await p.waitForFunction(apps[k].loggedIn, null, { timeout: 20000 })
      .catch(() => { throw new Error(`${k}: login failed (check ${k.toUpperCase()}_USER / _PASS and the selectors in sessions.mjs)`); });
    console.log(k, 'logged in');
  }
}
if (!auto) await readline.createInterface({ input: process.stdin, output: process.stdout }).question(`Log in to every tab (${keys.join(', ')}), then press Enter… `);
fs.mkdirSync(path.dirname(out), { recursive: true }); await ctx.storageState({ path: out });
console.log('saved', out); await b.close(); process.exit(0);
