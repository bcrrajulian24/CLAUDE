import React from "react";
import { Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

// F6 (R06) "voz en off y sticker de alimentos": la comida aparece grande sobre él cuando la voz en off la nombra
// y, con el veredicto (`flyAt`), vuela a su columna, donde queda apilada.
export type FoodPart = { src: string; dx?: number; dy?: number; h: number; at?: number; rotate?: number }; // dx/dy/h en px a tamaño grande; at absoluto

export const FoodSticker: React.FC<{
  from: number;
  flyAt: number;
  parts: FoodPart[];
  x?: number;
  y?: number;
  toX: number;
  toY: number;
  small?: number;
}> = ({ from, flyAt, parts, x = 0.5, y = 0.735, toX, toY, small = 0.36 }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const FLY = 0.4;
  const f0 = (flyAt - from) * fps;
  const k = interpolate(frame, [f0, f0 + FLY * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const land = spring({ frame: frame - f0 - FLY * fps, fps, config: { damping: 11, stiffness: 200 } });
  const bounce = k >= 1 ? 1 + 0.14 * Math.sin(Math.min(1, land) * Math.PI) : 1;
  const s = (1 + (small - 1) * k) * bounce;
  const cx = (x + (toX - x) * k) * width;
  const cy = (y + (toY - y) * k) * height - Math.sin(k * Math.PI) * 90;
  const bob = k === 0 ? Math.sin(frame / 9) * 4 : 0;
  // contorno fino + halo blanco, compensados por la escala para que no desaparezcan en la columna
  const o = 4 / Math.max(s, 0.55);
  const glow = `drop-shadow(${o}px 0 0 white) drop-shadow(-${o}px 0 0 white) drop-shadow(0 ${o}px 0 white) drop-shadow(0 -${o}px 0 white) drop-shadow(0 0 ${o * 2.5}px rgba(255,255,255,0.8))`;
  return (
    <div style={{ position: "absolute", left: cx, top: cy + bob, width: 0, height: 0, transform: `scale(${s})`, filter: glow }}>
      {parts.map((p, i) => {
        const d = ((p.at ?? from) - from) * fps;
        const pop = spring({ frame: frame - d, fps, config: { damping: 11, stiffness: 190 } });
        return (
          <Img
            key={i}
            src={staticFile(p.src)}
            style={{ position: "absolute", maxWidth: "none", left: p.dx ?? 0, top: p.dy ?? 0, height: p.h, transform: `translate(-50%,-50%) scale(${frame < d ? 0 : pop}) rotate(${p.rotate ?? 0}deg)` }}
          />
        );
      })}
    </div>
  );
};
