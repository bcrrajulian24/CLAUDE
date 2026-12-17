# Reel estilo Minecraft (amigo, barbería)
Ítems pixelados recortados del TikTok de referencia (@marttilv) que giran y flotan como ítems tirados de Minecraft, con sombra fija.
- `extract2.py`/`pix.py`/`clean.py`: recorte de los sprites desde los fotogramas del TikTok (rejilla de 2.8 px), tijera redibujada a mano.
- `render.py`: genera la capa de ítems (giro 3.8 s, flotación 1.9 s) → se superpone con ffmpeg al crudo a 1.2x.
- Música: audio del TikTok en bucle (frase de 2.84 s, empalmes en 5.28 s y 2.44 s), sin audio del crudo; `finalize.sh` a -14 LUFS.
