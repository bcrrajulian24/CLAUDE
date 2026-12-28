"""Shaker solo (sin el vaso ni la medida) a partir de batido_proteina.png; lo tapado se rehace en espejo y la leche se tiñe color batido."""
import numpy as np
from PIL import Image, ImageFilter
R = "assets/banco/recortes/"
a = np.array(Image.open(R + "batido_proteina.png").convert("RGBA")).astype(float)
Y, AX = 734, 239
o = a[:, :490].copy()
src = a.copy()
for y in range(Y, 1010):
    row = np.zeros((490, 4))
    row[:186] = src[y, :186]
    c = np.median(src[max(y - 4, 0):y + 5, 130:180].reshape(-1, 4), axis=0)
    f = np.clip((np.arange(AX + 1) - 110) / 60, 0, 1)[:, None]  # fundido suave hacia el centro liso
    row[:AX + 1] = row[:AX + 1] * (1 - f) + c * f
    for x in range(AX + 1, 2 * AX):
        row[x] = row[2 * AX - x]
    k = min(1, (y - Y) / 4)  # fundido con la parte original
    o[y] = row if y > Y + 4 else o[y] * (1 - k) + row * k
o[1010:] = 0
o[:, 456:] = 0
o[690:, 419:] = 0
yy = np.arange(o.shape[0])[:, None]
k = np.clip((yy - 585) / 25, 0, 1)[..., None] * 1.0
o[..., :3] *= 1 - k * (1 - np.array([226, 184, 150]) / 255)
im = Image.fromarray(o.clip(0, 255).astype(np.uint8))
im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
im.save(R + "shaker_batido.png"); print(im.size)
