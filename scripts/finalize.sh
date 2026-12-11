#!/usr/bin/env bash
# Uso: scripts/finalize.sh <render.mp4> <salida.mp4>
# Normaliza el audio a -14 LUFS (estándar Instagram) y deja el video listo para subir.
set -e
ffmpeg -v error -y -i "$1" -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$2"
ffmpeg -hide_banner -i "$2" -af ebur128 -f null - 2>&1 | grep " I:" | tail -1
