"""Recorta a la persona SIN pantalla verde (reel10: cortina roja): refina el alfa de Robust Video Matting y codifica el webm con alfa.

Uso: python3 -I scripts/matte_encode.py <dir con rgb.npy, a0.npy, a1.npy> <audio.mov> <salida.webm>
Las máscaras salen de scripts/matte_rvm.py. Cerca de la cabeza resta lo que tenga color de cortina (rojo-rosado con poco
amarillo; la piel tiene más amarillo) y en los bordes reemplaza el color por el del interior, para que no quede halo rojo.
"""
import subprocess, sys
from multiprocessing import Pool
import cv2
import numpy as np

D, AUDIO, OUT = sys.argv[1:4]
H, W = 960, 540
raw = np.load(f"{D}/rgb.npy", mmap_mode="r")
A = [np.load(f"{D}/a{i}.npy", mmap_mode="r") for i in (0, 1)]
n0 = len(A[0])
WX = np.clip((0.70 - np.arange(W) / W) / 0.06, 0, 1).astype(np.float32)[None]  # las manos entran por la derecha: ahí manda RVM


def frame(k):
    cv2.setNumThreads(1)
    fr = np.asarray(raw[k])
    a = np.asarray(A[0][k] if k < n0 else A[1][k - n0]).astype(np.float32) / 255
    lab = cv2.cvtColor(fr, cv2.COLOR_RGB2LAB)
    ca, cb = lab[..., 1].astype(np.float32) - 128, lab[..., 2].astype(np.float32) - 128
    small = cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    core = cv2.resize((cv2.erode(small, np.ones((9, 9))) > 0.97).astype(np.float32), (W, H))
    c = np.clip((ca - 0.9 * cb - 11) / 9, 0, 1) * np.clip((ca - 14) / 8, 0, 1) * (1 - core) * WX
    a = a * (1 - cv2.GaussianBlur(c, (5, 5), 0))
    a = np.clip((cv2.GaussianBlur(a, (3, 3), 0) - 0.12) / 0.8, 0, 1)
    solid = (a > 0.97).astype(np.float32)
    solid = cv2.erode(solid, np.ones((3, 3)))
    f = fr.astype(np.float32)
    num, den = cv2.blur(f * solid[..., None], (13, 13)), cv2.blur(solid, (13, 13))[..., None]
    ins = np.where(den > 0.01, num / np.maximum(den, 0.01), f)
    w = (1 - cv2.GaussianBlur(solid, (3, 3), 0))[..., None]
    rgb = f * (1 - w) + ins * w
    return np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8).tobytes()


if __name__ == "__main__":
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                          "-i", AUDIO, "-map", "0:v", "-map", "1:a", "-vf", "scale=1080:1920:flags=lanczos,format=yuva420p",
                          "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "7M", "-deadline", "realtime", "-cpu-used", "6",
                          "-row-mt", "1", "-auto-alt-ref", "0", "-c:a", "libopus", "-b:a", "160k", OUT], stdin=subprocess.PIPE)
    with Pool(3) as pool:
        for b in pool.imap(frame, range(len(raw)), chunksize=8):
            p.stdin.write(b)
    p.stdin.close()
    sys.exit(p.wait())
