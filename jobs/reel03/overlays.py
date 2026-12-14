"""Overlays del reel03 (F12 green screen clásico, rutina + método top set / back off).
Uso: python3 -I jobs/reel03/overlays.py  (después de words_from_cut.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from f12 import F12

R = F12(HERE)
for i, w in ((188, "sin"), (237, "hacer"), (288, "Combinás"), (365, "CLASE")):
    R.fix_word(i, w)
RUT = "assets/rutinas/rutina_empuje_lineal_4x10.jpg"
F = "assets/fotos/"

# 1. Gancho: "tu rutina se vea como esta" -> la rutina; "el cuerpo de tu adolescencia" -> antes + después
R.add(kind="title", **{"from": 0, "to": 3.1}, text="Tu rutina te\nmantiene FLACO", y=0.43, size=66)
R.media(0, 2.0, RUT, fit="contain", h=0.385, y=0.005, zoom=False, click=False)
R.split(2.0, 4.66, F + "antes-05-remera-roja-adolescente.jpg", F + "despues-01-calzoncillo-abs.jpg", delay=0.8)
# 2. La regla: priorizar volumen (series x repeticiones)
R.board(4.66, 9.36, "VOLUMEN", "series × repeticiones")
R.add(kind="bigNumber", **{"from": 6.0, "to": 9.36}, value=0, text="4 × 10", y=0.27, size=150)
R.chip(8.22, 9.36, "¿Más masa muscular?", "gray", 0.4, "lg")
# 3. El error de todos los flacos
R.media(9.36, 11.5, F + "antes-04-selfie-sin-remera.jpg", focus="50% 20%")
R.add(kind="redX", **{"from": 10.2, "to": 11.5}, x=0.5, y=0.25, size=0.5)
R.s("error", 10.2, 0.045)
# 4. Lo que lográs: calorías, fatiga, mismas mancuernas
R.board(11.5, 18.92, "LO ÚNICO QUE LOGRÁS")
R.icon(12.3, 18.92, "fire", "orange", 0.2, 0.27, "Más calorías", 120)
R.icon(13.9, 18.92, "battery", "red", 0.5, 0.27, "Más fatiga", 120)
R.icon(15.9, 18.92, "dumbbell", "gray", 0.8, 0.27, "Mismas mancuernas", 120)
R.chip(16.6, 18.92, "10 kg", "gray", 0.42, "lg", x=0.66)
R.chip(16.9, 18.92, "12 kg", "gray", 0.42, "lg", x=0.86)
R.chip(17.8, 18.92, "hace años", "red", 0.42, "lg", x=0.25)
# 5. La solución: menos y mejor
R.board(18.92, 21.64, "LA SOLUCIÓN")
R.chip(18.95, 21.64, "Hacer más", "red", 0.2, "xl")
R.add(kind="redX", **{"from": 19.5, "to": 21.64}, x=0.5, y=0.2, size=0.2)
R.s("error", 19.5, 0.045)
R.chip(20.1, 21.64, "Menos y de mejor calidad", "green", 0.33, "xl")
R.s("correct", 20.1, 0.12)
# 6. 2 o 3 series máximo
R.board(21.64, 25.88, "SERIES POR EJERCICIO")
R.add(kind="bigNumber", **{"from": 22.3, "to": 25.88}, value=0, text="2 – 3", y=0.26, size=170, color="green")
R.chip(23.9, 25.88, "máximo", "green", 0.39, "xl")
# 7. Rangos de repeticiones en lugar de series lineales 3x12 / 4x10
R.board(25.88, 29.0, "RANGOS DE REPETICIONES", "en lugar de series lineales")
R.chip(26.6, 29.0, "5 – 9 reps", "red", 0.26, "xl", x=0.3)
R.chip(27.2, 29.0, "10 – 15 reps", "blue", 0.26, "xl", x=0.72)
R.media(29.0, 30.94, RUT, fit="contain", h=0.5625, bg="white")
R.add(kind="redX", **{"from": 29.8, "to": 30.94}, x=0.5, y=0.28, size=0.55)
R.s("error", 29.8, 0.045)
R.media(30.94, 32.7, F + "antes-02-playa-bermuda.jpg", focus="50% 25%")
# 8. El problema de las series lineales: no progresás en cargas
R.board(32.7, 43.26, "SERIES LINEALES")
R.add(kind="curve", **{"from": 33.4, "to": 43.26}, shape="flat", color="red", axis="Carga", y=0.26, w=0.8, h=0.17)
R.chip(36.2, 43.26, "Misma carga", "red", 0.415, "lg", x=0.27)
R.chip(37.5, 43.26, "+ volumen", "orange", 0.415, "lg", x=0.73)
R.chip(41.3, 43.26, "Sin resultados", "red", 0.15, "xl", x=0.6)
R.s("error", 41.3, 0.045)
# 9. El método: top set + back off
R.board(43.26, 51.48, "TOP SET + BACK OFF", "con rangos de repeticiones")
R.add(kind="bars", **{"from": 46.0, "to": 51.48}, y=0.27, w=0.86, h=0.19, items=[
    {"label": "Serie 1", "color": "red", "from": 1.0, "to": 1.0, "tag": "5 – 9 reps"},
    {"label": "Serie 2", "color": "blue", "from": 0.0, "to": 0.62, "at": 48.0, "tag": "10 – 15"},
    {"label": "Serie 3", "color": "blue", "from": 0.0, "to": 0.62, "at": 48.2, "tag": "10 – 15"},
])
R.chip(46.3, 51.48, "TOP SET", "red", 0.455, "lg", x=0.17)
R.chip(48.0, 51.48, "BACK OFF", "blue", 0.455, "lg", x=0.67)
R.s("click", 48.0, 0.1)
# 10. Cómo progresar en cada serie
R.board(51.48, 60.86, "CÓMO PROGRESAR")
R.icon(52.9, 60.86, "dumbbell", "red", 0.27, 0.25, "Serie 1: + carga", 120)
R.icon(55.0, 60.86, "fire", "blue", 0.73, 0.25, "Series 2 y 3: + reps", 120)
R.chip(57.9, 60.86, "Bombeo", "blue", 0.42, "lg", x=0.27)
R.chip(59.1, 60.86, "Estrés metabólico", "purple", 0.42, "lg", x=0.7)
# 11. Fuerza + hipertrofia
R.board(60.86, 64.18, "LO MEJOR DE LOS DOS MUNDOS")
R.icon(61.2, 64.18, "dumbbell", "red", 0.27, 0.26, "Fuerza", 140, "lg")
R.icon(61.9, 64.18, "muscle", "green", 0.73, 0.26, "Hipertrofia", 140, "lg")
R.s("correct", 63.2, 0.12)
# 12. Resultados: rendimiento y cargas semana a semana
R.board(64.18, 69.82, "RESULTADOS")
R.add(kind="curve", **{"from": 64.5, "to": 69.82}, shape="rise", color="green", axis="Carga", y=0.26, w=0.8, h=0.17)
R.chip(66.4, 69.82, "Semana a semana", "green", 0.15, "lg", x=0.42)
R.chip(67.8, 69.82, "Mismo volumen semanal", "blue", 0.42, "lg")
R.s("correct", 66.4, 0.12)
# 13. Más masa muscular -> después
R.media(69.82, 73.62, F + "despues-03-espejo-musculosa-verde.jpg", focus="50% 30%")
R.s("correct", 71.0, 0.12)
# 14. CTA: clase (portada del recurso) sobre antes/después
R.split(73.62, R.end + 3, F + "antes-03-playa-silla-roja.jpg", F + "despues-02-musculosa-negra.jpg", delay=0.0)
R.add(kind="resourceCover", **{"from": 73.9, "to": R.end + 3}, x=0.5, y=0.25, w=0.4,
      kicker="CLASE COMPLETA", big="TOP SET", title="+ BACK OFF", pill="PASO A PASO", subtitle="CÓMO APLICARLO EN TU RUTINA")
R.add(kind="cta", **{"from": 76.18, "to": R.end}, word="CLASE", y=0.885)
R.s("zoom_in", 76.18, 0.25)
R.save(music_vol=0.13)
