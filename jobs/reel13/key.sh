#!/usr/bin/env bash
# Corte unido y sincronizado -> x1.2 + chroma key -> cut_keyed.webm. Uso: bash jobs/reel13/key.sh (desde la raíz; antes: mv parts/cut.mov parts/cut_x1.mov)
set -e
P=jobs/reel13/parts; OUT=remotion-editor/public/jobs/reel13
ffmpeg -v error -y -i $P/cut_x1.mov -i $P/voz_sync.wav -map 0:v -map 1:a -vf "setpts=PTS/1.2,fps=30" -af atempo=1.2 -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p -c:a pcm_s16le $P/cut.mov
ffmpeg -v error -y -i $P/cut.mov -filter_complex "[0:v]chromakey=0x00A340:0.13:0.05,despill=type=green:mix=0.6:expand=0.1,format=yuva420p[v]" -map "[v]" -map 0:a \
  -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 6M -deadline realtime -cpu-used 6 -row-mt 1 -auto-alt-ref 0 -c:a libopus -b:a 160k $OUT/cut_keyed.webm
