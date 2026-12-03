# <Venue year> — video script

**Paper:** *<exact paper title>*

- **Target length:** <3:30–4:00>. Demos take about 40% of the time; results stay short because the paper covers them.
- **Anonymous:** <yes/no>. If yes, no authors, affiliation, logos or repository links anywhere, and no text saying it is anonymous.
- **Voice:** Kokoro `<am_michael>` at <1.1>×. No background music.
- **Voice text:** each scene's spoken text lives in `compose/assets/voice/Sxx.txt` (words spelled for the TTS, see *Pronunciation*);
  `Sxx.cap.txt` has the same text with the correct spelling, for the subtitles. This file is the source for both.
- **Storyboard:** HTML pages `compose/scenes_html/s00.html` (style guide), `s01.html`, … (or a Figma file `<file URL>`, page `<Video>`, frames `Video – 01 …`).
- **Terminology:** always the paper's wording: <key terms>.

## Cases shown in the demos

| System | Document / case | What it shows |
|--------|-----------------|---------------|
| <System 1> | <id> | <…> |

If a demo does not show the paper's own case, the voice never says it does.

## Style

| Role | Value |
|------|-------|
| Title, section cards, closing | navy `#0e1530`; white Poppins Bold 96 |
| Content scenes | white `#ffffff`, 120 px margins |
| Scene kicker / title | Poppins SemiBold 22 +8% `#7a3df0` / Poppins Bold 52 `#1a1a1a` |
| Body / notes | Poppins Regular 30 `#4a4a4a` / Italic 22 `#8a8a8a` |
| <System 1> | <colour> (tint <…>; on navy <…>) |
| <System 2> | <colour> |
| Paper figures | identical to the paper, only centred / enlarged |
| Subtitles | Poppins Medium 36, white on navy 82%, sized to the text, bottom 64 px; nothing important in the bottom 130 px |

## Scenes

| # | Section | Visual (scene / recording) | Rec. |
|---|---------|----------------------------------|------|
| S01 | Title | 01 Title | – |
| S02 | Motivation | 02 … | – |
| … | | | |

---

### S01 — Title
> <spoken text>

**On screen:** <…>

### S0x — <Demo> (recording `<session>`, <case>)
> <spoken text>

**Clicks and zooms:**
- **<cue word>:** <action> · <zoom>

---

## Pronunciation (TTS text vs. subtitles)

| Word | In `Sxx.txt` | In `Sxx.cap.txt` |
|------|--------------|------------------|
| <SystemName> | <as it should sound> | <SystemName> |

## Recordings needed

- **`<session>`:** <system>, <case>. <what is shown>.
