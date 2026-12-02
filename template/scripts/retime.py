# re-pace a Playwright recording to page time: output frame n (t = n/30) shows the last input frame whose decoded
# page time is <= t, so the clip's timeline equals page time (the recorder drops time at 3200x1800);
# the timecode strip is painted over.  usage: retime.py raw.mp4 tc.json out.mp4
import json, os, subprocess, sys
src, tc, dst = sys.argv[1:4]
W, H, FPS = 3200, 1800, 30
pt = [p for _, p in json.load(open(tc))]
for k in range(1, len(pt)): pt[k] = max(pt[k], pt[k - 1])   # decode glitches never step time back
n_in, size = len(pt), W * H * 3 // 2
dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-vf", f"drawbox=x=0:y=ih-10:w=100:h=10:color={os.environ.get('STRIP_COLOR', '0xffffff')}:t=fill", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
i, cur, n = -1, None, 0
end = max(pt) + 0.7      # hold the last frame a little past the final scene end
while n / FPS <= end:
    t = n / FPS
    while i + 1 < n_in and pt[i + 1] <= t:          # advance to the last input frame at or before t
        i += 1; cur = dec.stdout.read(size)
    if cur is None: i += 1; cur = dec.stdout.read(size)
    if not cur: break
    enc.stdin.write(cur); n += 1
enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.wait()
print(n, "frames")
