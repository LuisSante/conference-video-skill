# EuroVis 2027 — video script

**Paper:** *Highlights or Justifications? Comparing Two Visual Explanation Designs for Legal Document Triage*

- **Target length:** about 4:00. The two demos (S08, S10) take about 40% of the time.
- **Voice:** Kokoro `am_michael` (male, en-US) at 1.1×.
- **Voice text:** the spoken text of each scene lives in `compose/assets/voice/Sxx.txt`, and this file is the source for it. Some words are spelled for the TTS (see *Pronunciation*). The correct spelling for the subtitles goes in `Sxx.cap.txt`.
- **Storyboard:** Figma, page *Video*, frames `Video – 01 … 13` (row at y = 9588). The style guide is `Video – 00 Style guide`.
- **Terminology:** we always use the paper's wording, "triaging Extraordinary Appeals by General Repercussion Theme" or "legal document triage".

## Cases used in the demos

| System | Process | Theme |
|--------|---------|-------|
| LegalAnalytics | 5013050-64.2019.8.13.0079 | Tema 1134 |
| LegalXplain | 0503423-20.2016.4.05.8100 | Tema 852 |

The two demos use **different appeals and themes**, unlike the paper, where both systems show the same case. The voice therefore never says "the same appeal", and it never names Theme 1134 during the LX part. What both systems do share is the data and the classifier, so the voice can say that.

## Style

| Role | Value |
|------|-------|
| Title and section cards | navy `#0e1530`; title white, Poppins Bold 96 |
| Content scenes | white `#ffffff` |
| Scene kicker | Poppins SemiBold 22, +8% letter spacing, purple `#7a3df0` |
| Scene title | Poppins Bold 52, ink `#1a1a1a` |
| Body text | Poppins Regular 30, `#4a4a4a`; notes in Italic 22, `#8a8a8a` |
| LegalAnalytics | blue `#2b7fff` (tint `#e8f0fd`; on navy `#96bfff`) |
| LegalXplain | orange `#fe9a00` (tint `#fff5e8`; on navy `#ffc66b`) |
| Theme chip | purple `#7a3df0` on `#efe8fd` |
| LX tags | Fato `#d6ecfb`, Argumento `#fbd9e3`, Pedido `#dcefd9` |
| Paper charts | exactly as in the paper (`#2a78d6` / `#eb6834`) |
| Subtitles | Poppins Medium 34, white, on a navy band (85%) in the bottom 130 px |
| Margins | 120 px |

In the demos, a zoom is shown as a rectangle on the recording in the system's color, with a dashed leader line to a magnified callout (×2, white card, drop shadow).

## Scenes

| # | Section | Visual (Figma frame) | Rec. |
|---|---------|----------------------|------|
| S01 | Title | 01 Title | – |
| S02 | Motivation: the task | 02 Motivation – the task | – |
| S03 | Motivation: the gap | 03 Motivation – the gap | – |
| S04 | Highlights or justifications? | 04 Question (3 design decisions) | – |
| S04b | LegalAnalytics requirements | 04b LA design goals R1–R3 | – |
| S05 | Design goals | 05 Design goals D1–D4 | – |
| S06 | Two workflows | 06 Two workflows (fig_workflows) | – |
| S07 | Section: LegalAnalytics | 07 Section card | – |
| S08 | LegalAnalytics demo | 08 Demo – LA (recording + zooms) | `la` |
| S09 | Section: LegalXplain | 09 Section card | – |
| S10 | LegalXplain demo | 10 Demo – LX (recording + zooms) | `lx` |
| S11 | Results: preference | 11 Results – preference (constructs + choices) | – |
| S12 | Results: reliance | 12 Results – reliance | – |
| S12b | Design guidelines | 12b Design guidelines G1–G5 | – |
| S13 | Closing | 13 Closing | – |

---

### S01 — Title
> How should an AI system explain its recommendation, when the evidence is buried in a long legal document?

**On screen:** the question, then the paper title and the two chips "How much? LegalAnalytics" and "Why? LegalXplain".

### S02 — Motivation: the task
> Brazil's Federal Supreme Court must match each Extraordinary Appeal to a General Repercussion Theme: a constitutional issue whose ruling binds later cases. An AI classifier can recommend a theme, but before accepting it, the analyst must find the supporting passages, read them in context, and judge whether they hold.

**On screen:** document stack → AI classifier → "Theme 1134" chip; the three steps appear one by one on **find**, **read** and **judge**.

### S03 — Motivation: the gap
> Brazilian regulation requires court AI to be explainable, contestable, and under human oversight, but it does not say how those explanations should look. And explanations can raise acceptance, even when the recommendation is wrong.

**On screen:** the CNJ card ticks its three principles, then the dashed "?" box, then the italic note.

### S04 — Highlights or justifications?
> So we ask: highlights, or justifications? We compare two designs that differ in three ways: relevance versus reasons, extracted text versus the original page, and always-visible versus on-demand explanations.

**On screen:** the column heads appear on **highlights** and **justifications**; one row per "versus".

### S04b — LegalAnalytics requirements
> We compare two systems: LegalAnalytics and LegalXplain. The first, LegalAnalytics, was built around three requirements: suggest pertinent themes from the appeal alone, with a confidence level; find similar appeals; and explain each suggestion through the passages that drove it.

**On screen:** cards R1–R3 (LA blue) appear on **suggest**, **find** and **explain**, then the note "Defined from interviews and weekly meetings with legal experts". Source: LegalAnalytics paper (AI and Law 2025), Section 3.5 *System requirements*.

### S05 — Design goals
> The second system, LegalXplain, which we introduce here, was designed around four goals: state the legal reason for each passage, keep the explanation in the document, reveal explanations progressively, and give access to legal sources.

**On screen:** D1–D4 cards appear one per clause.

### S06 — Two workflows
> Both systems share the same data and the same classifier. Legal Analytics explains the classifier's score with Lime; Legal Explain uses a language model to justify each passage against the theme.

**On screen:** `fig_workflows`; the shared preprocessing is lit first, then the blue branch, then the orange branch.

### S07 — Section: LegalAnalytics
> First, Legal Analytics.

### S08 — LegalAnalytics demo (recording `la`, process 5013050, Tema 1134)
> Legal Analytics ranks candidate themes, and explains the selected one with Lime. The appeal is shown as extracted text, and each paragraph is shaded in blue by its contribution to the theme score. This shows how much a paragraph matters, but not why. The shades are hard to tell apart, and a weight does not convey a passage's legal role.

**Clicks and zooms:**
- **ranks:** the theme list (Tema 1134 first).
- **selected:** click "Ver explicação" on Tema 1134.
- **extracted text:** scroll the text.
- **shaded:** zoom ×2 on two paragraphs with similar blue.
- **hard to tell apart:** side-by-side crop of the two shades.

### S09 — Section: LegalXplain
> Now, Legal Explain, shown here on another appeal.

### S10 — LegalXplain demo (recording `lx`, process 0503423, Tema 852)
> Legal Explain keeps the appeal in its original PDF layout. Given the theme's description and thesis, a language model selects the relevant paragraphs, and tags each one: Fahtoo, for citations of legal sources; Argoomentoo, for reasoning; and Pedjidoo, for requests for relief. Clicking a passage opens a short justification of how it relates to the theme. With Selection, users can mark any other paragraph and ask for an explanation. The language model reads it, and a few seconds later, the paragraph comes back tagged and justified, like the others. On demand, Deep Analysis retrieves the three closest passages from Supreme Court decisions, and writes a longer explanation next to its sources. The model never sees the classifier: it explains the theme, not the prediction.

**Clicks and zooms:**
- **original PDF layout:** PDF view with Tema 852.
- **selects:** the marks appear.
- **Fato / Argumento / Pedido:** zoom ×2 on each tag.
- **Clicking:** click a tagged paragraph, open the card, zoom on the justification.
- **Selection:** the "Seleção" button, drag a box over a paragraph, then "Explicar".
- **Deep Analysis:** "Aprofundar a análise"; zoom on the three precedents and their sources.
- **never sees the classifier:** small overlay "theme description + thesis → LLM" with no link to the classifier.

### S11 — Results: preference
> Sixteen law students used both systems in counterbalanced order. Both were well received, but participants leaned toward Legal Explain: fifty direct choices against nineteen. After correction, only visual design held up, mainly for navigating to the source text.

**On screen:** panel (b) first (50 / 11 / 19), then panel (a) with the "Visual design" row highlighted.

### S12 — Results: reliance
> But easier access to evidence did not mean closer scrutiny. In the second case, the first system shown recommended an incorrect theme, and fifteen of sixteen participants accepted it, with either design. With sixteen participants, these results are exploratory.

**On screen:** the reliance chart; the "Case 2 · first system (incorrect theme)" row is highlighted on **fifteen**.

### S12b — Design guidelines
> From these findings, the paper derives five design guidelines: keep explanations traceable to the source, make relevance encodings discriminable, show evidence against the recommendation, pair relevance cues with reasons, and label where each explanation comes from.

**On screen:** G1–G5 (Section 6.1 of the paper), one row per guideline, each on its first word (**keep**, **make**, **show**, **pair**, **label**).

### S13 — Closing
> Highlights show how much a passage matters. Justifications show why.

**On screen:** "how much" in blue and "why" in orange, then the paper title and venue, centered. No QR or DOI while the paper is anonymous.

---

## Pronunciation (TTS text vs. subtitles)

| Word | In `Sxx.txt` | In `Sxx.cap.txt` |
|------|--------------|------------------|
| LegalXplain | Legal Explain | LegalXplain |
| LegalAnalytics | Legal Analytics | LegalAnalytics |
| LIME | Lime | LIME |
| Fato / Argumento / Pedido | Fahtoo / Argoomentoo / Pedjidoo (test it, adjust by ear) | Fato / Argumento / Pedido |

## Recordings needed

- **`la`:** LegalAnalytics, process 5013050-64.2019.8.13.0079, Tema 1134. Theme list, selection, text scroll and zoom on the shades.
- **`lx`:** LegalXplain, process 0503423-20.2016.4.05.8100, Tema 852 (opens already selected). PDF view, tags, a justification card, Seleção → Explicar, and Deep Analysis with precedents. The current take already uses this case; it is re-recorded only to time it to the new S10 voice.
