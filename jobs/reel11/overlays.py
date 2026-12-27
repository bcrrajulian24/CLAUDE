"""Overlays del reel11 (tabla de carbohidratos, estilo F11). Uso: python3 -I jobs/reel11/overlays.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); PJ = os.path.join(HERE, "plan.json")
P = json.load(open(PJ)); p = P["plan"]
D = "assets/fondos/reel11/"; ROWS = [f"assets/tablas/carbos/{i:02d}.png" for i in range(14)]
END = 43.4
ov, sfx = [], []
def add(kind, a, b, **k): ov.append({"kind": kind, "from": a, "to": b, **k})
def s(n, t, v=1): sfx.append({"src": f"assets/sfx/{n}.wav", "at": max(0, t), "volume": round({"click": .75, "error": .36, "correct": .22}[n] * v, 3)})
def chip(a, b, t, c, y, size="lg", x=.5, snd=None):
    add("chip", a, b, text=t, color=c, y=y, size=size, x=x)
    if snd: s(snd, a)
def tile(a, b, n, x, y, w, label=None, color=None, rot=0, **k):
    add("photo", a, b, src=D + n + ".jpg", x=x, y=y, w=w, label=label, color=color, rotate=rot, **k); s("click", a)
def icon(a, b, i, c, x, y, label, size=110): add("icon", a, b, icon=i, color=c, x=x, y=y, label=label, size=size, labelSize="md"); s("click", a, .7)
def table(a, b, zones=(), steps=()):
    add("rowTable", a, b, rows=ROWS, y=.115, h=.655, zones=[dict(zip(("from", "to", "label", "color", "at", "top"), z)) for z in zones],
        steps=[{"at": q[0], **({"hl": q[1]} if q[1] else {}), "zoom": len(q) > 2} for q in steps])
FAST, MID, SLOW = [0, 6], [7, 8], [9, 13]   # gominolas–copos / zumo y plátano / pasta–lentejas
R = .81                                      # columna derecha, al lado de la tabla

# ---- Gancho: la tabla entera desde el primer cuadro + antes/después
table(-1.2, 4.56)
chip(-1, 4.56, "Tabla de carbohidratos", "orange", .078, "xl")
tile(2.94, 4.56, "antes_a", R, .225, .31, "Ectomorfo", "red", -3); tile(3.6, 4.56, "despues_a", R, .455, .31, None, None, 3)
# ---- Priorizar la proteína está mal
chip(4.56, 6.98, "Priorizar la proteína", "red", .1, "xl", snd="click")
tile(5.3, 6.98, "whey", .27, .3, .42, "Proteína", "red", cross=6.48); tile(5.74, 6.98, "pollo", .73, .3, .42, "Más proteína", "red", cross=6.6); s("error", 6.48)
# ---- Seguís usando mal los carbohidratos
chip(6.98, 9.4, "Carbohidratos mal usados", "orange", .1, "xl", snd="click")
for t, n, x, l in ((7.44, "arroz", .19, "Arroz"), (7.98, "pan", .5, "Pan"), (8.34, "banana", .81, "Banana")): tile(t, 9.4, n, x, .27, .28, l, "yellow")
chip(8.68, 9.4, "¿Cuándo comerlos?", "red", .455, "xl", snd="error")
# ---- Tipos: rápida / lenta / media (llaves al lado de la tabla)
table(9.4, 20.75, [(*FAST, "Rápida absorción", "red", 12.86), (*SLOW, "Lenta", "green", 14.5, True), (*MID, "Absorción media", "yellow", 15.98)],
      [(12.86, FAST), (14.3, SLOW), (15.98, MID), (16.95, None), (17.9, FAST), (18.64, FAST, 1)])
chip(9.4, 12.6, "Tipos de carbohidratos", "orange", .078, "xl"); chip(11.16, 12.6, "Mirá el color", "blue", .2, "md", R, "click")
for t in (12.86, 14.4, 15.98): s("click", t)
chip(12.6, 17.0, "Según su absorción", "blue", .078, "xl"); chip(17.0, 20.75, "Rápida absorción", "red", .078, "xl")
icon(18.8, 20.75, "bolt", "yellow", .83, .25, "Energía rápida"); chip(19.74, 20.75, "Los de arriba", "red", .4, "md", .83, "click")
# ---- Antes y después de entrenar
add("panel", 20.75, 23.72, title="Rápida absorción", y=.29, h=.24, size=140, items=[
    {"icon": D + "pan.jpg", "color": "red", "label": "Antes", "at": 20.88}, {"icon": "dumbbell", "color": "gray", "label": "Entreno", "at": 21.36}, {"icon": D + "arroz.jpg", "color": "red", "label": "Después", "at": 21.9}])
for t in (20.88, 21.36, 21.9): s("click", t)
chip(22.58, 23.72, "Lo más importante", "green", .47, "xl", snd="correct")
# ---- Más fibra / digestión lenta
table(23.72, 27.12, steps=[(23.72, SLOW), (24.4, SLOW, 1)])
chip(23.72, 27.12, "Lenta absorción", "green", .078, "xl")
icon(24.96, 27.12, D + "manzana.jpg", "green", .83, .23, "Más fibra", 130); icon(25.8, 27.12, "clock", "blue", .83, .43, "Digestión lenta")
# ---- Resto del día
chip(27.12, 31.4, "Van en el resto del día", "green", .1, "xl", snd="click")
for t, n, x, l in ((27.42, "avena", .19, "Avena"), (27.76, "pasta", .5, "Pasta"), (28.1, "manzana", .81, "Manzana")): tile(t, 31.4, n, x, .255, .27, l, "green")
add("dayBar", 28.48, 31.4, y=.45, w=.92, segs=[
    {"label": "Lenta", "color": "green", "flex": 3, "at": 28.6}, {"label": "Pre", "color": "red", "flex": 1.5, "at": 30.16}, {"label": "Entreno", "color": "#141414", "flex": 2, "at": 30.4},
    {"label": "Post", "color": "red", "flex": 1.5, "at": 30.64}, {"label": "Lenta", "color": "green", "flex": 3, "at": 28.9}])
s("click", 28.6); s("click", 30.16); s("click", 30.64)
# ---- Resumen sobre la tabla
table(31.4, 33.45, [(*FAST, "Pre y post", "red", 31.6), (*SLOW, "Resto del día", "green", 32.2, True)])
chip(31.4, 33.45, "Si aplicás esto", "blue", .078, "xl"); s("click", 31.6); s("click", 32.2)
# ---- Resultados
chip(33.45, 35.5, "Más rendimiento", "green", .1, "xl", snd="click")
add("curve", 33.45, 35.5, shape="rise", shape2="flat", color="green", x=.34, y=.3, w=.5, h=.2, draw=1.2)
icon(34.58, 35.5, "batteryFull", "green", .81, .29, "Recuperación", 130); s("correct", 34.6)
chip(35.5, 38.55, "Calorías suficientes", "orange", .1, "xl", snd="click")
tile(35.75, 38.55, "antes_b", .27, .27, .36, None, None, -3); tile(36.5, 38.55, "despues_b", .73, .27, .36, None, None, 3)
add("icon", 36.5, 38.55, icon="chartUp", color="green", x=.5, y=.27, size=110, card=False)
add("meter", 36.42, 38.55, mode="fill", y=.43, w=.86, label="Calorías", value=.96, color="orange")
chip(37.82, 38.55, "Subir de peso", "green", .5, "xl", snd="correct")
# ---- CTA
chip(38.55, END + .5, "Comentá “CARBOS”", "blue", .09, "xl", snd="click")
add("resourceCover", 39.5, END + .5, x=.28, y=.335, w=.43, src="assets/leadmagnets/carbos-rapida-lenta.jpg"); s("click", 39.5)
add("bigNumber", 40.42, END + .5, value=10, start=0, x=.76, y=.2, size=190, color="red"); chip(41.08, END + .5, "de rápida absorción", "red", .285, "md", .76, "click")
add("bigNumber", 42.0, END + .5, value=10, start=0, x=.76, y=.4, size=190, color="green"); chip(42.48, END + .5, "de lenta absorción", "green", .485, "md", .76, "correct")

FIX = {"puedes": "puede", "carbos": "“carbos”"}
for w in p["words"]: w["w"] = FIX.get(w["w"], w["w"])
p.update(speed=1.2, segments=[{"src": 0, "dur": END}], video="jobs/reel11/cut_keyed.webm", overlays=ov, sfx=sorted(sfx, key=lambda x: x["at"]),
         layout={"type": "infoGreen", "scale": .9, "positions": [{"at": 0, "x": .55}], "edgeLeft": [.31, .37], "fadeRight": False},
         subtitles={"style": "word", "font": "montserrat", "size": 60, "y": .872, "x": .735},
         music={"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": .10})
json.dump(P, open(PJ, "w"), ensure_ascii=False, indent=1); print(len(ov), len(sfx))
