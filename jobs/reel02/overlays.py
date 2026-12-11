"""Overlays del reel02 (formato F11 infografía green screen). Uso: python3 -I jobs/reel02/overlays.py"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "plan.json")))
p = P["plan"]
END = round(p["segments"][0]["dur"], 2)
ov, sfx = [], []


def chip(a, b, text, color, y, size="md", x=0.5):
    ov.append({"kind": "chip", "from": a, "to": b, "text": text, "color": color, "size": size, "y": y, "x": x})


def icon(a, b, name, color, x, y, label=None, size=110):
    ov.append({"kind": "icon", "from": a, "to": b, "icon": name, "color": color, "x": x, "y": y, "label": label, "size": size})
    sfx.append({"src": "assets/sfx/click.wav", "at": a, "volume": 0.1})


def s(name, at, vol):
    sfx.append({"src": f"assets/sfx/{name}.wav", "at": at, "volume": vol})


# secciones: cambio de lugar de la persona en seco
SECTIONS = [0, 3.8, 11.1, 17.95, 22.95, 28.85, 34.7, 42.1, 49.0, 54.3, 60.8]
XS = [0.5, 0.67, 0.33, 0.5, 0.67, 0.33, 0.5, 0.67, 0.33, 0.5, 0.5]
p["layout"] = {"type": "infoGreen", "scale": 0.7, "positions": [{"at": a, "x": x} for a, x in zip(SECTIONS, XS)]}
# regla del usuario: subtítulos palabra por palabra SIEMPRE (salvo formato crudo a cámara), blancos, a la altura del pecho
p["subtitles"] = {"style": "word", "font": "montserrat", "size": 58, "y": 0.83}

# línea de tiempo por etapas (3.8 – 54.3)
STEPS = ["El error", "El efecto", "La solución", "Tu límite"]
for i, (a, b, c) in enumerate([(3.8, 11.1, "red"), (11.1, 22.95, "red"), (22.95, 42.1, "green"), (42.1, 54.3, "blue")]):
    ov.append({"kind": "stepper", "from": a, "to": b, "steps": STEPS, "active": i, "color": c, "intro": i == 0})

# 1. Gancho (0 – 3.8)
ov.append({"kind": "photo", "from": 0, "to": 3.8, "src": "assets/fotos/antes-04-selfie-sin-remera.jpg", "x": 0.29, "y": 0.22, "w": 0.34, "h": 0.25, "label": "Ectomorfo", "color": "gray", "rotate": -3})
# regla del usuario: si aparece la foto de antes, SIEMPRE también la de después (sticker recortado o foto)
ov.append({"kind": "sticker", "from": 0.9, "to": 3.8, "src": "assets/fotos/recortes/despues-01-calzoncillo-abs.png", "x": 0.73, "y": 0.25, "h": 0.33, "outline": False})
s("click", 0.9, 0.1)
chip(2.45, 3.8, "Priorizar la proteína", "red", 0.45, "xl")
s("zoom_in", 0, 0.3)
s("error", 2.6, 0.045)

# 2. El error (3.8 – 11.1)
chip(3.85, 11.1, "El peor error", "red", 0.17, "lg")
chip(4.6, 11.1, "Todos los ectomorfos", "gray", 0.225, "md")
ov.append({"kind": "flow", "from": 6.4, "to": 11.1, "y": 0.37, "size": 105, "items": [
    {"icon": "shaker", "color": "red", "label": "Más proteína", "at": 6.6},
    {"icon": "muscle", "color": "green", "label": "¿Más músculo?", "at": 8.2}]})
s("click", 6.6, 0.1); s("click", 8.2, 0.1)
ov.append({"kind": "icon", "from": 10.2, "to": 11.1, "icon": "cross", "color": "red", "x": 0.5, "y": 0.355, "size": 230, "card": False})
chip(10.3, 11.1, "Error garrafal", "red", 0.5, "lg")
s("error", 10.25, 0.045)

# 3. El efecto (11.1 – 17.95)
ov.append({"kind": "panel", "from": 11.2, "to": 17.95, "title": "Proteína en exceso", "y": 0.285, "h": 0.215, "size": 84, "items": [
    {"icon": "stomach", "color": "red", "label": "Muy lleno", "at": 12.9},
    {"icon": "warning", "color": "orange", "label": "Inflamado", "at": 14.7},
    {"icon": "chartDown", "color": "red", "label": "Menos calorías", "at": 16.1}]})
for t in (12.9, 14.7, 16.1):
    s("click", t, 0.1)

# 4. Un gramo menos (17.95 – 22.95)
chip(18.1, 22.95, "Cada gramo extra de proteína", "red", 0.16, "lg")
ov.append({"kind": "bars", "from": 18.4, "to": 22.95, "y": 0.34, "h": 0.2, "w": 0.84, "items": [
    {"label": "Proteína", "color": "red", "from": 0.45, "to": 0.85, "at": 19.4, "tag": "+1 g"},
    {"label": "Carbos", "color": "orange", "from": 0.7, "to": 0.38, "at": 21.3, "tag": "−1 g"},
    {"label": "Grasas", "color": "yellow", "from": 0.55, "to": 0.28, "at": 22.2, "tag": "−1 g"}]})
s("error", 21.4, 0.04); s("error", 22.3, 0.04)

# 5. Carbos y grasas: lo importante (22.95 – 28.85)
chip(23.0, 28.85, "Los más importantes", "green", 0.16, "lg")
icon(23.6, 28.85, "rice", "orange", 0.3, 0.29, "Carbohidratos")
icon(24.4, 28.85, "drop", "yellow", 0.7, 0.29, "Grasas")
ov.append({"kind": "meter", "from": 26.5, "to": 28.85, "mode": "fill", "y": 0.45, "w": 0.8, "label": "Calorías", "value": 0.9, "color": "orange"})
ov.append({"kind": "meter", "from": 27.7, "to": 28.85, "mode": "fill", "y": 0.51, "w": 0.8, "label": "Rendimiento", "value": 0.85, "color": "green"})
s("correct", 26.6, 0.12); s("correct", 27.8, 0.12)

# 6. Rendimiento semana a semana (28.85 – 34.7)
chip(29.0, 34.7, "Priorizando carbos", "orange", 0.16, "lg")
ov.append({"kind": "curve", "from": 31.3, "to": 34.7, "shape": "rise", "shape2": "flat", "color": "green", "axis": "Cargas", "y": 0.33, "w": 0.74, "h": 0.14, "draw": 2.2})
chip(32.1, 34.7, "Repeticiones y cargas", "green", 0.235, "sm", 0.66)
chip(33.2, 34.7, "Semana a semana", "green", 0.46, "md")
s("correct", 33.3, 0.12)

# 7. Grasas + "desayunos como este" (34.7 – 42.1)
chip(35.0, 42.1, "Priorizando grasas", "yellow", 0.16, "lg")
icon(37.1, 40.1, "heart", "red", 0.3, 0.3, "Más ricas")
icon(38.5, 40.1, "fire", "orange", 0.7, 0.3, "Más calorías")
ov.append({"kind": "photo", "from": 40.15, "to": 42.1, "src": "assets/banco/huevos_revueltos.jpg", "x": 0.5, "y": 0.32, "w": 0.4, "h": 0.2, "label": "Solo proteína", "color": "red", "cross": 41.6})
s("click", 40.15, 0.12); s("error", 41.6, 0.045)

# 8. Tu límite de proteína (42.1 – 49.0)
chip(42.2, 49.0, "Tu rango de proteína", "blue", 0.16, "lg")
ov.append({"kind": "bigNumber", "from": 44.1, "to": 49.0, "value": 0, "text": "1,2 – 1,6", "y": 0.27, "size": 150})
chip(46.0, 49.0, "gramos por kilo de peso", "gray", 0.345, "md")
ov.append({"kind": "meter", "from": 46.8, "to": 49.0, "mode": "gradient", "reverse": True, "y": 0.43, "w": 0.78, "markers": [
    {"at": 0.25, "color": "green", "label": "Suficiente"},
    {"at": 0.9, "color": "red", "label": "Exceso", "delay": 1.7}]})
s("click", 44.1, 0.1); s("error", 48.55, 0.045)

# 9. A dónde va el exceso (49.0 – 54.3)
ov.append({"kind": "panel", "from": 49.1, "to": 54.3, "title": "Proteína de más", "y": 0.285, "h": 0.215, "size": 84, "items": [
    {"icon": "shaker", "color": "red", "label": "Exceso", "at": 49.4},
    {"icon": "drop", "color": "yellow", "label": "Grasa", "at": 51.7},
    {"icon": "drop", "color": "teal", "label": "Orina y sudor", "at": 53.6}]})
for t in (49.4, 51.7, 53.6):
    s("click", t, 0.1)

# 10. Glucosa = combustible (54.3 – 60.8)
ov.append({"kind": "panel", "from": 54.4, "to": 60.8, "title": "Carbohidratos", "y": 0.285, "h": 0.215, "size": 84, "items": [
    {"icon": "rice", "color": "orange", "label": "Glucosa", "at": 55.2},
    {"icon": "bolt", "color": "yellow", "label": "Combustible", "at": 57.3},
    {"icon": "batteryFull", "color": "green", "label": "Recuperación", "at": 59.2}]})
chip(58.1, 60.8, "Más rendimiento", "green", 0.49, "md")
for t in (55.2, 57.3, 59.2):
    s("click", t, 0.1)
s("correct", 58.2, 0.12)

# 11. CTA (60.8 – fin)
chip(60.85, END, "Comentá CARBO", "blue", 0.15, "xl")
# regla del usuario: SIEMPRE portada del recurso en el CTA (inventada con este diseño o la que mande él)
ov.append({"kind": "resourceCover", "from": 61.5, "to": END, "x": 0.3, "y": 0.385, "w": 0.3, "kicker": "RECETARIO PDF", "big": "30", "title": "RECETAS",
           "pill": "DE +700 KCAL", "subtitle": "PARA SUBIR DE PESO", "images": ["assets/banco/tostada_francesa_banana_mani.jpg", "assets/banco/spaghetti_bolognesa.jpg"]})
ov.append({"kind": "bigNumber", "from": 62.2, "to": END, "value": 30, "start": 0, "x": 0.71, "y": 0.29, "size": 170, "color": "orange"})
chip(62.5, END, "recetas", "orange", 0.375, "lg", 0.71)
chip(63.2, END, "de +700 calorías", "green", 0.44, "md", 0.71)
s("zoom_in", 60.85, 0.18); s("correct", 63.3, 0.12)

def rt(t):
    if t == END:
        return END
    if t < 18.0:
        return t
    if t < 42.1:
        return round(t - 0.44, 2)
    if t < 44.05:
        return round(41.66 + (t - 42.1) * 0.05, 2)  # la toma cortada ya no existe: arranca la sección
    return round(t - 0.44 - 1.93, 2)


for o in ov:
    for k in ("from", "to", "cross", "check"):
        if k in o:
            o[k] = rt(o[k])
    for it in o.get("items", []) if isinstance(o.get("items"), list) else []:
        if "at" in it:
            it["at"] = rt(it["at"])
for x in sfx:
    x["at"] = rt(x["at"])
p["layout"]["positions"] = [{"at": rt(q["at"]), "x": q["x"]} for q in p["layout"]["positions"]]
p["overlays"] = ov
p["sfx"] = sorted(sfx, key=lambda x: x["at"])
p["music"] = {"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": 0.15}  # reel02: 0.19 quedó un poco alta
json.dump(P, open(os.path.join(HERE, "plan.json"), "w"), ensure_ascii=False, indent=1)
print("overlays:", len(ov), "sfx:", len(sfx), "dur:", END)
