"""Aplica las tomas elegidas a mano (jobs/<job>/keep.json) + recorta silencios internos -> plan.segments.

keep.json: {"keep": [[ini, fin], ...] (segundos del crudo), "maxgap": 0.30}
Elegir los tramos leyendo jobs/<job>/chunks.txt (scripts/chunk_takes.py): quedarse con la ÚLTIMA toma completa
de cada frase y cortar los falsos arranques. Después: render_cut.py -> words_from_cut.py -> check_takes.py.
"""
import json, os, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
job = sys.argv[1]
J = os.path.join(ROOT, "jobs", job)
K = json.load(open(os.path.join(J, "keep.json")))
RAW = os.path.join(ROOT, "remotion-editor", "public", "jobs", job, "raw.mp4")
MAXGAP, KEEPGAP = K.get("maxgap", 0.30), 0.12

pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", RAW, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.float32)
db = np.array([20 * np.log10(np.sqrt(np.mean(a[i:i + 320] ** 2)) + 1e-9) for i in range(0, len(a) - 320, 160)])
voiced = db > (np.percentile(db, 95) - 30)

segs = []
for k0, k1 in K["keep"]:
    i0, i1 = int(k0 * 100), min(int(k1 * 100), len(voiced) - 1)
    idx = np.where(voiced[i0:i1])[0]
    if not len(idx):
        continue
    s, e = i0 + idx[0], i0 + idx[-1]
    cur, j = s, s
    while j <= e:
        if not voiced[j]:
            g0 = j
            while j <= e and not voiced[j]:
                j += 1
            if (j - g0) / 100 > MAXGAP:
                segs.append([cur / 100 - 0.05, g0 / 100 + KEEPGAP / 2])
                cur = j - int(KEEPGAP * 50)
        j += 1
    segs.append([cur / 100 - 0.05, e / 100 + 0.12])
# no pasarse de los bordes elegidos a mano (cortes en medio de una frase)
segs = [[round(max(s, k0), 3), round(min(e, k1), 3)] for s, e in segs for k0, k1 in K["keep"] if k0 - 0.2 <= s <= k1]
P = json.load(open(os.path.join(J, "plan.json")))
P["plan"]["segments"] = [{"src": s, "dur": round(e - s, 3)} for s, e in segs]
P["plan"]["words"] = []
for k in ("source_segments", "seg_bounds"):
    P["plan"].pop(k, None)
P["plan"]["video"] = f"jobs/{job}/raw.mp4"
json.dump(P, open(os.path.join(J, "plan.json"), "w"), ensure_ascii=False, indent=1)
print("duración final:", round(sum(e - s for s, e in segs), 2), "segmentos:", len(segs))
