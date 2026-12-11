"""Prepara un crudo para editar.

Uso:
  python3 -I scripts/make_plan.py <video_crudo> <nombre_job> [--gap 0.30] [--pad 0.08] [--model small]

Hace:
  1. Normaliza el crudo a 1080x1920, 30 fps, H.264/AAC -> remotion-editor/public/jobs/<job>/raw.mp4
  2. Transcribe con tiempos por palabra (faster-whisper) -> jobs/<job>/transcript.json
  3. Corta silencios/respiraciones: une palabras separadas por < gap s, deja pad s antes/después
  4. Escribe jobs/<job>/plan.json (segmentos + palabras remapeadas a la línea de tiempo final)
     y copia assets/ a remotion-editor/public/assets/ para que Remotion los encuentre.
Después Claude completa plan.json (formato, overlays, música) y renderiza.
"""
import argparse, json, os, shutil, subprocess, sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "remotion-editor", "public")


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("job")
    ap.add_argument("--gap", type=float, default=0.30)
    ap.add_argument("--pad", type=float, default=0.08)
    ap.add_argument("--model", default="small")
    a = ap.parse_args()

    jobdir = os.path.join(ROOT, "jobs", a.job)
    pubjob = os.path.join(PUB, "jobs", a.job)
    os.makedirs(jobdir, exist_ok=True)
    os.makedirs(pubjob, exist_ok=True)

    raw = os.path.join(pubjob, "raw.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", a.video,
         "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", raw])

    from faster_whisper import WhisperModel
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", raw, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.float32)
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio, language="es", word_timestamps=True, vad_filter=True,
                               initial_prompt="Ectomorfos, carbohidratos, calorías, proteína, Topset, Backoff, glucógeno.")
    words = [{"w": w.word, "s": w.start, "e": w.end} for s in segs for w in s.words]
    json.dump(words, open(os.path.join(jobdir, "transcript.json"), "w"), ensure_ascii=False, indent=1)
    if not words:
        sys.exit("No se detectó voz en el video.")

    dur = len(audio) / 16000
    # regiones de habla
    regions = []
    for w in words:
        s, e = max(0.0, w["s"] - a.pad), min(dur, w["e"] + a.pad)
        if regions and s - regions[-1][1] < a.gap:
            regions[-1][1] = max(regions[-1][1], e)
        else:
            regions.append([s, e])
    # remapear palabras
    segments, out_words, t = [], [], 0.0
    for s, e in regions:
        segments.append({"src": round(s, 3), "dur": round(e - s, 3)})
        for w in words:
            if w["s"] >= s - 1e-6 and w["e"] <= e + 1e-6:
                out_words.append({"w": w["w"], "s": round(w["s"] - s + t, 3), "e": round(w["e"] - s + t, 3)})
        t += e - s

    plan = {
        "fps": 30, "width": 1080, "height": 1920,
        "video": f"jobs/{a.job}/raw.mp4",
        "segments": segments,
        "words": out_words,
        "subtitles": {"style": "word"},
        "layout": {"type": "full"},
        "overlays": [],
    }
    json.dump({"plan": plan}, open(os.path.join(jobdir, "plan.json"), "w"), ensure_ascii=False, indent=1)

    # assets -> public/assets
    dst = os.path.join(PUB, "assets")
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(os.path.join(ROOT, "assets"), dst)

    with open(os.path.join(jobdir, "transcript.txt"), "w") as f:
        f.write(" ".join(w["w"].strip() for w in out_words))
    print(f"crudo: {dur:.1f}s -> editado: {t:.1f}s ({len(segments)} cortes, {len(out_words)} palabras)")
    print("plan:", os.path.join(jobdir, "plan.json"))


if __name__ == "__main__":
    main()
