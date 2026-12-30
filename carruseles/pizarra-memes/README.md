# Carrusel "Pizarra memes" (C1)

Carrusel en blanco y negro, dibujo a línea estilo meme. Primer uso: Topset-Backoff (30/12/2026).

**Láminas (1080×1350, 4:5):**
1. **Gancho:** dos personajes. El meme (flaco, de pie, agarrado del cuello) dice la creencia equivocada en un globo blanco; el científico de bata y lentes que lo agarra le responde la verdad en un globo negro. Dibujo completo en `assets/escena-gancho.png`. En cada carrusel cambia la cabeza del meme por el personaje que mande Julián (`assets/rulos.png` es el original del primero); el científico se mantiene.
2. **Problema:** título-pregunta arriba, pizarra con 3 puntos con tilde, recuadro con el dato clave y píldora negra con la pregunta que lleva a la siguiente.
3. **Beneficios:** título en la pizarra y 3 puntos numerados.
4. **CTA:** píldora negra `Comenta "PALABRA"` en neón, promesa del lead magnet y su captura con marco del mismo neón.

**Reglas de estilo:**
- Fondo blanco y tinta negra. El único color es el neón del CTA (`--neon`, verde `#22ff5e` en este; puede variar por carrusel).
- Letra a mano Sriracha engrosada; mayúsculas en gancho y títulos, minúsculas en el cuerpo (mínimo ~42 px).
- El profesor de bata va en las láminas 2 a 4, abajo a la derecha, por delante de la pizarra. En el gancho aparece siempre hablándole al meme (pedido de Julián: no dejar al meme solo).
- Pizarra grande, casi a todo el ancho (`data-b="izq,arriba,der,abajo"`).
- Conservar los textos de Julián; corregir solo ortografía o errores de sentido y avisarle.

**Uso:** copiar `plantilla.html`, cambiar textos e imágenes de `assets/`, y `node render.js plantilla.html <salida>`. Revisar que ningún texto se salga del marco.
Los personajes son PNG sin fondo; al recortar uno nuevo, borrar su globo original.
