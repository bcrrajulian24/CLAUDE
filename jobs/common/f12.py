"""Helpers para armar overlays del formato F12 (green screen clásico, fondo negro, imagen arriba).
Uso desde jobs/<job>/overlays.py:  from f12 import F12  (agregar jobs/common al sys.path)."""
import json, os

HANDLE = "@JULIANTHE.COACH"


class F12:
    def __init__(self, job_dir):
        self.path = os.path.join(job_dir, "plan.json")
        self.P = json.load(open(self.path))
        self.p = self.P["plan"]
        self.end = round(self.p["segments"][0]["dur"], 2)
        self.ov, self.sfx = [], []

    # ---- palabras ----
    def fix_word(self, idx, new):
        self.p["words"][idx]["w"] = new

    def merge_words(self, i, j):  # une palabras i..j (p.ej. "1" ",2"); no hace nada si ya se unieron
        ws = self.p["words"]
        if not ws[j]["w"].startswith(","):
            return
        ws[i]["w"] = "".join(w["w"] for w in ws[i:j + 1])
        ws[i]["e"] = ws[j]["e"]
        del ws[i + 1:j + 1]

    # ---- fondos (arriba) ----
    def media(self, a, b, src, fit="cover", h=0.64, click=True, **kw):
        self.ov.append({"kind": "media", "from": a, "to": b, "src": src, "fit": fit, "h": h, **kw})
        if click:
            self.s("click", a, 0.1)

    def food(self, a, b, name, h=0.5):  # foto del banco (fondo blanco) entera arriba
        self.media(a, b, f"assets/banco/{name}.jpg", fit="contain", h=h, bg="white", focus="50% 50%")

    def board(self, a, b, title=None, subtitle=None, h=0.5):
        self.ov.append({"kind": "board", "from": a, "to": b, "h": h, "title": title, "subtitle": subtitle})

    def split(self, a, b, left, right, delay=0.0, h=0.5):
        self.ov.append({"kind": "split", "from": a, "to": b, "left": left, "right": right, "delay": delay, "h": h})
        self.s("click", a, 0.1)
        if delay:
            self.s("click", a + delay, 0.1)

    # ---- gráficos (InfoStyle) ----
    def chip(self, a, b, text, color, y, size="md", x=0.5):
        self.ov.append({"kind": "chip", "from": a, "to": b, "text": text, "color": color, "size": size, "y": y, "x": x})

    def icon(self, a, b, name, color, x, y, label=None, size=120, label_size="md"):
        self.ov.append({"kind": "icon", "from": a, "to": b, "icon": name, "color": color, "x": x, "y": y, "label": label, "size": size, "labelSize": label_size})
        self.s("click", a, 0.1)

    def add(self, **o):
        self.ov.append(o)

    def s(self, name, at, vol):
        self.sfx.append({"src": f"assets/sfx/{name}.wav", "at": round(at, 2), "volume": vol})

    def save(self, music_vol, tail=3.0, scale=1.15):
        p = self.p
        p["layout"] = {"type": "mediaGreen", "scale": scale}
        p["subtitles"] = {"style": "word", "font": "montserrat", "size": 62, "y": 0.8}
        p["tail"] = tail
        total = self.end + tail
        self.ov.insert(0, {"kind": "watermark", "from": 0, "to": self.end, "handle": HANDLE, "x": 0.05, "y": 0.585})
        self.ov.append({"kind": "outro", "from": self.end, "to": total, "handle": HANDLE})
        self.s("zoom_in", 0, 0.3)
        for o in self.ov:
            o["from"], o["to"] = round(o["from"], 2), round(min(o["to"], total), 2)
        p["overlays"] = self.ov
        p["sfx"] = sorted(self.sfx, key=lambda x: x["at"])
        p["music"] = {"src": "assets/musica/circadian-rhythm-instrumental.mp3", "volume": music_vol}
        json.dump(self.P, open(self.path, "w"), ensure_ascii=False, indent=1)
        print("overlays:", len(self.ov), "sfx:", len(self.sfx), "dur:", total)
