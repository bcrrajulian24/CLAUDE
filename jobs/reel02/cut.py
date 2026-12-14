"""reel02: tomas elegidas a mano (última toma completa de cada frase) + recorte de silencios internos.
Uso: python3 -I jobs/reel02/cut.py  -> escribe plan.segments/plan.words en jobs/reel02/plan.json y imprime el guion con tiempos finales."""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
J = os.path.join(ROOT, "jobs", "reel02")
RAW = os.path.join(ROOT, "remotion-editor", "public", "jobs", "reel02", "raw.mp4")
KEEP = [  # segundos del crudo
    (0.0, 17.98),     # gancho + error + exceso de proteína
    (21.9, 32.45),    # "cada gramo de proteína extra..." (fuera el falso arranque "cada caloría..." y el "cada" suelto de 21.3)
    (41.45, 47.3),    # 2da toma "lo primero que vas a notar..."
    (52.6, 60.2),     # grasas + "desayunos como este"
    (79.3, 85.0),     # SOLO la última toma "Pasarte de entre 1,2 y 1,6..." (la de 77.3 se cortaba a la mitad y repetía la frase)
    (90.6, 96.35),    # 2da toma "realmente tu cuerpo va a terminar..."
    (106.15, 112.7),  # 2da toma "sin embargo, la glucosa..."
    (115.2, 119.3),   # CTA (2da toma)
]
FIX = {"Comenta": "Comentá", "querás": "querés", "Carbo": "CARBO", "kg": "kilogramo"}
MAXGAP, KEEPGAP = 0.30, 0.12

pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", RAW, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.float32)
db = np.array([20 * np.log10(np.sqrt(np.mean(a[i:i + 320] ** 2)) + 1e-9) for i in range(0, len(a) - 320, 160)])
voiced = db > (np.percentile(db, 95) - 30)

segs = []
for k0, k1 in KEEP:
    i0, i1 = int(k0 * 100), min(int(k1 * 100), len(voiced) - 1)
    v = voiced[i0:i1]
    idx = np.where(v)[0]
    if not len(idx):
        continue
    s, e = i0 + idx[0], i0 + idx[-1]
    # dividir en silencios internos largos
    cur = s
    j = s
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
segs = [[max(0, round(s, 3)), round(e, 3)] for s, e in segs]

words = json.load(open(os.path.join(J, "transcript.json")))
out, t, offs = [], 0.0, []
for s, e in segs:
    offs.append((s, e, t))
    t += e - s
def remap(x):
    for s, e, o in offs:
        if s - 0.05 <= x <= e + 0.05:
            return round(o + min(max(x, s), e) - s, 3)
    return None
for w in words:
    ts = remap(w["s"])
    if ts is None:
        continue
    txt = w["w"].strip()
    txt = FIX.get(txt.strip(",."), txt)
    out.append({"w": txt, "s": ts, "e": remap(w["e"]) or ts + 0.2})
P = json.load(open(os.path.join(J, "plan.json")))
P["plan"]["segments"] = [{"src": s, "dur": round(e - s, 3)} for s, e in segs]
P["plan"]["words"] = out
for k in ("source_segments", "seg_bounds"):
    P["plan"].pop(k, None)
P["plan"]["video"] = "jobs/reel02/raw.mp4"
json.dump(P, open(os.path.join(J, "plan.json"), "w"), ensure_ascii=False, indent=1)
print("duración final:", round(t, 2), "segmentos:", len(segs))
line, t0 = "", None
for w in out:
    t0 = w["s"] if t0 is None else t0
    line += " " + w["w"]
    if w["w"][-1] in ".?!,":
        print(f"{t0:6.2f}{line}"); line, t0 = "", None
print(line)
