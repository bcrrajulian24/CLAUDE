#!/usr/bin/env bash
# Uso: scripts/finalize.sh <render.mp4> <salida.mp4>
# Lleva el audio a ~-14 LUFS (estándar Instagram) y deja el video listo para subir.
# loudnorm en una pasada se quedaba en ~-17 LUFS cuando los SFX tienen picos altos (reel06): ahora se mide,
# se aplica la ganancia que falta (+2.5 dB por el limitador) y un limitador a -2.5 dB (el AAC sube los picos ~1 dB).
set -e
I=$(ffmpeg -nostats -i "$1" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14 - ($I) + 2.5, 2))")
echo "voz+música: $I LUFS -> ganancia ${G} dB"
ffmpeg -v error -y -i "$1" -c:v copy -af "volume=${G}dB,alimiter=limit=0.75:attack=2:release=60:level=false" \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$2"
ffmpeg -nostats -i "$2" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
