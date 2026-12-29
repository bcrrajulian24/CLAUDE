"""Fotos en tarjeta (1:1, 800 px) y versiones desenfocadas del gancho. Uso: python3 -I jobs/reel13/tiles.py"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageOps
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")
OUT = os.path.join(A, "fondos", "reel13"); os.makedirs(OUT, exist_ok=True)
N = 800
op = lambda f: ImageOps.exif_transpose(Image.open(os.path.join(A, f)))
def save(im, n): im.save(os.path.join(OUT, n + ".jpg"), quality=92); return im
def fit(f, n, box=None, c=(.5, .5)):
    im = op(f).convert("RGB"); im = im.crop(box) if box else im
    return save(ImageOps.fit(im, (N, N), Image.LANCZOS, centering=c), n)
def contain(f, n, pad=.05):
    im = op(f).convert("RGBA"); im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
    m = round(N * (1 - 2 * pad)); im = ImageOps.contain(im, (m, m), Image.LANCZOS)
    c = Image.new("RGB", (N, N), "white"); c.paste(im, ((N - im.width) // 2, (N - im.height) // 2), im); return save(c, n)
def spoon(f, n):
    im = op(f).convert("RGB").point(lambda v: min(255, int(v * 255 / 246))); h = im.height; im = im.crop((im.width - h - 390, 0, im.width, h))
    im = ImageOps.contain(im, (N, N), Image.LANCZOS); c = Image.new("RGB", (N, N), "white"); c.paste(im, (N - im.width, (N - im.height) // 2)); return save(c, n)
R, L = "banco/recortes/", "libres/recortes/"
T = [spoon("banco/miel_cuchara.jpg", "miel"),
     fit("libres/pan_blanco_tostado.jpg", "pan", (330, 30, 2030, 1730)),
     contain(R + "granola.png", "granola"),
     contain("banco/recortes/carne_picada_cruda.png", "carne") if os.path.exists(os.path.join(A, R, "carne_picada_cruda.png")) else fit("banco/carne_picada_cruda.jpg", "carne", (150, 0, 950, 800)),
     contain(R + "fideos_spaghetti.png", "pasta"),
     contain("internet/ensure_vainilla.png", "ensure", .04),
     contain(R + "aceite_oliva.png", "aceite", .03),
     contain(R + "pasta_de_mani_entrenuts.png", "mani"),
     contain(R + "cereales_bowl.png", "cereales"),
     fit("libres/datiles.jpg", "datiles")]
contain(R + "miel_frasco.png", "miel_frasco"); contain(R + "tostada_francesa.png", "tostada", .03); contain(R + "shaker_batido.png", "batido"); contain(R + "avena_yogur_frutillas.png", "avena_yogur", .03)
fit("libres/pan_blanco_rebanadas.jpg", "pan_rebanadas", (400, 150, 2150, 1900)); contain(R + "frutos_secos.png", "frutos_secos"); fit("libres/granola_bowl.jpg", "granola_bowl", (0, 230, 988, 1218))
fit("libres/yogur_con_frutas.jpg", "yogur_granola", (220, 40, 1000, 820)); contain(R + "tostada_francesa_banana_mani.png", "tostada_mani", .03)
fit("libres/carne_en_fetas.jpg", "magra"); fit("banco/carne_picada_cocida.jpg", "carne_cocida"); contain(R + "arroz_blanco.png", "arroz"); contain(R + "spaghetti_bolognesa.png", "bolognesa", .02)
contain(R + "vaso_leche.png", "vaso"); contain(R + "ensalada_pollo.png", "ensalada", .03); spoon("banco/mantequilla_mani_cuchara.jpg", "mani_cuchara"); fit("banco/cereales_banana_mani_yogur.jpg", "cereales_banana")
fit("banco/avena_bowl_madera.jpg", "avena"); fit("libres/datiles.jpg", "datiles_cerca", (900, 300, 1700, 1100))
# gancho sin spoiler: se achica a pocos píxeles antes de desenfocar, así no se reconoce
for i, im in enumerate(T):
    im.resize((40, 40), Image.BOX).filter(ImageFilter.GaussianBlur(3.6)).resize((N, N), Image.BICUBIC).save(os.path.join(OUT, f"blur_{i}.jpg"), quality=92)
fs = sorted(os.listdir(OUT)); S = Image.new("RGB", (9 * 210, 5 * 225), "gray")
for i, f in enumerate(fs):
    S.paste(Image.open(os.path.join(OUT, f)).resize((205, 205)), (i % 9 * 210, i // 9 * 225)); ImageDraw.Draw(S).text((i % 9 * 210, i // 9 * 225 + 207), f, fill="white")
S.save("/tmp/w/tiles.jpg")
