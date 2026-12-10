#!/bin/bash
# Builds the moving backgrounds: 6 s seamless loops at 1536x1024, 24 fps.
set -e
cd "$(dirname "$0")"
mkdir -p out
# 1) NASA "Earth Views from the ISS - No Music" (NHQ_2020_1221, public domain): 28:00 + 56 s, 8x speed, 3:2 crop, 1 s crossfade loop
ffmpeg -v error -y -ss 1680 -t 56 -i src/nasa-earth-views.mp4 -an \
  -vf "setpts=PTS/8,fps=24,crop=1020:680:130:40,scale=1536:1024:flags=lanczos,format=yuv420p" -c:v libx264 -crf 16 -preset slow work-earth-7s.mp4
ffmpeg -v error -y -i work-earth-7s.mp4 -filter_complex \
  "[0:v]split[a][b];[a]trim=0:1,setpts=PTS-STARTPTS[head];[b]trim=1:7,setpts=PTS-STARTPTS[body];[body][head]xfade=transition=fade:duration=1:offset=5[v]" \
  -map "[v]" -c:v libx264 -crf 25 -preset slow -g 12 -pix_fmt yuv420p -movflags +faststart out/earth.mp4
# 2) Moving checkerboard: the benchmark checkerboard (24 px squares, grey 62 and 213), scrolling diagonally 48 px (one period) per loop
python3 - <<'PY'
import numpy as np, subprocess
W,H,N,S=1536,1024,144,24
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","gray","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-crf","18","-preset","slow","-g","12","-pix_fmt","yuv420p","-movflags","+faststart","out/checker.mp4"],stdin=subprocess.PIPE)
y,x=np.mgrid[0:H,0:W]
for i in range(N):
    o=48*i/N
    f=((((x+o)//S).astype(int)+((y+o)//S).astype(int))%2)
    p.stdin.write(np.where(f==0,213,62).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
PY
ls -la out
# 3) Aero bubbles: Blender Cycles (bubbles.py) over the benchmark wallpaper, 144 PNG frames in frames-bubbles/
ffmpeg -v error -y -framerate 24 -i frames-bubbles/f_%04d.png -c:v libx264 -crf 25 -preset slow -g 12 -pix_fmt yuv420p -movflags +faststart out/bubbles.mp4
# 4) WebM (VP9) copies of all three, for browsers without H.264 (Chromium builds) and for smaller downloads
for n in earth checker bubbles; do
  ffmpeg -v error -y -i out/$n.mp4 -c:v libvpx-vp9 -b:v 0 -crf 34 -row-mt 1 -g 12 -deadline good -cpu-used 2 -an out/$n.webm
done
ls -la out
