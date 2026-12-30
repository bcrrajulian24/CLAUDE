"""Reel14 – F6 "voz en off y sticker de alimentos" (mismo formato que reel09). Correr después de cut.py: python3 -I jobs/reel14/overlays.py"""
import json, os

J = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(J, "cut.json")))
END = round(C["dur"], 3)
BL = {b["name"]: b for b in C["blocks"]}
# (palabra, segundo del crudo); tiempos de whisper medium por tramo suelto
VO = {
    "yogur": [("Yogur", 71.94), ("proteico.", 72.66)],
    "carne": [("Carne", 75.94), ("con", 76.38), ("papas", 76.56), ("al", 76.88), ("horno.", 77.04)],
    "avena": [("Avena.", 80.05)],
    "tostadas_mani": [("Tostadas", 90.00), ("con", 90.54), ("pasta", 90.74), ("de", 91.00), ("maní.", 91.14)],
    "tostadas_huevo": [("Tostadas", 97.42), ("con", 97.96), ("huevo.", 98.16)],
    "cereales": [("Cereales", 111.95), ("con", 112.63), ("pasta", 112.79), ("de", 113.01), ("maní,", 113.15), ("miel", 113.55), ("y", 113.81), ("yogur.", 113.97)],
    "ensalada": [("Ensalada", 122.45), ("proteica.", 123.08)],
    "pasta": [("Pasta", 130.80), ("con", 131.08), ("albóndigas", 131.24), ("y", 131.76), ("salsa", 131.94), ("boloñesa.", 132.22)],
    "batido": [("Batido", 136.82), ("de", 137.40), ("whey", 137.56), ("protein.", 137.80)],
    "cta": [("Y", 59.95), ("si", 60.09), ("querés", 60.19), ("recibir", 60.38), ("la", 60.65), ("lista", 60.80), ("de", 60.95), ("los", 61.12), ("mejores", 61.31),
            ("carbohidratos", 61.55), ("y", 62.11), ("grasas", 62.37), ("para", 62.69), ("subir", 62.88), ("de", 63.10), ("peso,", 63.30), ("comentá", 63.62), ("lista", 63.90),
            ("y", 64.17), ("te", 64.33), ("la", 64.43), ("dejo", 64.53), ("por", 64.72), ("mensaje", 64.86), ("privado.", 65.27)],
}
VER = {
    "yogur": [("Pasa", 3.30), ("otro", 3.58), ("año", 3.80), ("flaco.", 3.98)],
    "carne": [("Se", 10.40), ("queda", 10.58), ("flaco", 10.76), ("otro", 11.00), ("año", 11.14), ("más.", 11.28)],
    "avena": [("Flaco.", 8.52)],
    "tostadas_mani": [("Aumenta", 18.40), ("de", 18.96), ("peso.", 19.06)],
    "tostadas_huevo": [("Malísimo,", 15.12), ("se", 15.66), ("queda", 15.80), ("flaco.", 15.94)],
    "cereales": [("Excelente,", 41.13), ("aumenta", 41.68), ("de", 42.02), ("peso.", 42.14)],
    "ensalada": [("No", 26.26), ("sirve", 26.46), ("para", 26.70), ("ectomorfos,", 26.86), ("te", 27.30), ("queda", 27.41), ("flaco.", 27.54)],
    "pasta": [("Buena", 21.91), ("combinación,", 22.23), ("aumenta", 22.80), ("de", 23.23), ("peso.", 23.34)],
    "batido": [("Pésimos", 30.42), ("ingredientes,", 30.82), ("flaco.", 31.36)],
}
W = []
for b in C["blocks"]:
    n = b["name"]
    for tab, key, size in ((VO, "vo", 78 if n != "cta" else 60), (VER, "ver", 60)):
        ws = tab.get(n, [])
        for i, (w, s) in enumerate(ws):
            off = b[key][0] - b[key + "_src"]
            e = ws[i + 1][1] + off if i + 1 < len(ws) else b[key][1]
            W.append({"w": w, "s": round(max(0, s + off), 3), "e": round(e, 3), "size": size, "b": n, "k": key})
W[0]["s"] = 0.0


def t(b, word):
    return next(w["s"] for w in W if w["b"] == b and w["k"] == "vo" and w["w"].lower().startswith(word))


ov, sfx = [], []
snd = lambda name, at, vol: sfx.append({"src": f"assets/sfx/{name}.wav", "at": round(max(0, at), 2), "volume": vol})
R = "assets/banco/recortes/"
LX, RX, PX = 0.16, 0.84, 0.52
ROW0, STEP = 0.232, 0.0655
CLICK, ERR, OK = 1.0, 0.5, 0.3
Y = BL["cta"]["t0"]
count = {"L": 0, "R": 0}


def food(b, *parts, small=0.34):
    """parts: (archivo, alto_px, cuándo, dx, dy)"""
    side = BL[b]["side"]; n = count[side]; count[side] += 1
    ps = [{"src": R + a + ".png", "h": h, "at": round(at, 3), "dx": dx, "dy": dy} for a, h, at, dx, dy in parts]
    fly = BL[b]["fly"]
    ov.append({"kind": "foodSticker", "from": ps[0]["at"], "to": Y, "flyAt": fly, "parts": ps, "x": PX, "y": 0.70,
               "toX": LX if side == "L" else RX, "toY": round(ROW0 + STEP * n, 4), "small": small})
    for q in ps:
        snd("click", q["at"], CLICK)
    snd("error" if side == "L" else "correct", fly + 0.36, ERR if side == "L" else OK)


for text, color, x in (("FLACO OTRO\nAÑO MÁS", "red", 0.2), ("AUMENTA\nDE PESO", "green", 0.8)):
    ov.append({"kind": "label", "from": -0.6, "to": Y, "text": text, "color": color, "x": x, "y": 0.165, "size": 46})

food("yogur", ("yogur_proteico_yopro", 340, -0.6, 0, 0), small=0.31)
food("carne", ("bife_con_papas", 310, t("carne", "carne"), 0, 0))
food("avena", ("avena_bowl", 320, t("avena", "avena"), 0, 0))
food("tostadas_mani", ("pan_tostado", 340, t("tostadas_mani", "tostadas"), -90, 10), ("pasta_de_mani_entrenuts", 330, t("tostadas_mani", "pasta"), 130, 0), small=0.33)
food("tostadas_huevo", ("desayuno_huevos_tostadas", 320, t("tostadas_huevo", "tostadas"), 0, 0))
food("cereales", ("cereales_bowl", 300, t("cereales", "cereales"), 0, 30), ("pasta_de_mani_maniking", 270, t("cereales", "pasta"), -250, 10),
     ("miel_frasco", 270, t("cereales", "miel"), 235, 10), ("yogur_entero_natural", 230, t("cereales", "yogur"), 125, 125), small=0.31)
food("ensalada", ("ensalada_pollo", 320, t("ensalada", "ensalada"), 0, 0))
food("pasta", ("spaghetti_albondigas", 370, t("pasta", "pasta"), 0, 0))
food("batido", ("shaker_batido", 400, t("batido", "batido"), -80, 0), ("whey_gold_standard", 320, t("batido", "whey"), 110, 35), small=0.29)

# ===== CTA =====
ov.append({"kind": "resourceCover", "from": round(t("cta", "lista") - 0.1, 2), "to": END, "x": 0.5, "y": 0.15, "w": 0.3, "kicker": "LISTA COMPLETA", "big": "LISTA",
           "title": "LOS MEJORES", "pill": "CARBOS Y GRASAS", "subtitle": "PARA SUBIR DE PESO", "images": ["assets/banco/papas_horno.jpg", "assets/banco/palta.jpg"]})
snd("click", t("cta", "lista") - 0.1, CLICK)
ov.append({"kind": "cta", "from": round(t("cta", "comentá"), 2), "to": END, "word": "LISTA", "y": 0.90, "color": "#ffe34d"})

plan = {"fps": 30, "width": 1080, "height": 1920, "video": "jobs/reel14/raw.mp4", "segments": [{"src": 0, "dur": END}],
        "words": [{k: w[k] for k in ("w", "s", "e", "size")} for w in W], "layout": {"type": "full"},
        "subtitles": {"style": "word", "font": "montserrat", "size": 60, "y": 0.475, "x": 0.5}, "overlays": ov, "sfx": sorted(sfx, key=lambda x: x["at"]),
        "music": {"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": 0.13}}  # voz del corte a -19 LUFS
json.dump({"plan": plan}, open(os.path.join(J, "plan.json"), "w"), ensure_ascii=False, indent=1)
print(len(ov), "overlays", END)
