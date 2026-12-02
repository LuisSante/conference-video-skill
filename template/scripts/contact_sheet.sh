#!/bin/bash
# contact_sheet.sh <clip.mp4> <out.png> [start_s] [every_s]  -> 4x3 grid of frames of a take, to check it before composing
set -e
ffmpeg -loglevel error -y -ss "${3:-0}" -i "$1" -vf "fps=1/${4:-3},scale=640:-1,tile=4x3" -frames:v 1 "$2" && echo "$2"
