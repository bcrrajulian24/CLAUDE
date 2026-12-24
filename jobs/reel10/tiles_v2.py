"""Fotos en tarjeta para la v2 (1:1, 1000 px, fondo blanco) y versiones desenfocadas del gancho. Uso: python3 -I jobs/reel10/tiles_v2.py"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageOps
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")
OUT = os.path.join(A, "fondos", "reel10v2"); os.makedirs(OUT, exist_ok=True)
N = 800
op = lambda f: ImageOps.exif_transpose(Image.open(os.path.join(A, f)))

def fit(f, name, box=None):
    im = op(f).convert("RGB"); im = im.crop(box) if box else im
    im = ImageOps.fit(im, (N, N), Image.LANCZOS); im.save(os.path.join(OUT, name + ".jpg"), quality=92); return im

def contain(im, name, pad=0.06):
    im = im.convert("RGBA"); im = im.crop(im.getchannel("A").getbbox())
    m = round(N * (1 - 2 * pad)); im = ImageOps.contain(im, (m, m), Image.LANCZOS)
    c = Image.new("RGB", (N, N), "white"); c.paste(im, ((N - im.width) // 2, (N - im.height) // 2), im)
    c.save(os.path.join(OUT, name + ".jpg"), quality=92); return c

def pad(f, name):
    """foto horizontal con fondo blanco: se centra en un cuadrado blanco (el mango de la cuchara sale por el borde)"""
    im = op(f).convert("RGB").point(lambda v: min(255, int(v * 255 / 246))); h = im.height; im = im.crop((im.width - h - 390, 0, im.width, h)) 
    im = ImageOps.contain(im, (N, N), Image.LANCZOS); c = Image.new("RGB", (N, N), "white"); c.paste(im, (N - im.width, (N - im.height) // 2))
    c.save(os.path.join(OUT, name + ".jpg"), quality=92); return c

n = op("banco/nestum_cereales.jpg").convert("RGB"); ImageDraw.Draw(n).rectangle((0, 0, 130, 130), fill="white")
R = "banco/recortes/"
T = {"nestum": contain(n, "nestum", 0.0),
     "pan": fit("libres/pan_blanco_tostado.jpg", "pan", (330, 30, 2030, 1730)),
     "datiles": fit("libres/datiles.jpg", "datiles"),
     "mani": contain(op(R + "pasta_de_mani_entrenuts.png"), "mani"),
     "miel": pad("banco/miel_cuchara.jpg", "miel")}
fit("libres/crema_de_arroz.jpg", "crema"); fit("banco/avena_bowl_madera.jpg", "avena"); fit("libres/pan_blanco_rebanadas.jpg", "pan_rebanadas", (400, 150, 2150, 1900))
pad("banco/mantequilla_mani_cuchara.jpg", "mani_cuchara")
contain(op(R + "desayuno_huevos_tostadas.png"), "desayuno", 0.03); contain(op(R + "huevos_revueltos.png"), "huevos", 0.03)
contain(op(R + "tostada_francesa_banana_mani.png"), "tostada", 0.03); contain(op(R + "batido_proteina.png"), "batido", 0.03)
contain(op(R + "avena_yogur_frutillas.png"), "avena_yogur", 0.03)
# gancho sin spoiler: se achica a pocos píxeles antes de desenfocar, así no se lee ni se reconoce
for k, im in T.items():
    im.resize((40, 40), Image.BOX).filter(ImageFilter.GaussianBlur(3.6)).resize((N, N), Image.BICUBIC).save(os.path.join(OUT, f"blur_{k}.jpg"), quality=92)
fit("fotos/antes-05-remera-roja-adolescente.jpg", "antes"); fit("fotos/despues-02-musculosa-negra.jpg", "despues", (0, 300, 738, 1038))
fs = sorted(os.listdir(OUT)); S = Image.new("RGB", (7 * 260, 3 * 280), "gray")
for i, f in enumerate(fs):
    S.paste(Image.open(os.path.join(OUT, f)).resize((250, 250)), (i % 7 * 260, i // 7 * 280)); ImageDraw.Draw(S).text((i % 7 * 260, i // 7 * 280 + 252), f, fill="white")
S.save("/tmp/w/tiles.jpg")
