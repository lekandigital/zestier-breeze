#!/bin/bash
set -e
cd "$(dirname "$0")"
ffmpeg -loglevel error -y -f lavfi -i 'testsrc2=size=640x360:rate=25:duration=4' -vf 'hue=H=2*PI*t/4' -an -c:v libvpx-vp9 -b:v 0 -crf 34 -threads 5 -speed 5 moving.webm
ffmpeg -loglevel error -y -f lavfi -i 'testsrc=size=800x480:rate=1' -frames:v 1 -threads 1 colorful.png
