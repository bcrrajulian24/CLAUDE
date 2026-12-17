"""Reel06 – F7 Tier list (copia del formato de R07): nutrición para ectomorfos.
Tabla S/A/B/C/D arriba, él abajo (crudo horizontal 1024x576). Cada ítem aparece como badge sobre él cuando lo nombra
y vuela a su fila al decir "categoría X". Entre ítems, imágenes de apoyo (banco del usuario + íconos 3D Fluent Emoji).
Uso: python3 -I jobs/reel06/overlays.py   (después de render_cut.py + words_from_cut.py)
"""
import json, os

J = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(J, "plan.json")
P = json.load(open(path))
p = P["plan"]
W = p["words"]
END = round(sum(s["dur"] for s in p["segments"]), 2)

# En el audio dice "categoría D" para los carbos rápidos, pero por lo que explica (rinden mejor, ganar músculo) va en S.
for w in W:
    if 37.4 < w["s"] < 37.9 and w["w"].startswith("D"):
        w["w"] = "S."

R = "assets/banco/recortes/"
E = "assets/iconos3d/"
S, A, B, C, D = range(5)
ov, sfx = [], []


def s(name, at, vol):
    sfx.append({"src": f"assets/sfx/{name}.wav", "at": round(at, 2), "volume": vol})


def item(a, fly, row, slot, title, imgs, color):
    ov.append({"kind": "tierItem", "from": a, "to": END, "flyAt": fly, "row": row, "slot": slot,
               "title": title, "imgs": imgs, "color": color})
    s("click", a, 1.0)
    if row == D:
        s("error", fly + 0.45, 0.5)
    elif row == S:
        s("correct", fly + 0.45, 0.3)
    else:
        s("click", fly + 0.45, 0.6)


def pop(a, b, imgs, label=None, color="#ffffff", click=True, h=175, y=0.84):
    ov.append({"kind": "pop", "from": a, "to": b, "imgs": imgs, "label": label, "labelColor": color, "h": h, "y": y})
    if click:
        s("click", a, 1.0)


RED, GREEN, YELLOW = "#ff3b3b", "#39ff5a", "#ffd60a"

# Gancho: cartel blanco sobre la tabla (como "TIER LIST: ENTRENAMIENTO ECTOMORFOS‼️" en R07)
ov.append({"kind": "card", "from": 0, "to": 2.1, "text": "TIER LIST:\nNUTRICIÓN\nECTOMORFOS‼️", "y": 0.225})

# 1) Batidos de proteína -> D
item(0.0, 2.04, D, 0, "BATIDOS DE\nPROTEÍNA", [{"src": R + "whey_gold_standard.png"}, {"src": E + "cupstraw.png", "h": 0.8}], "#c8102e")
pop(2.55, 4.95, [{"src": R + "whey_gold_standard.png"}, {"src": E + "cross.png", "h": 0.7, "dx": -40}], "INNECESARIO", RED, click=False)

# 2) Proteína después de entrenar -> C
item(5.04, 6.84, C, 0, "PROTEÍNA\nPOST ENTRENO", [{"src": R + "pechuga_pollo.png", "h": 0.8}, {"src": E + "manlift.png"}], "#1f6fd6")
pop(7.35, 9.2, [{"src": E + "check.png", "h": 0.8}], "IMPORTANTE", GREEN, click=False)
pop(9.2, 12.05, [{"src": E + "stopwatch.png", "h": 0.85}], "NO ES PRIORIDAD", YELLOW, click=False)

# 3) Ultraprocesados para sumar calorías -> D ("Pésimo")
item(12.16, 15.36, D, 1, "ULTRA\nPROCESADOS", [{"src": E + "hamburger.png"}, {"src": E + "fries.png"}, {"src": E + "donut.png", "h": 0.85}], "#d61f1f")
pop(15.75, 20.05, [{"src": E + "pizza.png"}, {"src": E + "hotdog.png"}, {"src": E + "candy.png", "h": 0.85}], "COMIDA CHATARRA", RED)
pop(20.1, 22.05, [{"src": E + "syringe.png"}], "INSULINA ↓", RED, click=False)
pop(22.05, 23.75, [{"src": E + "bread.png"}, {"src": E + "rice.png"}], "ASIMILACIÓN ↓", RED)

# 4) Snacks entre comidas -> C
item(23.82, 25.48, C, 1, "SNACKS ENTRE\nCOMIDAS", [{"src": E + "cookie.png", "h": 0.85}, {"src": E + "pretzel.png", "h": 0.85}, {"src": E + "clock.png", "h": 0.9}], "#7b3fe4")
pop(25.8, 28.4, [{"src": E + "doctor.png"}], "NUTRICIONISTAS", "#ffffff", click=False)
pop(28.84, 31.9, [{"src": E + "plate.png", "h": 0.75}] * 3, "3 COMIDAS = SUPERÁVIT", GREEN, h=170)
s("correct", 30.42, 0.3)
pop(31.9, 34.3, [{"src": E + "cookie.png", "h": 0.85}, {"src": E + "cross.png", "h": 0.7, "dx": -40}], "NO HACE FALTA", RED, click=False)

# 5) Carbohidratos rápidos pre y post entrenamiento -> S
item(34.42, 37.62, S, 0, "CARBOS RÁPIDOS\nPRE Y POST", [{"src": R + "banana.png", "h": 0.85}, {"src": R + "miel_frasco.png"}, {"src": E + "rice.png", "h": 0.8}], "#e07800")
pop(38.36, 41.4, [{"src": E + "battery.png"}, {"src": E + "bolt.png", "h": 0.8}], "GLUCÓGENO LLENO", GREEN, click=False)
pop(41.45, 44.4, [{"src": E + "manlift.png"}], "+ RENDIMIENTO", GREEN, click=False)
pop(44.4, 45.45, [{"src": E + "biceps.png"}], "+ MÚSCULO", GREEN, click=False)
s("correct", 44.46, 0.3)

# CTA: portada real del recurso (10 carbos rápida / lenta) sobre la tabla + “10” 👇
ov.append({"kind": "glowCard", "from": 46.38, "to": END, "src": "assets/leadmagnets/carbos-rapida-lenta.jpg", "x": 0.5, "y": 0.225, "h": 0.41})
s("click", 46.38, 1.0)
pop(47.75, 49.1, [{"src": R + "banana.png", "h": 0.85}, {"src": R + "miel_frasco.png"}], "RÁPIDA", RED)
pop(49.1, 50.1, [{"src": R + "avena_bowl.png"}], "LENTA", GREEN)
ov.append({"kind": "cta", "from": 50.14, "to": END, "word": "10", "emoji": "👇", "y": 0.86})

for o in ov:
    o["from"], o["to"] = round(o["from"], 2), round(min(o["to"], END), 2)
p["layout"] = {"type": "tierList"}
p["subtitles"] = {"style": "word", "font": "montserrat", "size": 62, "y": 0.725}
p["overlays"] = ov
p["sfx"] = sorted(sfx, key=lambda x: x["at"])
# voz cortada -20.9 LUFS -> circadian 0.13 (regla: 0.15 con voz a -20 LUFS)
p["music"] = {"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": 0.13}
json.dump(P, open(path, "w"), ensure_ascii=False, indent=1)
print("overlays:", len(ov), "sfx:", len(sfx), "dur:", END)
