#!/bin/bash
# compress.sh <in.mp4> [out.mp4] [crf]   -> H.264 + AAC with fast start. CRF 26 keeps UI text readable (~84 MB -> ~24 MB
# for 3.5 min). For a hard size limit use MAXMB=<MB> instead: two-pass at the bitrate that fits.
set -e
IN=$1; OUT=${2:-${IN%.mp4}_small.mp4}; CRF=${3:-26}
if [ -n "$MAXMB" ]; then
  D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
  VB=$(python3 -c "print(int(($MAXMB*8*1024*0.96/$D - 128)))")k
  ffmpeg -loglevel error -y -i "$IN" -c:v libx264 -preset slow -b:v $VB -pass 1 -an -f mp4 /dev/null
  ffmpeg -loglevel error -y -i "$IN" -c:v libx264 -preset slow -b:v $VB -pass 2 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "$OUT"
  rm -f ffmpeg2pass-0.log*
else
  ffmpeg -loglevel error -y -i "$IN" -c:v libx264 -preset slow -crf $CRF -tune stillimage -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "$OUT"
fi
ls -la "$OUT"
