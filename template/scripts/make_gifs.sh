#!/bin/bash
# make_gifs.sh <scenes_dir> <out_base>  ->  <out_base>_loop/*.gif (infinite loop) and <out_base>_once/*.gif (play once, stop on last frame)
# Two-pass palette per clip for clean colours; 960 px wide, 12 fps.
set -e
IN=${1:-renders/scenes_clean}; OUT=${2:-renders/gifs}
FPS=${FPS:-12}; W=${W:-960}
mkdir -p "${OUT}_loop" "${OUT}_once"
for f in "$IN"/*.mp4; do
  n=$(basename "$f" .mp4)
  ffmpeg -loglevel error -y -i "$f" -vf "fps=$FPS,scale=$W:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -loop 0 "${OUT}_loop/$n.gif"
  ffmpeg -loglevel error -y -i "${OUT}_loop/$n.gif" -c copy -loop -1 "${OUT}_once/$n.gif" 2>/dev/null \
    || ffmpeg -loglevel error -y -i "$f" -vf "fps=$FPS,scale=$W:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -loop -1 "${OUT}_once/$n.gif"
  echo "$n $(du -h "${OUT}_loop/$n.gif" | cut -f1)"
done
