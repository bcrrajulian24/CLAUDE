import sys, json, os, subprocess
import numpy as np
from faster_whisper import WhisperModel
model = WhisperModel(sys.argv[1], device="cpu", compute_type="int8")
out = sys.argv[2]
for f in sys.argv[3:]:
    name = os.path.splitext(os.path.basename(f))[0]
    pcm = subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
    audio = np.frombuffer(pcm, np.float32)
    segs, info = model.transcribe(audio, language="es", word_timestamps=True, vad_filter=True)
    data = []
    for s in segs:
        data.append({"start": s.start, "end": s.end, "text": s.text,
                     "words": [{"w": w.word, "s": w.start, "e": w.end} for w in s.words]})
    json.dump(data, open(f"{out}/{name}.json", "w"), ensure_ascii=False, indent=1)
    with open(f"{out}/{name}.txt", "w") as t:
        for s in data:
            t.write(f"[{s['start']:6.2f}-{s['end']:6.2f}] {s['text'].strip()}\n")
    print("done", name, flush=True)
