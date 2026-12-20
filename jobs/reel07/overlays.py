"""Overlays del reel07 (F2 B-roll dividido con look F12: comida arriba, él abajo a cámara, velocidad normal).
Tema: cambiar el desayuno de pan con huevo revuelto por tostada francesa con mantequilla de maní, miel y banana.
Uso: python3 -I jobs/reel07/overlays.py  (después de words_from_cut.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from f12 import F12, HANDLE

R = F12(HERE)
W = R.p["words"]
for i, w in ((0, "¿Sabías"), (86, "físico?"), (98, "qué"), (105, "qué")):
    R.fix_word(i, w)
t = lambda i: W[i]["s"]  # inicio de la palabra i (línea de tiempo cortada)
F = "assets/fotos/"
B = "assets/banco/"
RC = "assets/banco/recortes/"
E = R.end
GREEN, RED = "#39ff5a", "#ff2a3d"


def sticker(a, b, name, x, y, h, click=True, rotate=0):
    R.add(kind="sticker", **{"from": a, "to": b}, src=RC + name + ".png", x=x, y=y, h=h, outline=False, rotate=rotate)
    if click:
        R.s("click", a, 1.0)


def neon(a, b, text, x, y, size=84):
    good = not text.startswith("-")
    R.add(kind="neon", **{"from": a, "to": b}, text=text, x=x, y=y, size=size, color=GREEN if good else RED)
    R.s("correct" if good else "error", a, 0.3 if good else 0.5)


def white(a, b, title=None):  # lámina blanca arriba (fondo de los recortes)
    R.board(a, b, title)


def food(a, b, name, click=True):  # foto del banco entera sobre blanco
    R.media(a, b, B + name + ".jpg", fit="contain", h=0.5, bg="white", focus="50% 50%", click=False)
    if click:
        R.s("click", a, 1.0)


# 1. Gancho: antes + después y título
R.add(kind="title", **{"from": 0, "to": t(7)}, text="Duplicá las calorías\nde tu DESAYUNO", y=0.4, size=64)
R.split(0, t(7), F + "antes-03-playa-silla-roja.jpg", F + "despues-02-musculosa-negra.jpg", delay=0.7)
# 2. El típico: pan con huevo revuelto -> -350cal + X
white(t(7), t(14))
sticker(t(7), t(14), "desayuno_pan_huevo_cafe", 0.5, 0.25, 0.36)
R.chip(t(7) + 0.1, t(14), "El típico", "gray", 0.06, "lg")
neon(t(12), t(14), "-350cal", 0.5, 0.44)
R.add(kind="redX", **{"from": t(13), "to": t(14)}, x=0.5, y=0.25, size=0.5)
R.s("error", t(13), 0.5)
# 3. El mismo pan con huevo, pero remojado
food(t(14), t(21), "pan_tostado")
R.add(kind="photoCard", **{"from": t(19), "to": t(21)}, src=B + "huevo_duro.jpg", x=0.8, y=0.3, w=0.3, rotate=6)
R.chip(t(19), t(21), "+ huevo", "yellow", 0.44, "lg", x=0.8)
R.s("click", t(19), 1.0)
R.chip(t(21), t(22), "Remojado", "yellow", 0.43, "xl")
food(t(21), t(22), "huevos_revueltos", click=False)
# 4. Cocido en la sartén con mantequilla
food(t(22), t(31), "tostada_francesa")
R.chip(t(22) + 0.1, t(31), "En sartén con manteca", "orange", 0.44, "lg")
# 5. Se arma: tostada + mantequilla de maní + miel + banana
white(t(31), t(42))
sticker(t(31), t(42), "tostada_francesa", 0.5, 0.29, 0.25)
sticker(t(34), t(42), "mantequilla_mani_cuchara", 0.2, 0.12, 0.13, rotate=-8)
R.chip(t(34), t(42), "Mantequilla de maní", "orange", 0.205, "md", x=0.24)
sticker(t(37), t(42), "miel_frasco", 0.82, 0.13, 0.16, rotate=6)
R.chip(t(37), t(42), "Miel", "yellow", 0.225, "md", x=0.82)
sticker(t(40), t(42), "banana", 0.8, 0.39, 0.13, rotate=-10)
R.chip(t(40), t(42), "Banana", "yellow", 0.465, "md", x=0.8)
# 6. Resultado: muchos más carbos de rápida absorción
food(t(42), t(54), "tostada_francesa_banana_mani")
R.chip(t(50), t(54), "+ Carbos de rápida absorción", "green", 0.44, "lg")
R.s("correct", t(50), 0.3)
# 7. Más del doble de calorías: comparación (fondo negro para que brille el neón)
sticker(t(54), t(64), "desayuno_pan_huevo_cafe", 0.26, 0.2, 0.2, click=False)
sticker(t(54) + 0.3, t(64), "tostada_francesa_banana_mani", 0.74, 0.2, 0.22)
neon(t(54) + 0.1, t(64), "350cal", 0.26, 0.36, 70)
R.ov[-1]["color"] = RED
R.sfx[-1] = {"src": "assets/sfx/error.wav", "at": round(t(54) + 0.1, 2), "volume": 0.5}
neon(t(54) + 0.5, t(64), "+750cal", 0.74, 0.36, 70)
R.add(kind="neon", **{"from": t(58), "to": t(64)}, text="x2 CALORÍAS", x=0.5, y=0.45, size=78, color="#ffe23a")
R.s("correct", t(58), 0.3)
# 8. Mejorar el rendimiento en el gimnasio / progresar en cargas
R.board(t(64), t(77), "EN EL GYM")
R.chip(t(66), t(77), "Más rendimiento", "yellow", 0.25, "xl", x=0.3)
R.s("click", t(66), 1.0)
R.add(kind="bars", **{"from": t(72), "to": t(77)}, x=0.76, y=0.25, w=0.4, h=0.17, items=[
    {"label": "Hoy", "color": "gray", "from": 0.45, "to": 0.45},
    {"label": "Cargas", "color": "green", "from": 0.45, "to": 1.0, "at": t(74) + 0.2, "tag": "+ kg"},
])
R.s("correct", t(74) + 0.2, 0.3)
# 9. Se refleja en tu físico: antes + después
R.split(t(77), t(87), F + "antes-01-buzo-camino.jpg", F + "despues-04-espejo-musculosa-verde-b.jpg", delay=0.6)
R.sfx[-2:] = []
R.s("click", t(77), 1.0)
R.s("click", t(77) + 0.6, 1.0)
# 10. Lo más importante no es qué tan saludable
R.board(t(87), t(96), "LO MÁS IMPORTANTE", "en la dieta de un ectomorfo")
R.chip(t(89), t(96), "¿Qué tan saludable?", "gray", 0.27, "xl")
R.chip(t(93), t(96), "¿O cuántas calorías?", "green", 0.38, "xl")
R.s("click", t(93), 1.0)
food(t(96), t(104), "ensalada_verde")
R.chip(t(98), t(104), "¿Saludable?", "gray", 0.44, "xl")
R.add(kind="redX", **{"from": t(100), "to": t(104)}, x=0.5, y=0.25, size=0.45)
R.s("error", t(100), 0.5)
# 11. Sino cuántas calorías en forma de carbohidratos
food(t(104), t(115), "arroz_y_fideos")
neon(t(107), t(115), "+CALORÍAS", 0.5, 0.07, 80)
R.chip(t(113), t(115), "Carbohidratos", "orange", 0.44, "xl")
R.s("click", t(113), 1.0)
# 12. Lo que mueve la aguja: estancado vs progresar
R.board(t(115), t(134), "LO QUE MUEVE LA AGUJA")
R.add(kind="curve", **{"from": t(121), "to": t(134)}, shape="rise", shape2="flat", color="green", axis="Rendimiento", x=0.5, y=0.29, w=0.78, h=0.2)
R.chip(t(123), t(134), "Estancado", "red", 0.40, "md", x=0.3)
R.s("error", t(123), 0.5)
R.chip(t(130), t(134), "Progresar", "green", 0.17, "md", x=0.74)
R.s("correct", t(130), 0.3)
# 13. CTA: portada real del recurso (10 carbos rápida / 10 lenta) + "CARBOS"
R.add(kind="resourceCover", **{"from": t(134), "to": E + 2.5}, x=0.5, y=0.235, w=0.3, src="assets/leadmagnets/carbos-rapida-lenta.jpg")
R.s("click", t(134), 1.0)
R.add(kind="cta", **{"from": t(135), "to": E}, word="CARBOS", y=0.47)

# ---- guardar (layout dividido, sin zoom_in, música más baja) ----
p = R.p
TAIL = 2.5
p["layout"] = {"type": "splitTop", "top": 0.5}
p["subtitles"] = {"style": "word", "font": "montserrat", "size": 60, "y": 0.915}
p["tail"] = TAIL
total = E + TAIL
R.ov.insert(0, {"kind": "watermark", "from": 0, "to": E, "handle": HANDLE, "x": 0.04, "y": 0.515})
R.ov.append({"kind": "outro", "from": E, "to": total, "handle": HANDLE, "y": 0.4})
for o in R.ov:
    o["from"], o["to"] = round(o["from"], 2), round(min(o["to"], total), 2)
p["overlays"] = R.ov
p["sfx"] = sorted(R.sfx, key=lambda x: x["at"])
# voz cruda -22 LUFS -> 0.15 a -20 LUFS, en proporción ~0.12
p["music"] = {"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": 0.12}
import json
json.dump(R.P, open(R.path, "w"), ensure_ascii=False, indent=1)
print("overlays:", len(R.ov), "sfx:", len(R.sfx), "dur:", total)
