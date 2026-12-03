# conference-video-skill

A Claude Code skill and toolkit that turns a research paper into a conference presentation video, with the same workflow and quality every time.

**What it produces:** a 1080p video with a narrated script, scene frames designed in Figma (paper figures reproduced faithfully), screen recordings of the real systems synced to the voice with zooms, subtitles, and a compressed copy for upload.

**How it works:**

1. Reads the paper (LaTeX, PDF or Word) and extracts its text, sections and figures.
2. Asks once for what the paper doesn't say: venue, anonymity, length, voice, systems to demo.
3. Proposes a script that follows the paper's structure and waits for your approval.
4. Builds the storyboard in Figma, generates the voice locally (Kokoro), records the systems (Playwright), composes the video (HyperFrames), and renders it.
5. Reports what it checked and what it didn't.

## Installation

Requirements: Linux or macOS, `git`, `curl` and [Claude Code](https://claude.com/claude-code) with the **Figma** connector enabled.

```bash
git clone https://github.com/<user>/conference-video-skill.git ~/conference-video-skill
bash ~/conference-video-skill/setup.sh
```

- **What `setup.sh` does:** installs every tool and links the skill into `~/.claude/skills/paper-video`. It is safe to run again.
- **Don't move the cloned folder afterwards:** the skill is a link to it. If you move it, run `setup.sh` again.
- **Update:** `cd ~/conference-video-skill && git pull`. Improvements apply to new videos.
- **Check:** open Claude Code and type `/paper-video`. If it appears, the skill is installed.

## Usage

In Claude Code, from your paper's folder:

> make the conference video of the paper in `<paper folder>`

or use a subcommand directly: `/paper-video <subcommand>` in Claude Code, or `pv <subcommand>` in the terminal.

| Subcommand | What it does |
|---|---|
| `install` | Installs or repairs the tools (`setup.sh`) |
| `doctor [Videos]` | Checks the tools and, given a video folder, the material, the systems (whether they respond and how to start them) and the logins. Marks ✅ ⚠️ ❌ |
| `new <paper>` | Creates `<paper>/Videos/`, reads the paper, converts its figures to 300 dpi PNG, writes a summary to `inputs/paper/summary.md` and prefills `inputs/video.yaml` |
| `scan [Videos]` | Reads the paper again after adding material |
| `status [Videos]` | Which stage the video is at (1–7), what is out of date, and what comes next |
| `render [Videos]` | Builds, checks, renders `renders/<name>_vN.mp4` and writes the compressed copy |

`inputs/video.yaml` holds every setting of a video: venue, anonymity, voice, limits, paper, Figma file and the systems to demo. Credentials never go there, only the names of their environment variables.

## Tools

| Tool | Used for |
|---|---|
| conda env `hfvideo` | Node, Python 3.11, ffmpeg and the Python libraries |
| HyperFrames | Composing the video in HTML + GSAP, checking it and rendering it |
| Kokoro-82M | Local text-to-speech (male and female English voices) |
| Parakeet | Word timings, for subtitles and for syncing recordings to the voice |
| Playwright + Chromium | Recording the real interfaces at 2× resolution |
| Figma connector | Storyboard frames and paper figures |
| ffmpeg, Pillow | Re-timing, contact sheets, compression, GIFs |

## Contents

| Path | What it is |
|---|---|
| `setup.sh` | Tool installer |
| `pv`, `pv.py` | The command with the subcommands (`setup.sh` links it to `~/.local/bin/pv`) |
| `new_video.sh` | Creates `<paper>/Videos/` from `template/`. `node_modules` links to the shared tools (`~/.cache/paper-video/tools`), so nothing heavy is copied into the paper |
| `skill/SKILL.md` | The full workflow Claude follows. It is linked into `~/.claude/skills/`, so edits apply immediately |
| `template/` | What is copied into each paper |
| `template/inputs/video.yaml` | Video settings, one per paper |
| `template/scripts/record.mjs`, `template/compose/build.py` | Generic recording and composition engines. **Not edited per paper** |
| `template/sessions.mjs` | **Per paper:** what to record in each system: login, clicks synced to words of the voice, and zoom marks |
| `template/compose/scenes.py` | **Per paper:** scene order, reveals synced to the voice, and camera zooms |
| `template/timing.json` | Lead, tail and extra pauses per scene, shared by recording and composition |
| `template/SCRIPT.md` | Script template: scenes, spoken text, style and pronunciation table |
| `template/scripts/*` | Helpers: `tts_chunked.sh`, `voice_samples.sh`, `login.mjs`, `probe/labels/textprobe/shot.mjs`, `contact_sheet.sh`, `draw_builds.py`, `tile.py`, `compress.sh`, `speedup.py`, `make_gifs.sh`, `timecode.py`, `retime.py` |
| `examples/` | A complete reference project (`SCRIPT.md`, `sessions.mjs`, `scenes.py`, `timing.json`) to read before starting a new one |

## Layout of `<paper>/Videos/`

```
Videos/
  env.sh  timing.json  sessions.mjs  SCRIPT.md  .gitignore
  inputs/   video.yaml  paper/ (summary, text, figure list)
  scripts/  engines and helpers
  clips/    recorded takes (+ auth.json, ignored)
  compose/  build.py  scenes.py  index.html  compositions/
            assets/voice/Sxx.{txt,cap.txt,wav,words.json}
            assets/img/scenes/sNN.png    (Figma frames, 1920×1080)
            assets/img/figures/          (paper figures, 300 dpi)
            assets/video/                (copies of the takes)
  renders/  <name>_vN.mp4  <name>_vN_small.mp4
```

The `.gitignore` keeps heavy and private files out of git and Overleaf: `node_modules`, takes, renders and the `auth.json` session.

## Manual commands

Inside `Videos/`, after `source env.sh`:

```bash
bash scripts/voice_samples.sh S02                         # voice samples to choose from
(cd compose && bash ../scripts/tts_chunked.sh S01 S02 …)  # voice + word timings
APP_USER=… APP_PASS=… node scripts/login.mjs              # login (credentials only in the environment)
node scripts/record.mjs <session>                         # recording synced to the voice
bash scripts/contact_sheet.sh clips/<session>.mp4 sheet.png 5 3
python3 scripts/draw_builds.py                            # check the reveal boxes
(cd compose && python3 build.py && npx hyperframes check --json)
(cd compose && npx hyperframes snapshot --at 10,20,30)
(cd compose && npx hyperframes render . -o ../renders/video_v1.mp4 --video-frame-format png)
bash scripts/compress.sh renders/video_v1.mp4             # or MAXMB=50 for a size limit
```

## Improving the kit

- A change to `template/scripts/record.mjs` or `template/compose/build.py` applies to new papers. Existing ones keep their copy; to update them, copy the file into their `Videos/`.
- A change to `skill/SKILL.md` changes the workflow Claude follows.

## License

MIT © 2026 Luis Sante Taipe (see `LICENSE`). It covers the code and text in this repository. The tools installed by `setup.sh` (HyperFrames, Kokoro, Parakeet, Playwright, ffmpeg…) have their own licenses.
