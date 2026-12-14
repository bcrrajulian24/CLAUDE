"""Transcribe el crudo POR TRAMOS (separados por silencios) para ver todas las tomas, incluidas las repetidas.

Uso: python3 -I scripts/chunk_takes.py <job> [--gap 0.25] [--model medium]
Whisper sobre el crudo entero fusiona las tomas repetidas y los falsos arranques (no aparecen en transcript.txt).
Este script corta el audio en cada silencio > gap, transcribe cada tramo solo (sin VAD ni contexto) y escribe
jobs/<job>/chunks.txt: "inicio-fin | texto". Con eso se eligen los tramos KEEP de cut.py (última toma completa).
"""
import argparse, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("job")
ap.add_argument("--gap", type=float, default=0.25)
ap.add_argument("--model", default="medium")
a = ap.parse_args()
raw = os.path.join(ROOT, "remotion-editor", "public", "jobs", a.job, "raw.mp4")
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", raw, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(pcm, np.float32)
db = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 320] ** 2)) + 1e-9) for i in range(0, len(x) - 320, 160)])
voiced = db > (np.percentile(db, 95) - 30)
# tramos con voz separados por silencios > gap
chunks, s, last = [], None, None
for i, v in enumerate(voiced):
    if v:
        if s is None:
            s = i
        elif (i - last) / 100 > a.gap:
            chunks.append((s, last)); s = i
        last = i
if s is not None:
    chunks.append((s, last))
chunks = [(c0 / 100, c1 / 100) for c0, c1 in chunks if (c1 - c0) > 8]
m = WhisperModel(a.model, device="cpu", compute_type="int8")
out = []
for c0, c1 in chunks:
    seg = x[int(max(0, c0 - 0.08) * 16000):int((c1 + 0.12) * 16000)]
    r, _ = m.transcribe(seg, language="es", vad_filter=False, temperature=0, condition_on_previous_text=False, beam_size=5)
    txt = " ".join(t.text.strip() for t in r)
    line = f"{c0:7.2f}-{c1:7.2f} | {txt}"
    print(line, flush=True)
    out.append(line)
open(os.path.join(ROOT, "jobs", a.job, "chunks.txt"), "w").write("\n".join(out) + "\n")
