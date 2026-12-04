#!/bin/bash
# Assemble ELUNA Blender frames (12 fps, every 2nd frame) into a 24 fps 1080x1920 video with text overlays.
set -e
D=/tmp/claude-0/-home-user-ricca-skills/a5855b6d-443d-5cd5-b5e8-9b76ee4cc013/scratchpad/blender
OUT=${1:-$D/ELUNA-ad.mp4}
mkdir -p $D/seq
# shot order: A(1-84) B(85-168) C(169-276) E(361-420) F(421-480) D(277-360)
n=1
for r in "1 168" "169 276" "361 420" "421 480" "277 360"; do
  set -- $r
  for i in $(seq $1 2 $2); do
    f=$(printf "$D/frames/%04d.png" $i)
    [ -f "$f" ] || { echo "missing $f"; exit 1; }
    cp "$f" $(printf "$D/seq/%04d.png" $n); n=$((n+1))
  done
done
ffmpeg -y -loglevel error \
  -framerate 12 -i $D/seq/%04d.png \
  -loop 1 -framerate 24 -t 20 -i $D/ovl/o1.png \
  -loop 1 -framerate 24 -t 20 -i $D/ovl/o2.png \
  -loop 1 -framerate 24 -t 20 -i $D/ovl/o3.png \
  -loop 1 -framerate 24 -t 20 -i $D/ovl/o4.png \
  -filter_complex "
  [0:v]minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:flags=lanczos,noise=alls=5:allf=t,fade=t=in:st=0:d=0.6,format=yuv420p,format=rgba[bg];
  [1:v]format=rgba,fade=t=in:st=0.5:d=0.6:alpha=1,fade=t=out:st=3.0:d=0.5:alpha=1[a1];
  [2:v]format=rgba,fade=t=in:st=4.0:d=0.6:alpha=1,fade=t=out:st=6.6:d=0.5:alpha=1[a2];
  [3:v]format=rgba,fade=t=in:st=8.4:d=0.8:alpha=1,fade=t=out:st=10.9:d=0.5:alpha=1[a3];
  [4:v]format=rgba,fade=t=in:st=16.9:d=0.8:alpha=1[a4];
  [bg][a1]overlay=0:0[v1];[v1][a2]overlay=0:0[v2];[v2][a3]overlay=0:0[v3];[v3][a4]overlay=0:0,format=yuv420p[v]" \
  -map "[v]" -t 20 -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart "$OUT"
echo "OK $OUT"
