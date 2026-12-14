"""Transcribe el audio YA CORTADO (jobs/<job>/parts/cut.mov) palabra por palabra -> plan.words.

Uso: python3 -I scripts/words_from_cut.py <job>
Más exacto que remapear la transcripción del crudo: en el crudo whisper fusiona tomas repetidas y corre los tiempos.
Correcciones de palabras: "fix" en jobs/<job>/keep.json ({"mal": "bien"}, se compara sin puntuación).
"""
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
job = sys.argv[1]
J = os.path.join(ROOT, "jobs", job)
fix = json.load(open(os.path.join(J, "keep.json"))).get("fix", {})
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(J, "parts", "cut.mov"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
m = WhisperModel("medium", device="cpu", compute_type="int8")
r, _ = m.transcribe(np.frombuffer(pcm, np.float32), language="es", word_timestamps=True, beam_size=5)
words = []
for seg in r:
    for w in seg.words:
        t = w.word.strip()
        core = t.strip(",.?!")
        if core in fix:
            t = t.replace(core, fix[core])
        words.append({"w": t, "s": round(w.start, 3), "e": round(w.end, 3)})
P = json.load(open(os.path.join(J, "plan.json")))
P["plan"]["words"] = words
json.dump(P, open(os.path.join(J, "plan.json"), "w"), ensure_ascii=False, indent=1)
open(os.path.join(J, "cut_transcript.txt"), "w").write(" ".join(w["w"] for w in words) + "\n")
print(" ".join(w["w"] for w in words))
