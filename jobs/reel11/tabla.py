"""Separa la tabla de carbohidratos que mandó Julián en 14 franjas (sin el pedazo de foto del borde derecho) y arma las fotos en tarjeta.
Uso: python3 -I jobs/reel11/tabla.py <captura_de_la_tabla.jpeg>"""
import io, os, sys
import numpy as np
from PIL import Image, ImageCms, ImageOps
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")
T = os.path.join(A, "tablas", "carbos"); F = os.path.join(A, "fondos", "reel11")
os.makedirs(T, exist_ok=True); os.makedirs(F, exist_ok=True)
im = Image.open(sys.argv[1]); icc = im.info.get("icc_profile")
if icc: im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"), outputMode="RGB")
Y = [6, 125, 244, 363, 482, 601, 719, 839, 958, 1077, 1196, 1315, 1434, 1553]
a = np.asarray(im.convert("RGB"))
for i, y in enumerate(Y):
    r = a[y + 2:y + 106, 22:683]                       # la foto ajena empieza en x=686
    end = np.repeat(np.median(r[:, -5:], axis=(0, 1)).astype(np.uint8)[None, None], 104, 0)
    tail = np.repeat(end, 240, 1)
    s = Image.fromarray(np.concatenate([r, tail], 1))
    s.resize((s.width * 2, s.height * 2), Image.LANCZOS).save(os.path.join(T, f"{i:02d}.png"))
N = 800
_d = ImageOps.exif_transpose(Image.open(os.path.join(A, "fotos/despues-03-espejo-musculosa-verde.jpg"))).size
DB = tuple(round(v * _d[0]) for v in (.13, .2, .69, .76))  # más cerca: el espejo entero lo deja chico
def fit(f, name, box=None, cy=.5):
    p = ImageOps.exif_transpose(Image.open(os.path.join(A, f))).convert("RGB"); p = p.crop(box) if box else p
    ImageOps.fit(p, (N, N), Image.LANCZOS, centering=(.5, cy)).save(os.path.join(F, name + ".jpg"), quality=92)
def contain(f, name, pad=.05):
    p = Image.open(os.path.join(A, f)).convert("RGBA"); p = p.crop(p.getchannel("A").getbbox()); m = round(N * (1 - 2 * pad))
    p = ImageOps.contain(p, (m, m), Image.LANCZOS); c = Image.new("RGB", (N, N), "white")
    c.paste(p, ((N - p.width) // 2, (N - p.height) // 2), p); c.save(os.path.join(F, name + ".jpg"), quality=92)
R = "banco/recortes/"
contain(R + "whey_gold_standard.png", "whey"); contain(R + "pechuga_pollo.png", "pollo"); contain(R + "arroz_blanco.png", "arroz")
contain(R + "banana.png", "banana"); contain(R + "fideos_spaghetti.png", "pasta"); contain(R + "avena_bowl_madera.png", "avena")
fit("libres/pan_blanco_tostado.jpg", "pan", (330, 30, 2030, 1730)); m = Image.open(os.path.join(A, "banco/manzana_rodajas.jpg")).convert("RGB")
m = ImageOps.invert(ImageOps.invert(m).crop(ImageOps.invert(m).convert("L").point(lambda v: 255 * (v > 25)).getbbox()))
ImageOps.pad(ImageOps.expand(m, m.width // 20, "white"), (N, N), Image.LANCZOS, color="white").save(os.path.join(F, "manzana.jpg"), quality=92)
fit("fotos/antes-03-playa-silla-roja.jpg", "antes_a", cy=.35); fit("fotos/antes-01-buzo-camino.jpg", "antes_b", cy=.35)
fit("fotos/despues-02-musculosa-negra.jpg", "despues_a", (0, 300, 738, 1038)); fit("fotos/despues-03-espejo-musculosa-verde.jpg", "despues_b", DB)
fs = sorted(os.listdir(F)); S = Image.new("RGB", (6 * 210, 2 * 210 + 14 * 32), "gray")
for i, f in enumerate(fs): S.paste(Image.open(os.path.join(F, f)).resize((200, 200)), (i % 6 * 210, i // 6 * 210))
for i in range(14): S.paste(Image.open(os.path.join(T, f"{i:02d}.png")).resize((260, 30)), (0, 420 + i * 32))
S.save("/tmp/w/tiles.jpg")
