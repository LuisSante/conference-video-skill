// usage: node scripts/boxes.mjs <abs path of compose/scenes_html/sNN.html> id1 id2 …  -> [x, y, w, h] of each element (1920x1080),
// the boxes for the builds in compose/scenes.py
import { chromium } from 'playwright';
const [file, ...ids] = process.argv.slice(2);
const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage();
await p.goto('file://' + file); await p.waitForTimeout(500);
for (const id of ids) { const r = await p.locator('#' + id).boundingBox(); console.log(id, [r.x, r.y, r.width, r.height].map(Math.round)); }
await b.close();
