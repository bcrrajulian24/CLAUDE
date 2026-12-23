"""Corrige el desfase entre labios y voz de un corte ya unido.

Uso: python3 -I scripts/sync_audio.py <job>
Cada tramo de jobs/<job>/parts/p*.mov tiene el video redondeado a cuadros enteros y el audio exacto; al unirlos,
el audio se adelanta un poco en cada corte (hasta 0,3 s al final). Esto rehace el audio completando cada tramo con
silencio hasta la duración de su video, lo cambia en public/jobs/<job>/cut* (sin recodificar el video)
y escribe jobs/<job>/sync.json con el comienzo de cada tramo en video y en audio.
"""
import glob, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
job = sys.argv[1]
parts = os.path.join(ROOT, "jobs", job, "parts")
pub = os.path.join(ROOT, "remotion-editor", "public", "jobs", job)


def durs(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration", "-of", "json", f],
                         capture_output=True, text=True, check=True).stdout
    return {s["codec_type"]: float(s["duration"]) for s in json.loads(out)["streams"]}


SR, pcm, tramos, v, au = 48000, b"", [], 0.0, 0.0
for f in sorted(glob.glob(os.path.join(parts, "p[0-9][0-9].mov"))):
    d = durs(f)
    tramos.append({"v": round(v, 4), "a": round(au, 4), "dv": round(d["video"], 4), "da": round(d["audio"], 4)})
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    v, au = v + d["video"], au + d["audio"]
    fin = round(v * SR) * 4
    pcm = (pcm + raw)[:fin].ljust(fin, b"\0")
wav = os.path.join(parts, "voz_sync.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", wav], input=pcm, check=True)
json.dump(tramos, open(os.path.join(ROOT, "jobs", job, "sync.json"), "w"), indent=1)
src = next(f for f in (os.path.join(pub, n) for n in ("cut_keyed.webm", "cut.mp4")) if os.path.exists(f))
tmp = src.replace("cut", "tmp_cut")
codec = ["libopus", "-b:a", "160k"] if src.endswith("webm") else ["aac", "-b:a", "192k"]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", *codec, tmp], check=True)
os.replace(tmp, src)
print(job, "tramos", len(tramos), "desfase corregido", round(v - au, 3), "s")
