#!/usr/bin/env bash
# Rehace los videos cortados de los 9 reels (no están en git) SIN tocar los subtítulos ni los planes aprobados.
# Uso: jobs/trials/recut.sh 01 02 ...   (reel05/08 leen el crudo de duo.json; U = carpeta de subidas)
set -e
cd "$(dirname "$0")/../.."
U=${U:-/mnt/project-files/uploads/hearth}
for n in "$@"; do
  j=reel$n; pub=remotion-editor/public/jobs/$j; mkdir -p $pub
  cp jobs/$j/plan.json /tmp/w/plan_$n.json
  size=1080:1920; key=""
  case $n in
    01) src=jobs/$j/crudo.mp4; key=0x00A542;;
    02) src=jobs/$j/crudo.mp4; key=0x00A33F;;
    03|04) src=jobs/$j/crudo.mp4; key=0x0CBC43;;
    06) src=$(ls $U/8fb9274f*); size=1920:1080;;
    07) src=$(ls $U/34a8b1db*);;
    09) src=$(ls $U/cfc85a1e*);;
  esac
  if [ $n != 05 ] && [ $n != 08 ]; then
    ffmpeg -v error -y -i $src -vf "scale=$size:force_original_aspect_ratio=increase,crop=$size,fps=30" -c:v libx264 -preset veryfast -crf 18 \
      -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 $pub/raw.mp4
    if [ $n != 09 ]; then
      python3 -I - $j <<'P'
import json,sys
f=f"jobs/{sys.argv[1]}/plan.json";P=json.load(open(f));p=P["plan"];p["segments"]=p["source_segments"];p["words"]=[];json.dump(P,open(f,"w"))
P
      python3 -I scripts/render_cut.py $j ${key:+--key $key}
      if [ $n = 06 ]; then
        ffmpeg -v error -y -i jobs/$j/parts/cut.mov -vf "setpts=PTS/1.2,fps=30" -af atempo=1.2 -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k $pub/cut.mp4
      fi
    fi
  else
    if [ $n = 05 ]; then cp "/mnt/project-files/Proyecto Reel pantalla dividida.mp4" /tmp/w/in5.mp4; fi
    [ -f /tmp/w/in.mp4 ] || cp $U/66f7470c* /tmp/w/in.mp4
    python3 -I scripts/compose_duo.py $j
  fi
  cp /tmp/w/plan_$n.json jobs/$j/plan.json
  for v in $pub/cut*; do [ -f $v ] && echo "$j $(ffprobe -v error -show_entries format=duration -of csv=p=0 $v)"; done
done
