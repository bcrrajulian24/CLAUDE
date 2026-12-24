"""Fondos 1080x1920 del reel10 (alimento grande arriba, él tapa la mitad de abajo). Uso: python3 -I jobs/reel10/fondos.py"""
import os
from PIL import Image, ImageChops, ImageFilter, ImageOps, ImageDraw
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")
OUT = os.path.join(A, "fondos", "reel10")
W, H = 1080, 1920
op = lambda f: ImageOps.exif_transpose(Image.open(os.path.join(A, f)))
save = lambda im, n: im.convert("RGB").save(os.path.join(OUT, n + ".jpg"), quality=92)

def base():
    return Image.new("RGB", (W, H), (255, 255, 255))

def put_white(c, im, cx, cy, w):
    """producto con fondo blanco: se multiplica sobre el lienzo blanco (sin bordes)"""
    im = im.convert("RGB").point(lambda v: min(255, int(v * 255 / 246)))
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    lay = Image.new("RGB", (W, H), (255, 255, 255)); lay.paste(im, (round(cx - w / 2), round(cy - im.height / 2)))
    return ImageChops.multiply(c, lay)

def put_png(c, im, cx, cy, w):
    im = im.convert("RGBA").resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    p = (round(cx - w / 2), round(cy - im.height / 2))
    sh = Image.new("L", (W, H), 0); sh.paste(im.getchannel("A").point(lambda v: v * 90 // 255), (p[0], p[1] + 18))
    c.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    c.paste(im, p, im)
    return c

def cover(f, box=None):
    im = op(f).convert("RGB")
    return ImageOps.fit(im.crop(box) if box else im, (W, H), Image.LANCZOS)

nes = op("banco/nestum_cereales.jpg").convert("RGB"); ImageDraw.Draw(nes).rectangle((0, 0, 130, 130), fill="white")
pan = op("libres/pan_blanco_tostado.jpg")
jar, tos = op("banco/recortes/pasta_de_mani_entrenuts.png"), op("banco/recortes/tostada_francesa_banana_mani.png")
save(put_white(base(), nes, 540, 550, 740), "nestum")
save(put_white(base(), pan, 540, 555, 1200), "pan")
save(put_white(base(), op("banco/mantequilla_mani_cuchara.jpg"), 540, 520, 1180), "mani_cuchara")
save(put_white(base(), op("banco/miel_cuchara.jpg"), 540, 520, 1180), "miel_cuchara")
save(put_png(base(), jar, 540, 525, 340), "mani_frasco")
save(put_png(base(), tos, 540, 540, 980), "tostada")
save(put_white(base(), op("banco/avena_bowl_madera.jpg"), 540, 520, 900), "avena")
# gancho: los 5 juntos sobre fondo oscuro (el neón amarillo no se lee sobre blanco)
def cut(im):
    """saca el fondo blanco liso inundando desde las esquinas"""
    im = im.convert("RGB"); im.thumbnail((1000, 1000)); k = im.copy()
    for xy in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)):
        ImageDraw.floodfill(k, xy, (255, 0, 255), thresh=40)
    m = Image.new("L", im.size); m.putdata([0 if p == (255, 0, 255) else 255 for p in k.getdata()])
    im = im.convert("RGBA"); im.putalpha(m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))); return im.crop(m.getbbox())
r = Image.radial_gradient("L").resize((2600, 2600)).crop((760, 600, 1840, 2520))
c = Image.merge("RGB", [r.point(lambda v, q=q: int(q - v * q * 0.0032)) for q in (92, 84, 78)])
c = put_png(c, cut(pan), 830, 470, 400); c = put_png(c, cut(nes), 250, 480, 400)
c = put_png(c, op("banco/recortes/miel_cuchara.png"), 850, 770, 440); c = put_png(c, jar, 545, 590, 250)
d = ImageOps.fit(op("libres/datiles.jpg").convert("RGB"), (300, 300), Image.LANCZOS); m = Image.new("L", (1200, 1200), 0)
ImageDraw.Draw(m).ellipse((0, 0, 1199, 1199), fill=255); d.putalpha(m.resize((300, 300), Image.LANCZOS)); c = put_png(c, d, 190, 840, 300)
save(c, "gancho")
def upper(f, box, h=1230):
    """foto horizontal: nítida arriba, abajo desenfocada (queda detrás de él)"""
    im = op(f).convert("RGB"); im = im.crop(box) if box else im
    top = ImageOps.fit(im, (W, h), Image.LANCZOS)
    b = ImageOps.fit(im, (W // 4, H // 4)).filter(ImageFilter.GaussianBlur(14)).resize((W, H)).point(lambda v: int(v * 0.6))
    k = Image.new("L", (W, h), 255); g = Image.linear_gradient("L").rotate(180).resize((W, 250)); k.paste(g, (0, h - 250)); b.paste(top, (0, 0), k)
    return b
save(upper("libres/datiles.jpg", None), "datiles")
save(upper("libres/crema_de_arroz.jpg", None), "crema")
save(upper("libres/pan_blanco_rebanadas.jpg", (300, 200, 2300, 1800)), "pan_rebanadas")
save(upper("banco/huevos_revueltos.jpg", None), "huevos")
save(upper("banco/desayuno_pan_huevo_cafe.jpg", None), "desayuno")
save(cover("fotos/despues-02-musculosa-negra.jpg", (0, 145, 738, 1457)), "gym1")
save(cover("fotos/despues-03-espejo-musculosa-verde.jpg", (560, 620, 2060, 3287)), "gym2")
S = Image.new("RGB", (6 * 220, 3 * 390))
for i, f in enumerate(sorted(os.listdir(OUT))):
    S.paste(Image.open(os.path.join(OUT, f)).resize((214, 380)), (i % 6 * 220, i // 6 * 390)); print(i, f)
S.save("/tmp/w/fondos.jpg")
g = Image.open(os.path.join(OUT, "gancho.jpg")).filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.6)); save(g, "gancho_oscuro")
