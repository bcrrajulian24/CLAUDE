"""Reel12 – F13 pantalla dividida con dos crudos (IMG_2619 camisa a rayas = FLACO izq. | IMG_2620 remera negra = AUMENTA der.).
Correr después de compose_duo.py + sync_audio.py + words_from_cut.py:  python3 -I jobs/reel12/overlays.py"""
import json, os

J = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(J, "plan.json")))
p = P["plan"]
W = p["words"]
# correcciones de transcripción (cotejadas tramo por tramo con el crudo)
FIX = {"proteí": "proteico,", "cruas.": "crudas.", "listo": "lista", "muchas fibras.": "", "100": "100%"}
for i, w in enumerate(W):
    if w["w"] == "una" and W[i + 1]["w"].startswith("oficina"):
        w["w"] = "la"
    if w["w"] == "muchas" and W[i + 1]["w"] == "fibras.":
        w["w"], W[i + 1]["w"] = "mucha", "fibra."
    if w["w"] == "mantienes":
        w["w"] = "mantiene"
    if w["w"] == "a" and W[i + 1]["w"] == "lo" and W[i + 2]["w"].startswith("acompaño"):
        w["w"] = "esto"  # "y (a) esto lo acompaño"
    w["w"] = FIX.get(w["w"], w["w"])


def t(word, after=0.0):
    for w in W:
        if w["s"] >= after - 0.12 and w["w"].lower().strip(",.¿?¡!").startswith(word.lower()):
            return w["s"]
    raise KeyError((word, after))


END = p["segments"][0]["dur"]
TURNS = p["turns"]
L, R = 0.25, 0.75
PY, PW = 0.825, 0.40
NEON = 0.925
ov, sfx = [], []


def s(name, at, vol):
    sfx.append({"src": f"assets/sfx/{name}.wav", "at": round(at, 2), "volume": vol})


def click(at):
    s("click", at, 1.0)


def food(a, b, name, x, y, h, snd=True, rotate=0, lib="banco"):
    ov.append({"kind": "sticker", "from": round(a, 2), "to": round(b, 2), "src": f"assets/{lib}/recortes/{name}.png",
               "x": x, "y": y, "h": h, "outline": False, "rotate": rotate})
    if snd:
        click(a)


def cal(a, b, text, side):
    good = text.startswith("+")
    ov.append({"kind": "neon", "from": round(a, 2), "to": round(b, 2), "text": text, "x": side, "y": NEON, "size": 80,
               "color": "#39ff5a" if good else "#ff2a3d"})
    s("correct" if good else "error", a, 0.3 if good else 0.5)


T = [x["at"] for x in TURNS]  # A desayuno, B, A almuerzo, B, A merienda, B, A cena, B cierre
ALM, MER, CENA = T[2], T[4], T[6]
COM = t("comentá", T[7])

ov.append({"kind": "table", "from": -1, "to": COM, "y": 0.742, "mesa": False, "plates": [{"x": L, "y": PY, "w": PW}, {"x": R, "y": PY, "w": PW}]})
ov.append({"kind": "label", "from": -1, "to": COM, "text": "FLACO\nCON +30", "color": "red", "x": L, "y": 0.25, "size": 50})
ov.append({"kind": "label", "from": -1, "to": COM, "text": "AUMENTA\nDE PESO", "color": "green", "x": R, "y": 0.25, "size": 50})

# ===== DESAYUNO =====
food(t("batido"), ALM, "batido_vaso", L, 0.795, 0.095, lib="libres")
food(t("avena"), ALM, "avena_bowl_madera", 0.155, 0.832, 0.05)
food(t("banana"), ALM, "banana", 0.345, 0.832, 0.055)
food(t("whey"), ALM, "whey_gold_standard", 0.06, 0.785, 0.085)
food(t("leche"), ALM, "vaso_leche", 0.445, 0.785, 0.08)
cal(t("recupero"), ALM, "-450cal", L)
B = T[1]
ban = t("banana", B)
food(t("cereales", B), ban, "cereales_bowl", R, 0.808, 0.09)
food(t("yogur", B), ALM, "yogur_entero_natural", 0.555, 0.79, 0.07)
food(t("mantequilla", B), ALM, "mantequilla_mani_cuchara", 0.93, 0.872, 0.038)
food(t("miel", B), ALM, "miel_frasco", 0.945, 0.785, 0.085)
food(ban, ALM, "cereales_banana_mani_yogur", R, 0.808, 0.095)
food(t("granola", B), ALM, "granola", 0.585, 0.872, 0.036)
cal(ban + 0.2, ALM, "+1100cal", R)  # antes de "arriba": si no, dura 0,3 s

# ===== ALMUERZO =====
food(t("pechuga", ALM), MER, "pechuga_pollo", 0.31, 0.812, 0.06)
food(t("papas", ALM), MER, "papas_horno", 0.18, 0.812, 0.065)
food(t("verduras", ALM), MER, "ensalada_verduras", 0.265, 0.858, 0.042, lib="libres")
cal(t("pocas", T[3]), MER, "-400cal", L)
B = T[3]
sal, mus = t("salsa", B), t("muslo", B)
food(t("pasta", B), MER, "fideos_spaghetti", R, 0.815, 0.09)
food(sal, MER, "salsa_tomate_cuchara", 0.585, 0.868, 0.042)
food(mus, MER, "muslo_pollo", 0.775, 0.787, 0.066)
food(t("queso", B), MER, "queso_rallado", 0.70, 0.84, 0.034)
food(t("aceite", B), MER, "aceite_oliva", 0.955, 0.78, 0.11)
cal(t("triple", B), MER, "+1200cal", R)

# ===== MERIENDA =====
cafe = t("café", MER)
food(cafe, CENA, "desayuno_cafe", L, 0.803, 0.105)
food(t("huevitos", MER), CENA, "desayuno_huevos_tostadas", L, 0.803, 0.105)
click(t("tostadas", MER))
cal(t("flaco", T[5]), CENA, "-400cal", L)
B = T[5]
fr = t("tostadas", B)
food(t("pan", B), fr, "pan_tostado", 0.68, 0.81, 0.075)
food(t("huevos", B), fr, "huevos_revueltos", 0.82, 0.815, 0.07)
food(fr, CENA, "tostada_francesa", R, 0.81, 0.085)
food(t("mantequilla", B), CENA, "mantequilla_mani_cuchara", 0.93, 0.872, 0.038)
food(t("miel", B), CENA, "miel_frasco", 0.555, 0.785, 0.085)
food(t("mermelada", B), CENA, "mermelada_cuchara", 0.585, 0.872, 0.038)
food(t("leche", B), CENA, "vaso_leche", 0.945, 0.785, 0.085)
cal(t("triple", B), CENA, "+1200cal", R)

# ===== CENA (sólo el flaco) =====
food(t("carne", CENA), COM, "bife_grillado", 0.32, 0.812, 0.08)
food(t("papas", CENA), COM, "papas_doradas", 0.18, 0.815, 0.07, lib="libres")
cal(t("dormir", CENA), COM, "-450cal", L)

# ===== CTA =====
ov.append({"kind": "cta", "from": round(COM, 2), "to": END, "word": "LISTA", "y": 0.86, "color": "#ffe34d"})
rec = t("30", COM)
ov.append({"kind": "resourceCover", "from": round(rec, 2), "to": END, "x": 0.5, "y": 0.21, "w": 0.36, "src": "assets/leadmagnets/30-recetas-700cal.jpg"})
click(rec)

p["layout"] = {"type": "full"}
p["subtitles"] = {"style": "word", "font": "montserrat", "size": 50, "y": 0.545,
                  "x": [{"at": tr["at"], "x": L if tr["who"] == "A" else R} for tr in TURNS]}
p["overlays"] = ov
p["sfx"] = sorted(sfx, key=lambda x: x["at"])
p["music"] = {"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": 0.15}  # voz del crudo a -20.2 LUFS
json.dump(P, open(os.path.join(J, "plan.json"), "w"), ensure_ascii=False, indent=1)
print("overlays", len(ov), "sfx", len(sfx), "dur", END)
