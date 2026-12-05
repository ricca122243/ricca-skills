#!/bin/bash
# Fast-cut ELUNA edit: each shot is retimed separately, joined with hard cuts, then grain + text overlays.
set -e
D=/tmp/claude-0/-home-user-ricca-skills/a5855b6d-443d-5cd5-b5e8-9b76ee4cc013/scratchpad/blender
OUT=${1:-$D/ELUNA-ad-v2.mp4}
mkdir -p $D/segs
# name first last playback_fps
SHOTS="A 1 83 18
G 481 527 12
B 85 167 18
C 169 275 24
E 361 419 18
F 421 479 18
D 277 323 12
H 529 577 10"
LIST=$D/segs/list.txt; : > $LIST
echo "$SHOTS" | while read N A B R; do
  mkdir -p $D/segs/$N; n=1
  for i in $(seq $A 2 $B); do cp $(printf "$D/frames/%04d.png" $i) $(printf "$D/segs/$N/%04d.png" $n); n=$((n+1)); done
  if [ "$R" -lt 24 ]; then VF="minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"; else VF=""; fi
  ffmpeg -nostdin -v error -y -framerate $R -i $D/segs/$N/%04d.png -vf "${VF}fps=24,$([ $N = H ] && echo 'tpad=stop_mode=clone:stop_duration=1.0,')scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -crf 8 -preset fast $D/segs/$N.mp4
  echo "file '$D/segs/$N.mp4'" >> $LIST
done
ffmpeg -v error -y -f concat -safe 0 -i $LIST -c copy $D/segs/cut.mp4
T=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $D/segs/cut.mp4)
ffmpeg -y -loglevel error -i $D/segs/cut.mp4 \
  -loop 1 -framerate 24 -t $T -i $D/ovl/o1.png -loop 1 -framerate 24 -t $T -i $D/ovl/o2.png \
  -loop 1 -framerate 24 -t $T -i $D/ovl/o3.png -loop 1 -framerate 24 -t $T -i $D/ovl/o4.png \
  -filter_complex "
  [0:v]noise=alls=5:allf=t,fade=t=in:st=0:d=0.4,format=rgba[bg];
  [1:v]format=rgba,fade=t=in:st=0.3:d=0.4:alpha=1,fade=t=out:st=3.6:d=0.4:alpha=1[a1];
  [2:v]format=rgba,fade=t=in:st=4.5:d=0.4:alpha=1,fade=t=out:st=6.3:d=0.35:alpha=1[a2];
  [3:v]format=rgba,fade=t=in:st=6.85:d=0.45:alpha=1,fade=t=out:st=8.55:d=0.35:alpha=1[a3];
  [4:v]format=rgba,fade=t=in:st=15.0:d=0.8:alpha=1[a4];
  [bg][a1]overlay[v1];[v1][a2]overlay[v2];[v2][a3]overlay[v3];[v3][a4]overlay,format=yuv420p[v]" \
  -map "[v]" -c:v libx264 -preset slow -crf 19 -maxrate 20M -bufsize 40M -pix_fmt yuv420p -movflags +faststart "$OUT"
echo "OK $OUT $T"
