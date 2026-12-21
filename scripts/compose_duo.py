"""F13 pantalla dividida (BIEN / MAL): arma el video de dos personajes lado a lado a partir del crudo.

Uso: python3 -I scripts/compose_duo.py <job>
Lee jobs/<job>/duo.json:
  {
    "source": "ruta al crudo ORIGINAL (sin recortar)",
    "switch": 221.55,                 # segundo del crudo donde termina el personaje A y empieza el B
    "A": {"crop": [x, y, w, h], "side": "left",  "idle": [[ini, fin], ...]},   # p.ej. FLACO (izq.)
    "B": {"crop": [x, y, w, h], "side": "right", "idle": [[ini, fin], ...]}    # p.ej. AUMENTA (der.)
  }
  crop: zona del crudo donde está cada personaje (relación 540:1920 = 0.28125).
  idle: tramos del crudo donde ese personaje está quieto en silencio (escuchando) -> se usan
        en su mitad mientras habla el otro (sin audio).
Opcional: "speed": 1.2, "idle_per_turn": true (un tramo idle por turno, en orden).
y plan.segments (de cut_keep.py; src = segundos del crudo). Cada segmento habla A si src < switch, si no B.
Salida: jobs/<job>/parts/cut.mov (1080x1920 + audio del que habla), public/jobs/<job>/cut.mp4,
plan.video -> cut.mp4, plan.segments = [un tramo], plan.source_segments, plan.seg_bounds y plan.turns
([{at, who: "A"|"B"}], para ubicar subtítulos y gráficos).
Después: words_from_cut.py <job> (subtítulos sobre el audio ya cortado).
"""
import json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
job = sys.argv[1]
J = os.path.join(ROOT, "jobs", job)
PUB = os.path.join(ROOT, "remotion-editor", "public", "jobs", job)
D = json.load(open(os.path.join(J, "duo.json")))
P = json.load(open(os.path.join(J, "plan.json")))
p = P["plan"]
segs = p.get("source_segments") or p["segments"]
SRC = D["source"]
parts = os.path.join(J, "parts")
shutil.rmtree(parts, ignore_errors=True)
os.makedirs(parts)


class Idle:
    """Recorre los tramos 'idle' de un personaje en orden (vuelve a empezar si se acaban)."""

    def __init__(self, ranges):
        self.r, self.i, self.t = ranges, 0, ranges[0][0]

    def next_range(self):
        if self.t > self.r[self.i][0]:
            self.i = (self.i + 1) % len(self.r)
            self.t = self.r[self.i][0]

    def take(self, dur):
        out = []
        while dur > 1e-3:
            a, b = self.r[self.i]
            n = min(dur, b - self.t)
            if n > 0.05:
                out.append((self.t, n))
                dur -= n
                self.t += n
            if b - self.t <= 0.05:
                self.i = (self.i + 1) % len(self.r)
                self.t = self.r[self.i][0]
        return out


idle = {k: Idle(D[k]["idle"]) for k in ("A", "B")}


SPEED = D.get("speed", 1.0)  # p.ej. 1.2 = voz y video 20 % más rápidos (atempo mantiene el tono)


def vf(who):
    x, y, w, h = D[who]["crop"]
    return f"crop={w}:{h}:{x}:{y},scale=540:1920:flags=lanczos,unsharp=5:5:0.5,setpts=PTS/{SPEED},fps=30,setsar=1"


lst, turns, t = [], [], 0.0
prev_who = None
for i, s in enumerate(segs):
    who = "A" if s["src"] < D["switch"] else "B"
    other = "B" if who == "A" else "A"
    # idle_per_turn: cada turno nuevo usa el tramo idle siguiente (reacciones grabadas en contexto)
    if D.get("idle_per_turn") and who != prev_who:
        idle[other].next_range()
    prev_who = who
    dur = s["dur"]  # segundos del crudo
    odur = dur / SPEED  # segundos en el reel
    # mitad del que habla (con audio)
    talk = os.path.join(parts, f"t{i:02d}.mov")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s["src"]), "-t", str(dur), "-i", SRC, "-vf", vf(who),
                    "-af", f"atempo={SPEED},afade=t=in:d=0.01,areverse,afade=t=in:d=0.015,areverse",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", talk], check=True)
    # mitad del que escucha (sin audio, puede venir de varios tramos)
    pieces = idle[other].take(dur)
    ins, flt = [], []
    for k, (a, n) in enumerate(pieces):
        ins += ["-ss", str(a), "-t", str(n), "-i", SRC]
        flt.append(f"[{k}:v]{vf(other)},setpts=PTS-STARTPTS[v{k}]")
    cat = "".join(f"[v{k}]" for k in range(len(pieces)))
    lis = os.path.join(parts, f"l{i:02d}.mov")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex",
                    ";".join(flt) + f";{cat}concat=n={len(pieces)}:v=1:a=0[o]", "-map", "[o]", "-t", str(odur),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", lis], check=True)
    left, right = (talk, lis) if D[who]["side"] == "left" else (lis, talk)
    out = os.path.join(parts, f"p{i:02d}.mov")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", left, "-i", right, "-filter_complex",
                    "[0:v][1:v]hstack=inputs=2[v]", "-map", "[v]", "-map", f"{0 if left == talk else 1}:a", "-t", str(odur),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
                    "-c:a", "pcm_s16le", out], check=True)
    lst.append(f"file 'p{i:02d}.mov'")
    print(f"{i:02d} {who} src {s['src']:.2f} +{dur:.2f}", flush=True)

open(os.path.join(parts, "list.txt"), "w").write("\n".join(lst))
cut = os.path.join(parts, "cut.mov")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(parts, "list.txt"), "-c", "copy", cut], check=True)


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)


real = [dur(os.path.join(parts, f"p{i:02d}.mov")) for i in range(len(segs))]
offs, o = [], 0.0
for r in real:
    offs.append(round(o, 3))
    o += r
# si ya había subtítulos de una composición anterior, se remapean tramo por tramo (evita re-transcribir)
old = p.get("seg_bounds")
if old and p.get("words") and len(old) == len(segs):
    old_end = old[1:] + [p["segments"][0]["dur"]]
    def remap(x):
        k = max(i for i in range(len(old)) if old[i] <= x + 1e-6)
        f = real[k] / max(1e-6, old_end[k] - old[k])
        return round(offs[k] + (x - old[k]) * f, 3)
    for w in p["words"]:
        w["s"], w["e"] = remap(w["s"]), remap(w["e"])
os.makedirs(PUB, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cut, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", os.path.join(PUB, "cut.mp4")], check=True)
p["video"] = f"jobs/{job}/cut.mp4"
p["source_segments"] = segs
p["segments"] = [{"src": 0, "dur": round(sum(real), 3)}]
p["seg_bounds"] = offs
p["turns"] = []
for i, s in enumerate(segs):
    who = "A" if s["src"] < D["switch"] else "B"
    if not p["turns"] or p["turns"][-1]["who"] != who:
        p["turns"].append({"at": offs[i], "who": who})
json.dump(P, open(os.path.join(J, "plan.json"), "w"), ensure_ascii=False, indent=1)
print("duración:", round(sum(real), 2), "turnos:", p["turns"])
