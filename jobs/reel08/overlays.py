"""Reel08 – F13 pantalla dividida (FLACO CON +30 izq. | AUMENTA DE PESO der.: en este crudo se miran así).
Correr después de compose_duo.py + words_from_cut.py:  python3 -I jobs/reel08/overlays.py"""
import json, os

J = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(J, "plan.json")))
p = P["plan"]
W = p["words"]

# ---- correcciones de transcripción (cotejadas con la transcripción del crudo completo) ----
FIX = {"sectomorfos": "ectomorfos", "tuna": "atún", "va": "vas", "madera": "magra", "comentaré": "comentá"}
out = []
for i, w in enumerate(W):
    core = w["w"].strip(",.?!")
    if core == "te" and W[i + 1]["w"].startswith("coment"):
        continue
    if core == "grasa" and out and out[-1]["w"] == "semi":
        out[-1]["w"], out[-1]["e"] = "semigrasa.", w["e"]
        continue
    if core in FIX:
        w["w"] = w["w"].replace(core, FIX[core])
    out.append(w)
for i, w in enumerate(out):  # palabra que quedó con duración 0
    if w["w"] == "quedar" and w["e"] - w["s"] < 0.05:
        out[i - 1]["e"] = w["s"] = round(w["s"] - 0.13, 2)
W = p["words"] = out


def t(word, after=0.0):
    for w in W:
        if w["s"] >= after - 1e-3 and w["w"].lower().strip(",.¿?¡!").startswith(word.lower()):
            return w["s"]
    raise KeyError((word, after))


END = p["segments"][0]["dur"]
TURNS = p["turns"]
L, R = 0.25, 0.75  # L = FLACO, R = AUMENTA
PY, PW = 0.795, 0.43
ov, sfx = [], []


def s(name, at, vol):
    sfx.append({"src": f"assets/sfx/{name}.wav", "at": round(at, 2), "volume": vol})


def click(at):
    s("click", at, 0.75)


def food(a, b, name, x, y, h, snd=True, rotate=0):
    ov.append({"kind": "sticker", "from": round(a, 2), "to": round(b, 2), "src": f"assets/banco/recortes/{name}.png",
               "x": x, "y": y, "h": h, "outline": False, "rotate": rotate})
    if snd:
        click(a)


def cal(a, b, text, side):
    good = text.startswith("+")
    ov.append({"kind": "neon", "from": round(a, 2), "to": round(b, 2), "text": text, "x": side, "y": 0.915, "size": 80,
               "color": "#39ff5a" if good else "#ff2a3d"})
    s("correct" if good else "error", a, 0.22 if good else 0.36)


T = [x["at"] for x in TURNS]  # A desayuno, B, A almuerzo, B, A merienda, B, A cena, B cierre
ALM, MER, CENA = T[2], T[4], T[6]
COM = t("comentá", T[7])

ov.append({"kind": "table", "from": 0, "to": COM, "y": 0.715, "mesa": False, "plates": [{"x": L, "y": PY, "w": PW}, {"x": R, "y": PY, "w": PW}]})
ov.append({"kind": "label", "from": 0, "to": COM, "text": "FLACO EL\nPRÓXIMO AÑO", "color": "red", "x": L, "y": 0.25, "size": 50})
ov.append({"kind": "label", "from": 0, "to": COM, "text": "AUMENTA\nDE PESO", "color": "green", "x": R, "y": 0.25, "size": 50})

# ===== DESAYUNO =====
food(t("café"), ALM, "desayuno_cafe", L, 0.775, 0.115)  # detrás de los huevos (mismo encuadre de la foto)
food(t("huevos"), ALM, "desayuno_huevos_tostadas", L, 0.775, 0.115)
click(t("tostadas"))
cal(t("café") + 0.2, ALM, "-400cal", L)
B = T[1]
ban = t("banana", B)
food(t("tostadas", B), ban, "tostada_francesa", R, 0.785, 0.085)
food(ban, ALM, "tostada_francesa_banana_mani", R, 0.783, 0.095)
food(t("mantequilla", B), ALM, "mantequilla_mani_cuchara", 0.925, 0.835, 0.04)
food(t("miel", B), ALM, "miel_frasco", 0.565, 0.74, 0.08)
food(t("leche", B), ALM, "vaso_leche", 0.94, 0.745, 0.08)
cal(t("triple", B), ALM, "+1200cal", R)

# ===== ALMUERZO =====
food(t("ensalada", ALM), MER, "ensalada_verde", 0.325, 0.782, 0.085)
food(t("atún", ALM), MER, "atun_bowl", 0.19, 0.783, 0.07)
food(t("huevo", ALM), MER, "huevo_duro", 0.25, 0.815, 0.04)
food(t("aceite", ALM), MER, "aceite_oliva", 0.045, 0.74, 0.105)
cal(t("pocas", T[3]), MER, "-350cal", L)
B = T[3]
alb = t("albóndigas", B)
food(t("pasta", B), alb, "spaghetti_bolognesa", R, 0.783, 0.09)
click(t("salsa", B))
food(alb, MER, "spaghetti_albondigas", R, 0.78, 0.12)
food(t("aceite", B), MER, "aceite_oliva", 0.955, 0.74, 0.105)
cal(t("triple", B), MER, "+1050cal", R)

# ===== MERIENDA =====
food(t("avena", MER), CENA, "avena_bowl", L, 0.783, 0.085)
food(t("yogur", MER), CENA, "yogur_griego_mevgal", 0.06, 0.755, 0.07)
food(t("whey", MER), CENA, "whey_gold_standard", 0.44, 0.745, 0.085)
food(t("banana", MER), CENA, "banana_rodajas", L, 0.763, 0.038)
cal(t("arriba", MER), CENA, "-450cal", L)
B = T[5]
gran = t("granola", B)
food(t("cereales", B), CENA, "cereales_banana_mani_yogur", R, 0.78, 0.095)
food(t("yogur", B), CENA, "yogur_bebible_serenisima", 0.56, 0.745, 0.08)
food(t("mantequilla", B), CENA, "mantequilla_mani_cuchara", 0.925, 0.835, 0.04)
food(t("miel", B), CENA, "miel_frasco", 0.94, 0.745, 0.08)
click(t("banana", B))
food(gran, CENA, "granola", 0.6, 0.838, 0.036)
cal(t("triple", B), CENA, "+1350cal", R)

# ===== CENA (sólo el flaco) =====
food(t("papas", CENA), COM, "papas_horno", 0.175, 0.785, 0.075)
food(t("carne", CENA), COM, "bife_grillado", 0.325, 0.785, 0.08)
cal(t("magra", CENA) + 0.15, COM, "-400cal", L)

# ===== CTA =====
ov.append({"kind": "cta", "from": round(COM, 2), "to": END, "word": "RECETAS", "y": 0.905, "color": "#ffe34d"})
rec = t("30", COM) - 0.3
ov.append({"kind": "resourceCover", "from": round(rec, 2), "to": END, "x": 0.5, "y": 0.21, "w": 0.36, "src": "assets/leadmagnets/30-recetas-700cal.jpg"})
click(rec)

p["layout"] = {"type": "full"}
p["subtitles"] = {"style": "word", "font": "montserrat", "size": 50, "y": 0.535,
                  "x": [{"at": tr["at"], "x": L if tr["who"] == "A" else R} for tr in TURNS]}
p["overlays"] = ov
p["sfx"] = sorted(sfx, key=lambda x: x["at"])
p["music"] = {"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": 0.10}  # voz del crudo a -23.9 LUFS
json.dump(P, open(os.path.join(J, "plan.json"), "w"), ensure_ascii=False, indent=1)
print("overlays", len(ov), "sfx", len(sfx), "dur", END)
