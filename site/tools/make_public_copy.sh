#!/bin/bash
# Makes the public copy of the site from a full build, small enough for Vercel's 100 MB limit, without touching any page:
# loops re-encoded smaller and MP4 only, moving previews only for Hawaii and for the every-background page, files the pages never load left out,
# and each file that several pages share stored once in /_s/ with a rewrite from every place a page asks for it.
set -e
W=$(cd "$1" && pwd); D=$2; C=${3:-$W.loops}  # usage: make_public_copy.sh <full build> <public copy> [folder to keep the smaller loops in]
mkdir -p $C
for f in $W/bg/*.mp4; do n=$(basename $f); [ -s $C/$n ] || ffmpeg -v error -y -i $f -an -c:v libx264 -preset slow -crf ${CRF:-34} -pix_fmt yuv420p -movflags +faststart -threads 8 $C/$n; done
rm -rf $D; cp -al $W $D; cd $D
rm -f bg/*.webm; for f in $C/*.mp4; do rm -f bg/$(basename $f); cp $f bg/; done
find previews -name '*.webm' -delete
for d in previews/*/; do b=$(basename $d); [ "$b" = hawaii ] || [ "$b" = original ] || find $d -type f ! -name 'o-astra-p2.*' -delete; done
rm -rf o/player-astra-p1/assets o/player-astra-p1/src o/o-astra-p2/src o/o-astra-p2/build.mjs o/o-astra-p2/package.json o/o-astra-p2/package-lock.json o/player-astra-p2/package.json o/player-astra-p2/package-lock.json o/o-agy13-p2/refs o/o-agy13-p2/screenshots o/o-agy13-p2/package.json
python3 - <<'PY'
import os, hashlib, json, re, shutil, collections
by = collections.defaultdict(list)
for dp, _, fs in os.walk('o'):
    for f in fs:
        p = os.path.join(dp, f); by[hashlib.sha1(open(p, 'rb').read()).hexdigest()].append(p)
os.makedirs('_s', exist_ok=True); rules = []
for h, ps in by.items():
    ps = [p for p in ps if os.path.basename(p) != 'index.html']  # a page's own file stays put, so its folder address works
    if len(ps) < 2: continue
    ext = os.path.splitext(ps[0])[1].lower(); dst = f'_s/{h[:16]}{ext}'
    shutil.copy2(ps[0], dst)
    for p in ps:
        os.remove(p); rules.append({'source': '/' + re.sub(r'([()+*?:])', r'\\\1', p), 'destination': '/' + dst})
v = json.load(open('vercel.json')); v['rewrites'] = rules + v['rewrites']; json.dump(v, open('vercel.json', 'w'), indent=1)
print(len(rules), 'rewrites for', sum(len(p) > 1 for p in by.values()), 'shared files')
PY
du -sh --apparent-size . o _s bg previews shots ref | tr '\n' ' '; echo; find . -type f | wc -l
