"""Reel09 – F6 "voz en off y sticker de alimentos" (R06): la voz en off nombra la comida, él da el veredicto con la mano
y el sticker vuela a esa columna. En este crudo señala FLACO hacia la izquierda de la pantalla y AUMENTA hacia la derecha.
Correr después de make_plan.py + cut_keep.py:  python3 -I jobs/reel09/overlays.py"""
import json, os

J = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(J, "plan.json")))
p = P["plan"]
RAW = json.load(open(os.path.join(J, "transcript.json")))  # tiempos del crudo


def m(x):  # crudo -> línea de tiempo cortada
    acc = 0.0
    for g in p["segments"]:
        if x < g["src"]:
            return acc
        if x <= g["src"] + g["dur"]:
            return acc + x - g["src"]
        acc += g["dur"]
    return acc


END = round(sum(g["dur"] for g in p["segments"]), 3)
FIX = {"tuna": "atún", "algondigas": "albóndigas", "querrás": "querés"}
OFF = [(0, 2.05), (3.6, 5.4), (6.8, 8.0), (9.9, 11.05), (12.1, 13.6), (15.3, 16.6)]  # voz en off (segundos del crudo)
W = []
for i, w in enumerate(RAW):
    t = w["w"].strip()
    if t == "y" and RAW[i + 1]["w"].strip() == "magra":  # "carne magra"
        W[-1]["e"] = round(m(w["e"]), 3)
        continue
    core = t.strip(",.")
    t = t.replace(core, FIX.get(core, core))
    d = {"w": t, "s": round(m(w["s"]), 3), "e": round(m(w["e"]), 3)}
    if any(a <= w["s"] < b for a, b in OFF):
        d["size"] = 78
    W.append(d)
for i, w in enumerate(W):  # "tu" quedó con duración 0
    if w["w"] == "tu" and w["e"] - w["s"] < 0.05:
        w["s"] = round(w["s"] - 0.14, 3)
p["words"] = W


def t(word, after=0.0):
    for w in W:
        if w["s"] >= after - 1e-3 and w["w"].lower().strip(",.").startswith(word):
            return w["s"]
    raise KeyError((word, after))


ov, sfx = [], []
s = lambda name, at, vol: sfx.append({"src": f"assets/sfx/{name}.wav", "at": round(at, 2), "volume": vol})
R = "assets/banco/recortes/"
LX, RX = 0.215, 0.785
ROWS = [0.236, 0.302, 0.368, 0.434]
count = {"L": 0, "R": 0}
Y = m(17.32)  # "Y si querés…": se va la comida y entra el CTA


def food(fly, side, *parts, small=0.36):
    """parts: (archivo, alto_px, cuándo, dx, dy)"""
    n = count[side]
    count[side] += 1
    ps = [{"src": R + a + ".png", "h": h, "at": round(at, 3), "dx": dx, "dy": dy} for a, h, at, dx, dy in parts]
    ov.append({"kind": "foodSticker", "from": ps[0]["at"], "to": Y, "flyAt": round(m(fly), 3), "parts": ps, "x": 0.475,
               "toX": LX if side == "L" else RX, "toY": ROWS[n], "small": small})
    for q in ps:
        s("click", max(0, q["at"]), 0.85)
    s("error" if side == "L" else "correct", m(fly) + 0.36, 0.42 if side == "L" else 0.26)


ov.append({"kind": "label", "from": -0.6, "to": Y, "text": "FLACO EL\nPRÓXIMO AÑO", "color": "red", "x": LX, "y": 0.165, "size": 46})
ov.append({"kind": "label", "from": -0.6, "to": Y, "text": "AUMENTA\nDE PESO", "color": "green", "x": RX, "y": 0.165, "size": 46})

food(2.10, "L", ("avena_yogur_frutillas", 330, -0.6, 0, 0))
en = t("ensalada")
food(5.50, "L", ("ensalada_pollo", 310, en, 0, -10), ("atun_bowl", 165, t("atún"), -185, 95), ("huevo_duro", 130, t("huevo"), 175, 105), small=0.34)
food(7.98, "R", ("spaghetti_albondigas", 350, t("pasta"), 0, 0), small=0.35)
food(11.05, "L", ("batido_proteina", 390, t("batido"), 0, 0), small=0.31)
food(13.70, "L", ("bife_con_papas", 310, t("carne"), 0, 0))
food(16.62, "R", ("tostada_francesa_banana_mani", 340, t("tostadas"), 0, 0))

# ===== CTA =====
ov.append({"kind": "resourceCover", "from": round(t("lista") - 0.1, 2), "to": END, "x": 0.5, "y": 0.195, "w": 0.36, "kicker": "LISTA COMPLETA", "big": "20",
           "title": "MEJORES", "pill": "CARBOS Y GRASAS", "subtitle": "PARA SUBIR DE PESO", "images": ["assets/banco/papas_horno.jpg", "assets/banco/palta.jpg"]})
s("click", t("lista") - 0.1, 0.85)
ov.append({"kind": "cta", "from": round(t("comentá"), 2), "to": END, "word": "LISTA", "y": 0.895, "color": "#ffe34d"})

p["layout"] = {"type": "full"}
p["subtitles"] = {"style": "word", "font": "montserrat", "size": 60, "y": 0.55, "x": 0.475}
p["overlays"] = ov
p["sfx"] = sorted(sfx, key=lambda x: x["at"])
p["music"] = {"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": 0.12}  # voz del crudo a -21.7 LUFS
json.dump(P, open(os.path.join(J, "plan.json"), "w"), ensure_ascii=False, indent=1)
print("overlays", len(ov), "sfx", len(sfx), "dur", END, p["segments"])
