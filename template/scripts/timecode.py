# decode the 12-bit page-time strip (bottom-left, 8x8 px per bit, 50 ms units) from every frame -> [[video_t, page_t]]
import json, subprocess, sys
import numpy as np
src = sys.argv[1]
w, h = 3200, 1800
p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-vf", f"crop=96:8:0:{h-8},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True)
fr = np.frombuffer(p.stdout, np.uint8).reshape(-1, 8, 96)
out, last = [], 0          # sessions stay < 204.8 s, so no wrap; a decoded value is kept only if it moves 0..1.5 s forward
for i, f in enumerate(fr):
    bits = [int(f[2:6, 8 * k + 2:8 * k + 6].mean() > 128) for k in range(12)]
    v = int("".join(map(str, bits)), 2)
    if 0 <= v - last <= 30: last = v
    out.append([i / 30, last * 0.05])
print(json.dumps(out))
