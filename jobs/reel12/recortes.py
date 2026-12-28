"""Recortes nuevos del reel12 (muslo, mermelada, queso rallado, salsa). Uso: python3 recortes.py <muslo.png> <mermelada.png>"""
import sys
import cv2, numpy as np
from PIL import Image
from rembg import new_session, remove
R = "assets/banco/recortes/"

def grab(src, box, rect, poly=None, it=8):
    im = cv2.imread(src)[box[1]:box[3], box[0]:box[2]]
    m = np.full(im.shape[:2], cv2.GC_BGD, np.uint8)
    if poly is not None:
        p = np.array(poly) - np.array(box[:2])
        cv2.fillPoly(m, [p.astype(np.int32)], 255)
        a = m * (m == 255)
    else:
        x, y, w, h = rect
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        m[y:y+h, x:x+w] = cv2.GC_PR_BGD
        m[(hsv[..., 1] > 110) & (m == cv2.GC_PR_BGD)] = cv2.GC_PR_FGD
        cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), it, cv2.GC_INIT_WITH_MASK)
        a = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
        a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((5, 5)))
        n, l, st, _ = cv2.connectedComponentsWithStats(a)
        a = np.where(l == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
        a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9)))
    a = cv2.GaussianBlur(cv2.erode(a.astype(np.uint8), np.ones((3, 3))), (3, 3), 0)
    return Image.fromarray(np.dstack([cv2.cvtColor(im, cv2.COLOR_BGR2RGB), a]))

def save(i, n):
    i = i.crop(i.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()); i.thumbnail((900, 900)); i.save(R + n + ".png"); print(n, i.size)

MUSLO = [(274, 553), (283, 543), (308, 527), (330, 507), (357, 499), (383, 495), (406, 489), (411, 463), (423, 440), (445, 415), (470, 392), (495, 376), (517, 372), (533, 371), (533, 358), (547, 345), (570, 337), (610, 332), (650, 327), (683, 327), (713, 333), (727, 342), (743, 360), (760, 375), (778, 403), (784, 427), (783, 450), (773, 477), (757, 503), (730, 527), (713, 545), (687, 562), (650, 576), (617, 573), (587, 562), (573, 545), (571, 508), (550, 511), (517, 509), (490, 522), (450, 524), (440, 536), (420, 541), (385, 545), (370, 563), (330, 582), (306, 600), (290, 587), (275, 570)]
save(grab(sys.argv[1], (0, 0, 1024, 768), None, MUSLO), "muslo_pollo")
import math  # cuchara de mermelada: elipse girada + arranque del mango
cx, cy, a, b, th = 497, 304, 288, 152, math.radians(-23)
el = [(cx + a*math.cos(t)*math.cos(th) - b*math.sin(t)*math.sin(th), cy + a*math.cos(t)*math.sin(th) + b*math.sin(t)*math.cos(th)) for t in np.linspace(0, 2*math.pi, 90)]
save(grab(sys.argv[2], (0, 0, 1024, 575), None, el), "mermelada_cuchara")
m = Image.open(R + "mermelada_cuchara.png"); al = m.getchannel("A")  # foto muy oscura: se aclara
m = m.convert("RGB").point(lambda v: min(255, int(255 * (v / 255) ** 0.62))); m.putalpha(al); m.save(R + "mermelada_cuchara.png")
s = new_session("isnet-general-use")
for f, n in (("queso_rallado", "queso_rallado"), ("salsa_tomate_cuchara", "salsa_tomate_cuchara")):
    save(remove(Image.open(f"assets/banco/{f}.jpg").convert("RGB"), session=s), n)
