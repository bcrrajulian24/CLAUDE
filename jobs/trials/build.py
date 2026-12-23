"""Variaciones para Trial Reels: 2 por reel (A y B) a partir de los planes aprobados de jobs/reelXX/plan.json.
Uso: python3 -I jobs/trials/build.py   -> escribe jobs/trials/planes/reelXX_{A,B}.json
Cambios chicos y siempre los mismos ejes: canción (A = Blade Runner, B = Circadian desde otro tramo y más baja), fotos de comida,
fotos de antes/después, encuadre (punch-in leve) y color leve. El guion, los cortes y los subtítulos NO cambian.
Reglas vigentes que se aplican también a los reels viejos: sin @ ni cierre con logo, sólo los 3 SFX del usuario, comidas siempre con foto."""
import copy, json, os
from PIL import Image
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "jobs", "trials", "planes")
os.makedirs(OUT, exist_ok=True)
B, R, L, LR, F, FR, PR = ("assets/banco/", "assets/banco/recortes/", "assets/libres/", "assets/libres/recortes/", "assets/fotos/", "assets/fotos/recortes/", "assets/productos/")
ANTES = {1: "antes-01-buzo-camino", 2: "antes-02-playa-bermuda", 3: "antes-03-playa-silla-roja", 4: "antes-04-selfie-sin-remera", 5: "antes-05-remera-roja-adolescente"}
DESP = {1: "despues-01-calzoncillo-abs", 2: "despues-02-musculosa-negra", 3: "despues-03-espejo-musculosa-verde", 4: "despues-04-espejo-musculosa-verde-b"}
an, de = (lambda i: F + ANTES[i] + ".jpg"), (lambda i: F + DESP[i] + ".jpg")
anr, der = (lambda i: FR + ANTES[i] + ".png"), (lambda i: FR + DESP[i] + ".png")
CIRC, BLADE = "assets/musica/circadian-rhythm-instrumental.mp3", "assets/musica/synthwave-goose-blade-runner-2049.mp3"


def ar(src):
    w, h = Image.open(os.path.join(ROOT, src)).size
    return w / h


class V:
    def __init__(self, n, v):
        self.n, self.v = n, v
        self.p = copy.deepcopy(json.loads(subprocess.run(["git", "-C", ROOT, "show", f"HEAD:jobs/reel{n:02d}/plan.json"], capture_output=True, check=True).stdout)["plan"])
        self.ov = self.p["overlays"]
        self.end = sum(s["dur"] for s in self.p["segments"])
        vol = self.p["music"]["volume"]
        # Blade Runner está masterizada ~7 dB más fuerte que Circadian: 0.42 la deja a la misma altura bajo la voz
        self.p["music"] = ({"src": BLADE, "volume": round(vol * 0.42, 3), "startAt": 22 + 8 * (n % 4)} if v == "A"
                           else {"src": CIRC, "volume": round(vol * 0.75, 3), "startAt": 28 + 4 * (n % 3)})
        self.p["videoStyle"] = {"zoom": 1.03, "filter": "contrast(1.05) saturate(1.06)"} if v == "A" else {"zoom": 1.06, "filter": "brightness(1.05) saturate(0.95)"}

    def items(self):
        """todos los dicts con una imagen: (dict, clave, overlay)"""
        for o in self.ov:
            for k in ("src", "left", "right"):
                if isinstance(o.get(k), str):
                    yield o, k, o
            for it in o.get("imgs", []) + o.get("parts", []):
                yield it, "src", o

    def swap(self, old, new, nth=None, **kw):
        """cambia la foto `old` por `new`; nth = lista de apariciones (0,1,..). Mantiene el área de los stickers."""
        k, done = 0, 0
        for d, key, o in list(self.items()):
            if os.path.basename(d[key]).rsplit(".", 1)[0] != old:
                continue
            k += 1
            if nth is not None and k - 1 not in nth:
                continue
            a0, a1 = ar(d[key]), ar(new)
            d[key] = new
            if o["kind"] in ("sticker", "foodSticker") and "h" in d:
                d["h"] = round(d["h"] * (a0 / a1) ** 0.5, 4)
            d.update(kw)
            done += 1
        assert done, (self.n, self.v, old)

    def find(self, kind, **kw):
        r = [o for o in self.ov if o["kind"] == kind and all(o.get(k) == x for k, x in kw.items())]
        assert r, (self.n, kind, kw)
        return r

    def sfx_usuario(self, click, extra_foods=False):
        """reels 01-04: sólo los 3 efectos del usuario con las proporciones aprobadas (reel05/08)"""
        out = []
        for s in self.p["sfx"]:
            name = os.path.basename(s["src"])[:-4]
            if name in ("click", "error", "correct"):
                out.append({**s, "volume": round(click * {"click": 1, "error": 0.48, "correct": 0.3}[name], 3)})
        self.p["sfx"] = out

    def click(self, at, vol):
        self.p["sfx"].append({"src": "assets/sfx/click.wav", "at": round(at, 2), "volume": vol})

    def limpiar(self):
        """sin marca de agua, sin cierre congelado"""
        self.p.pop("tail", None)
        self.ov[:] = [o for o in self.ov if o["kind"] not in ("watermark", "outro")]
        for o in self.ov:
            o["to"] = round(min(o["to"], self.end), 3)

    def desenfoques(self):
        """Relleno desenfocado de los fondos "upper", calculado una sola vez (un cuarto de tamaño)."""
        from PIL import Image, ImageEnhance, ImageFilter, ImageOps
        d = os.path.join(ROOT, "remotion-editor/public/jobs/trials/blur")
        os.makedirs(d, exist_ok=True)
        for o in self.ov:
            if o["kind"] != "bg" or o.get("area") != "upper" or o.get("video"):
                continue
            n = o["src"].replace("/", "_")
            if not os.path.exists(f"{d}/{n}"):
                im = ImageOps.exif_transpose(Image.open(os.path.join(ROOT, o["src"]))).convert("RGB")
                im = ImageOps.fit(im, (270, 480)).filter(ImageFilter.GaussianBlur(10))
                ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(0.38)).enhance(0.8).save(f"{d}/{n}", quality=95)
            o["blurSrc"] = f"jobs/trials/blur/{n}"

    def sincronizar(self):
        """Subtítulos y gráficos de estos reels siguen al audio original (sin silencios entre tramos): cada tramo de
        video se muestra sólo lo que dura su audio, así labios, voz y subtítulos quedan juntos (scripts/sync_audio.py)."""
        if self.n in (3, 4, 5, 8):
            tr = json.load(open(os.path.join(ROOT, f"jobs/reel{self.n:02d}/sync.json")))
            self.p["segments"] = [{"src": x["v"], "dur": x["da"]} for x in tr]

    def save(self):
        self.desenfoques()
        self.sincronizar()
        self.p["sfx"].sort(key=lambda s: s["at"])
        for d, k, o in self.items():
            assert os.path.exists(os.path.join(ROOT, d[k])), d[k]
        json.dump({"plan": self.p}, open(f"{OUT}/reel{self.n:02d}_{self.v}.json", "w"), ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- reel01
def r01(x, A):
    x.sfx_usuario(0.8)
    x.p["layout"]["scale"] = 1.19 if A else 1.12
    for o in x.find("card"):
        o["text"] = o["text"].replace(" 🍞", "").replace(" 🥣", "")
    for o in x.find("neon"):
        o["text"] = o["text"].replace("⚡ ", "")
    x.swap("antes-05-remera-roja-adolescente", anr(1 if A else 3))
    x.swap("despues-02-musculosa-negra", der(1 if A else 4))
    x.swap("tostada_francesa", L + "tostada_francesa_plato.jpg" if A else B + "tostadas_canela.jpg")
    x.swap("mantequilla_mani_cuchara", B + ("pasta_de_mani_entrenuts.jpg" if A else "pasta_de_mani_maniking.jpg"))
    x.swap("banana", L + "bananas_racimo.jpg" if A else B + "banana_rodajas.jpg")
    if not A:
        x.swap("batido", L + "batido_vaso.jpg")
    if A:
        x.swap("miel_cuchara", B + "miel_frasco.jpg")
        x.swap("granola", L + "granola_bowl.jpg")
        x.swap("avena_yogur_frutillas", L + "avena_frutillas.jpg")
        x.swap("whey_gold_standard", B + "proteina_scoop_polvo.jpg", nth=[1])
    else:
        x.swap("desayuno_pan_huevo_cafe", L + "pan_tostado_rebanadas.jpg", nth=[1])
        i = next(i for i, o in enumerate(x.ov) if o.get("src", "").endswith("pan_tostado_rebanadas.jpg"))
        x.ov.insert(i + 1, {"kind": "photoCard", "from": 9.0, "to": 9.9, "src": B + "huevo_duro.jpg", "x": 0.76, "y": 0.3, "w": 0.3, "rotate": 5})
        x.click(9.0, 0.8)
        x.swap("frutos_secos", L + "nueces.jpg")
        x.swap("whey_gold_standard", B + "proteina_scoop_polvo.jpg", nth=[0])


# ---------------------------------------------------------------- reel02
def r02(x, A):
    x.sfx_usuario(0.9)
    x.p["layout"]["scale"] = 0.73 if A else 0.68
    if not A:  # él arranca del otro lado en cada sección
        for q in x.p["layout"]["positions"]:
            q["x"] = round(1 - q["x"], 2)
        x.p["layout"]["tint"] = "rgba(255,236,205,0.22)"
    # la cabeza está un poco a la izquierda del recuadro: subtítulo centrado bajo la barbilla
    x.p["subtitles"]["x"] = [{**q, "x": round(q["x"] - 0.045, 3)} for q in x.p["layout"]["positions"]]
    x.swap("antes-04-selfie-sin-remera", an(5 if A else 1))
    x.swap("despues-01-calzoncillo-abs", der(2 if A else 4))
    foto = {"shaker": R + "whey_gold_standard.png" if A else LR + "batido_vaso.png",
            "rice": LR + ("spaghetti_bolognesa_plato.png" if A else "arroz_bowl.png"),
            "Grasas": LR + "palta_corte.png" if A else R + "pasta_de_mani_entrenuts.png",
            "Glucosa": LR + "banana_entera.png" if A else R + "miel_frasco.png"}
    for o in x.ov:
        for it in [o] + (o.get("items") or []):
            if it.get("icon") in ("shaker", "rice") or it.get("label") == "Grasas" and it.get("icon"):
                it["icon"] = foto.get(it.get("label")) or foto[it["icon"]]
    x.swap("huevos_revueltos", B + "desayuno_pan_huevo_cafe.jpg" if A else B + "huevo_duro.jpg")
    x.find("resourceCover")[0]["images"] = [L + "tostada_francesa_plato.jpg", L + "spaghetti_bolognesa_plato.jpg"] if A else [B + "cereales_banana_mani_yogur.jpg", B + "bife_con_papas.jpg"]


# ---------------------------------------------------------------- reel03
def r03(x, A):
    x.limpiar()
    x.sfx_usuario(0.85)
    x.p["layout"]["scale"] = 1.19 if A else 1.12
    x.swap("antes-05-remera-roja-adolescente", an(1 if A else 3))
    x.swap("despues-01-calzoncillo-abs", de(2 if A else 3))
    x.swap("antes-04-selfie-sin-remera", an(3 if A else 5), focus="50% 20%")
    x.swap("antes-02-playa-bermuda", an(5 if A else 1), focus="50% 25%")
    i = 0
    for o in x.ov:  # segundo antes/después (CTA) y el "después" suelto
        if o["kind"] == "split" and o["from"] > 60:
            o["left"], o["right"] = an(4 if A else 1), de(1 if A else 4)
        if o["kind"] == "media" and o["from"] > 60:
            o["src"], o["focus"] = de(4 if A else 2), "50% 30%"
    if not A:
        x.find("title")[0]["text"] = "Por esto tu rutina\nno te hace CRECER"


# ---------------------------------------------------------------- reel04
def r04(x, A):
    x.limpiar()
    x.sfx_usuario(0.6)
    x.p["layout"]["scale"] = 1.19 if A else 1.12
    s = x.find("split")
    s[0]["left"], s[0]["right"] = an(5 if A else 4), de(1 if A else 3)
    s[1]["left"], s[1]["right"] = an(1 if A else 5), de(3 if A else 2)
    if not A:
        x.find("title")[0]["text"] = "Dejá de pesar lo mismo\nque en tu ADOLESCENCIA"
    x.swap("proteina_scoop_polvo", B + "whey_gold_standard.jpg" if A else LR + "batido_vaso.png")
    x.swap("pechuga_pollo", LR + "pollo_con_arvejas.png" if A else B + "bife_grillado.jpg")
    x.swap("banana_pelada", B + "banana.jpg" if A else B + "miel_cuchara.jpg")
    x.swap("avena_bowl", LR + "avena_bowl_pasas.png" if A else B + "avena_bowl_madera.jpg")
    x.swap("arroz_y_fideos", L + "spaghetti_bolognesa_plato.jpg" if A else B + "arroz_blanco.jpg")
    platos = [R + "bife_con_papas.png", R + "ensalada_pollo.png", R + "spaghetti_bolognesa.png", R + "tostada_francesa_banana_mani.png"]
    if not A:
        platos = [R + "desayuno_completo.png", LR + "pollo_con_arvejas.png", R + "cereales_banana_mani_yogur.png", LR + "bife_con_esparragos.png"]
    k = 0
    for o in x.find("icon"):
        if o["icon"] == "plate":
            o["icon"] = platos[k]; k += 1
        elif o["icon"] == "rice":
            o["icon"] = R + "avena_bowl.png" if A else R + "avena_bowl_madera.png"


# ---------------------------------------------------------------- reel05
def r05(x, A):
    x.p["subtitles"]["y"] = 0.505  # justo bajo la barbilla (regla del reel07; el original iba al pecho)
    x.swap("ensalada_verde", LR + ("ensalada_verduras.png" if A else "ensalada_lechuga.png"))
    x.swap("desayuno_pan_huevo_cafe", R + "desayuno_completo.png")
    x.swap("tostada_francesa", LR + "tostada_francesa_plato.png")
    x.swap("mantequilla_mani_cuchara", R + ("pasta_de_mani_entrenuts.png" if A else "pasta_de_mani_maniking.png"), rotate=0)
    x.swap("papas_horno", LR + ("papas_doradas.png" if A else "papas_doradas_plato.png"))
    x.swap("spaghetti_bolognesa", LR + ("spaghetti_bolognesa_plato.png" if A else "albondigas_spaghetti.png"))
    if A:
        x.swap("pechuga_pollo", LR + "pollo_con_arvejas.png", rotate=-25)
        x.swap("yogur_griego_mevgal", R + "yogurisimo_natural.png")
    else:
        x.swap("avena_bowl", R + "avena_bowl_madera.png")
        x.swap("miel_frasco", R + "miel_cuchara.png", nth=[1])
    x.find("cta")[0]["color"] = "#ffffff" if A else "#ffe34d"


# ---------------------------------------------------------------- reel06
def r06(x, A):
    x.swap("hamburguesa", LR + "hamburguesa_completa.png")
    x.swap("papas_fritas", LR + "papas_fritas_porcion.png")
    x.swap("donas", L + "donas_surtidas.jpg" if A else LR + "pizza_pepperoni_entera.png")
    x.swap("pizza_pepperoni", LR + "pizza_pepperoni_entera.png" if A else LR + "hamburguesa_completa.png")
    x.swap("pancho", L + "donas_surtidas.jpg" if A else L + "donas_surtidas.jpg")
    x.swap("batido", L + ("batido_vaso.jpg" if A else "batido_avena.jpg"))
    x.swap("arroz_blanco", L + "arroz_bowl.jpg", nth=[0] if A else [1])
    x.swap("pan_tostado", L + "pan_tostado_rebanadas.jpg")
    if A:
        x.swap("pechuga_pollo", LR + "pollo_con_arvejas.png")
        x.swap("bife_con_papas", L + "bife_con_esparragos.jpg")
        x.swap("spaghetti_bolognesa", L + "spaghetti_bolognesa_plato.jpg")
        x.swap("granola", L + "granola_bowl.jpg")
        x.swap("banana", LR + "bananas_racimo.png")
        x.swap("despues-02-musculosa-negra", de(1))
    else:
        x.swap("proteina_scoop_polvo", LR + "batido_vaso.png")
        x.swap("barra_proteina", L + "barra_cereal.jpg")
        x.swap("ensalada_pollo", L + "pollo_con_arvejas.jpg")
        x.swap("banana", LR + "banana_entera.png")
        x.swap("despues-02-musculosa-negra", de(3))
        x.swap("avena_bowl", R + "avena_bowl_madera.png")


# ---------------------------------------------------------------- reel07
def r07(x, A):
    s = x.find("split")
    s[0]["left"], s[0]["right"] = an(5 if A else 4), de(1 if A else 3)
    s[1]["left"], s[1]["right"] = an(3 if A else 5), de(2)
    if not A:
        x.find("title")[0]["text"] = "El desayuno que te hace\nSUBIR DE PESO"
    x.swap("desayuno_pan_huevo_cafe", R + "desayuno_completo.png")
    x.swap("pan_tostado", L + "pan_tostado_rebanadas.jpg", fit="cover")
    x.find("media", src=B + "tostada_francesa_banana_mani.jpg")[0]["src"] = R + "tostada_francesa_banana_mani.png"
    med = [o for o in x.find("media") if o["src"].endswith("/tostada_francesa.jpg")][0]
    med["src"] = L + "tostada_francesa_plato.jpg" if A else B + "tostadas_canela.jpg"
    med["fit"] = "cover"
    if A:
        x.swap("mantequilla_mani_cuchara", R + "pasta_de_mani_entrenuts.png", rotate=-4)
        x.swap("banana", LR + "banana_entera.png")
        x.swap("arroz_y_fideos", L + "spaghetti_bolognesa_plato.jpg")
        x.swap("ensalada_verde", L + "ensalada_verduras.jpg")
    else:
        x.swap("mantequilla_mani_cuchara", R + "pasta_de_mani_maniking.png", rotate=-4)
        x.swap("banana", R + "banana_rodajas.png")
        x.swap("arroz_y_fideos", R + "cereales_banana_mani_yogur.png")
        x.swap("ensalada_verde", LR + "ensalada_lechuga.png")
        x.swap("tostada_francesa", LR + "tostada_francesa_plato.png")


# ---------------------------------------------------------------- reel08
def r08(x, A):
    # huevos + tostadas, y al nombrar el café aparece la foto completa con la taza
    caf = [o for o in x.ov if o.get("src", "").endswith("desayuno_cafe.png")][0]
    hue = [o for o in x.ov if o.get("src", "").endswith("desayuno_huevos_tostadas.png")][0]
    x.swap("desayuno_cafe", R + "desayuno_completo.png")
    caf["h"] = hue["h"]
    hue["to"] = caf["from"]
    x.ov.remove(caf); x.ov.insert(x.ov.index(hue) + 1, caf)
    x.swap("ensalada_verde", LR + ("ensalada_verduras.png" if A else "ensalada_lechuga.png"))
    x.swap("tostada_francesa", LR + "tostada_francesa_plato.png")
    x.swap("mantequilla_mani_cuchara", R + ("pasta_de_mani_entrenuts.png" if A else "pasta_de_mani_maniking.png"), rotate=0)
    x.swap("papas_horno", LR + ("papas_doradas.png" if A else "papas_doradas_plato.png"))
    x.swap("bife_grillado", LR + ("bife_con_esparragos.png" if A else "carne_en_fetas.png"))
    x.swap("spaghetti_bolognesa", LR + "spaghetti_bolognesa_plato.png")
    if A:
        x.swap("spaghetti_albondigas", LR + "albondigas_spaghetti.png")
        x.swap("yogur_griego_mevgal", R + "yogurisimo_natural.png")
    else:
        x.swap("avena_bowl", R + "avena_bowl_madera.png")
        x.swap("miel_frasco", R + "miel_cuchara.png", nth=[1])
        x.swap("vaso_leche", LR + "batido_vaso.png")
    x.find("cta")[0]["color"] = "#ffffff" if A else "#ffe34d"


# ---------------------------------------------------------------- reel09
def r09(x, A):
    if not A:
        x.swap("batido_proteina", LR + "batido_vaso.png")
    x.swap("bife_con_papas", LR + ("bife_con_esparragos.png" if A else "carne_en_fetas.png"))
    if A:
        x.swap("spaghetti_albondigas", LR + "albondigas_spaghetti.png")
        x.swap("tostada_francesa_banana_mani", LR + "tostada_francesa_plato.png")
    papas = [o for o in x.find("foodSticker") if "carne" in o["parts"][0]["src"] or "esparragos" in o["parts"][0]["src"]][0]
    papas["parts"].append({"src": LR + "papas_doradas.png", "h": 190, "at": round(papas["from"] + 0.55, 3), "dx": 215, "dy": 60})
    x.find("resourceCover")[0]["images"] = [L + "arroz_bowl.jpg", L + "palta_corte.jpg"] if A else [B + "miel_cuchara.jpg", B + "frutos_secos.jpg"]
    x.find("cta")[0]["color"] = "#ffffff" if A else "#ffe34d"


for n, f in enumerate((r01, r02, r03, r04, r05, r06, r07, r08, r09), 1):
    for v in "AB":
        x = V(n, v)
        f(x, v == "A")
        x.save()
        print(f"reel{n:02d}_{v}", x.p["music"], len(x.ov), round(x.end, 2))
