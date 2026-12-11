"""Construye segmentos + palabras del plan a partir de tomas elegidas a mano.

Uso: python3 -I scripts/build_cut.py jobs/<job>/cut.json
cut.json = {
  "transcript": "jobs/<job>/transcript_medium.json",   # palabras con tiempos (crudo)
  "audio": "remotion-editor/public/jobs/<job>/raw.mp4",
  "keep": [[ini, fin], ...],          # tramos del crudo a conservar (segundos)
  "drop_words": [[ini, fin], ...],    # opcional: palabras a eliminar dentro de los tramos (muletillas)
  "fix": {"t": "texto"}               # opcional: corrige la palabra que empieza en t (2 decimales); "" la borra
  "gap": 0.25, "pad": 0.06
}
Escribe plan.segments y plan.words en jobs/<job>/plan.json (conserva el resto del plan).
"""
import json, os, subprocess, sys
import numpy as np

cfg_path = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(ROOT, cfg_path)))
jobdir = os.path.dirname(os.path.join(ROOT, cfg_path))
words = json.load(open(os.path.join(ROOT, cfg["transcript"])))
gap, pad = cfg.get("gap", 0.25), cfg.get("pad", 0.06)
fix = cfg.get("fix", {})

pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, cfg["audio"]), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.float32)
hop = 160  # 10 ms
rms = np.array([np.sqrt(np.mean(a[i:i + 320] ** 2)) for i in range(0, len(a) - 320, hop)])
db = 20 * np.log10(rms + 1e-9)
thr = np.percentile(db, 95) - 32  # umbral de voz relativo


def voiced(t):
    i = int(t * 100)
    return 0 <= i < len(db) and db[i] > thr


def trim(s, e):
    # recorta silencio al inicio/fin del tramo
    while s < e - 0.05 and not voiced(s):
        s += 0.01
    while e > s + 0.05 and not voiced(e):
        e -= 0.01
    return s, e


def dropped(w):
    return any(d0 <= w["s"] < d1 for d0, d1 in cfg.get("drop_words", []))


segments, out, t = [], [], 0.0
for k0, k1 in cfg["keep"]:
    ws = [w for w in words if k0 <= w["s"] < k1 and not dropped(w)]
    if not ws:
        continue
    # agrupar en regiones dentro del tramo
    regions = []
    for w in ws:
        s, e = w["s"], min(w["e"], w["s"] + 0.9)
        if regions and s - regions[-1][1] < gap:
            regions[-1][1] = max(regions[-1][1], e)
            regions[-1][2].append(w)
        else:
            regions.append([s, e, [w]])
    for s, e, rw in regions:
        s, e = trim(max(k0, s - 0.1), min(k1, e + 0.25))
        s, e = max(k0, s - pad), min(k1, e + pad)
        if segments:  # nunca solapar con el segmento anterior (evita sílabas repetidas)
            prev_end = segments[-1]["src"] + segments[-1]["dur"]
            if s < prev_end and s > segments[-1]["src"]:
                s = prev_end
        segments.append({"src": round(s, 3), "dur": round(e - s, 3)})
        for w in rw:
            key = f"{w['s']:.2f}"
            txt = fix.get(key, w["w"].strip())
            if txt == "":
                continue
            ws_, we_ = max(w["s"], s), min(w["e"], e)
            out.append({"w": txt, "s": round(ws_ - s + t, 3), "e": round(max(we_, ws_ + 0.05) - s + t, 3)})
        t += e - s

plan_path = os.path.join(jobdir, "plan.json")
p = json.load(open(plan_path))
p["plan"]["segments"], p["plan"]["words"] = segments, out
json.dump(p, open(plan_path, "w"), ensure_ascii=False, indent=1)
open(os.path.join(jobdir, "edit.txt"), "w").write(" ".join(w["w"] for w in out))
print(f"duración final: {t:.2f}s  segmentos: {len(segments)}  palabras: {len(out)}")
