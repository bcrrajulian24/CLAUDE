"""Overlays del reel04 (F12 green screen clásico, la proteína te deja flaco -> priorizar carbohidratos).
Uso: python3 -I jobs/reel04/overlays.py  (después de words_from_cut.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from f12 import F12

R = F12(HERE)
for i, w in ((13, "ectomorfo"), (64, "hace"), (177, "rendir"), (203, "de"), (304, "saciedad"), (340, "Comentá"), (341, "CARBOS")):
    R.fix_word(i, w)
R.merge_words(112, 113)
R.merge_words(109, 110)
F = "assets/fotos/"
E = R.end

# 1. Gancho: antes + después, barrera de los 65 kg
R.add(kind="title", **{"from": 0, "to": 3.4}, text="Rompé la barrera\nde los 65 KG", y=0.43, size=66)
R.split(0, 3.48, F + "antes-01-buzo-camino.jpg", F + "despues-02-musculosa-negra.jpg", delay=0.8)
R.board(3.48, 6.34, "LA BARRERA")
R.add(kind="bigNumber", **{"from": 3.5, "to": 6.34}, value=65, start=55, suffix=" kg", y=0.25, size=170, color="red")
R.chip(5.3, 6.34, "Lo mismo que en tu adolescencia", "gray", 0.4, "lg")
# 2. La proteína te deja flaco
R.food(6.34, 9.94, "proteina_scoop_polvo")
R.add(kind="redX", **{"from": 8.6, "to": 9.94}, x=0.5, y=0.25, size=0.45)
R.s("error", 8.6, 0.045)
R.food(9.94, 11.9, "pechuga_pollo")
# 3. Restás margen a carbos y grasas
R.board(11.9, 20.46, "TUS MACROS")
R.add(kind="bars", **{"from": 11.9, "to": 20.46}, y=0.27, w=0.86, h=0.19, items=[
    {"label": "Proteína", "color": "red", "from": 1.0, "to": 0.45, "at": 15.6},
    {"label": "Carbos", "color": "orange", "from": 0.25, "to": 1.0, "at": 18.9, "tag": "+ rendimiento"},
    {"label": "Grasas", "color": "yellow", "from": 0.25, "to": 0.7, "at": 17.3, "tag": "+ calorías"},
])
R.chip(13.0, 15.6, "Sin margen", "red", 0.15, "lg", x=0.62)
R.s("correct", 17.3, 0.1)
R.s("correct", 18.9, 0.12)
# 4. El límite: 1,2 – 1,6 g por kg
R.board(20.46, 24.0, "TU LÍMITE DE PROTEÍNA")
R.add(kind="bigNumber", **{"from": 21.0, "to": 24.0}, value=0, text="1,2 – 1,6", y=0.25, size=160, color="blue")
R.chip(22.4, 24.0, "gramos por kilo de peso", "blue", 0.37, "lg")
# 5. Pasarte: más saciedad, digestión lenta, menos espacio
R.board(24.0, 30.76, "SI TE PASÁS")
R.icon(24.6, 30.76, "stomach", "red", 0.27, 0.25, "Más saciedad", 130, "lg")
R.icon(25.6, 30.76, "clock", "orange", 0.73, 0.25, "Digestión lenta", 130, "lg")
R.chip(27.4, 30.76, "Menos espacio para el resto", "red", 0.425, "lg")
R.s("error", 27.4, 0.045)
# 6. Paso 1: carbos de rápida absorción antes y después de entrenar
R.food(30.76, 33.4, "banana_pelada")
R.board(33.4, 39.44, "RÁPIDA ABSORCIÓN")
R.chip(33.4, 39.44, "Antes de entrenar", "orange", 0.15, "lg", x=0.28)
R.chip(33.9, 39.44, "Después", "orange", 0.15, "lg", x=0.75)
R.add(kind="meter", **{"from": 34.6, "to": 39.44}, mode="fill", y=0.26, w=0.8, value=1, color="green", label="Glucógeno")
R.icon(35.6, 39.44, "bolt", "yellow", 0.3, 0.37, None, 90)
R.chip(35.6, 39.44, "Rendir", "yellow", 0.43, "md", x=0.3)
R.icon(36.9, 39.44, "battery", "green", 0.7, 0.37, None, 90)
R.chip(36.9, 39.44, "Recuperar", "green", 0.43, "md", x=0.7)
# 7. Resto del día: absorción lenta
R.food(39.44, 42.88, "avena_bowl")
R.board(42.88, 45.96, "ABSORCIÓN LENTA")
R.icon(42.9, 45.96, "rice", "green", 0.27, 0.26, "Más fibra", 130, "lg")
R.icon(44.4, 45.96, "clock", "teal", 0.73, 0.26, "Digestión más lenta", 130, "lg")
# 8. Proteínas y grasas: porción pequeña en 4 comidas, máx 20 %
R.board(45.96, 50.54, "PROTEÍNAS Y GRASAS", "una porción pequeña")
for k, x in enumerate((0.13, 0.375, 0.625, 0.87)):
    R.icon(47.6 + 0.25 * k, 50.54, "plate", "gray", x, 0.27, f"Comida {k + 1}", 110, "md")
R.board(50.54, 54.7, "SIN PASARTE DEL")
R.add(kind="bigNumber", **{"from": 50.6, "to": 54.7}, value=20, start=0, suffix=" %", y=0.24, size=180, color="red")
R.chip(52.9, 54.7, "de las calorías del día", "red", 0.38, "lg")
# 9. El macro que más impacta: carbohidrato
R.board(54.7, 63.88, "EL CARBOHIDRATO")
R.icon(55.6, 63.88, "bolt", "orange", 0.5, 0.2, "Más rendimiento", 120, "lg")
R.chip(60.2, 63.88, "Más fácil de incluir", "green", 0.33, "lg", x=0.5)
R.chip(61.3, 63.88, "Menos saciedad", "green", 0.395, "lg", x=0.3)
R.chip(62.6, 63.88, "Más calorías", "green", 0.395, "lg", x=0.73)
R.s("correct", 62.6, 0.12)
R.food(63.88, 66.64, "arroz_y_fideos")
R.s("correct", 65.4, 0.1)
# 10. CTA: portada del recurso del usuario (carbos rápida/lenta)
R.split(66.64, E + 3, F + "antes-03-playa-silla-roja.jpg", F + "despues-04-espejo-musculosa-verde-b.jpg")
R.add(kind="resourceCover", **{"from": 66.9, "to": E + 3}, x=0.5, y=0.25, w=0.38, src="assets/leadmagnets/carbos-rapida-lenta.jpg")
R.add(kind="cta", **{"from": 69.48, "to": E}, word="CARBOS", y=0.885)
R.s("zoom_in", 69.48, 0.25)
R.save(music_vol=0.08)
