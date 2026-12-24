"""Overlays del reel10 v2: estilo F11 (fondo claro, carteles blancos con borde negro, motion graphics), gancho sin spoiler.
Los tiempos están sobre el corte v1; T() descuenta la parte "de cereales enteros" que pidió sacar. Uso: python3 -I jobs/reel10/overlays_v2.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
p = json.load(open(os.path.join(HERE, "plan.json")))["plan"]
END0, C0, C1 = 52.1, 413 / 30, 439 / 30
T = lambda t: round(t if t <= C0 else max(C0, t - (C1 - C0)), 3)
D = "assets/fondos/reel10v2/"
ov, sfx = [], []
def add(kind, a, b, **k):
    if "items" in k: k["items"] = [{**i, "at": T(i["at"])} if "at" in i else i for i in k["items"]]
    for q in ("cross", "check"):
        if q in k: k[q] = T(k[q])
    ov.append({"kind": kind, "from": T(a), "to": T(b), **k})
def s(n, t, v=1): sfx.append({"src": f"assets/sfx/{n}.wav", "at": max(0, T(t)), "volume": round({"click": .85, "error": .42, "correct": .26}[n] * v, 3)})
def chip(a, b, t, c, y, size="lg", x=.5, snd=None):
    add("chip", a, b, text=t, color=c, y=y, size=size, x=x)
    if snd: s(snd, a)
def tile(a, b, n, x, y, w=.36, label=None, color=None, rot=0, snd=True, **k):
    add("photo", a, b, src=D + n + ".jpg", x=x, y=y, w=w, label=label, color=color, rotate=rot, **k)
    if snd: s("click", a)
def icon(a, b, i, c, x, y, label, size=120): add("icon", a, b, icon=i, color=c, x=x, y=y, label=label, size=size, labelSize="md"); s("click", a, .7)
def flow(a, b, title, items, y=.33, h=.215):
    add("panel", a, b, title=title, y=y, h=h, size=120, items=[dict(zip(("icon", "color", "label", "at"), i)) for i in items])
    for i in items: s("click", i[3], .8)

# ---- Gancho: los 5 alimentos desenfocados, con signo de pregunta
G = 2.2
add("bigNumber", -.6, G, value=0, text="TOP 5", y=.105, size=190, color="orange")
for i, (n, x, y) in enumerate((("nestum", .2, .245), ("pan", .5, .245), ("datiles", .8, .245), ("mani", .35, .415), ("miel", .65, .415))):
    tile(-.5, G, "blur_" + n, x, y, .255, snd=False, rot=(-3, 2, 3, -2, 3)[i])
    add("bigNumber", .15 + i * .28, G, value=0, text="?", x=x, y=y, size=150, color=("orange", "yellow", "red", "green", "blue")[i]); s("click", .15 + i * .28, .7)
tile(G, 5.17, "antes", .27, .245, .42, "Peso de adolescente", "red", -3)
tile(3.0, 5.17, "despues", .73, .245, .42, "Peso de hombre", "green", 3)
add("icon", 3.0, 5.17, icon="chartUp", color="green", x=.5, y=.245, size=110, card=False)
chip(4.62, 5.17, "Subir de peso", "green", .445, "xl", snd="correct")

# ---- Línea de tiempo: cada nombre aparece recién cuando llega (sin spoiler)
B = [5.17, 12.17, 20.34, 29.58, 37.34, 46.76]
N = ["Nestum", "Pan blanco", "Dátiles", "Maní", "Miel"]; TT = ["#1 Nestum", "#2 Pan blanco", "#3 Dátiles", "#4 Mantequilla de maní", "#5 Miel"]
K = ["orange", "yellow", "red", "green", "blue"]
for i in range(5):
    add("stepper", B[i], B[i + 1], steps=[N[j] if j <= i else f"#{j + 1}" for j in range(5)], active=i, color=K[i], intro=i == 0)
    chip(B[i], B[i + 1], TT[i], K[i], .165, "xl")

# ---- 1 Nestum
tile(5.3, 6.84, "nestum", .28, .33, .38, "Nestum", "orange"); tile(6.2, 6.84, "crema", .72, .33, .38, "Crema de arroz", "orange")
tile(6.84, 9.66, "avena", .28, .33, .38, "Avena", "red", cross=7.95); s("error", 7.95)
icon(8.12, 9.66, "clock", "red", .72, .29, "Digestión lenta"); chip(9.1, 9.66, "Mucha más fibra", "red", .42, "md", .72)
tile(9.66, 12.17, "nestum", .28, .325, .38)
icon(10.2, 12.17, "bolt", "yellow", .72, .3, "Digestión rápida")
add("meter", 10.9, 12.17, mode="fill", y=.475, w=.84, label="Calorías", value=.95, color="orange"); s("correct", 11.2)
# ---- 2 Pan blanco
tile(12.45, 14.7, "pan", .5, .345, .52)
tile(14.7, 17.5, "pan_rebanadas", .28, .33, .38, "Pan blanco", "yellow")
icon(14.9, 17.5, "fire", "orange", .72, .29, "Más calorías"); s("correct", 15.2)
chip(16.2, 17.5, "Fácil de digerir", "green", .42, "md", .72, "click")
add("curve", 17.5, 20.34, shape="rise", shape2="flat", color="green", axis="Rendimiento", y=.34, w=.78, h=.17, draw=1.9)
chip(18.14, 20.34, "Rendimiento en el gimnasio", "green", .485, "lg"); s("correct", 19.4)
# ---- 3 Dátiles
tile(20.8, 22.3, "datiles", .5, .345, .52)
tile(22.3, 25.5, "desayuno", .28, .33, .38, "Cualquier desayuno", "orange")
tile(24.05, 25.5, "huevos", .72, .33, .38, "Hasta los huevos", "yellow")
flow(25.5, 29.58, "Carbohidratos", [(D + "datiles.jpg", "red", "Dátiles", 25.6), ("bolt", "yellow", "Rápida absorción", 26.35), ("dumbbell", "green", "Más rendimiento", 28.4)])
s("correct", 28.5)
# ---- 4 Mantequilla de maní
tile(30.1, 32.2, "mani", .28, .33, .38); tile(31.3, 32.2, "mani_cuchara", .72, .33, .38)
for t, n, x in ((32.2, "tostada", .2), (32.55, "avena_yogur", .5), (32.9, "batido", .8)): tile(t, 33.65, n, x, .3, .27)
chip(32.7, 33.65, "Va con casi todo", "green", .425, "lg")
tile(33.65, 35.35, "mani_cuchara", .28, .325, .38, snd=False)
icon(33.9, 35.35, "fire", "orange", .72, .3, "Muchas más calorías")
add("meter", 34.1, 35.35, mode="fill", y=.475, w=.84, label="Calorías", value=.95, color="orange"); s("correct", 34.5)
flow(35.35, 37.34, "Un simple agregado", [(D + "avena_yogur.jpg", "gray", "Tu comida", 35.45), (D + "mani_cuchara.jpg", "green", "+ Maní", 36.1), ("fire", "orange", "+ Calorías", 36.8)])
# ---- 5 Miel
tile(38.1, 40.05, "miel", .5, .345, .52)
tile(40.05, 43.26, "miel", .28, .33, .38, "1 cucharada sopera", "yellow", snd=False)
add("bigNumber", 40.05, 43.26, value=60, start=0, x=.73, y=.3, size=210, color="orange"); chip(40.84, 43.26, "calorías", "orange", .39, "lg", .73, "correct")
tile(43.38, 45.9, "avena_yogur", .28, .305, .32, "Comida 1", "gray"); tile(43.75, 45.9, "tostada", .72, .305, .32, "Comida 2", "gray")
chip(45.04, 45.9, "2 cucharadas", "yellow", .468, "md", .28, "click"); chip(45.24, 45.9, "2 cucharadas", "yellow", .468, "md", .72)
add("bigNumber", 45.9, 46.76, value=0, text="+240", y=.3, size=250, color="green"); chip(45.95, 46.76, "calorías por día", "green", .42, "xl", snd="correct")
# ---- CTA
chip(46.76, END0, "Comentá “TOP”", "blue", .1, "xl", snd="click")
add("resourceCover", 47.9, END0, x=.29, y=.32, w=.38, src="assets/leadmagnets/30-recetas-700cal.jpg"); s("click", 48)
add("bigNumber", 48.5, END0, value=30, start=0, x=.74, y=.25, size=220, color="orange")
chip(49.2, END0, "recetas", "orange", .345, "xl", .74); chip(50.0, END0, "+700 calorías", "green", .415, "lg", .74, "correct")

W = []
for w in p["words"]:
    if C0 - .1 <= w["s"] < C1 - .1: continue
    W.append({**w, "s": T(w["s"]), "e": T(w["e"])})
Q = [(0, .58), (G, .64)] + [(b, (.58, .64)[i % 2]) for i, b in enumerate(B)]
POS = [{"at": T(a), "x": x} for a, x in Q]
p.update(video="jobs/reel10/cut_keyed_v2.webm", segments=[{"src": 0, "dur": round(C0, 4)}, {"src": round(C1, 4), "dur": round(END0 - C1, 4)}],
         words=W, overlays=ov, sfx=sorted(sfx, key=lambda x: x["at"]),
         layout={"type": "infoGreen", "scale": .84, "positions": POS, "fadeRight": False},
         subtitles={"style": "word", "font": "montserrat", "size": 60, "y": .89, "x": [{**q, "x": round(q["x"] - .067, 3)} for q in POS]})
json.dump({"plan": p}, open(os.path.join(HERE, "plan_v2.json"), "w"), ensure_ascii=False, indent=1)
print(len(ov), len(sfx), T(END0), " ".join(w["w"] for w in W[42:62]))
