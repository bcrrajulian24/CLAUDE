# Proyecto: edición de reels de marca (fitness, ectomorfos +30)

Claude es el editor de video de este creador. Cada video crudo que el usuario envía se edita
siguiendo **GUIA_DE_ESTILO.md** (leerla completa antes de editar) y el formato que el usuario
elija (F1–F10). Si no elige, recomendar uno según el contenido del video.

## Estructura
- `GUIA_DE_ESTILO.md` — guía de estilo completa (voz, guion, subtítulos, gráficos, cortes, música, 10 formatos).
- `reels-referencia/R01..R10.mp4` — los 10 reels originales de referencia (`analisis/map.txt` mapea nombres).
- `analisis/` — transcripciones con tiempos por palabra (`transcripts/*.json`), hojas de contacto 1 fps (`sheets/`), fotogramas de detalle (`detail/`), cortes detectados (`cuts/`).
- `assets/` — música, fotos antes/después, portadas de lead magnets, PNG de productos (los aporta el usuario).
- `scripts/transcribe.py` — transcripción con faster-whisper (palabra por palabra).
- `remotion-editor/` — proyecto Remotion usado para editar/renderizar.

## Puesta en marcha en una sesión nueva
Este repositorio (github.com/bcrrajulian24/CLAUDE) es la fuente de verdad: al terminar cada reel, commit + push a `main`.
Los videos finales no se suben (pesan): se entregan al usuario por el chat.
```bash
cd remotion-editor && npm install
pip install faster-whisper
```
- Render: `npx remotion render <Composición> out/video.mp4` (en la nube de Claude, el navegador está configurado en `remotion.config.ts` → Chromium preinstalado en /opt/pw-browsers).
- Transcribir: `python3 -I scripts/transcribe.py small <carpeta_salida> <video.mp4>` (requiere acceso a huggingface.co y sus CDN; si falla la descarga probar `HF_HUB_DISABLE_XET=1`).

## Flujo de edición (probado de punta a punta)
1. `pip install faster-whisper "rembg[cpu]"` y `cd remotion-editor && npm install` (sesión nueva).
2. `python3 -I scripts/make_plan.py <crudo.mp4> <job>` → normaliza el crudo, transcribe, corta silencios y escribe `jobs/<job>/plan.json` (+ copia `assets/` a `remotion-editor/public/assets/`).
3. Leer `jobs/<job>/transcript.txt`, corregir palabras mal transcritas en `plan.words`, quitar tomas repetidas/errores de `plan.segments` (y sus palabras), y completar `layout`, `subtitles`, `overlays` y `music` según el formato (ver GUIA_DE_ESTILO.md §6–8).
4. Revisar con stills: `cd remotion-editor && npx remotion still Reel out/s.png --props=../jobs/<job>/plan.json --frame=N`.
5. Render: `npx remotion render Reel out/<job>.mp4 --props=../jobs/<job>/plan.json`.
6. `scripts/finalize.sh remotion-editor/out/<job>.mp4 <salida_final>.mp4` → audio a -14 LUFS, listo para Instagram.
7. Enviar al usuario el video final y un par de capturas; aplicar sus correcciones.

Reglas: hablar desde el fotograma 0, sin silencios; música ~6–8 dB bajo la voz (F8 sin música); 1080×1920, 30 fps, H.264 + AAC.
Los recortes PNG sin fondo de las fotos ya están en `assets/fotos/recortes/` (rembg, modelo u2net_human_seg).

## Aprendizajes (reel01, green screen F4)
- Elegir tomas a mano: el usuario repite frases (falsos arranques "Número 2…" varias veces, "me complica…"). Quedarse con la ÚLTIMA toma completa de cada frase y eliminar muletillas. Usar `scripts/build_cut.py jobs/<job>/cut.json` (tramos `keep` + correcciones `fix`), con transcripción del modelo **medium** (mucho más preciso que small).
- `scripts/render_cut.py <job> --key 0x00A542` corta, une, re-sincroniza subtítulos y hace el chroma key → `cut_keyed.webm` (VP9 con alfa). No hacer todo en un solo filtro de ffmpeg (se queda sin memoria).
- El crudo green screen viene como recuadro (x 0.31–0.99 del ancho): layout `greenScreen` con `scale 1.15, shiftX -0.15, edge [0.3148, 0.9889]` lo centra y difumina los bordes.
- Imágenes: `scripts/fetch_images.py` (Wikimedia Commons; requiere hosts commons/upload/thumb.wikimedia.org). Wikimedia limita por IP: ~1 consulta/min, correr en segundo plano. Revisar candidatas en hoja de contacto: búsquedas ambiguas fallan ("glass of milk" → vajilla "milk glass").
- Música: medir la voz del crudo (`ebur128`) y poner la música ~7 dB por debajo (reel01: voz -22.4 LUFS → circadian a volumen 0.2). Al final `finalize.sh` lleva todo a -14 LUFS.
- Overlays por reel en `jobs/<job>/overlays.py` (+ `eleccion.json` con las imágenes elegidas en `assets/productos/`).

## Reglas del usuario (feedback reel01)
- **PROHIBIDO mostrar mujeres** en cualquier imagen. Público: hombres ectomorfos de +30; si aparece una persona, debe ser un hombre de ese perfil.
- **Imágenes de alimentos: usar SIEMPRE el banco del usuario `assets/banco/`** (catálogo en `assets/banco/catalogo.json`, nombres descriptivos). Las rota entre reels. Wikimedia solo como último recurso, y si no hay imagen buena es mejor no poner nada.
- Música: más baja de lo que parece; reel01 quedó en volumen 0.15 (circadian) con voz cruda a -22 LUFS.
- **Efectos de sonido** (`assets/sfx/`, sintetizados, campo `plan.sfx`): `zoom_in` en t=0 (gancho, vol 0.3), `click` muy bajito (0.12) cuando aparece cada imagen de alimento, `error` (0.045) con cada cruz roja, `correct` (0.14) en los "x2/x3 CALORÍAS". Ver bloque SFX en `jobs/reel01/overlays.py`.
- Lo que gustó del reel01: el gancho (neón TOP 3 + antes/después + X roja) y el estilo general.

## Reglas del usuario (feedback reel02, green screen F11) — ver GUIA_DE_ESTILO.md §9.1
- **Cortes:** correr `scripts/check_takes.py <job>` antes de renderizar; nunca dejar una toma cortada ni repetir el arranque de una frase (fue el error más grave del reel02).
- **Hook de físico:** foto de antes SIEMPRE acompañada de la de después (sticker recortado o foto).
- **SFX:** usar los efectos `error`/`correct` que mande el usuario (no los sintetizados).
- **Música:** ~0.15 con voz a -20 LUFS (un poco más baja que el reel02).
- **Subtítulos SIEMPRE** salvo formato crudo a cámara: palabra por palabra, Montserrat bold blanca, al pecho y centrada sobre la persona.
- **CTA:** SIEMPRE una portada del recurso (`resourceCover`, inventada en ese estilo o la que mande el usuario).

## Reel03 / reel04 (F12 green screen clásico, estilo del reel que editó el usuario) — ver GUIA_DE_ESTILO.md §10
- "Estilo green screen" = fondo negro, él grande abajo, imagen/lámina arriba a todo el ancho, título blanco en el gancho, marca de agua @JULIANTHE.COACH y cierre con logo de IG.
- Cortes: `chunk_takes.py` → `keep.json` → `cut_keep.py` → `render_cut.py` → `words_from_cut.py` → `check_takes.py` (§10.1).
- Las imágenes de internet (Pinterest, Unsplash, Wikimedia) están bloqueadas en la nube; si faltan imágenes, pedírselas al usuario o resolver con gráficos.
- ~~SFX del usuario pendientes~~ → ya están (ver abajo).

## Reel05 (F13 pantalla dividida BIEN / MAL) — ver GUIA_DE_ESTILO.md §11–12
- "Pantalla dividida" = los dos personajes lado a lado TODO el tiempo: AUMENTA DE PESO (izq., verde) | FLACO CON +30 (der., rojo), se miran;
  SIN mesa inventada (fondo real), un plato por lado, comidas que aparecen al nombrarlas y calorías neón rojo/verde debajo.
  Clips a x1.2. CTA con la portada real del recurso centrada. Script clave: `scripts/compose_duo.py`.
- **SFX del usuario** (click, error, correct) ya están en `assets/sfx/` y se usan en TODOS los reels de ahora en adelante
  (volúmenes: click 1.0 en CADA alimento nombrado, error 0.5, correct 0.3). **Sólo esos 3: nada de zoom_in ni otros efectos.**. Los sintetizados viejos quedaron en `assets/sfx/sintetizados/`.
- Recortes sin fondo de comidas del banco: `assets/banco/recortes/` (rembg `isnet-general-use`).
- Al cortar con ffmpeg y `areverse`, poner `-t` ANTES de `-i` (si no, carga todo el audio del crudo y se queda sin memoria).

## Reel06 (F7 Tier list, copia de R07) — ver GUIA_DE_ESTILO.md §13
- **Velocidad x1.2 en TODOS los reels viralizables** (todo formato salvo el crudo hablando a cámara / talking head): acelerar `parts/cut.mov`
  con `setpts=PTS/1.2` + `atempo=1.2`, re-transcribir con `words_from_cut.py` y dividir los tiempos de overlays por `plan.speed`.
- **Tier list del usuario = A, B, C, D (SIN fila S)**: `layout.tiers = ["A","B","C","D"]`. Nunca mover un ítem a otra categoría distinta de la que dice.
- **NADA de emojis** (ni íconos 3D tipo WhatsApp/Facebook) para comidas: sólo fotos reales (banco del usuario, recortes, o fotos reales de internet en tarjeta con borde blanco).
  Si no hay foto para una idea abstracta (insulina, glucógeno, nutricionistas), sólo etiqueta neón grande.
- Fotos reales de internet: Pinterest/Unsplash/Wikimedia bloqueados, pero huggingface.co sí → dataset Food-101 (`ethz/food101`, parquet de validación)
  para comida chatarra (hamburguesa, papas fritas, donas, pizza, pancho) en `assets/internet/` (ver LEEME.md).
- Crudo horizontal (1024×576) a la mesa: `raw.mp4` se normaliza a 1920×1080 (no el 1080×1920 de make_plan, recorta demasiado) y el layout `tierList` lo encuadra abajo (55 %).
- Componentes en `remotion-editor/src/TierStyle.tsx`: `tierItem` (badge fotos + título que aparece sobre él y vuela a su fila al decir "categoría X"; `nrows`, `small` 0.7 con 4 filas), `pop` (fotos de apoyo con etiqueta neón, o sólo etiqueta), `glowCard` (portada del recurso sobre la tabla en el CTA). Fotos `.jpg` se muestran en tarjeta, PNG como recorte.
- `make_plan`/`cut_keep` pueden comerse una palabra final dicha en voz baja ("músculo"): revisar el final de cada tramo contra `transcript.json`.
- `finalize.sh` ahora mide y aplica ganancia + limitador (loudnorm de una pasada quedaba en -17 LUFS por los picos de los SFX).

## Reel07 (F2 B-roll dividido, talking head) — desayuno pan con huevo → tostada francesa
- Crudo a cámara (720×1280, sin green screen) → velocidad NORMAL (excepción talking head). Layout `splitTop` (`top` 0.5, opcional `focus`):
  arriba fotos/láminas del banco (look F12: fondo negro o lámina clara, recortes que se suman al nombrarlos, neón de calorías), él abajo.
  (`plan.tail` también congela el último cuadro en `splitTop`, pero ya NO se usa: ver regla de abajo).
- Subtítulos a y 0.872 (entre barbilla y cuello en este encuadre) y CTA “CARBOS” arriba de él (y 0.47) bajo la portada real.
- Neón sobre lámina clara se lee mal: usar fondo negro para comparaciones de calorías y chips en las láminas.
- Música circadian 0.12 con voz cruda a -22 LUFS. Script: `jobs/reel07/overlays.py`.

## Reglas del usuario (feedback reel07) — OBLIGATORIAS en TODOS los formatos
- **NADA de marca de agua @JULIANTHE.COACH ni cierre congelado con pantalla negra y logo de IG** (`watermark`/`outro`/`plan.tail`):
  venían de un reel descargado de Instagram, no son parte de la edición; quedan feos. El reel corta cuando termina de hablar.
  (Esto reemplaza lo que dice GUIA_DE_ESTILO.md §10 y el `save()` de `jobs/common/f12.py`.)
- **Subtítulos SIEMPRE entre la barbilla y el cuello** (justo debajo de la boca/barba), no más abajo en el pecho: así el ojo no salta
  entre el borde inferior y las imágenes de arriba. Medir en un still dónde queda la barbilla en cada encuadre.

## Reel08 (F13 pantalla dividida, crudo 720×1280 de CapCut con cada personaje en su mitad)
- **Lados:** lo que manda es que "se miren entre ellos". En este crudo el flaco (remera clara) mira a la derecha → va a la IZQUIERDA; mirar la hoja de contacto antes de decidir.
- `duo.json` → `"idle_per_turn": true`: cada turno usa el tramo de "escuchando" que grabó para esa respuesta (reacciones en contexto).
- Voz cruda a -23.9 LUFS → música 0.10, click 0.75, error 0.36, correct 0.22 (mismas proporciones que reel05).
- **Más fotos reales de alimentos (licencia CC BY):** Open Images se puede bajar desde la nube (etiquetas en storage.googleapis.com/openimages,
  fotos en open-images-dataset.s3.amazonaws.com); buscar la clase por nombre en inglés y elegir en hoja de contacto.
- Recortes nuevos en `assets/banco/recortes/`: atún, huevo duro, aceite, bife, banana en rodajas, vaso de leche, yogur entero, huevos con tostadas + café (dos capas de la misma foto).
- **Feedback v2:** el crudo ya venía a la velocidad que quería → `"speed": 1.0` (62 s). El x1.2 lo pidió porque su voz sonaba lenta en otros crudos: si el crudo ya viene ágil, no acelerarlo de más.
  Cartel rojo de este reel: "FLACO EL / PRÓXIMO AÑO" (dos líneas) en vez de "FLACO CON +30". El resto quedó aprobado ("todo perfecto").

## Reel09 (F6 "voz en off y sticker de alimentos", copia de R06) — ver GUIA_DE_ESTILO.md §14
- Así llama el usuario al estilo de R06: la voz en off nombra la comida (sticker grande sobre él), él da el veredicto y el sticker vuela a su columna.
- **Lado de cada cartel = hacia donde señala con la mano** en el crudo (reel09: FLACO izquierda, AUMENTA derecha). Mirar hoja de contacto a 4 fps.
- Crudo ya ágil (~200 palabras/min) → velocidad 1.0. Voz a -21.7 LUFS → música 0.12, click 0.85, error 0.42, correct 0.26.
- Recortes nuevos en `assets/banco/recortes/`: avena_yogur_frutillas, ensalada_pollo, bife_con_papas, batido_proteina.

## Variaciones para Trial Reels (2 por reel, A y B)
- `jobs/trials/build.py` lee cada `jobs/reelXX/plan.json` y escribe `jobs/trials/planes/reelXX_{A,B}.json`. Para un reel nuevo: agregar su función `rNN`.
- **A** = canción Blade Runner (viene ~7 dB más fuerte que Circadian: volumen base × 0.42). **B** = Circadian desde otro tramo, más baja (base × 0.75).
  Además cambian fotos de comida, fotos de antes/después, encuadre (`plan.videoStyle.zoom`), color (`plan.videoStyle.filter`) y en algunos el título del gancho.
- Los cortes salen de `jobs/trials/recut.sh` (reconstruye los `cut*` desde los crudos). Render en lote con un solo bundle: `node lote.mjs bundle|stills|video` en `remotion-editor/`.
- **Fotos libres nuevas (CC0):** `assets/libres/` (+ `recortes/`, `catalogo.json`, `LEEME.md`), sacadas del dataset PD12M. Usarlas para dar variedad junto al banco.
- NO usar del banco: `ensalada_verde` (caras dibujadas en los tomates), `ramen` y `palta` (marcas de agua / crédito de bancos pagos).
- Fotos con fondo negro sobre lámina clara: usar siempre el recorte PNG. Foto horizontal en tarjeta cuadrada: revisar que no quede cortada.
- Subtítulos de reel02: `subtitles.x` acepta la misma lista que `layout.positions` (la cabeza está 0.045 a la izquierda del centro del recuadro).
- `finalize.sh` corrige la ganancia hasta quedar a menos de 0.4 dB de -14 LUFS.
- Reel05 original tenía los subtítulos al pecho (y 0.575); en las variaciones van a 0.505, bajo la barbilla.
- El relleno desenfocado de los fondos `upper` (reel01) se calcula una sola vez (`bg.blurSrc`): el blur en cada cuadro hacía muy lento el render.
- **Sincronía labios/voz:** al unir los tramos, el audio se adelantaba hasta 0,3 s hacia el final (el video de cada tramo se redondea a cuadros enteros).
  Después de `render_cut.py` / `compose_duo.py` y ANTES de `words_from_cut.py`, correr `python3 -I scripts/sync_audio.py <job>`.
- `node lote.mjs audio` renderiza sólo el sonido (20 s): si cambia únicamente la música o el volumen, no hace falta renderizar el video de nuevo.

## Reel10 (F4 TOP 5 "estilo TOP green screen", crudo SIN pantalla verde)
- "Estilo TOP green screen" = lista tipo R04/reel01: alimento grande de fondo (blanco o foto a pantalla completa), él recortado abajo, cartel blanco "#N ALIMENTO".
- Crudo con cortina roja: el recorte se hace con Robust Video Matting (`scripts/matte_rvm.py` + `scripts/matte_encode.py`), no con chroma key.
- Fondos 1080x1920 compuestos en `jobs/reel10/fondos.py`; datos en carteles `label` verdes/rojos (el neón no se lee sobre blanco). Gancho sobre fondo oscuro con neón "TOP 5".
- "Peso de adolescente → peso de hombre": `antes-05` + `despues-02`. Subtítulos y 0.868, x 0.45 (barbilla de este encuadre). CTA “TOP” + portada 30 recetas.
- Velocidad x1.2 (queda en ~255 palabras/min). Voz -21.8 LUFS → música 0.12, click 0.85, error 0.42, correct 0.26.
- Fotos nuevas CC0 en `assets/libres/`: datiles, pan_blanco_*, crema_de_arroz. Después de cambiar de rama, correr `npm install` otra vez.

### Reel10 v2 (correcciones del usuario: así quiere los TOP green screen)
- **Gancho sin spoiler:** los alimentos del TOP van DESENFOCADOS (tarjetas `blur_*` + "?" que aparecen); nunca mostrar ni nombrar cuáles son antes de llegar a cada uno (la línea de tiempo muestra "#2", "#3"… hasta que los menciona).
- **Carteles y características en estilo F11 / reel02_B:** fondo claro (`infoGreen`), `chip`, `photo`, `stepper`, `panel`, `meter`, `curve`, `bigNumber`. Nada de carteles verdes/rojos planos ni fotos a pantalla completa.
- Encuadre: persona `scale 0.84`, x 0.58 / 0.64, `fadeRight: false`; gráficos entre y 0.085 y 0.49; subtítulos y 0.89.
- Se sacó "de cereales enteros" con dos `segments` en `plan_v2.json`; el audio de `cut_keyed_v2.webm` lleva micro-fundidos en ese corte.
- Archivos: `jobs/reel10/tiles_v2.py`, `overlays_v2.py`, `plan_v2.json`.

## Reel11 (F11 con tabla que manda el usuario) — tabla de carbohidratos
- Tabla/captura del usuario = protagonista: `jobs/reel11/tabla.py` la separa en franjas (`assets/tablas/carbos/`, sin los restos de otras fotos) y el overlay `rowTable`
  la arma, resalta grupos (`hl`) y hace foco (`zoom`) según lo que nombra; llaves `zones` a la derecha. `dayBar` = barra del día (lenta / pre / entreno / post).
- Crudo de CapCut con recuadro (x 0.31–1.0): `infoGreen` `scale 0.9`, x 0.55, `edgeLeft [0.31, 0.37]`, `fadeRight: false`; subtítulos y 0.872, x 0.735. Verde `0x00A340`.
- La tabla va a la izquierda a casi todo el alto (y 0.115–0.77) y él abajo a la derecha: así se lee en el celular y él la señala.
- Corte: se sacó "los que tienen mayor índice glucémico" (se dijo sobre los lentos, que tienen MENOR). Cortar por energía/cruces por cero y no por los tiempos de whisper (quedaba un "los" suelto).
- `lote.mjs bundle` falla si la carpeta ya existe: usar `BUNDLE=/tmp/otra` en cada bundle nuevo. x1.2 + chroma: `jobs/reel11/key.sh`. Voz -23.3 LUFS → música 0.10, click 0.75, error 0.36, correct 0.22.

## Reel12 (F13 pantalla dividida con DOS crudos, uno por personaje, sentado a la mesa)
- IMG_2619 (camisa a rayas) = FLACO CON +30, izquierda; IMG_2620 (remera negra) = AUMENTA DE PESO, derecha (así se miran).
  Los dos crudos se unen en uno solo (`concat`, 540×960) y `duo.json` → `switch` = duración del primero; crop de 270 px de ancho por personaje.
- La mesa es REAL: platos apoyados en ella (y 0.825, w 0.40), productos al costado, calorías y 0.925. Subtítulos y 0.545.
- Crudos sin editar, ~215 palabras/min → `speed` 1.2 (queda ~258, igual que el reel08 aprobado, 249). Voz -20.2 LUFS → música 0.15, click 1.0, error 0.5, correct 0.3.
- Recortes nuevos en `assets/banco/recortes/`: muslo_pollo y mermelada_cuchara (Open Images, CC BY, en `assets/internet/`), queso_rallado, salsa_tomate_cuchara (`jobs/reel12/recortes.py`).
- Primer cuadro: carteles y platos con `from: -1` para que ya estén en el fotograma 0 (portada).
- **Feedback v2 (reel12):** "batido" = SHAKER (`assets/banco/recortes/shaker_batido.png`), nunca un vaso: al lado del vaso de leche parecían dos leches. Dos alimentos distintos no pueden verse iguales.
  El CTA tenía un falso arranque ("y si querés… y si querés romper") que whisper fusionaba: además de `check_takes.py`, transcribir el audio cortado en ventanas de ~2,5 s
  y desconfiar de una palabra que dura > 0,6 s. Música 0.12 (con voz a -20 LUFS). El resto quedó aprobado ("está muy bien").
- `words_from_cut.py` lee `cut.mov` (sin sincronizar): sumar a cada palabra el desfase de `sync.json` (v - a).

## Reel13 (F4/F11 TOP 10 "green screen formato TOP", crudo con verde liso 540×960)
- Mismo estilo que Reel10 v2 (gancho desenfocado con "?", chips, fotos en tarjeta, medidores). Con 10 puestos la línea de tiempo lleva sólo números y el nombre aparece en el chip cuando lo dice.
- Encuadre: `infoGreen` `scale 1.04`, x 0.515, sin difuminar bordes (el crudo llega de lado a lado); gráficos entre y 0.075 y 0.44; subtítulos y 0.86, x 0.59. Verde `0x00A340`, `jobs/reel13/key.sh`.
- Subtítulos: transcribir el corte POR BLOQUE (uno por alimento, `blocks.json`): sobre el audio entero whisper se comía finales ("merienda o desayuno", el CTA).
- **Fotos de productos de marca:** Open Food Facts se baja desde la nube (parquet en huggingface.co/datasets/openfoodfacts/product-database para buscar la marca;
  fotos originales en openfoodfacts-images.s3.eu-west-3.amazonaws.com/data/<código>/1.jpg). CC BY-SA.
- "Este número de calorías que te dejo por acá" = hay que ponerlo en pantalla: Ensure 230 kcal por vaso (etiqueta).
- Voz -20.8 LUFS → música 0.115, click 0.9, error 0.44, correct 0.27.

## Reel14 (F6 voz en off y stickers, crudo SIN armar: primero los veredictos en cámara, después el CTA y al final las comidas en audio)
- `jobs/reel14/cut.py`: cada bloque = comida (voz en off) sobre el tramo en que él está callado justo ANTES de un veredicto + ese veredicto. Video continuo dentro del bloque y audio armado muestra por muestra (sin desfase).
- Grabó 13 veredictos genéricos para 9 comidas: se eligen por sentido (flaco / aumenta), no por orden. "Carne con papas al horno" = FLACO, igual que en reel09.
- **Revisar cada corte 3 cuadros antes y después:** si la mano queda a medio gesto, atrasar el inicio (`FROM`, estira los cuadros quietos) o alargar el final (`VTAIL`).
- Voz pareja a -18 dB RMS por frase. ~258 palabras/min en el crudo → velocidad 1.0. Música 0.13, click 1.0, error 0.5, correct 0.3. Encuadre recortado x1.15; subtítulos y 0.475.
- Recorte nuevo `yogur_proteico_yopro.png` (foto de Open Food Facts, CC BY-SA, código 9344962001721; fecha de vencimiento borrada).
