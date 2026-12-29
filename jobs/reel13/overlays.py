"""Overlays del reel13 (TOP 10 alimentos, estilo reel10 v2). Tiempos en segundos del corte final (x1.2). Uso: python3 -I jobs/reel13/overlays.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "plan.json"))); p = P["plan"]
END = 83.7
D = "assets/fondos/reel13/"
VOL = {"click": .9, "error": .44, "correct": .27}
ov, sfx = [], []
def add(kind, a, b, **k): ov.append({"kind": kind, "from": round(a, 3), "to": round(b, 3), **k})
def s(n, t, v=1): sfx.append({"src": f"assets/sfx/{n}.wav", "at": max(0, round(t, 3)), "volume": round(VOL[n] * v, 3)})
def chip(a, b, t, c, y, size="lg", x=.5, snd=None):
    add("chip", a, b, text=t, color=c, y=y, size=size, x=x)
    if snd: s(snd, a)
def tile(a, b, n, x, y=.295, w=.34, label=None, color=None, rot=0, snd=True, **k):
    add("photo", a, b, src=D + n + ".jpg", x=x, y=y, w=w, label=label, color=color, rotate=rot, **k)
    if snd: s("click", a)
def big(a, b, n): tile(a, b, n, .5, .316, .44)
def icon(a, b, i, c, x, y, label, size=112, snd=True):
    add("icon", a, b, icon=i, color=c, x=x, y=y, label=label, size=size, labelSize="md")
    if snd: s("click", a, .7)
def meter(a, b, y, label, v, c): add("meter", a, b, mode="fill", y=y, w=.86, label=label, value=v, color=c)
def num(a, b, x, y, size, color="orange", **k): add("bigNumber", a, b, x=x, y=y, size=size, color=color, **{"value": 0, **k})
def flow(a, b, title, items, y=.31, h=.215):
    add("panel", a, b, title=title, y=y, h=h, size=120, items=[dict(zip(("icon", "color", "label", "at"), i)) for i in items])
    for i in items: s("click", i[3], .8)
LX, RX = .27, .73
K = ["orange", "yellow", "red", "green", "blue"] * 2

# ---- Gancho: los 10 alimentos desenfocados con "?" (sin spoiler)
G = 3.3
num(-.6, G, .5, .1, 180, text="TOP 10")
for i in range(10):
    x, y = .14 + (i % 5) * .18, .222 + (i // 5) * .115
    tile(-.5, G, f"blur_{i}", x, y, .158, snd=False, rot=(-3, 2, -2, 3, -2, 2, -3, 2, -2, 3)[i])
    t = .12 + i * .15
    num(t, G, x, y, 100, K[i], text="?"); s("click", t, .55)
chip(1.98, G, "Para subir de peso", "green", .425, "xl", snd="correct")

# ---- Línea de tiempo + título de cada puesto
B = [3.3, 11.2, 20.0, 25.82, 37.84, 42.92, 51.04, 58.54, 64.04, 74.5, 79.5]
TT = ["Miel", "Pan blanco", "Granola", "Carne semigrasa", "Pasta", "Ensure", "Aceite de oliva", "Mantequilla de maní", "Cereales", "Dátiles"]
for i in range(10):
    add("stepper", B[i], B[i + 1], steps=[str(j + 1) for j in range(10)], active=i, color=K[i], intro=i == 0, y=.075)
    # el nombre aparece recién cuando lo dice
    n = B[i] + (.62 if i < 9 else .55)
    chip(B[i], n, f"#{i + 1}", K[i], .152, "xl", snd="click"); chip(n, B[i + 1], f"#{i + 1} {TT[i]}", K[i], .152, "xl")

# ---- 1 Miel
big(3.92, 4.6, "miel_frasco")
tile(4.6, 6.9, "miel", LX, label="1 cucharada", color="yellow")
num(5.28, 6.9, RX, .27, 200, start=0, value=60); chip(5.7, 6.9, "calorías", "orange", .36, "lg", RX, "correct")
tile(7.3, 10.15, "tostada", .19, .28, .27, "Tostadas", "yellow"); tile(8.6, 10.15, "batido", .5, .28, .27, "Líquidos", "blue"); tile(9.5, 10.15, "avena_yogur", .81, .28, .27, "Sólidos", "green")
tile(10.15, B[1], "miel", LX, snd=False); icon(10.3, B[1], "chartUp", "green", RX, .295, "Suma sin notarlo"); s("correct", 10.4)
# ---- 2 Pan blanco
big(11.82, 13.6, "pan")
tile(13.6, 16.5, "pan_rebanadas", LX, label="Pan blanco", color="yellow", snd=False)
icon(13.95, 14.92, "fire", "orange", RX, .295, "Muchas calorías"); icon(14.96, 16.5, "bolt", "yellow", RX, .295, "Carbos rápidos")
flow(16.5, B[2], "Antes de entrenar", [(D + "pan.jpg", "yellow", "Pan blanco", 16.6), ("bolt", "yellow", "Energía", 17.5), ("dumbbell", "green", "Rendimiento", 19.15)]); s("correct", 19.3)
# ---- 3 Granola
big(20.62, 21.2, "granola")
tile(21.2, 22.55, "granola", LX, label="Granola", color="red", check=21.5, snd=False); tile(21.95, 22.55, "frutos_secos", RX, label="Frutos secos", color="gray")
tile(22.55, 24.05, "granola_bowl", LX, snd=False); icon(22.75, 24.05, "check", "green", RX, .295, "Ni lo notás")
tile(24.05, B[3], "yogur_granola", LX, label="Merienda", color="blue"); tile(25.0, B[3], "avena_yogur", RX, label="Desayuno", color="orange")
# ---- 4 Carne semigrasa
big(26.44, 28.0, "carne")
tile(28.0, 31.9, "magra", LX, .26, .26, "Corte magro", "red", cross=29.2); s("error", 29.2)
icon(29.7, 31.9, "chartDown", "red", RX, .265, "Menos calorías"); meter(30.8, 31.9, .405, "Grasas", .22, "red")
tile(31.9, 33.6, "carne_cocida", LX, .285, .32, "Semigrasa", "green"); icon(32.3, 33.6, "check", "green", RX, .285, "La que conviene")
flow(33.6, 36.2, "Rica en proteína", [(D + "carne.jpg", "red", "Carne", 33.7), ("muscle", "orange", "Proteína", 34.6), ("dumbbell", "green", "Post entreno", 35.5)])
tile(36.2, B[4], "carne_cocida", LX, .265, .3, snd=False); icon(36.4, B[4], "drop", "yellow", RX, .27, "+ Grasas"); meter(36.95, B[4], .4, "Calorías", .95, "orange"); s("correct", 37.1)
# ---- 5 Pasta
tile(38.46, 41.25, "pasta", LX, .27, .29); tile(39.6, 41.25, "arroz", RX, .27, .29)
meter(39.0, 41.25, .38, "Pasta", .92, "orange"); meter(39.7, 41.25, .42, "Arroz", .75, "gray"); s("correct", 39.2)
tile(41.25, B[5], "bolognesa", LX); icon(41.6, B[5], "bolt", "yellow", RX, .295, "Gran carbohidrato")
# ---- 6 Ensure
big(43.54, 44.65, "ensure")
tile(44.65, 47.6, "ensure", LX, label="1 vaso", color="orange", snd=False)
num(45.78, 47.6, RX, .27, 190, start=0, value=230); chip(46.4, 47.6, "calorías", "orange", .36, "lg", RX, "correct")
tile(47.6, 50.45, "vaso", .2, .285, .28, "Vaso 1", "blue"); tile(48.2, 50.45, "vaso", .5, .285, .28, "Vaso 2", "blue")
num(49.2, 50.45, .81, .265, 130, "green", start=230, value=460, prefix="+"); chip(49.4, 50.45, "por día", "green", .335, "md", .81, "correct")
icon(50.45, B[6], "chartUp", "green", .5, .285, "Superávit", 150)
# ---- 7 Aceite de oliva
big(51.66, 53.1, "aceite")
tile(53.1, 56.05, "aceite", LX, snd=False); icon(53.2, 54.7, "heart", "red", RX, .295, "Grasas saludables"); icon(54.95, 56.05, "fire", "orange", RX, .295, "Muchas calorías"); s("correct", 55.3)
tile(56.05, B[7], "aceite", LX, .27, .27, snd=False); icon(56.2, B[7], "heart", "green", RX, .255, "Más saludable", 95)
meter(57.42, B[7], .38, "Oliva", .92, "green"); meter(57.42, B[7], .42, "Otros", .92, "gray"); chip(57.6, B[7], "Mismas calorías", "orange", .335, "sm", RX, "click")
# ---- 8 Mantequilla de maní
tile(59.16, 60.45, "mani", LX); tile(59.84, 60.45, "mani_cuchara", RX)
tile(60.45, 62.2, "mani_cuchara", LX, snd=False); chip(60.72, 62.2, "Proteínas", "red", .265, "lg", RX, "click"); chip(61.36, 62.2, "Carbohidratos", "yellow", .325, "lg", RX, "click")
add("curve", 62.2, B[8], shape="rise", shape2="flat", color="green", axis="Rendimiento", y=.29, w=.78, h=.155, draw=1.1)
chip(63.1, B[8], "Rendimiento en el gimnasio", "green", .425, "lg", snd="correct")
# ---- 9 Cereales
big(64.66, 65.4, "cereales")
tile(65.4, 67.4, "cereales", LX, snd=False); chip(65.45, 67.4, "Con azúcar", "orange", .265, "lg", RX, "click"); chip(66.0, 67.4, "Sin azúcar", "green", .325, "lg", RX, "click")
tile(67.4, 69.3, "cereales", LX, label="Esta variante", color="green", check=67.6, snd=False); icon(68.0, 69.3, "cross", "red", RX, .295, "Edulcorantes"); s("error", 68.1, .8)
tile(69.3, 70.7, "cereales_banana", LX); icon(69.75, 70.7, "bolt", "yellow", RX, .295, "Gran carbohidrato")
tile(70.7, 73.2, "cereales", LX, .26, .26, check=71.0, snd=False); tile(71.4, 73.2, "avena", RX, .26, .26)
meter(71.95, 73.2, .39, "Cereales", .95, "green"); meter(72.05, 73.2, .43, "Avena", .6, "gray"); chip(71.95, 73.2, "Velocidad de absorción", "yellow", .356, "sm", .5)
icon(73.2, B[9], "stomach", "green", .5, .285, "Mejor digestión", 150); s("correct", 73.7)
# ---- 10 Dátiles
big(75.05, 76.6, "datiles")
tile(76.6, B[10], "datiles_cerca", LX, label="Dátiles", color="blue", snd=False)
icon(76.85, 77.9, "fire", "orange", RX, .295, "Calorías"); icon(77.95, B[10], "bolt", "yellow", RX, .27, "Carbos rápidos", 100); chip(78.72, B[10], "Si son azucarados", "red", .375, "sm", RX, "click")
# ---- CTA
chip(B[10], END, "Comentá “RECETAS”", "blue", .085, "xl", snd="click")
add("resourceCover", 80.35, END, x=.29, y=.285, w=.36, src="assets/leadmagnets/30-recetas-700cal.jpg"); s("click", 80.4)
num(80.55, END, .74, .22, 210, start=0, value=30); chip(80.8, END, "recetas", "orange", .31, "xl", .74); chip(81.5, END, "+700 calorías", "green", .375, "lg", .74, "correct")

# ---- Subtítulos: transcripción por bloques + correcciones
FIX = {"Ectomorfo.": "ectomorfo.", "uno,": "1,", "miel,": "miel.", "está": None, "puedes": "podés", "sóleos": "sólidos", "notas": "notás", "empecé": "empezá", "sedulcorantes": "edulcorantes", "tanto": "tantos",
       "blanco,": "blanco.", "granola,": "granola.", "pasta": "pasta,", "oliva,": "oliva.", "dátiles,": "dátiles.", "comentar": "Comentá", "si": None}
W = []
for bi, r in enumerate(json.load(open(os.path.join(HERE, "blocks.json")))):
    for i, w in enumerate(r):
        t = w["w"]
        if t == "está": t = "Este" if bi == 1 else t
        elif t == "si": t = "sí" if bi == 10 and r[i + 1]["w"] == "te" else t
        elif t == "Puedes": continue
        elif t == "cuenta." and W[-1]["w"] == "des": W[-1].update(w="des cuenta.", e=w["e"]); continue
        else: t = FIX.get(t) or t
        W.append({"w": t, "s": w["s"], "e": w["e"]})
for a, b in zip(W, W[1:]):  # dos palabras no pueden empezar juntas
    if b["s"] - a["s"] < .07: b["s"] = round(a["s"] + .1, 3)
p.update(video="jobs/reel13/cut_keyed.webm", segments=[{"src": 0, "dur": END}], words=W, overlays=ov, sfx=sorted(sfx, key=lambda x: x["at"]),
         layout={"type": "infoGreen", "scale": 1.04, "positions": [{"at": 0, "x": .515}], "edgeLeft": [-.02, -.01], "fadeRight": False},
         subtitles={"style": "word", "font": "montserrat", "size": 62, "y": .86, "x": .59},
         music={"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": .115})
for k in ("source_segments", "seg_bounds"): p.pop(k, None) if k == "seg_bounds" else None
json.dump(P, open(os.path.join(HERE, "plan.json"), "w"), ensure_ascii=False, indent=1)
print(len(ov), len(sfx), " ".join(w["w"] for w in W))
