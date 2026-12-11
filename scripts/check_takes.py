"""Verifica que no queden frases repetidas ni falsos arranques en los tramos elegidos.

Uso: python3 -I scripts/check_takes.py <job>   (antes de render_cut.py)
Transcribe CADA tramo de plan.segments por separado (modelo medium, sin VAD ni contexto) y lo imprime.
Whisper sobre el audio ya unido "esconde" las repeticiones (las fusiona), por eso hay que mirar tramo por tramo:
un tramo que termina en "..." o que empieza igual que el siguiente es una toma a descartar.
"""
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
job = sys.argv[1]
p = json.load(open(os.path.join(ROOT, "jobs", job, "plan.json")))["plan"]
segs = p.get("source_segments") or p["segments"]
raw = os.path.join(ROOT, "remotion-editor", "public", "jobs", job, "raw.mp4")
m = WhisperModel("medium", device="cpu", compute_type="int8")
prev = ""
for s in segs:
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s["src"]), "-t", str(s["dur"]), "-i", raw, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    r, _ = m.transcribe(np.frombuffer(pcm, np.float32), language="es", vad_filter=False, temperature=0, condition_on_previous_text=False)
    txt = " ".join(x.text.strip() for x in r)
    flag = ""
    if txt.endswith("...") or len(txt.split()) <= 2:
        flag = "  <-- ¿toma cortada / fragmento suelto?"
    w1, w0 = txt.lower().split()[:3], prev.lower().split()[:3]
    if w1 and w1 == w0:
        flag += "  <-- ¡empieza igual que el tramo anterior!"
    print(f"{s['src']:7.2f} +{s['dur']:5.2f} | {txt}{flag}")
    prev = txt
