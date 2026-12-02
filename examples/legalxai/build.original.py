#!/usr/bin/env python3
"""Build the HyperFrames composition of the EuroVis video from the voices, the recordings and the Figma scene PNGs.

    cd Video/compose && python3 build.py      -> index.html + compositions/*.html

Inputs
  assets/voice/Sxx.{wav,words.json,cap.txt}   voice, word timings (Parakeet), subtitle text (correct spelling)
  assets/img/scenes/sNN.png                   static scenes exported from Figma (page Video, frames "Video – NN …")
  ../clips/{la,lx}.{mp4,json}                 screen recordings + manifest (scene starts and zoom marks) from record.mjs

Each scene lasts LEAD + voice + TAIL (+ EXTRA), the same rule record.mjs uses, so the recordings stay in sync.
"""
import json, os, re, shutil, html, wave

LEAD, TAIL = 0.35, 0.65
EXTRA = {'S01': 1.2, 'S07': 0.4, 'S09': 0.4, 'S13': 1.8}   # holds after the voice (keep record.mjs EXTRA in sync for S08/S10)
W, H = 1920, 1080
NAVY, LA, LX = '#0e1530', '#2b7fff', '#fe9a00'
HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = os.path.join(HERE, '..', 'clips')

# scene id -> kind, image or recording
SCENES = [
    ('S01', 'img', 's01'), ('S02', 'img', 's02'), ('S03', 'img', 's03'), ('S04', 'img', 's04'),
    ('S04b', 'img', 's04b'), ('S05', 'img', 's05'), ('S06', 'img', 's06'), ('S07', 'img', 's07'), ('S08', 'rec', 'la'),
    ('S09', 'img', 's09'), ('S10', 'rec', 'lx'), ('S11', 'img', 's11'), ('S12', 'img', 's12'),
    ('S12b', 'img', 's12b'), ('S13', 'img', 's13'),
]


def words(sid):
    w = json.load(open(f'{HERE}/assets/voice/{sid}.words.json'))
    return w['words'] if isinstance(w, dict) else w


def dur(sid):
    return round(LEAD + words(sid)[-1]['end'] + TAIL + EXTRA.get(sid, 0), 2)


def cue(sid, tok, nth=1):
    """scene time of the nth spoken word that starts with tok (tok may be a list of alternatives)"""
    for t in ([tok] if isinstance(tok, str) else tok):
        n = 0
        for w in words(sid):
            if re.sub(r'[^\w]', '', w['text'].lower()).startswith(t.lower()):
                n += 1
                if n == nth:
                    return round(LEAD + w['start'], 2)
    raise KeyError(f'cue {sid}:{tok}')


# ------------------------------------------------------------------ builds on static scenes
# Each entry: (cue, kind, box) with box in frame px [x, y, w, h].
#   'cover'  a patch of the background colour that fades away at the cue (reveals what is under it)
#   'hl'     an outline that draws on at the cue
def builds(sid):
    c = lambda *a, **k: cue(sid, *a, **k)
    if sid == 'S02':
        return [(c('classifier'), 'cover', [572, 360, 520, 212]),
                (c('recommend'), 'cover', [1132, 370, 560, 206]),
                (c('before'), 'cover', [752, 712, 470, 50]),
                (c('find'), 'cover', [752, 766, 470, 50]),
                (c('read'), 'cover', [752, 820, 470, 50]),
                (c('judge'), 'cover', [752, 874, 470, 50])]
    if sid == 'S03':
        return [(c('does'), 'cover', [980, 320, 800, 420]),
                (c('and', 2), 'cover', [140, 780, 1640, 80])]
    if sid == 'S04':
        rows = [c('relevance'), c('extracted'), c('always')]
        return [(t, 'cover', [130, 400 + i * 170, 1660, 168]) for i, t in enumerate(rows)]
    if sid == 'S04b':
        ts = [c('suggest'), c('find'), c('explain', 2)]                  # 1st "explain" is in "Legal Explain"
        return [(t, 'cover', [110 + i * 573, 320, 553, 480]) for i, t in enumerate(ts)] + \
               [(c('explain', 2) + 1.2, 'cover', [120, 850, 1680, 60])]
    if sid == 'S12b':
        ts = [c('keep'), c('make'), c('show'), c('pair'), c('label')]
        return [(t, 'cover', [110, 295 + i * 118, 1700, 108]) for i, t in enumerate(ts)]
    if sid == 'S05':
        ts = [c('state'), c('keep'), c('reveal'), c('give')]
        return [(t, 'cover', [110 + i * 430, 320, 412, 480]) for i, t in enumerate(ts)] + \
               [(c('give') + 1.2, 'cover', [120, 850, 1680, 60])]
    if sid == 'S06':
        return [(c('share'), 'hl', [240, 505, 400, 290], '#7a3df0'),
                (c('analytics'), 'hl', [780, 405, 1040, 250], LA),
                (c(['explain', 'legal'], 2) if False else c('language'), 'hl', [780, 650, 1040, 240], LX)]
    if sid == 'S11':
        return [(0, 'cover', [100, 320, 980, 560]),                 # panel a hidden while b is explained
                (c('correction'), 'uncover', [100, 320, 980, 560]),
                (c('visual'), 'hl', [110, 562, 980, 60], LX)]
    if sid == 'S12':
        return [(c(['fifteen', '15']), 'hl', [310, 590, 1200, 92], LX)]
    if sid == 'S13':
        return [(0, 'cover', [0, 320, W, 420]),
                (c('highlights'), 'uncover', [0, 320, W, 205]),
                (c('justifications'), 'uncover', [0, 525, W, 215])]
    return []


BG = {'s01': NAVY, 's07': NAVY, 's09': NAVY, 's13': NAVY}


def img_scene(sid, img, d):
    bg = BG.get(img, '#ffffff')
    els, tw = [], []
    covers = {}
    for i, b in enumerate(builds(sid)):
        t, kind, box = b[0], b[1], b[2]
        x, y, w, h = box
        if kind in ('cover', 'uncover'):
            if kind == 'cover':
                cid = f'{sid}-c{i}'
                covers[tuple(box)] = cid
                els.append(f'<div id="{cid}" class="cover" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{bg}"></div>')
                if t > 0:
                    tw.append(f'tl.fromTo("#{cid}", {{opacity: 1}}, {{opacity: 0, duration: 0.45, ease: "power2.out"}}, {t});')
            else:   # uncover: a fresh cover over part of an earlier full cover; done by fading a slice
                cid = f'{sid}-u{i}'
                els.append(f'<div id="{cid}" class="cover" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{bg}"></div>')
                tw.append(f'tl.fromTo("#{cid}", {{opacity: 1}}, {{opacity: 0, duration: 0.5, ease: "power2.out"}}, {t});')
        else:
            col = b[3]
            hid = f'{sid}-h{i}'
            els.append(f'<div id="{hid}" class="hl" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-color:{col}"></div>')
            tw.append(f'tl.fromTo("#{hid}", {{opacity: 0, scale: 1.04}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "power3.out"}}, {t});')
    # a full cover that is later "uncovered" in slices: the full cover must go at once when the first slice is added
    for i, b in enumerate(builds(sid)):
        if b[1] == 'uncover':
            full = [k for k in covers if k[0] <= b[2][0] and k[1] <= b[2][1]]
            for k in full:
                tw.append(f'tl.set("#{covers[k]}", {{opacity: 0}}, 0.01);')
            break
    zoom_to = 1.035 if img not in ('s11', 's12') else 1.0
    return f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; background: {bg}; overflow: hidden; }}
    #root .bgimg {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; }}
    #root .cover {{ position: absolute; }}
    #root .hl {{ position: absolute; border: 5px solid; border-radius: 18px; box-shadow: 0 0 0 9999px rgba(255,255,255,0); }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
    <div id="{sid}-cam" class="cam" style="position:absolute;inset:0">
      <img id="{sid}-img" class="bgimg" src="assets/img/scenes/{img}.png" alt="">
      {''.join(els)}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#{sid}-cam", {{opacity: {1 if sid == 'S01' else 0}}}, {{opacity: 1, duration: 0.35, ease: "power1.out"}}, 0);
    tl.fromTo("#{sid}-cam", {{scale: 1}}, {{scale: {zoom_to}, duration: {d}, ease: "none", transformOrigin: "50% 45%"}}, 0);
    {chr(10).join("    " + x for x in tw).strip()}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
'''


# ------------------------------------------------------------------ recordings with zooms
VIEW = 1600   # CSS px width of the recorded layout


def zoom_for(box, cap=2.4, margin=1.35):
    """camera (x, y, scale) that centres box (1600x900 CSS px) in the frame without showing past the video edge"""
    k = W / VIEW
    x, y, w, h = [v * k for v in box]
    s = min(cap, W / (w * margin), H / (h * margin))
    s = max(s, 1)
    cx, cy = x + w / 2, y + h / 2
    tx = min(0, max(W - s * W, W / 2 - s * cx))
    ty = min(0, max(H - s * H, H / 2 - s * cy))
    return round(tx, 1), round(ty, 1), round(s, 3)


def rec_zooms(sid, man):
    m = {k: v['box'] for k, v in man.get('marks', {}).items()}
    c = lambda *a, **k: cue(sid, *a, **k)
    full = (0, 0, 1)
    if sid == 'S08':
        text = [232, 441, 824, 435]
        trio = m.get('trio', [280, 560, 640, 220])
        return [(c('ranks') - 0.2, zoom_for([220, 150, 1370, 200], margin=1.08)),
                (c('selected') + 0.6, full),
                (c('extracted'), zoom_for(text, margin=1.08)),
                (c('how') + 1.0, zoom_for(trio, cap=2.2, margin=1.25)),
                (c('role') + 0.9, full)]
    if sid == 'S10':
        return [(c('tags') + 0.8, zoom_for(m.get('tags', [560, 300, 500, 360]), cap=1.9, margin=1.6)),
                (c('clicking') - 0.1, full),
                (c('short') + 1.1, zoom_for(m.get('card', [1080, 120, 500, 500]), cap=1.8, margin=1.15)),
                (c('selection') - 0.1, full),
                (c('explanation') + 0.6, zoom_for([560, 560, 1040, 330], cap=1.7, margin=1.1)),
                (c('justified') + 0.9, zoom_for(m.get('sel', [1233, 400, 351, 300]), cap=1.8, margin=1.15)),
                (c('deep') - 0.1, full),
                (c('three') + 0.9, zoom_for(m.get('deep', [1080, 120, 500, 700]), cap=1.8, margin=1.1)),
                (c('never') - 0.2, full)]
    return []


def rec_scene(sid, name, d):
    man = json.load(open(f'{CLIPS}/{name}.json'))
    ms = man['scenes'][sid]['mediaStart']
    tw = []
    for t, (x, y, s) in rec_zooms(sid, man):
        tw.append(f'tl.to("#{sid}-cam", {{x: {x}, y: {y}, scale: {s}, duration: 0.9, ease: "power3.inOut"}}, {max(0, t):.2f});')
    return f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; background: #ffffff; overflow: hidden; }}
    #root video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: fill; }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
    <div id="{sid}-cam" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px">
      <video id="{sid}-vid" class="clip" src="assets/video/{name}.mp4" data-start="0" data-duration="{d}" data-media-start="{ms}" data-track-index="0" muted playsinline></video>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.set("#{sid}-cam", {{x: 0, y: 0, scale: 1, transformOrigin: "0 0"}}, 0);
    {chr(10).join("    " + x for x in tw).strip()}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
'''


# ------------------------------------------------------------------ subtitles (English, from Sxx.cap.txt)
def caption_groups(sid, t0):
    """split the subtitle text into groups of <= 7 words (breaking after punctuation) and time each group by
    mapping its character span onto the spoken-word timings (the TTS spelling differs from the subtitle spelling)."""
    cap = open(f'{HERE}/assets/voice/{sid}.cap.txt').read().split()
    ws = words(sid)
    spoken = ' '.join(w['text'] for w in ws)
    # character fraction -> time, from the spoken words
    marks, pos = [], 0
    for w in ws:
        marks.append((pos / len(spoken), w['start'], w['end']))
        pos += len(w['text']) + 1
    def at(f, end=False):
        best = marks[0]
        for m in marks:
            if m[0] <= f + 1e-9:
                best = m
        return best[2] if end else best[1]
    # clauses: break after . ? ! ; : always, after a comma only when the clause is already 4+ words
    clauses, cur = [], []
    for wd in cap:
        cur.append(wd)
        if wd[-1] in '.?!;:' or (wd[-1] == ',' and len(cur) >= 4):
            clauses.append(cur); cur = []
    if cur:
        clauses.append(cur)
    # merge very short clauses into a neighbour when the result stays readable
    merged = []
    for cl in clauses:
        if merged and (len(cl) <= 2 or len(merged[-1]) <= 2) and len(merged[-1]) + len(cl) <= 8 \
                and merged[-1][-1][-1] not in '.?!':
            merged[-1] = merged[-1] + cl
        else:
            merged.append(cl)
    # long clauses are cut into balanced parts of at most 7 words
    groups = []
    for cl in merged:
        k = -(-len(cl) // 7)
        size = -(-len(cl) // k)
        groups += [cl[i:i + size] for i in range(0, len(cl), size)]
    total = len(' '.join(cap))
    out, pos = [], 0
    for g in groups:
        txt = ' '.join(g)
        f0, f1 = pos / total, (pos + len(txt)) / total
        pos += len(txt) + 1
        s = at(f0)
        last = [m for m in marks if m[0] < f1 - 0.5 / total]
        e = last[-1][2] if last else at(f1, True)
        out.append([t0 + LEAD + s, t0 + LEAD + e, txt])
    for a, b in zip(out, out[1:]):          # hold each group until the next one starts (no flicker in short pauses)
        if b[0] - a[1] < 0.6:
            a[1] = b[0]
    return out


def captions_comp(groups, total):
    els, tw = [], []
    for i, (s, e, txt) in enumerate(groups):
        els.append(f'<div id="cap{i}" class="cg"><span>{html.escape(txt)}</span></div>')
        tw.append(f'tl.fromTo("#cap{i}", {{opacity: 0}}, {{opacity: 1, duration: 0.12, ease: "power1.out"}}, {s - 0.05:.2f});')
        tw.append(f'tl.to("#cap{i}", {{opacity: 0, duration: 0.1, ease: "power2.in"}}, {e + 0.05:.2f});')
        tw.append(f'tl.set("#cap{i}", {{visibility: "hidden"}}, {e + 0.16:.2f});')
    return f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    #root .cg {{ position: absolute; left: 0; right: 0; bottom: 64px; text-align: center; opacity: 0; overflow: visible; }}
    #root .cg span {{ display: inline-block; max-width: 1500px; font-family: Poppins, sans-serif; font-weight: 500; font-size: 36px;
      line-height: 1.3; color: #ffffff; background: rgba(14, 21, 48, 0.82); padding: 8px 22px 10px; border-radius: 10px; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}" data-layout-allow-caption-zone>
    {(chr(10) + "    ").join(els)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {(chr(10) + "    ").join(tw)}
    window.__timelines["captions"] = tl;
  </script>
</template>
'''


def main():
    os.makedirs(f'{HERE}/compositions', exist_ok=True)
    os.makedirs(f'{HERE}/assets/video', exist_ok=True)
    hosts, audios, groups, t = [], [], [], 0.0
    for sid, kind, src in SCENES:
        d = dur(sid)
        if kind == 'rec':
            man = json.load(open(f'{CLIPS}/{src}.json'))
            d = man['scenes'][sid]['duration']
            mp4 = f'{HERE}/assets/video/{src}.mp4'
            if not os.path.exists(mp4) or os.path.getmtime(mp4) < os.path.getmtime(f'{CLIPS}/{src}.mp4'):
                shutil.copy(f'{CLIPS}/{src}.mp4', mp4)
            body = rec_scene(sid, src, d)
        else:
            body = img_scene(sid, src, d)
        open(f'{HERE}/compositions/{sid}.html', 'w').write(body)
        hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
                     f'data-start="{t:.2f}" data-duration="{d}" data-track-index="0" data-track-kind="graphics" '
                     f'data-width="{W}" data-height="{H}" style="z-index:1"></div>')
        with wave.open(f'{HERE}/assets/voice/{sid}.wav') as wf:
            alen = round(wf.getnframes() / wf.getframerate(), 2)
        audios.append(f'<audio id="vo-{sid}" class="clip" src="assets/voice/{sid}.wav" data-start="{t + LEAD:.2f}" '
                      f'data-duration="{alen}" data-track-index="2" data-volume="1"></audio>')
        groups += caption_groups(sid, t)
        t += d
    total = round(t, 2)
    open(f'{HERE}/compositions/captions.html', 'w').write(captions_comp(groups, total))
    hosts.append(f'<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" '
                 f'data-start="0" data-duration="{total}" data-track-index="1" data-track-kind="captions" '
                 f'data-width="{W}" data-height="{H}" style="z-index:5"></div>')
    index = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #ffffff; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
      {(chr(10) + "      ").join(hosts)}
      {(chr(10) + "      ").join(audios)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
    open(f'{HERE}/index.html', 'w').write(index)
    print(f'{len(SCENES)} scenes, {len(groups)} caption groups, {total:.1f} s')


if __name__ == '__main__':
    main()
