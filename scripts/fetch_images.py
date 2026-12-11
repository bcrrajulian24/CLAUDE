"""Busca y descarga imágenes libres de Wikimedia Commons.

Uso: python3 -I scripts/fetch_images.py <salida_dir> "nombre=consulta" ["nombre=consulta" ...]
Guarda hasta 3 candidatas por consulta: <salida_dir>/<nombre>_<k>.jpg (ancho ~1080) y credits.json.
Respeta el límite de Wikimedia (espera y reintenta ante 429).
"""
import json, os, sys, time, urllib.parse, urllib.request

UA = "ReelEditBot/1.0 (video editing script)"
API = "https://commons.wikimedia.org/w/api.php?"


def get(url, binary=False):
    for attempt in range(8):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
                return data if binary else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = int(e.headers.get("retry-after", "10")) + 2 + attempt * 3
                time.sleep(wait)
                continue
            raise
    raise RuntimeError("demasiados 429: " + url)


out = sys.argv[1]
os.makedirs(out, exist_ok=True)
credits_path = os.path.join(out, "credits.json")
credits = json.load(open(credits_path)) if os.path.exists(credits_path) else {}
for arg in sys.argv[2:]:
    name, q = arg.split("=", 1)
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"filetype:bitmap {q}", "gsrnamespace": "6", "gsrlimit": "8",
        "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": "1080",
    }
    try:
        d = get(API + urllib.parse.urlencode(params))
    except Exception as ex:
        print(name, "fallo búsqueda", ex, flush=True)
        continue
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    k = 0
    for p in pages:
        ii = p["imageinfo"][0]
        if ii.get("mime") not in ("image/jpeg", "image/png") or ii["width"] < 600:
            continue
        time.sleep(3)
        try:
            img = get(ii["thumburl"], binary=True)
        except Exception as ex:
            print("  fallo", ii["thumburl"], ex, flush=True)
            continue
        fn = f"{name}_{k}.jpg" if ii["mime"] == "image/jpeg" else f"{name}_{k}.png"
        open(os.path.join(out, fn), "wb").write(img)
        md = ii.get("extmetadata", {})
        credits[fn] = {"title": p["title"], "license": md.get("LicenseShortName", {}).get("value"),
                       "artist": md.get("Artist", {}).get("value"), "url": ii["descriptionurl"]}
        k += 1
        if k == 2:
            break
    print(name, "->", k, "imágenes", flush=True)
    json.dump(credits, open(credits_path, "w"), ensure_ascii=False, indent=1)
    time.sleep(6)
