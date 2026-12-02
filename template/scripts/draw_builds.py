#!/usr/bin/env python3
"""Draw the reveal boxes of compose/scenes.py over the scene PNGs (red = cover, green = outline) into one sheet,
to check positions before rendering.   usage (from Videos/): python3 scripts/draw_builds.py [out.png]"""
import os, sys
sys.path.insert(0, 'compose')
import build, scenes
from PIL import Image, ImageDraw
out = sys.argv[1] if len(sys.argv) > 1 else 'clips/builds.png'
ims = []
for spec in scenes.SCENES:
    sid, kind, src = spec[:3]
    if kind != 'img' or not hasattr(scenes, 'builds'):
        continue
    bs = scenes.builds(sid, lambda *a, **k: build.cue(sid, *a, **k))
    if not bs:
        continue
    im = Image.open(f'compose/assets/img/scenes/{src}.png').convert('RGB'); d = ImageDraw.Draw(im)
    for b in bs:
        x, y, w, h = b[2]
        d.rectangle([x, y, x + w, y + h], outline=(230, 0, 0) if b[1] == 'cover' else (0, 170, 0), width=5)
    d.text((20, 20), sid, fill=(230, 0, 0))
    im.thumbnail((960, 540)); ims.append(im)
if not ims:
    sys.exit('no builds to draw')
sheet = Image.new('RGB', (1920, 540 * ((len(ims) + 1) // 2)), 'white')
for i, im in enumerate(ims):
    sheet.paste(im, ((i % 2) * 960, (i // 2) * 540))
os.makedirs(os.path.dirname(out) or '.', exist_ok=True); sheet.save(out); print(out, len(ims), 'scenes')
