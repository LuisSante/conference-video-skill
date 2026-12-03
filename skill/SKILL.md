---
name: paper-video
description: Produce the conference presentation video of a research paper end to end, with the same flow and quality every time - script, scenes built in HTML (or Figma), paper figures, Kokoro voice, Playwright recordings of the real systems with zooms, HyperFrames composition with subtitles, render and compression. Use when the user asks for a video of a paper ("make a video of my paper", "conference video", "paper presentation video", "video for the talk"), or to resume or edit a video made with this kit (a Videos/ folder with sessions.mjs and compose/scenes.py).
---

# Paper video

Kit (from here on `$KIT`): the folder that contains this skill's `skill/` folder, wherever the repository was cloned. Find it with
`KIT=$(dirname "$(readlink -f ~/.claude/skills/paper-video)")` (setup.sh creates that link). If the link is missing, the kit is not installed: ask the user where they cloned it and run `bash <clone>/setup.sh`.
- `$KIT/setup.sh` installs the tools once per machine.
- `$KIT/new_video.sh <paper>` creates `<paper>/Videos/` from `$KIT/template/`.
- The per-paper files in `$KIT/template/` (`SCRIPT.md`, `sessions.mjs`, `compose/scenes.py`, `timing.json`) document their own format in their header comments. Read them before writing the files of a new paper.

The video's language is English by default, or whatever the user asks for.

## Subcommands

The first word of the skill's arguments selects a subcommand. Each one is a thin layer over `pv` (`$KIT/pv`, also on PATH as `pv`); run it and explain the result.

| Invocation | Do |
|---|---|
| `/paper-video install` | `pv install` (= setup.sh). Then `pv doctor`; for every ❌, fix it or tell the user what they must do (e.g. add `~/.local/bin` to PATH) |
| `/paper-video doctor [Videos]` | `pv doctor [Videos]`. If the user works with Figma, also check the connector with its `whoami` tool. Report ❌ first, each with its fix |
| `/paper-video new <paper folder>` | `pv new <paper>`: creates `Videos/`, scans the paper (LaTeX, Word or HTML via `paper.source`: text, sections, figures → PNG at 300 dpi in `compose/assets/img/figures/`; PDF: text only, plus the list of figures found by their captions; summary in `inputs/paper/summary.md`) and prefills `inputs/video.yaml`. Then read the summary and the paper, and ask in ONE message for what `doctor` marks ❌/⚠️ and is not in the paper. Write the answers into `video.yaml` (never credentials) |
| `/paper-video status [Videos]` | `pv status`: stage 1–7, stale parts (voice newer than a recording, composition older than its inputs) and the next step. Continue from there if the user agrees |
| `/paper-video render [Videos]` | Snapshot review first (step 5), then `pv render`: build, check (stops on errors), `renders/<output_name>_vN.mp4` and the compressed copy (`max_size_mb` respected) |
| no subcommand, or a request like "make a video of my paper…" | the full flow below, starting with `pv doctor` and `pv new` (or `pv status` if `Videos/` exists) |

`inputs/video.yaml` is the single place for the video's settings: venue, anonymity, authors, language, voice, speed, length and size limits, output name, paper source/PDF/title, Figma file, systems (key, name, url, start command, login URL, `login_env` = name of the credential variables, case, what to show), figures, notes. Read it at the start of every session and keep it up to date.

## Tools

| Tool | What it is for |
|---|---|
| conda env `hfvideo` | Node ≥ 22.19, Python 3.11, ffmpeg/ffprobe, Kokoro deps, Pillow. `source env.sh` puts it on PATH and turns telemetry off |
| HyperFrames (npm, version pinned) | Compose the video in HTML + GSAP; `tts`, `transcribe`, `check`, `snapshot`, `render`, `preview`. Read `/hyperframes` before composing |
| Kokoro-82M | Local voice (`am_michael` by default; samples via `scripts/voice_samples.sh`) |
| Parakeet | Word timings: subtitles and recording cues |
| Playwright + Chromium | Record the real interfaces, clicks timed to the voice (`scripts/record.mjs` + `sessions.mjs`) |
| HTML + Playwright | Scene frames (default): one 1920×1080 HTML page per scene, screenshotted to PNG |
| Figma connector (optional) | Scene frames when the user has a Figma file; export with `get_screenshot` `maxDimension: 1920` + `curl` |
| ffmpeg, Pillow | Re-timing, contact sheets, compression, GIFs |

The shared Node tools live in `~/.cache/paper-video/tools`; `Videos/node_modules` is a link to them.

## 0. Setup and inputs

1. **Tools.** Run `pv doctor`. If anything is ❌, run `pv install` (safe to re-run). Scenes are built in HTML by default. Only if the user wants Figma, check the connector with its `whoami` tool.
2. **Folder.** Run `pv new <paper folder>`. If `Videos/` already exists, run `pv status` and resume from the stage it reports.
3. **Read the paper.** Start from `inputs/paper/summary.md` and `inputs/paper/text.txt`, then read the sources themselves (abstract, intro, design goals, method, study, results, figures, tables) before asking anything. The figures are already PNG in `compose/assets/img/figures/`.
4. **Ask once, in one message, only what you cannot get from the paper:**
   - venue and year;
   - whether the video must be anonymous;
   - target length and size limit;
   - the voice (offer samples);
   - the systems to show: URL, how to start them, which document or case, what must be visible;
   - credentials, if needed;
   - whether they want the scenes in Figma (file and page) instead of HTML;
   - the figure files, when the paper is a PDF (only its text is read): list the figures from the summary with their captions and ask for one file per figure (PDF, PNG or JPG, named with its number: `fig3.pdf`) in `Videos/inputs/figures/`, then run `pv scan`;
   - any other material that is missing (data, figure sources).

   Write every answer into `inputs/video.yaml`, then run `pv doctor <Videos>` until only expected ⚠️ remain.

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

## 2. Scenes (HTML by default, or Figma)

Every scene that is not a recording is a 1920×1080 image in `compose/assets/img/scenes/sNN.png`. Build them in HTML unless the user asked for Figma; the rules below apply to both.

**HTML (default).** Write one page per scene in `compose/scenes_html/sNN.html`, all sharing `compose/scenes_html/style.css`:
- the template's `style.css` already holds the style guide (CSS variables, Poppins bundled in `fonts/`, 120 px margins, subtitle band) and the scene header, chip and card classes; add the paper's colours;
- paper figures as `<img>` of the 300 dpi PNGs in `compose/assets/img/figures/`;
- give every element that appears progressively an `id`, and measure the boxes for `builds` with `node scripts/boxes.mjs "$PWD/compose/scenes_html/sNN.html" id1 id2 …`;
- screenshot each page at 1920×1080: `SHOT_SIZE=1920x1080 node scripts/shot.mjs "file://$PWD/compose/scenes_html/sNN.html" compose/assets/img/scenes/sNN.png 1500`, and check that no box overflows its card.

**Figma (optional).** On the agreed page, create `Video – 00 Style guide` and the two components (scene header with kicker + title as text properties, and a chip), then one frame per scene named `Video – NN Name`, in one row.

**Both:**
- **Style guide.** The palette, Poppins type scale, 120 px margins and the subtitle band (bottom 130 px).
- **Scene frames.** One 1920×1080 frame per scene. Use navy `#0e1530` for the title, section cards and closing, and white for content. Each system keeps one colour throughout.
- **Paper figures.**
  - Replicate them identically: render the PDF at 300 dpi, measure, and map the coordinates.
  - Use Noto Sans when the paper uses DejaVu; fall back to Inter for glyphs it lacks (− ← →).
  - Only centre and enlarge the figures; never redesign them.
- **Placement.**
  - Nothing important goes in the subtitle band.
  - Elements that appear progressively get their own clear box, so `builds` can reveal them.
- **Review.** Look at every frame and fix it before moving on.
- **Export (Figma only).** Use `get_screenshot(nodeId, maxDimension: 1920)` + `curl` to `compose/assets/img/scenes/sNN.png`.
- **Anonymous videos.** Leave out the authors line entirely; add no placeholder text.

## 3. Voice

- **Text files.**
  - `compose/assets/voice/Sxx.txt` holds the text spelled to be pronounced ("NumPy" → "Num Pie", "SQL" → "Sequel").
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
   - Example: three consecutive paragraphs whose highlight colours are hard to tell apart, when that is the point being made.
3. **Write `sessions.mjs`** (`apps` + `sessions`; see the example and the header comments):
   - Cue words: use the words *as Parakeet transcribed them*, with alternatives: `cue('S05', ['numpy', 'num'])`.
   - Scrolling: use `h.smooth(sel, s)`, never wheel loops. Never start two scrolls on the same container at once. `record.mjs` warns when an action runs late.
   - Zoom targets: call `h.mark('name', sel[, sel2])` to save the box the camera should zoom to.
   - Documents: prefer preloaded documents and cached results.
   - Selections: box exactly one paragraph (or the unit the user names), computed at take time from its text (first and last line in the PDF text layer) plus a small padding, never a fixed rectangle that may catch neighbours.
   - Drawing or box-selection tools: the take renders at 2× with CSS zoom, so tools that compute `clientX - rect.left` draw the box 2× too far (often off screen: "nothing happens"). Set `zoomMouseFix: '<selector of the drawing area>'` in the session.
   - Full-height apps (`100vh`, `h-screen`): under the 2× zoom they grow to twice the window and the lower panels fall off screen. Pin them in the session's `css` (e.g. `.h-screen{height:900px !important}`), and probe geometry with the same zoom and CSS as the take.
   - Hover popups (tooltips, heatmaps on hover) open wherever the cursor rests: park the cursor on labels or margins, or hide the popup in the session's `css`, unless the popup is what you want to show.
   - Modifier clicks (Ctrl-click to pick nodes): `await p.keyboard.down('Control'); await h.click(sel); await p.keyboard.up('Control');`.
   - Slow server actions (an LLM call): measure their latency in a probe first. The voice must leave that time (describe what is appearing), and the action should wait for the app's own signal (a toast, a new element) rather than a fixed delay.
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

- **Render and compress.** Run `pv render`. It builds, checks (stops on errors), renders `renders/<output_name>_vN.mp4` with the next free N (earlier versions are never overwritten) and writes the compressed copy (CRF 26, about ¼ of the size, or two-pass to `max_size_mb`). Compare a crop of the smallest UI text against the original.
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
