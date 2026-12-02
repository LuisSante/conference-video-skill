"""Scenes of THIS paper's video (the engine is build.py; worked example: [Video-Template]/examples/legalxai/scenes.py).

SCENES  order of the film: (scene id, kind, source, options)
          kind 'img': source = PNG name in assets/img/scenes/ (Figma frame "Video – NN …" exported at 1920x1080)
          kind 'rec': source = session name in clips/ (record.mjs); the scene id must be one of that session's scenes
          options: bg (background colour of the frame, used by 'cover'), push (slow push-in, default 1.035;
                   1.0 for paper figures), zoom_dur (camera move seconds on recordings, default 0.9)
builds(sid, c)     reveals on 'img' scenes, timed with c(word) = moment the word is spoken in that scene:
                     (t, 'cover', [x, y, w, h])         hide that box until t (frame px, 1920x1080)
                     (t, 'hl', [x, y, w, h], '#color')   draw an outline at t
zooms(sid, c, m)   camera moves on 'rec' scenes: (t, zoom_for(box, cap, margin)) or (t, FULL);
                     box = CSS px of the 1600x900 recording; m = marks saved by h.mark() during the take
Optional: BG_DEFAULT, CAPTION_STYLE = {'font', 'weight', 'size', 'color', 'bg', 'bottom'}, CAPTION_WORDS (max words per group, 7)

Check every box: python3 ../scripts/draw_builds.py  (draws builds over the PNGs), and snapshot the zooms.
"""
from build import zoom_for, FULL, W, H   # noqa: F401

NAVY = '#0e1530'          # title, section cards and closing
BG_DEFAULT = '#ffffff'    # content scenes

SCENES = [
    # ('S01', 'img', 's01', {'bg': NAVY}),
    # ('S02', 'img', 's02'),
    # ('S08', 'rec', 'app1'),
    # ('S11', 'img', 's11', {'push': 1.0}),
]


def builds(sid, c):
    # if sid == 'S02':
    #     return [(c('classifier'), 'cover', [470, 370, 560, 260]),
    #             (c(['fifteen', '15']), 'hl', [310, 590, 1200, 92], '#fe9a00')]
    return []


def zooms(sid, c, m):
    # if sid == 'S08':
    #     return [(c('selected') + 0.6, zoom_for(m.get('detail', [280, 560, 640, 220]), cap=2.2, margin=1.25)),
    #             (c('role') + 0.9, FULL)]
    return []
