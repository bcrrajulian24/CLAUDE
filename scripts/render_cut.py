"""Aplica los cortes del plan al crudo y (opcional) recorta el fondo verde.

Uso: python3 -I scripts/render_cut.py <job> [--key 0x00A542]
- Corta cada segmento de plan.segments desde remotion-editor/public/jobs/<job>/raw.mp4 (con micro-fundidos de audio)
- Los une en jobs/<job>/parts/cut.mov y re-sincroniza plan.words con la duración real de cada tramo
- Con --key: chroma key + despill -> public/jobs/<job>/cut_keyed.webm (VP9 con alfa); si no, cut.mp4
- Deja plan.video apuntando al resultado y plan.segments = [un único tramo]
"""
import argparse, glob, json, os, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("job")
ap.add_argument("--key", default=None)
ap.add_argument("--similarity", default="0.13")
a = ap.parse_args()

jobdir = os.path.join(ROOT, "jobs", a.job)
pub = os.path.join(ROOT, "remotion-editor", "public", "jobs", a.job)
plan_path = os.path.join(jobdir, "plan.json")
P = json.load(open(plan_path))
p = P["plan"]
parts = os.path.join(jobdir, "parts")
shutil.rmtree(parts, ignore_errors=True)
os.makedirs(parts)

lst = []
for i, s in enumerate(p["segments"]):
    out = os.path.join(parts, f"p{i:02d}.mov")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s["src"]), "-i", os.path.join(pub, "raw.mp4"), "-t", str(s["dur"]),
                    "-af", "afade=t=in:d=0.01,areverse,afade=t=in:d=0.015,areverse",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
                    "-c:a", "pcm_s16le", "-ar", "48000", out], check=True)
    lst.append(f"file 'p{i:02d}.mov'")
open(os.path.join(parts, "list.txt"), "w").write("\n".join(lst))
cut = os.path.join(parts, "cut.mov")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(parts, "list.txt"), "-c", "copy", cut], check=True)


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)


real = [dur(f) for f in sorted(glob.glob(os.path.join(parts, "p*.mov")))]
plan_off, o = [], 0.0
for s in p["segments"]:
    plan_off.append(o)
    o += s["dur"]
real_off, o = [], 0.0
for r in real:
    real_off.append(o)
    o += r


def remap(t):
    k = max(i for i in range(len(plan_off)) if plan_off[i] <= t + 1e-6)
    return round(t - plan_off[k] + real_off[k], 3)


for w in p["words"]:
    w["s"], w["e"] = remap(w["s"]), remap(w["e"])

if a.key:
    outv = os.path.join(pub, "cut_keyed.webm")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "4", "-i", cut, "-filter_complex",
                    f"[0:v]chromakey={a.key}:{a.similarity}:0.05,despill=type=green:mix=0.6:expand=0.1,format=yuva420p[vk]",
                    "-map", "[vk]", "-map", "0:a", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "6M",
                    "-deadline", "realtime", "-cpu-used", "6", "-row-mt", "1", "-auto-alt-ref", "0",
                    "-c:a", "libopus", "-b:a", "160k", outv], check=True)
    p["video"] = f"jobs/{a.job}/cut_keyed.webm"
else:
    outv = os.path.join(pub, "cut.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cut, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", outv], check=True)
    p["video"] = f"jobs/{a.job}/cut.mp4"

p["source_segments"] = p["segments"]
p["segments"] = [{"src": 0, "dur": round(sum(real), 3)}]
p["seg_bounds"] = [round(x, 3) for x in real_off]
json.dump(P, open(plan_path, "w"), ensure_ascii=False, indent=1)
print("duración:", round(sum(real), 3), "límites:", p["seg_bounds"])
