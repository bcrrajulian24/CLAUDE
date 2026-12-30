"""Reel14: arma el corte. El crudo trae primero los veredictos en cámara, después el CTA y al final la voz en off de las comidas.
Cada bloque = [comida en voz en off, sobre el tramo en que él está callado justo ANTES del veredicto] + [veredicto en cámara]:
el video de cada bloque es continuo (no hay salto dentro del bloque) y el audio se arma muestra por muestra, así no hay desfase.
Uso: python3 -I jobs/reel14/cut.py <crudo.mp4>  -> public/jobs/reel14/raw.mp4 + jobs/reel14/cut.json"""
import json, os, subprocess, sys
import numpy as np

J = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(J))
PUB = os.path.join(ROOT, "remotion-editor/public/jobs/reel14"); os.makedirs(PUB, exist_ok=True)
SRC = sys.argv[1]; SR, FPS = 48000, 30
PRE, POST, GAP = 0.09, 0.13, 0.05  # aire antes/después de cada frase; pausa extra entre comida y veredicto
# (nombre, comida ini, fin, veredicto ini, fin, gesto de la mano, lado)
B = [("yogur", 71.94, 73.33, 3.30, 4.26, 3.62, "L"),
     ("carne", 75.94, 77.21, 10.40, 11.52, 10.52, "L"),
     ("avena", 80.05, 80.51, 8.52, 8.83, 8.50, "L"),
     ("tostadas_mani", 90.00, 91.35, 18.40, 19.28, 18.48, "R"),
     ("tostadas_huevo", 97.42, 98.46, 15.12, 16.18, 15.42, "L"),
     ("cereales", 111.95, 114.33, 41.13, 42.32, 41.60, "R"),
     ("ensalada", 122.45, 123.67, 26.26, 27.79, 26.88, "L"),
     ("pasta", 130.80, 132.94, 21.91, 23.51, 22.66, "R"),
     ("batido", 136.82, 138.17, 30.42, 31.60, 30.96, "L")]
# Bloques cuyo tramo callado empieza con la mano todavía bajando de otro gesto: el video arranca recién en este segundo del crudo
# y los cuadros quietos se estiran un poco (~x0.85, no se nota) hasta el veredicto.
FROM = {"carne": 9.10, "cereales": 38.75}
VTAIL = {"avena": 0.36}  # deja terminar de bajar la mano antes de cortar
CTA = (59.95, 65.52, 0.35)

a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)


def grab(s, e, ref=-18.0):
    """frase con aire, micro-fundidos y nivel parejo (la voz en off y los veredictos se grabaron a distancias distintas)"""
    core = a[int(s * SR):int(e * SR)]
    g = np.clip(ref - 20 * np.log10(np.sqrt(np.mean(core ** 2))), -7, 7)
    x = a[int((s - PRE) * SR):int((e + POST) * SR)].copy() * 10 ** (g / 20)
    n, m = int(.02 * SR), int(.05 * SR)
    x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m)
    return x


clips, audio, info, f0 = [], [], [], 0
for name, vs, ve, s, e, hand, side in B:
    vo, ver = grab(vs, ve), grab(s, e)
    skip = int((PRE - 0.02) * SR) if not clips else 0  # fotograma 0: ya está hablando
    vo = vo[skip:]
    lead = len(vo) / SR + GAP + PRE
    v0 = round((s - lead) * FPS)            # primer fotograma del crudo
    nf = round((e + VTAIL.get(name, POST)) * FPS) - v0
    buf = np.zeros(round(nf / FPS * SR), np.float32)
    buf[:len(vo)] += vo
    o = round((s - PRE - v0 / FPS) * SR); k = min(len(ver), len(buf) - o); buf[o:o + k] += ver[:k]
    t0 = f0 / FPS
    info.append({"name": name, "side": side, "t0": round(t0, 3), "vo": [round(t0 + PRE - skip / SR, 3), round(t0 + PRE - skip / SR + ve - vs, 3)], "vo_src": vs,
                 "ver": [round(t0 + s - v0 / FPS, 3), round(t0 + e - v0 / FPS, 3)], "ver_src": s, "fly": round(t0 + hand - v0 / FPS, 3), "v_src": [v0 / FPS, (v0 + nf) / FPS]})
    clips.append((v0, nf, round(FROM[name] * FPS) if name in FROM else None, round((s - 0.12) * FPS))); audio.append(buf); f0 += nf
s, e, tail = CTA
v0 = round((s - PRE) * FPS); nf = round((e + tail) * FPS) - v0
buf = np.zeros(round(nf / FPS * SR), np.float32); x = grab(s, e); buf[:len(x)] = x
info.append({"name": "cta", "t0": round(f0 / FPS, 3), "vo": [round(f0 / FPS + s - v0 / FPS, 3), round(f0 / FPS + e - v0 / FPS, 3)], "vo_src": s, "v_src": [v0 / FPS, (v0 + nf) / FPS]})
clips.append((v0, nf, None, 0)); audio.append(buf); f0 += nf
y = np.concatenate(audio); y = np.tanh(y * 1.0 / .95) * .95 if np.abs(y).max() > .95 else y
# los bloques no van en el orden del crudo: un trim por bloque + concat. Encuadre 1.15 (menos techo y mesa).
cuts = []  # (inicio, fin en el crudo, cuadros de salida)
for v, k, frm, sp in clips:
    cuts += [(v, v + k, k)] if frm is None else [(frm, sp, sp - v), (sp, v + k, v + k - sp)]
n = len(cuts)
print("estirado:", [round((y1 - x1) / k1, 2) for x1, y1, k1 in cuts if y1 - x1 != k1])
fc = f"[0:v]fps={FPS},split={n}" + "".join(f"[i{i}]" for i in range(n)) + ";"
fc += ";".join(f"[i{i}]trim=start_frame={x1}:end_frame={y1},setpts=(PTS-STARTPTS)*{k1 / (y1 - x1):.6f},fps={FPS},tpad=stop_mode=clone:stop=3,trim=end_frame={k1}[o{i}]"
               for i, (x1, y1, k1) in enumerate(cuts)) + ";"
fc += "".join(f"[o{i}]" for i in range(n)) + f"concat=n={n}:v=1[c];[c]crop=626:1112:47:92,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4[v]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", "-g", "15", "-c:a", "aac", "-b:a", "256k", os.path.join(PUB, "raw.mp4")], input=y.tobytes(), check=True)
json.dump({"dur": f0 / FPS, "blocks": info}, open(os.path.join(J, "cut.json"), "w"), indent=1, ensure_ascii=False)
print("dur", f0 / FPS); [print(b) for b in info]
