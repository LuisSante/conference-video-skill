// What the demos of THIS paper record (the engine is scripts/record.mjs; full worked example:
// [Video-Template]/examples/legalxai/sessions.mjs).
//
// apps      how to log into each system (used by scripts/login.mjs; credentials come from <KEY>_USER / <KEY>_PASS)
// sessions  one continuous take per system: the page to open, an optional `prepare` before the take starts, and per
//           scene a list of [time, action]. Times come from cue(scene, word): the moment that word is spoken.
//
// Rules that keep takes in sync and of good quality:
//  - cue words: use them as Parakeet transcribed them (see the line tts_chunked.sh prints), with alternatives:
//    cue('S08', ['fifteen', '15']). A missing cue stops the take with the list of spoken words.
//  - pick stable selectors first (ids, data-*, visible text) with scripts/probe.mjs, labels.mjs, textprobe.mjs, shot.mjs.
//  - no action may block the next ones: scroll with h.smooth(sel, seconds), never with wheel loops; never start two
//    scrolls on the same container at once. record.mjs warns when an action runs late.
//  - h.mark('name', sel[, sel2]) stores the box of what the camera should zoom to; compose/scenes.py uses it.
//  - prefer preloaded documents/cached results: calls to LLMs or slow APIs make the take drift.
//
// Helpers: h.moveXY(x, y, s) h.moveTo(sel, s) h.click(sel) h.smooth(sel, s, frac) h.scrollIntoView(sel)
//          h.dragXY(x1, y1, x2, y2, s) h.type(sel, text) h.mark(name, sel, sel2) h.wait(s)      (x, y: CSS px of 1600x900)
export default ({ cue, env }) => {
  const apps = {
    // app1: { loginUrl: 'http://localhost:5173/login',
    //   login: async (p, user, pass) => { await p.getByPlaceholder('Email').fill(user); await p.getByPlaceholder('Password').fill(pass);
    //     await p.locator('button[type=submit]').click(); },
    //   loggedIn: () => document.cookie.includes('session=') },        // runs in the page; true once logged in
  };

  const sessions = {
    // app1: {
    //   url: env.APP1_URL ?? 'http://localhost:5173/',
    //   css: '',                                // extra CSS for the take (e.g. pin 100vh panels to 900px)
    //   zoomMouseFix: '.drawer',                // drawing/selection tools whose box lands 2x off under the 2x zoom (selector of the drawing area)
    //   prepare: async (p) => {},               // open the document before the take starts (not recorded in the scene)
    //   settle: 3000,                           // ms to wait after prepare
    //   scenes: () => [
    //     ['S08', [
    //       [cue('S08', 'ranks'), (p, h) => h.moveTo('#list', 0.8)],
    //       [cue('S08', 'selected'), (p, h) => h.click('text=Open')],
    //       [cue('S08', 'shaded') + 0.8, (p, h) => h.mark('detail', '#item3', '#item5')],
    //     ]],
    //   ],
    // },
  };
  return { apps, sessions };
};
