"""Variable-speed + compressed version of a rendered film.
Speech plays at SPEECH x, silent stretches inside scenes at SILENT x (a short margin around speech stays at SPEECH x),
silent section cards at CARD x. Writes the film and its per-scene clips (scene starts mapped through the time warp).
usage: python3 scripts/speedup.py renders/_raw.mp4 compose/scenes.json renders/legalxai.mp4 renders/scenes [mute]
CARDS: comma-separated scene ids without voice (none in the current script), e.g. CARDS=S01,S14
"""
import json, os, re, subprocess, sys
from pathlib import Path
SPEECH, SILENT, CARD, MARGIN = (float(os.environ.get(k, d)) for k, d in (("SPEECH", 1.0), ("SILENT", 2.0), ("CARD", 1.3), ("MARGIN", 0.12)))
CARDS = {c for c in os.environ.get("CARDS", "").split(",") if c}
ENC = ["-c:v", "libx264", "-preset", "slow", "-crf", os.environ.get("CRF", "20"), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-ac", "1", "-movflags", "+faststart"]
src, scenes_json, dst, scene_dir = sys.argv[1:5]
MUTE = "mute" in sys.argv[5:]                # optional: scene clips without audio
scenes = json.load(open(scenes_json))
total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)

# silences from the audio track
log = subprocess.run(["ffmpeg", "-i", src, "-vn", "-af", "silencedetect=noise=-38dB:d=0.35", "-f", "null", "-"], capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)] + [total]
silences = [(a + MARGIN, b - MARGIN) for a, b in zip(starts, ends) if b - a > 2 * MARGIN + 0.1]
cards = [(a, a + d) for sid, a, d in scenes if sid in CARDS]

# speed per point: cards > silences > speech; build segments on a fine grid of breakpoints
pts = sorted({0.0, total, *[x for iv in silences + cards for x in iv if 0 < x < total]})
def speed_at(t):
    if any(a <= t < b for a, b in cards): return CARD
    if any(a <= t < b for a, b in silences): return SILENT
    return SPEECH
segs = []
for a, b in zip(pts, pts[1:]):
    s = speed_at((a + b) / 2)
    if segs and segs[-1][2] == s: segs[-1][1] = b
    else: segs.append([a, b, s])
segs = [x for x in segs if x[1] - x[0] > 0.02]

def warp(t):                                   # old time -> new time
    out = 0.0
    for a, b, s in segs:
        if t <= a: break
        out += (min(t, b) - a) / s
    return out

graph = []
for i, (a, b, s) in enumerate(segs):
    graph.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=(PTS-STARTPTS)/{s}[v{i}];")
    graph.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,atempo={s}[a{i}];")
graph.append("".join(f"[v{i}][a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[vc][ac];[vc]fps=30[vo]")
gfile = Path(dst).with_suffix(".filter.txt"); gfile.write_text("\n".join(graph))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-filter_complex_script", str(gfile), "-map", "[vo]", "-map", "[ac]", *ENC, dst], check=True)
gfile.unlink()

Path(scene_dir).mkdir(parents=True, exist_ok=True)
marks = []
for sid, a, d in scenes:
    na, nb = warp(a), warp(a + d)
    marks.append((sid, round(na, 2), round(nb - na, 2)))
    enc = [x for x in ENC if x not in ("-c:a", "aac", "-b:a", "96k", "-ac", "1")] + ["-an"] if MUTE else ENC
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{na:.3f}", "-t", f"{nb - na:.3f}", "-i", dst, *enc, f"{scene_dir}/{sid}.mp4"], check=True)
Path(scene_dir, "scenes.json").write_text(json.dumps(marks))
print(f"segments {len(segs)}  {total:.1f}s -> {warp(total):.1f}s")
