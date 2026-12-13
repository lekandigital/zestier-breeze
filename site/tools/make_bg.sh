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
# 5) Apple Aerial screensavers from the Apple TV and the Mac (footage by Apple), none of them space. Columns: name, start (s), speed-up, left edge of the 3:2 crop, file.
#    Each is read straight from Apple's server, sped up, and crossfaded into a 6 s loop: out/<name>.webm, .mp4 and .jpg.
#    Apple's server uses Apple's own root certificate: export "Apple Root CA" from a Mac's keychain as src-aerial/apple-root.pem.
#    The loops stay out of this repo (site/.gitignore).
if [ -f src-aerial/apple-root.pem ]; then
  while read -r n ss sp x f; do
    [ -f "out/$n.mp4" ] && continue
    ffmpeg -nostdin -v error -y -tls_verify 1 -ca_file src-aerial/apple-root.pem -ss "$ss" -t $((7 * sp + 1)) -i "https://sylvan.apple.com/$f" -an -filter_complex \
      "[0:v]setpts=(PTS-STARTPTS)/$sp,fps=24,trim=0:7,scale=1920:1080:flags=lanczos,crop=1620:1080:$x:0,scale=1536:1024:flags=lanczos,format=yuv420p,split[a][b];[a]trim=0:1,setpts=PTS-STARTPTS[head];[b]trim=1:7,setpts=PTS-STARTPTS[body];[body][head]xfade=transition=fade:duration=1:offset=5[v]" \
      -map "[v]" -c:v libx264 -crf 12 -preset fast "work-$n.mp4"
    ffmpeg -nostdin -v error -y -i "work-$n.mp4" -c:v libvpx-vp9 -b:v 0 -crf 36 -row-mt 1 -g 12 -deadline good -cpu-used 2 "out/$n.webm"
    ffmpeg -nostdin -v error -y -i "work-$n.mp4" -vf "select=eq(n\,72),scale=480:-2" -frames:v 1 -q:v 4 "out/$n.jpg"
    ffmpeg -nostdin -v error -y -i "work-$n.mp4" -c:v libx264 -crf 27 -preset slow -g 12 -pix_fmt yuv420p -movflags +faststart "out/$n.mp4"
    rm "work-$n.mp4"
  done <<'LIST'
hawaii 180 4 60 Videos/comp_H007_C003_PS_v01_SDR_PS_20180925_SDR_2K_AVC.mov
coral 14 3 150 Videos/PA_A004_C003_SDR_20190719_SDR_2K_AVC.mov
dolphins 70 2 150 Videos/DL_B002_C011_SDR_20191122_SDR_2K_AVC.mov
jellies 62 2 150 Videos/PA_A010_C007_SDR_20190717_SDR_2K_AVC.mov
greenland 190 4 60 Videos/comp_GL_G002_C002_PSNK_v03_SDR_PS_20180925_SDR_2K_AVC.mov
dunes 95 4 150 Videos/comp_LW_L001_C003__PSNK_DENOISE_v04_SDR_PS_FINAL_20180803_SDR_2K_AVC.mov
canyon 70 4 150 Videos/G010_C026_UHD_SDR_v02_2K_AVC.mov
hongkong 385 5 120 Videos/comp_HK_H004_C008_PSNK_v19_SDR_PS_20180914_SDR_2K_AVC.mov
dubai 115 4 100 Videos/comp_DB_D011_C010_PSNK_DENOISE_v19_SDR_PS_20180914_SDR_2K_AVC.mov
capsules-pink 2 3 150 itunes-assets/Aerials116/v4/cb/5b/50/cb5b5035-6701-619f-9065-3d7d0e5fbef4/Pink_Comp_2x_Crop_v0041_4xFRC_sdr_4k_rate10000_240p_t3524_grover74_tsa.mov
capsules-lime 2 3 150 itunes-assets/Aerials116/v4/cb/5b/50/cb5b5035-6701-619f-9065-3d7d0e5fbef4/Yellow_Comp_2x_Crop_v0041_4xFRC_sdr_4k_rate10000_240p_t3524_grover74_tsa.mov
capsules-purple 2 3 150 itunes-assets/Aerials116/v4/cb/5b/50/cb5b5035-6701-619f-9065-3d7d0e5fbef4/Silver_Comp_2x_Crop_v0041_4xFRC_sdr_4k_rate10000_240p_t3524_grover74_tsa.mov
tea 150 3 150 itunes-assets/Aerials116/v4/cb/5b/50/cb5b5035-6701-619f-9065-3d7d0e5fbef4/SDR_ann0040_flamecomp_v0006.00789786_sdr_4k_rate16000_240p_t2160_grover74_tsa.mov
goa 180 4 150 itunes-assets/Aerials116/v4/cb/5b/50/cb5b5035-6701-619f-9065-3d7d0e5fbef4/SDR_ann0060_flamecomp_v0003.00815886_FRC_sdr_4k_rate12000_240p_t2160_grover74_tsa.mov
iceland 100 4 150 Videos/I003_C008_SDR_2K_AVC.mov
snow 50 4 150 Videos/Y009_C015_SDR_2K_AVC.mov
redcoral 135 1 150 Videos/RS_A008_C010_SDR_20191218_SDR_2K_AVC.mov
sunset 75 4 150 Videos/comp_H012_C009_PS_v01_SDR_PS_20180925_SDR_2K_AVC.mov
freeway 30 4 150 Videos/comp_DB_D008_C010_PSNK_v21_SDR_PS_20180914_F0F16157_SDR_2K_AVC.mov
bridge 100 3 150 Videos/comp_A006_C003_1219EE_CC_v01_SDR_PS_FINAL_20180709_SDR_2K_AVC.mov
rays 60 2 150 Videos/MEX_A006_C008_SDR_20190923_SDR_2K_AVC.mov
newyork 62 3 150 Videos/comp_N013_C004_PS_v01_SDR_PS_20180925_F1970F7193_SDR_2K_AVC.mov
LIST
fi
# 6) Test backgrounds made for this page: bold shapes, stripes, rings, text, rainbow, neon, white, colour tiles
python3 -I "$(dirname "$0")/patterns.py" out
