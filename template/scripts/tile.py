#!/usr/bin/env python3
"""Tile the PNGs of a `npx hyperframes snapshot` run into sheets of 6 (2x3) for a quick review.
usage: python3 scripts/tile.py <snapshot dir> <out prefix>   -> <out prefix>0.png, 1.png, …"""
import glob, sys
from PIL import Image
src, pre = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(f'{src}/*.png'))
for k in range(0, len(fs), 6):
    ims = [Image.open(f).convert('RGB').resize((960, 540)) for f in fs[k:k + 6]]
    sh = Image.new('RGB', (1920, 540 * ((len(ims) + 1) // 2)), 'white')
    for i, im in enumerate(ims):
        sh.paste(im, ((i % 2) * 960, (i // 2) * 540))
    sh.save(f'{pre}{k // 6}.png'); print(f'{pre}{k // 6}.png')
