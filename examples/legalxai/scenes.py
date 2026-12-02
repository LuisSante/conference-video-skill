"""LegalXAI (EuroVis 2027) — scenes of legalxai_v2.mp4 (13 scenes, 3:34). Worked example for compose/scenes.py.
Boxes of builds are frame px (1920x1080) measured on the Figma frames; zoom boxes are CSS px of the 1600x900 recording."""
from build import zoom_for, FULL, W

NAVY, LA, LX, PURPLE = '#0e1530', '#2b7fff', '#fe9a00', '#7a3df0'
BG_DEFAULT = '#ffffff'

# (scene id, 'img' | 'rec', png name in assets/img/scenes/ | session name in clips/, options)
SCENES = [
    ('S01', 'img', 's01', {'bg': NAVY}),            # title
    ('S02', 'img', 's02'),                          # motivation: the task
    ('S03', 'img', 's03'),                          # motivation: the gap
    ('S04', 'img', 's04'),                          # highlights or justifications? (3 design decisions)
    ('S04b', 'img', 's04b'),                        # LegalAnalytics requirements R1–R3
    ('S05', 'img', 's05'),                          # design goals D1–D4
    ('S06', 'img', 's06'),                          # two workflows (paper figure)
    ('S07', 'img', 's07', {'bg': NAVY}),            # section card LegalAnalytics
    ('S08', 'rec', 'la'),                           # LegalAnalytics demo
    ('S09', 'img', 's09', {'bg': NAVY}),            # section card LegalXplain
    ('S10', 'rec', 'lx'),                           # LegalXplain demo
    ('S11', 'img', 's11', {'push': 1.0}),           # results: preference (paper figure, no push-in)
    ('S12', 'img', 's12', {'push': 1.0}),           # results: reliance
    ('S12b', 'img', 's12b'),                        # design guidelines G1–G5
    ('S13', 'img', 's13', {'bg': NAVY}),            # closing
]


def builds(sid, c):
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
        return [(c('share'), 'hl', [240, 505, 400, 290], PURPLE),
                (c('analytics'), 'hl', [780, 405, 1040, 250], LA),
                (c('language'), 'hl', [780, 650, 1040, 240], LX)]
    if sid == 'S11':
        return [(c('correction'), 'cover', [100, 320, 980, 560]),     # panel a appears on "after correction"
                (c('visual'), 'hl', [110, 562, 980, 60], LX)]
    if sid == 'S12':
        return [(c(['fifteen', '15']), 'hl', [310, 590, 1200, 92], LX)]
    if sid == 'S13':
        return [(c('highlights'), 'cover', [0, 320, W, 205]),
                (c('justifications'), 'cover', [0, 525, W, 215])]
    return []


def zooms(sid, c, m):
    if sid == 'S08':
        return [(c('ranks') - 0.2, zoom_for([220, 150, 1370, 200], margin=1.08)),
                (c('selected') + 0.6, FULL),
                (c('extracted'), zoom_for([232, 441, 824, 435], margin=1.08)),
                (c('how') + 1.0, zoom_for(m.get('trio', [280, 560, 640, 220]), cap=2.2, margin=1.25)),
                (c('role') + 0.9, FULL)]
    if sid == 'S10':
        return [(c('tags') + 0.8, zoom_for(m.get('tags', [560, 300, 500, 360]), cap=1.9, margin=1.6)),
                (c('clicking') - 0.1, FULL),
                (c('short') + 1.1, zoom_for(m.get('card', [1080, 120, 500, 500]), cap=1.8, margin=1.15)),
                (c('selection') - 0.1, FULL),
                (c('explanation') + 0.6, zoom_for([560, 560, 1040, 330], cap=1.7, margin=1.1)),
                (c('justified') + 0.9, zoom_for(m.get('sel', [1233, 400, 351, 300]), cap=1.8, margin=1.15)),
                (c('deep') - 0.1, FULL),
                (c('three') + 0.9, zoom_for(m.get('deep', [1080, 120, 500, 700]), cap=1.8, margin=1.1)),
                (c('never') - 0.2, FULL)]
    return []
