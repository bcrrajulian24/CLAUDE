"""Reel05 – F13 pantalla dividida BIEN / MAL (FLACO CON +30 izq. | AUMENTA DE PESO der.).
Correr después de compose_duo.py + words_from_cut.py:  python3 -I jobs/reel05/overlays.py"""
import json, os

J = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(J, "plan.json")))
p = P["plan"]
W = p["words"]

# ---- correcciones de transcripción ----
if W[82]["w"] == "Ahora" and W[83]["w"] == "tengo":  # "Tengo carbohidratos" (whisper agregó "Ahora")
    W[83]["w"], W[83]["s"] = "Tengo", W[82]["s"]
    del W[82]
FIX = {"salvables": "saludables", "semigraza": "semigrasa"}
for w in W:
    core = w["w"].strip(",.?!")
    if core in FIX:
        w["w"] = w["w"].replace(core, FIX[core])


SPEED = json.load(open(os.path.join(J, "duo.json"))).get("speed", 1.0)


def t(word, after=0.0):
    """inicio de la primera palabra que empieza con `word` después de `after` (segundos a velocidad x1)"""
    after /= SPEED
    for w in W:
        if w["s"] >= after - 1e-3 and w["w"].lower().strip(",.¿?¡!").startswith(word.lower()):
            return w["s"]
    raise KeyError(word)


END = p["segments"][0]["dur"]
TURNS = p["turns"]
R, L = 0.25, 0.75  # L = FLACO (ahora a la DERECHA), R = AUMENTA (izquierda): se miran entre ellos
PY, PW = 0.795, 0.43  # plato: centro y ancho
ov, sfx = [], []


def s(name, at, vol):
    sfx.append({"src": f"assets/sfx/{name}.wav", "at": round(at, 2), "volume": vol})


def food(a, b, name, x, y, h, click=True, rotate=0):
    ov.append({"kind": "sticker", "from": round(a, 2), "to": round(b, 2), "src": f"assets/banco/recortes/{name}.png",
               "x": x, "y": y, "h": h, "outline": False, "rotate": rotate})
    if click:
        s("click", a, 1.0)


def cal(a, b, text, side):
    good = text.startswith("+")
    ov.append({"kind": "neon", "from": round(a, 2), "to": round(b, 2), "text": text, "x": side, "y": 0.915, "size": 80,
               "color": "#39ff5a" if good else "#ff2a3d"})
    s("correct" if good else "error", a, 0.3 if good else 0.5)


# ---- secciones (cambia la comida de los dos platos) ----
ALM = t("Ahora", 30)          # almuerzo flaco
MER = t("Voy", 50)            # merienda flaco
CTA = t("Si", 69.5)           # cierre

# mesa + platos vacíos fijos, etiquetas arriba (hasta el CTA)
ov.append({"kind": "table", "from": 0, "to": END, "y": 0.715, "mesa": False, "plates": [{"x": L, "y": PY, "w": PW}, {"x": R, "y": PY, "w": PW}]})
ov.append({"kind": "label", "from": 0, "to": CTA, "text": "FLACO\nCON +30", "color": "red", "x": L, "y": 0.2, "size": 50})
ov.append({"kind": "label", "from": 0, "to": CTA, "text": "AUMENTA\nDE PESO", "color": "green", "x": R, "y": 0.2, "size": 50})

# ===== DESAYUNO =====
# flaco: sin desayunar, después bowl de whey + avena + yogur griego
food(t("bowl"), ALM, "avena_bowl", L, 0.783, 0.085)
food(t("whey"), ALM, "whey_gold_standard", 0.915, 0.745, 0.085)
food(t("yogur"), ALM, "yogur_griego_mevgal", 0.59, 0.755, 0.07)
cal(t("proteínas"), ALM, "-400cal", L)
# aumenta: tostadas francesas + mantequilla de maní + banana + miel
f0 = t("tostadas", 9)
ban = t("banana", 20)
food(f0, ban, "tostada_francesa", R, 0.785, 0.085)
food(ban, ALM, "tostada_francesa_banana_mani", R, 0.783, 0.095, click=False)
s("click", ban, 1.0)
food(t("mantequilla", 19), ALM, "mantequilla_mani_cuchara", 0.415, 0.75, 0.05, rotate=-8)
food(t("miel", 22), ALM, "miel_frasco", 0.075, 0.745, 0.085)
cal(t("Tengo", 23.5), ALM, "+900cal", R)

# ===== ALMUERZO =====
# flaco: pechuga + papas al horno + verduras
food(t("Pechuga", ALM), MER, "pechuga_pollo", 0.795, 0.778, 0.055, rotate=-6)
food(t("papas", ALM), MER, "papas_horno", 0.69, 0.79, 0.07)
food(t("verduras", ALM), MER, "ensalada_verde", 0.915, 0.75, 0.07)
cal(t("tengo", 36), MER, "-450cal", L)
# aumenta: pasta con albóndigas y salsa bolognesa -> el triple
food(t("Pasta", ALM), MER, "spaghetti_bolognesa", R, 0.783, 0.09)
cal(t("triple", 45), MER, "+1300cal", R)

# ===== MERIENDA =====
# flaco: 4 huevos revueltos + 2 tostadas + café
food(t("huevos", MER), CTA, "desayuno_pan_huevo_cafe", L, 0.78, 0.095)
cal(t("café", MER), CTA, "-450cal", L)
# aumenta: bowl de cereales con azúcar + yogur bebible + mantequilla de maní + miel + banana + granola
food(t("cereales", MER), CTA, "cereales_banana_mani_yogur", R, 0.78, 0.095)
food(t("yogur", 60), CTA, "yogur_bebible_serenisima", 0.07, 0.745, 0.08)
food(t("miel", 63), CTA, "miel_frasco", 0.425, 0.745, 0.08)
cal(t("triple", 65), CTA, "+1200cal", R)

# click extra en cada alimento nombrado que no tiene sticker propio (como en el ejemplo)
for word, after in [("avena", 0), ("albóndigas", 40), ("bolognesa", 40), ("tostadas", 50), ("café", 50),
                    ("mantequilla", 60), ("banana", 60), ("granola", 60)]:
    at = t(word, after)
    if all(abs(x["at"] - at) > 0.35 for x in sfx if x["src"].endswith("click.wav")):
        s("click", at, 1.0)

# ===== CTA =====
com = t("comentá", CTA)
ov.append({"kind": "cta", "from": round(com, 2), "to": END, "word": "LISTA", "y": 0.905, "color": "#ffe34d"})
rec = t("recetas", CTA)
ov.append({"kind": "resourceCover", "from": round(rec - 0.4, 2), "to": END, "x": 0.5, "y": 0.21, "w": 0.36, "src": "assets/leadmagnets/30-recetas-700cal.jpg"})
s("click", rec - 0.4, 1.0)

# ---- plan ----
p["layout"] = {"type": "full"}
p["subtitles"] = {"style": "word", "font": "montserrat", "size": 50, "y": 0.575,
                  "x": [{"at": tr["at"], "x": L if tr["who"] == "A" else R} for tr in TURNS]}
p["overlays"] = ov
p["sfx"] = sorted(sfx, key=lambda x: x["at"])
p["music"] = {"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": 0.15}
json.dump(P, open(os.path.join(J, "plan.json"), "w"), ensure_ascii=False, indent=1)
print("overlays", len(ov), "sfx", len(sfx), "dur", END)
