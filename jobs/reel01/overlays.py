"""Overlays del reel01 (formato green screen F4). Uso: python3 -I jobs/reel01/overlays.py"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "plan.json")))
p = P["plan"]
END = p["segments"][0]["dur"]
choice = json.load(open(os.path.join(HERE, "eleccion.json")))  # nombre -> archivo en assets/productos


def img(name):
    return f"assets/{choice[name]}" if name in choice else None


ov = []


def bg(a, b, name):
    if img(name):
        ov.append({"kind": "bg", "from": a, "to": b, "src": img(name), "area": "upper"})


def card(t, name, x, y, until, w=0.27, rot=0):
    if img(name):
        ov.append({"kind": "photoCard", "from": t, "to": until, "src": img(name), "x": x, "y": y, "w": w, "rotate": rot})


def neon(a, b, text, color="#39ff5a", y=0.16, size=96, x=0.5):
    ov.append({"kind": "neon", "from": a, "to": b, "text": text, "color": color, "y": y, "size": size, "x": x})


def redx(a, b, y=0.3, size=0.62):
    ov.append({"kind": "redX", "from": a, "to": b, "x": 0.5, "y": y, "size": size})


def title(a, b, text):
    ov.append({"kind": "card", "from": a, "to": b, "text": text, "y": 0.075})


# ---------- HOOK (0 - 7.37) ----------
bg(0, 7.37, "pan_huevo")
redx(1.7, 3.2)
neon(3.3, 5.7, "TOP 3", color="#fff23a", size=150, y=0.2)
neon(4.0, 5.7, "DESAYUNOS PRE-ENTRENO", color="#ffffff", size=58, y=0.29)
ov.append({"kind": "sticker", "from": 5.7, "to": 7.37, "src": "assets/fotos/recortes/antes-05-remera-roja-adolescente.png", "x": 0.24, "y": 0.27, "h": 0.25, "rotate": -5})
ov.append({"kind": "sticker", "from": 5.85, "to": 7.37, "src": "assets/fotos/recortes/despues-02-musculosa-negra.png", "x": 0.76, "y": 0.27, "h": 0.28, "rotate": 5})
ov.append({"kind": "hook", "from": 5.7, "to": 7.37, "text": "➜", "y": 0.27, "size": 120})

# ---------- #1 TOSTADA FRANCESA (7.37 - 29.67) ----------
title(7.37, 29.6, "#1 TOSTADA FRANCESA 🍞")
bg(7.37, 9.9, "pan_huevo")
bg(9.9, 16.7, "tostada_francesa")
bg(16.7, 21.9, "tostada_completa")
card(16.7, "mani", 0.2, 0.3, 19.3, rot=-4)
card(17.9, "miel", 0.5, 0.27, 19.3)
card(18.8, "banana", 0.8, 0.3, 19.3, rot=4)
neon(20.3, 21.2, "x2 CALORÍAS", y=0.3)
bg(21.9, 26.6, "cafe_leche")
card(23.9, "leche", 0.78, 0.3, 25.5, rot=4)
neon(25.6, 26.6, "x2 CALORÍAS", y=0.3)
bg(26.6, 29.67, "tostada_completa")
neon(26.7, 29.6, "⚡ RÁPIDA ABSORCIÓN", color="#fff23a", size=64, y=0.3)

# ---------- #2 BOWL DE CEREALES (29.67 - 44.87) ----------
title(29.67, 44.8, "#2 BOWL DE CEREALES 🥣")
bg(29.67, 32.9, "avena_yogur")
redx(31.3, 32.9)
bg(32.9, 39.3, "cereales")
bg(39.3, 44.87, "cereales_completo")
card(34.8, "yogur_bebible", 0.18, 0.21, 39.2, w=0.25, rot=-4)
card(36.6, "mani", 0.5, 0.19, 39.2, w=0.25)
card(37.3, "miel", 0.82, 0.21, 39.2, w=0.25, rot=4)
card(37.6, "banana", 0.32, 0.37, 39.2, w=0.25, rot=-3)
card(38.1, "granola", 0.68, 0.37, 39.2, w=0.25, rot=3)
neon(40.1, 41.4, "+ CALORÍAS", y=0.3)
neon(41.5, 43.1, "BAJO EN FIBRA", color="#fff23a", size=80, y=0.3)
neon(43.2, 44.8, "⚡ CHISPAZO", color="#fff23a", size=90, y=0.3)

# ---------- #3 BATIDO HIPERCALÓRICO (44.87 - 66.97) ----------
title(44.87, 66.9, "#3 BATIDO HIPERCALÓRICO")
bg(44.87, 47.5, "whey")
redx(47.0, 47.5 + 0.9)
bg(47.5, 66.97, "batido")
card(48.8, "leche", 0.18, 0.21, 52.9, w=0.25, rot=-4)
card(49.5, "mani", 0.5, 0.19, 52.9, w=0.25)
card(50.2, "miel", 0.82, 0.21, 52.9, w=0.25, rot=4)
card(50.5, "banana", 0.18, 0.37, 52.9, w=0.25, rot=-3)
card(51.2, "granola", 0.5, 0.39, 52.9, w=0.25)
card(52.3, "frutos_secos", 0.82, 0.37, 52.9, w=0.25, rot=3)
neon(55.2, 56.9, "x3 CALORÍAS", y=0.3)
neon(58.4, 60.6, "½ MAÑANA + ½ TARDE", color="#ffffff", size=62, y=0.3)
neon(61.5, 62.7, "x3 CALORÍAS", y=0.3)
bg(63.2, 66.97, "whey")
redx(63.4, 66.97)

# ---------- CTA (66.97 - fin) ----------
ov.append({"kind": "bg", "from": 66.97, "to": END, "src": "assets/leadmagnets/carbos-rapida-lenta.jpg", "area": "full", "zoom": False})
ov.append({"kind": "cta", "from": 67.0, "to": END, "word": "carbos", "emoji": "👇"})

OLD = [0, 7.367, 29.667, 36.5, 44.867, 51.067, 52.167, 52.9, 54.567, 66.967]
NEW = p["seg_bounds"]


def T(t):
    k = max(i for i in range(len(OLD)) if OLD[i] <= t + 1e-6)
    return round(min(END, t - OLD[k] + NEW[k]), 3)


for o in ov:
    o["from"], o["to"] = T(o["from"]), T(o["to"])
p["overlays"] = ov
p["layout"] = {"type": "greenScreen", "scale": 1.15, "shiftX": -0.15, "edge": [0.3148, 0.9889]}
p["subtitles"] = {"style": "word", "y": 0.8}
p["music"] = {"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": 0.15}

# ---------- SFX ----------
VOL = {"click": 0.12, "zoom_in": 0.3, "error": 0.045, "correct": 0.14}
sfx = [{"src": "assets/sfx/zoom_in.wav", "at": 0.0, "volume": VOL["zoom_in"]}]
seen = set()
for o in ov:
    k = o["kind"]
    if k == "photoCard" or (k == "bg" and o["from"] > 0.5 and "leadmagnets" not in o["src"]):
        name = "click"
    elif k == "redX":
        name = "error"
    elif k == "neon" and "CALOR" in o["text"] and "x" in o["text"]:
        name = "correct"
    else:
        continue
    key = (name, round(o["from"], 1))
    if key in seen:
        continue
    seen.add(key)
    sfx.append({"src": f"assets/sfx/{name}.wav", "at": o["from"], "volume": VOL[name]})
errs = [x["at"] for x in sfx if "error" in x["src"]]
sfx = [x for x in sfx if not ("click" in x["src"] and (any(abs(x["at"] - e) < 0.6 for e in errs) or x["at"] < 8))]
p["sfx"] = sorted(sfx, key=lambda x: x["at"])
json.dump(P, open(os.path.join(HERE, "plan.json"), "w"), ensure_ascii=False, indent=1)
missing = [n for n in ["pan_huevo", "tostada_francesa", "mani", "miel", "banana", "cafe_leche", "leche", "tostada_completa", "cereales_completo", "avena_yogur",
                       "cereales", "yogur_bebible", "granola", "whey", "batido", "frutos_secos"] if n not in choice]
print(len(ov), "overlays; sin imagen:", missing)
