---
name: paper-video
description: Produce the conference presentation video of a research paper end to end, with the same flow and quality every time - storyboard and paper figures in Figma, script, Kokoro voice, Playwright recordings of the real systems with zooms, HyperFrames composition with subtitles, render and compression. Use when the user asks for a video of a paper ("haz el video del paper", "video para la conferencia", "conference video", "paper presentation video"), or to resume or edit a video made with this kit (a Videos/ folder with sessions.mjs and compose/scenes.py).
---

# Paper video

Kit (from here on `$KIT`): the folder that contains this skill's `skill/` folder, wherever the repository was cloned. Find it with
`KIT=$(dirname "$(readlink -f ~/.claude/skills/paper-video)")` (setup.sh creates that link). If the link is missing, the kit is not installed: ask the user where they cloned it and run `bash <clone>/setup.sh`.
- `$KIT/setup.sh` installs the tools once per machine.
- `$KIT/new_video.sh <paper>` creates `<paper>/Videos/` from `$KIT/template/`.
- `$KIT/examples/legalxai/` holds the reference video: `SCRIPT.md`, `sessions.mjs`, `scenes.py`. Its result (`legalxai_v2.mp4`, 3:34) is the quality bar. Read the example before writing the files of a new paper.

Talk to the user in Spanish. The video's language is whatever they ask for (English by default).

## Tools

| Tool | What it is for |
|---|---|
| conda env `hfvideo` | Node ≥ 22.19, Python 3.11, ffmpeg/ffprobe, Kokoro deps, Pillow. `source env.sh` puts it on PATH and turns telemetry off |
| HyperFrames (npm, version pinned) | Compose the video in HTML + GSAP; `tts`, `transcribe`, `check`, `snapshot`, `render`, `preview`. Read `/hyperframes` before composing |
| Kokoro-82M | Local voice (`am_michael` by default; samples via `scripts/voice_samples.sh`) |
| Parakeet | Word timings: subtitles and recording cues |
| Playwright + Chromium | Record the real interfaces, clicks timed to the voice (`scripts/record.mjs` + `sessions.mjs`) |
| Figma connector | Style guide, storyboard frames, paper figures replicated identically; export with `get_screenshot` `maxDimension: 1920` + `curl` |
| ffmpeg, Pillow | Re-timing, contact sheets, compression, GIFs |

The shared Node tools live in `~/.cache/paper-video/tools`; `Videos/node_modules` is a link to them.

## 0. Setup and inputs

1. **Tools.** Check them: `~/.cache/paper-video/tools/node_modules` and `$(conda info --base)/envs/hfvideo` must exist. If anything is missing, run `bash "$KIT/setup.sh"`; it is safe to re-run. The Figma connector must be connected; if it isn't, ask the user to connect it.
2. **Folder.** Run `bash "$KIT/new_video.sh" <paper folder>`. If `Videos/` already exists, resume from where it is.
3. **Read the paper.** Read all of it (abstract, intro, design goals, method, study, results, figures, tables) before asking anything.
4. **Ask once, in one message, only what you cannot get from the paper:**
   - venue and year;
   - whether the video must be anonymous;
   - target length and size limit;
   - the voice (offer samples);
   - the systems to show: URL, how to start them, which document or case, what must be visible;
   - credentials, if needed;
   - the Figma file and page;
   - any material that is missing (figure sources, data).

   Credentials go only in environment variables on the command line (`APP_USER=… APP_PASS=… node scripts/login.mjs`). Never write them in a file.

## 1. Plan (stop for approval)

- **Structure.** Follow the paper, not a new structure:
  1. title;
  2. motivation (task, problem, gap);
  3. question / contribution, including design goals if there are any;
  4. design or method (main figure);
  5. a section card and a demo per system;
  6. study and results;
  7. closing line.
- **Length.** About 150 words per minute at 1.1×. The demos take about 40% of the time.
- **Proposal.** Write the scene table and the spoken text in `SCRIPT.md` (template in `Videos/SCRIPT.md`) and show it.
- **Content checks:**
  - Use the paper's terminology.
  - Check every number against the paper.
  - If a demo shows a different case than the paper, the voice must not say it is the same one.

## 2. Storyboard in Figma

On the agreed page:
- **Style guide.** Create `Video – 00 Style guide` with the palette, Poppins type scale, 120 px margins and the subtitle band (bottom 130 px).
- **Components.** Create two: a scene header (kicker + title, as text properties) and a chip.
- **Scene frames.** One 1920×1080 frame per scene, named `Video – NN Name`, in one row. Use navy `#0e1530` for the title, section cards and closing, and white for content. Each system keeps one colour throughout.
- **Paper figures.**
  - Replicate them identically: render the PDF at 300 dpi, measure, and map the coordinates.
  - Use Noto Sans when the paper uses DejaVu; fall back to Inter for glyphs it lacks (− ← →).
  - Only centre and enlarge the figures; never redesign them.
- **Placement.**
  - Nothing important goes in the subtitle band.
  - Elements that appear progressively get their own clear box, so `builds` can reveal them.
- **Review.** Screenshot every frame and fix it before moving on.
- **Export.** Use `get_screenshot(nodeId, maxDimension: 1920)` + `curl` to `compose/assets/img/scenes/sNN.png`.
- **Anonymous videos.** Leave out the authors line entirely; add no placeholder text.

## 3. Voice

- **Text files.**
  - `compose/assets/voice/Sxx.txt` holds the text spelled to be pronounced ("LegalXplain" → "Legal Explain", "LIME" → "Lime").
  - `Sxx.cap.txt` holds the correct spelling.
  - Keep the pronunciation table in `SCRIPT.md`.
- **Generate.** From `compose/`, run `source ../env.sh && bash ../scripts/tts_chunked.sh S01 … Snn`. The script works sentence by sentence (Kokoro drops words in long texts) and transcribes with Parakeet.
- **Check every printed line:**
  - If the word count differs or a word is garbled (e.g. "progressively" → "detainely"), rewrite that phrase and regenerate only that scene.
  - Numbers may come back as digits ("15").
  - Tell the user about doubtful pronunciations.
- **Changing voice or speed** changes every timing, so the recordings must be redone (step 4).

## 4. Recordings (one take per system)

1. **Log in** right before recording, because sessions expire: run `node scripts/login.mjs` with the variables set. An `HTTP 401` or a timeout in `prepare` means the session expired.
2. **Explore the app** with `scripts/shot.mjs`, `probe.mjs`, `labels.mjs` and `textprobe.mjs`. Pick stable selectors and the exact elements worth zooming into.
   - Example: in LegalAnalytics, three consecutive paragraphs with near-identical blue.
3. **Write `sessions.mjs`** (`apps` + `sessions`; see the example and the header comments):
   - Cue words: use the words *as Parakeet transcribed them*, with alternatives: `cue('S10', ['fato', 'far'])`.
   - Scrolling: use `h.smooth(sel, s)`, never wheel loops. Never start two scrolls on the same container at once. `record.mjs` warns when an action runs late.
   - Zoom targets: call `h.mark('name', sel[, sel2])` to save the box the camera should zoom to.
   - Documents: prefer preloaded documents and cached results.
4. **Record.** Run `node scripts/record.mjs <session>`, then `bash scripts/contact_sheet.sh clips/<s>.mp4 <png> <start> 3`. Look at the contact sheet: every action visible, nothing blocked, no tooltips or stray widgets.

## 5. Composition

- **`compose/scenes.py`:**
  - `SCENES`: order, `img` / `rec`, `bg`, `push`.
  - `builds`: reveals synced to the voice (`cover` hides a box until a cue, `hl` draws an outline on a cue).
  - `zooms`: camera moves to `zoom_for(box)` / `FULL`, using the marks.
- **Check the builds** with `python3 scripts/draw_builds.py` before composing.
- **Build and check.** Run `cd compose && python3 build.py && npx hyperframes check --json`: zero errors. Weigh the warnings; the `content_overlap` info on subtitles is expected.
- **Snapshots.** Run `npx hyperframes snapshot --at t1,t2,…` at every build, every zoom, each result and the closing, then `python3 ../scripts/tile.py <dir> <prefix>` and look:
  - subtitles never cover key content;
  - zooms frame the right thing;
  - reveals land on the right word.
- **Fixed by the engine (do not undo):**
  - the first scene has no fade from black;
  - every `<audio>` has its `data-duration`;
  - subtitles: groups of ≤ 7 words, clause-based, timed to the spoken words.

## 6. Render and delivery

- **Render.** Run `npx hyperframes render . -o ../renders/<name>_vN.mp4 --video-frame-format png`. Keep earlier versions and never overwrite.
- **Compress.** Run `bash ../scripts/compress.sh ../renders/<name>_vN.mp4` (CRF 26, about ¼ of the size). Use `MAXMB=<n>` for a hard limit. Compare a crop of the smallest UI text against the original.
- **Optional:**
  - `NOCAP=1 python3 build.py` for a version without subtitles;
  - `scripts/speedup.py` to speed up the silences;
  - `scripts/make_gifs.sh` for GIFs.
- **Report to the user:**
  - path, length and size;
  - what you checked and what you did not (e.g. "not watched end to end");
  - doubtful pronunciations;
  - demo moments you could not confirm;
  - which decisions remain theirs.

## Rules

- **Decisions that belong to the user:** case or document shown, voice, scene order, anonymity, cutting content. When one comes up mid-way, ask.
- **Files:** look before deleting or overwriting anything. Keep old voices in `_old/` and number the renders.
- **Privacy:** never send the user's personal data to external services.
- **Version control:** if the paper folder is synced (Overleaf or git), `Videos/.gitignore` keeps heavy and private files out (`node_modules`, takes, renders, `auth.json`).
