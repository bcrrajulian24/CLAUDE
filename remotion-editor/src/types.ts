// Plan de edición: lo genera scripts/make_plan.py y lo completa Claude a mano para cada reel.
// Todos los tiempos están en SEGUNDOS sobre la línea de tiempo FINAL (ya cortada).

export type Word = { w: string; s: number; e: number; size?: number }; // size: tamaño propio (p. ej. la voz en off de F6)

export type Segment = {
  // tramo del video crudo que se conserva (segundos del crudo)
  src: number;
  dur: number;
  zoom?: number; // punch-in, p.ej. 1.12
};

export type Layout =
  | { type: "full" } // talking head a pantalla completa
  | { type: "splitTop"; top?: number; focus?: string } // F2: imágenes arriba, él abajo desde `top` (fracción, default 0.5); focus = object-position del crudo
  | { type: "tierList"; tiers?: string[] } // F7: tabla arriba, él abajo (tiers por defecto S,A,B,C,D)
  | { type: "sideBySide"; second: string } // F5: segundo crudo a la derecha
  | {
      type: "greenScreen"; // F4/F10: video recortado (webm con alfa) sobre imágenes de fondo
      scale?: number; // escala anclada abajo al centro
      shiftX?: number; // desplazamiento horizontal en fracción del ancho (negativo = izquierda)
      edge?: [number, number]; // bordes izq./der. del recuadro original (fracción) para difuminarlos
      baseBg?: string; // fondo por defecto cuando no hay imagen
    }
  | {
      type: "infoGreen"; // F11: fondo claro tipo papel, él recortado abajo, infografías arriba
      scale?: number; // tamaño de la persona (1 = alto completo)
      // posiciones horizontales de la persona en el tiempo (centro, fracción del ancho); cambia en seco
      positions?: { at: number; x: number }[];
      tint?: string; // tinte suave del fondo
      edgeLeft?: [number, number]; // borde izq. del recuadro del crudo (fracción): de transparente a opaco (reel11: 0.31–0.37)
      fadeRight?: boolean; // false = no difuminar el borde derecho (queda pegado al de la pantalla)
    }
  | {
      type: "mediaGreen"; // F12: fondo negro, él recortado grande abajo, imágenes arriba a todo el ancho
      scale?: number; // escala anclada abajo al centro (crudo reel03/04: 1.15)
      shiftX?: number; // fracción del ancho
    };

export type Overlay =
  | { kind: "hook"; from: number; to: number; text: string; y?: number; size?: number }
  | { kind: "tierItem"; from: number; to: number; flyAt: number; row: number; slot: number; title: string; imgs: { src: string; h?: number; rotate?: number; dx?: number }[]; color?: string; y?: number; small?: number; nrows?: number } // F7
  | { kind: "pop"; from: number; to: number; imgs: { src: string; h?: number; rotate?: number; dx?: number }[]; h?: number; x?: number; y?: number; label?: string; labelColor?: string } // F7 imágenes de apoyo
  | { kind: "glowCard"; from: number; to: number; src: string; x?: number; y?: number; h?: number } // F7 portada del CTA
  | { kind: "foodSticker"; from: number; to: number; flyAt: number; parts: { src: string; dx?: number; dy?: number; h: number; at?: number; rotate?: number }[]; x?: number; y?: number; toX: number; toY: number; small?: number } // F6
  | { kind: "card"; from: number; to: number; text: string; y?: number } // cartel blanco con ‼️
  | { kind: "question"; from: number; to: number; title?: string; text: string }
  | { kind: "section"; from: number; to: number; text: string; y?: number }
  | {
      kind: "sticker"; // PNG recortado con borde blanco, pop-in
      from: number;
      to: number;
      src: string;
      x: number; // 0..1 centro
      y: number; // 0..1 centro
      h: number; // alto en fracción de pantalla
      outline?: boolean;
      rotate?: number;
    }
  | {
      kind: "bg"; // imagen/clip de fondo (B-roll). area: full | top
      from: number;
      to: number;
      src: string;
      area?: "full" | "top" | "upper"; // upper: foto nítida arriba (62%) + versión desenfocada de relleno
      zoom?: boolean; // ken burns suave
      video?: boolean;
      blurSrc?: string; // relleno ya desenfocado y oscurecido (evita calcular el blur en cada cuadro)
    }
  | {
      kind: "photoCard"; // foto en tarjeta blanca redondeada con glow (como las ilustraciones de R03)
      from: number;
      to: number;
      src: string;
      x: number;
      y: number;
      w: number; // ancho en fracción de pantalla
      rotate?: number;
    }
  | { kind: "neon"; from: number; to: number; text: string; color?: string; x?: number; y?: number; size?: number }
  | { kind: "label"; from: number; to: number; text: string; color: "red" | "green"; x: number; y: number; size?: number }
  // F13 pantalla dividida: mesa a todo el ancho abajo + platos vacíos fijos (las comidas van como sticker sin borde)
  | { kind: "table"; from: number; to: number; y?: number; mesa?: boolean; plates?: { x: number; y: number; w: number }[] }
  | { kind: "redX"; from: number; to: number; x?: number; y?: number; size?: number }
  | { kind: "cta"; from: number; to: number; word: string; emoji?: string; color?: string; y?: number }
  // ----- F12 green screen clásico (ver MediaStyle.tsx) -----
  | { kind: "media"; from: number; to: number; src: string; h?: number; y?: number; w?: number; fit?: "cover" | "contain"; zoom?: boolean; video?: boolean; focus?: string; bg?: string }
  | { kind: "split"; from: number; to: number; left: string; right: string; h?: number; delay?: number }
  | { kind: "board"; from: number; to: number; h?: number; title?: string; subtitle?: string }
  | { kind: "title"; from: number; to: number; text: string; y?: number; size?: number; color?: string }
  | { kind: "watermark"; from: number; to: number; handle: string; x?: number; y?: number; align?: "left" | "right" }
  | { kind: "outro"; from: number; to: number; handle: string; y?: number }
  // ----- F11 infografía (ver InfoStyle.tsx). Colores: red orange yellow green blue purple gray teal o #hex -----
  | { kind: "chip"; from: number; to: number; text: string; color?: string; size?: "xl" | "lg" | "md" | "sm"; x?: number; y: number }
  | { kind: "stepper"; from: number; to: number; steps: string[]; active: number; color?: string; y?: number; intro?: boolean }
  | {
      kind: "curve";
      from: number;
      to: number;
      shape: "peak" | "flat" | "rise" | "fall" | "wave" | "steady";
      shape2?: "peak" | "flat" | "rise" | "fall" | "wave" | "steady";
      color?: string;
      axis?: string;
      x?: number;
      y: number;
      w?: number;
      h?: number;
      draw?: number;
    }
  | { kind: "icon"; from: number; to: number; icon: string; color?: string; label?: string; labelColor?: string; card?: boolean; size?: number; labelSize?: "xl" | "lg" | "md" | "sm"; x: number; y: number }
  | { kind: "flow"; from: number; to: number; items: { icon: string; color?: string; label?: string; at: number }[]; y: number; size?: number }
  | {
      kind: "meter";
      from: number;
      to: number;
      mode: "gradient" | "fill";
      x?: number;
      y: number;
      w?: number;
      value?: number;
      color?: string;
      label?: string;
      markers?: { at: number; color?: string; label?: string; delay?: number }[];
      reverse?: boolean;
    }
  | {
      kind: "panel";
      from: number;
      to: number;
      title: string;
      subtitle?: string;
      y: number;
      h: number;
      items?: { icon: string; color?: string; label?: string; at: number }[]; // flujo dentro de la tarjeta (at absoluto)
      size?: number;
    }
  | {
      kind: "bigNumber";
      from: number;
      to: number;
      value: number;
      start?: number;
      prefix?: string;
      suffix?: string;
      color?: string;
      x?: number;
      y: number;
      size?: number;
      decimals?: number;
      text?: string;
    }
  | {
      kind: "photo"; // foto en tarjeta con borde negro; cross/check = segundos absolutos
      from: number;
      to: number;
      src: string;
      x: number;
      y: number;
      w: number;
      h?: number;
      label?: string;
      color?: string;
      cross?: number;
      check?: number;
      rotate?: number;
    }
  | {
      kind: "resourceCover"; // portada del recurso del CTA (obligatoria en el CTA final)
      from: number;
      to: number;
      x: number;
      y: number;
      w: number;
      src?: string;
      kicker?: string;
      big?: string;
      title?: string;
      pill?: string;
      subtitle?: string;
      images?: string[];
      accent?: string;
    }
  | {
      kind: "bars"; // barras verticales; items[].at absoluto (cuándo pasan de from a to)
      from: number;
      to: number;
      items: { label: string; color?: string; from: number; to: number; at?: number; tag?: string }[];
      x?: number;
      y: number;
      w?: number;
      h: number;
    }
  // reel11: tabla de franjas (assets/tablas/...) y barra del día; todos los `at` son absolutos
  | { kind: "rowTable"; from: number; to: number; rows: string[]; x?: number; y: number; w?: number; h: number; zoomY?: number; zoomH?: number; zoomW?: number; zones?: { from: number; to: number; label: string; color?: string; at: number; top?: boolean }[]; steps?: { at: number; hl?: [number, number]; zoom?: boolean }[] }
  | { kind: "dayBar"; from: number; to: number; x?: number; y: number; w?: number; segs: { label: string; color?: string; flex: number; at: number }[] }
  | { kind: "wash"; from: number; to: number; color: string };

export type Plan = {
  fps: number;
  width: number;
  height: number;
  video: string; // ruta dentro de public/
  segments: Segment[];
  words: Word[];
  subtitles: { style: "word" | "phrase" | "none"; y?: number; x?: number | { at: number; x: number }[]; maxWords?: number; font?: "inter" | "montserrat"; size?: number };
  layout: Layout;
  overlays: Overlay[];
  music?: { src: string; volume: number; startAt?: number };
  sfx?: { src: string; at: number; volume: number }[];
  voiceVolume?: number;
  videoStyle?: { zoom?: number; filter?: string }; // variaciones: leve punch-in y color sobre el crudo (jobs/trials)
  tail?: number; // segundos extra al final con el último cuadro congelado (cierre con logo)
};
