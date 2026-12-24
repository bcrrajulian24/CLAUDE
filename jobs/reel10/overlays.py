"""Overlays del reel10 (F4 TOP 5 green screen, fondo quitado sin pantalla verde). Uso: python3 -I jobs/reel10/overlays.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "plan.json"))); p = P["plan"]
W = json.load(open(os.path.join(HERE, "words.json")))
END = 52.1
FIX = {0: "Top", 2: "mejores", 3: "alimentos", 4: "para", 5: "dejar", 6: "de", 7: "tener", 8: "el", 9: "peso", 10: "corporal", 11: "de",
       12: "un", 13: "adolescente", 14: "y", 15: "pasar", 16: "a", 17: "tener", 18: "el", 19: "de", 20: "un", 21: "hombre."}
for i, w in FIX.items():
    W[i]["w"] = w
for i, w in enumerate(W):
    if w["w"] == "estum":
        w["w"] = "Nestum"; W[i - 1]["w"] = "el"
    w["w"] = {"puedes": "podés", "Comenta": "Comentá", "TOP": "“TOP”"}.get(w["w"], w["w"])
    if w["w"] == "por" and W[i + 1]["w"] == "que" and W[i + 2]["w"] == "también":
        W[i + 1]["w"] = "lo que"
p["words"] = W
ov, sfx = [], []
F = "assets/fondos/reel10/"
def add(kind, a, b, **k): ov.append({"kind": kind, "from": a, "to": b, **k})
def s(n, t): sfx.append({"src": f"assets/sfx/{n}.wav", "at": t, "volume": {"click": .85, "error": .42, "correct": .26}[n]})
def bg(a, b, n, click=False):
    add("bg", a, b, src=F + n + ".jpg", area="full")
    if click: s("click", a)
def lab(a, b, t, color="green", y=0.4, size=62, x=0.5, snd=None):
    add("label", a, b, text=t, color=color, x=x, y=y, size=size)
    if snd: s(snd, a)
def pic(a, b, src, x, y, w=0.27, rot=0): add("photoCard", a, b, src=src, x=x, y=y, w=w, rotate=rot); s("click", a)

# Gancho
bg(0, 2.14, "gancho"); add("neon", -0.6, 2.14, text="TOP 5", color="#fff23a", y=0.1, size=190)
bg(2.14, 5.17, "gym1")
ov[-1]["src"] = F + "gancho_oscuro.jpg"
R = "assets/fotos/recortes/"
add("sticker", 2.2, 5.17, src=R + "antes-05-remera-roja-adolescente.png", x=0.25, y=0.275, h=0.26, rotate=-4)
add("sticker", 3.0, 5.17, src=R + "despues-02-musculosa-negra.png", x=0.76, y=0.28, h=0.29, rotate=4)
add("hook", 3.0, 5.17, text="➜", y=0.25, size=120)
lab(2.36, 5.17, "PESO DE\nADOLESCENTE", "red", 0.095, 46, 0.25)
lab(4.62, 5.17, "PESO DE\nHOMBRE", "green", 0.095, 46, 0.76)
# 1
add("card", 5.17, 12.17, text="#1 NESTUM", y=0.075)
bg(5.17, 6.2, "nestum", True); bg(6.2, 6.84, "crema", True)
bg(6.84, 9.66, "avena", True); add("redX", 7.9, 9.66, x=.5, y=.26, size=.5); s("error", 7.9)
lab(8.12, 9.66, "DIGESTIÓN LENTA", "red", .345); lab(9.3, 9.66, "+ FIBRA", "red", .4)
ov[-1]["from"] = 9.0
bg(9.66, 12.17, "nestum"); lab(10.3, 12.17, "DIGESTIÓN RÁPIDA", "green", .345); lab(11.3, 12.17, "+ CALORÍAS", "green", .4, snd="correct")
# 2
add("card", 12.17, 20.34, text="#2 PAN BLANCO", y=0.075)
bg(12.17, 14.6, "pan", True); bg(14.6, 17.6, "pan_rebanadas")
lab(14.9, 17.6, "+ CALORÍAS", "green", .345, snd="correct"); lab(16.2, 17.6, "FÁCIL DE DIGERIR", "green", .395)
bg(17.6, 20.34, "gym1"); lab(18.14, 20.34, "+ RENDIMIENTO", "green", .395)
# 3
add("card", 20.34, 29.58, text="#3 DÁTILES", y=0.075)
D = "assets/libres/datiles.jpg"
bg(20.34, 22.3, "datiles", True)
bg(22.3, 24.0, "desayuno", True); pic(22.7, 24.0, D, .5, .33, .3, -4)
bg(24.0, 25.5, "huevos", True); pic(24.55, 25.5, D, .5, .3, .3, 4)
bg(25.5, 27.5, "datiles"); lab(26.1, 27.5, "RÁPIDA ABSORCIÓN", "green", .4, snd="correct")
bg(27.5, 29.58, "gym2"); lab(28.4, 29.58, "+ RENDIMIENTO", "green", .395)
# 4
add("card", 29.58, 37.34, text="#4 MANTEQUILLA DE MANÍ", y=0.075)
bg(29.58, 31.24, "mani_cuchara", True); bg(31.24, 32.3, "mani_frasco")
bg(32.3, 33.65, "tostada", True)
bg(33.65, 35.35, "mani_cuchara"); lab(34.4, 35.35, "+ CALORÍAS", "green", .4, snd="correct")
bg(35.35, 37.34, "mani_frasco")
pic(35.6, 37.34, "assets/banco/cereales_banana_mani_yogur.jpg", .17, .27, .28, -5); pic(36.12, 37.34, "assets/banco/avena_yogur_frutillas.jpg", .83, .27, .28, 5)
# 5
add("card", 37.34, 46.76, text="#5 MIEL", y=0.075)
bg(37.34, 41.3, "miel_cuchara", True); lab(40.44, 41.3, "60 CALORÍAS", "green", .4, 76, snd="correct")
bg(41.3, 43.3, "tostada", True)
bg(43.3, 46.76, "miel_cuchara")
lab(43.54, 46.76, "2 COMIDAS", "green", .345, 54, .3); lab(45.04, 46.76, "2 CUCHARADAS", "green", .345, 54, .7)
lab(45.96, 46.76, "+240 CALORÍAS", "green", .402, 76, snd="correct")
# CTA
bg(46.76, END, "gancho"); ov[-1]["src"] = F + "gancho_oscuro.jpg"
add("glowCard", 46.8, END, src="assets/leadmagnets/30-recetas-700cal.jpg", x=.5, y=.195, h=.31)
add("cta", 47.3, END, word="top", emoji="👇", y=.395)

p.update(video="jobs/reel10/cut_keyed.webm", segments=[{"src": 0, "dur": END}], overlays=ov, sfx=sorted(sfx, key=lambda x: x["at"]), speed=1.2,
         layout={"type": "greenScreen", "scale": 1.0}, subtitles={"style": "word", "font": "montserrat", "size": 62, "y": 0.868, "x": 0.45},
         music={"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": 0.12})
p.pop("seg_bounds", None)
json.dump(P, open(os.path.join(HERE, "plan.json"), "w"), ensure_ascii=False, indent=1)
print(len(ov), len(sfx), " ".join(w["w"] for w in W))
