"""Genera los PNG de la escena 'pantalla dividida' (F13): mesa (textura piedra) y plato blanco en perspectiva.
Uso: python3 -I scripts/make_scene.py  -> assets/escena/mesa.png, assets/escena/plato.png"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "escena")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

# ---- mesa: piedra beige/gris con vetas suaves ----
W, H = 1080, 620
def noise(scale):
    n = rng.random((H // scale + 2, W // scale + 2)).astype(np.float32)
    im = Image.fromarray((n * 255).astype(np.uint8)).resize((W + 2 * scale, H + 2 * scale), Image.BICUBIC)
    return np.asarray(im, np.float32)[:H, :W] / 255
t = 0.45 * noise(160) + 0.3 * noise(40) + 0.15 * noise(8) + 0.1 * noise(2)
base = np.array([168, 158, 142], np.float32)
img = base[None, None, :] * (0.78 + 0.4 * t[..., None])
y = np.linspace(0, 1, H)[:, None, None]
img *= 0.92 + 0.12 * y            # más claro hacia el frente
img[:24] *= np.linspace(0.55, 1, 24)[:, None, None]  # canto superior (sombra contra la pared/cuerpo)
mesa = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
mesa.save(os.path.join(OUT, "mesa.png"))

# ---- plato blanco visto en perspectiva (elipse) ----
S = 4
PW, PH = 900 * S, 560 * S
p = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
sh = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
ImageDraw.Draw(sh).ellipse([60 * S, 70 * S, PW - 60 * S, PH - 10 * S], fill=(0, 0, 0, 120))
sh = sh.filter(ImageFilter.GaussianBlur(18 * S))
p.alpha_composite(sh)
d = ImageDraw.Draw(p)
box = [40 * S, 30 * S, PW - 40 * S, PH - 40 * S]
d.ellipse(box, fill=(236, 236, 238, 255))
# brillo del ala
hl = Image.new("L", (PW, PH), 0)
ImageDraw.Draw(hl).ellipse([60 * S, 40 * S, PW - 60 * S, PH - 70 * S], fill=255)
hl = hl.filter(ImageFilter.GaussianBlur(30 * S))
white = Image.new("RGBA", (PW, PH), (255, 255, 255, 255))
mask = Image.new("L", (PW, PH), 0)
ImageDraw.Draw(mask).ellipse(box, fill=255)
p.paste(white, (0, 0), Image.fromarray((np.asarray(hl, np.float32) * np.asarray(mask, np.float32) / 255 * 0.7).astype(np.uint8)))
# fondo (hueco) con sombra interna
inner = [150 * S, 105 * S, PW - 150 * S, PH - 125 * S]
ring = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
ImageDraw.Draw(ring).ellipse([inner[0] - 6 * S, inner[1] - 8 * S, inner[2] + 6 * S, inner[3] + 2 * S], fill=(150, 150, 160, 110))
ring = ring.filter(ImageFilter.GaussianBlur(10 * S))
p.alpha_composite(ring)
d = ImageDraw.Draw(p)
d.ellipse(inner, fill=(246, 246, 248, 255))
p = p.resize((PW // S, PH // S), Image.LANCZOS)
p.save(os.path.join(OUT, "plato.png"))
print("ok")
