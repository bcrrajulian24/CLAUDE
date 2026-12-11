// Plan de edición: lo genera scripts/make_plan.py y lo completa Claude a mano para cada reel.
// Todos los tiempos están en SEGUNDOS sobre la línea de tiempo FINAL (ya cortada).

export type Word = { w: string; s: number; e: number };

export type Segment = {
  // tramo del video crudo que se conserva (segundos del crudo)
  src: number;
  dur: number;
  zoom?: number; // punch-in, p.ej. 1.12
};

export type Layout =
  | { type: "full" } // talking head a pantalla completa
  | { type: "splitTop" } // F2: mitad superior para imágenes, él abajo sobre negro
  | { type: "tierList" } // F7: tabla arriba, él abajo
  | { type: "sideBySide"; second: string } // F5: segundo crudo a la derecha
  | {
      type: "greenScreen"; // F4/F10: video recortado (webm con alfa) sobre imágenes de fondo
      scale?: number; // escala anclada abajo al centro
      shiftX?: number; // desplazamiento horizontal en fracción del ancho (negativo = izquierda)
      edge?: [number, number]; // bordes izq./der. del recuadro original (fracción) para difuminarlos
      baseBg?: string; // fondo por defecto cuando no hay imagen
    };

export type Overlay =
  | { kind: "hook"; from: number; to: number; text: string; y?: number; size?: number }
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
  | { kind: "label"; from: number; to: number; text: string; color: "red" | "green"; x: number; y: number }
  | { kind: "redX"; from: number; to: number; x?: number; y?: number; size?: number }
  | { kind: "cta"; from: number; to: number; word: string; emoji?: string; color?: string };

export type Plan = {
  fps: number;
  width: number;
  height: number;
  video: string; // ruta dentro de public/
  segments: Segment[];
  words: Word[];
  subtitles: { style: "word" | "phrase" | "none"; y?: number; maxWords?: number };
  layout: Layout;
  overlays: Overlay[];
  music?: { src: string; volume: number; startAt?: number };
  sfx?: { src: string; at: number; volume: number }[];
  voiceVolume?: number;
};
