// F7 – Tier list (reel06, copia de R07): tabla S/A/B/C/D arriba (45 %), él abajo.
// Cada ítem aparece como badge (imágenes + título) sobre él cuando lo nombra y vuela a su fila al decir la categoría.
import React from "react";
import { Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import "@fontsource/montserrat/800.css";
import "@fontsource/montserrat/800-italic.css";

const MONT = "Montserrat, sans-serif";
// Colores por letra (R07). El usuario usa A/B/C/D (sin S): layout.tiers = ["A","B","C","D"].
const TIER_COLORS: Record<string, string> = { S: "#ff4d4d", A: "#ff9f40", B: "#ffe14d", C: "#b6f25b", D: "#4ee05a" };
export const DEFAULT_TIERS = ["S", "A", "B", "C", "D"];
const BOARD_H = 0.45 * 1920;
const LETTER_W = 170;

// Pic: PNG recortado (contorno blanco) o foto .jpg en tarjeta cuadrada con borde blanco (fotos reales de comida).
export type Pic = { src: string; h?: number; rotate?: number; dx?: number };
const isPhoto = (src: string) => /\.jpe?g$/i.test(src);

const Pics: React.FC<{ imgs: Pic[]; h: number; gap?: number }> = ({ imgs, h, gap = -14 }) => (
  <div style={{ display: "flex", alignItems: "flex-end", justifyContent: "center" }}>
    {imgs.map((im, i) =>
      isPhoto(im.src) ? (
        <Img
          key={i}
          src={staticFile(im.src)}
          style={{
            width: h * 0.88 * (im.h ?? 1),
            height: h * 0.88 * (im.h ?? 1),
            objectFit: "cover",
            marginLeft: i ? Math.max(gap, 8) : 0,
            borderRadius: 18,
            border: "5px solid white",
            boxShadow: "0 0 12px rgba(255,255,255,0.6), 0 6px 12px rgba(0,0,0,0.5)",
            transform: `translateX(${im.dx ?? 0}px) rotate(${im.rotate ?? 0}deg)`,
          }}
        />
      ) : (
      <Img
        key={i}
        src={staticFile(im.src)}
        style={{
          height: h * (im.h ?? 1),
          marginLeft: i ? gap : 0,
          transform: `translateX(${im.dx ?? 0}px) rotate(${im.rotate ?? 0}deg)`,
          filter: "drop-shadow(0 0 3px white) drop-shadow(0 0 3px white) drop-shadow(0 6px 10px rgba(0,0,0,0.55))",
        }}
      />
      ),
    )}
  </div>
);

const Badge: React.FC<{ title: string; imgs: Pic[]; color: string; w: number }> = ({ title, imgs, color, w }) => (
  <div style={{ width: w, display: "flex", flexDirection: "column", alignItems: "center" }}>
    <Pics imgs={imgs} h={170} />
    <div
      style={{
        marginTop: -12,
        maxWidth: w,
        padding: "8px 22px 10px",
        borderRadius: 18,
        border: "5px solid white",
        background: `linear-gradient(180deg, ${color} 0%, #1b0505 140%)`,
        boxShadow: "0 0 16px rgba(255,255,255,0.75), 0 0 40px rgba(255,255,255,0.25), 0 8px 18px rgba(0,0,0,0.6)",
        fontFamily: MONT,
        fontWeight: 800,
        fontStyle: "italic",
        fontSize: 44,
        lineHeight: 1.02,
        color: "white",
        textAlign: "center",
        textTransform: "uppercase",
        letterSpacing: -0.5,
        textShadow: "0 3px 0 rgba(0,0,0,0.55)",
        whiteSpace: "pre-line",
      }}
    >
      {title}
    </div>
  </div>
);

// Ítem de la tier list: badge grande sobre él (y) desde `from`; en `flyAt` (absoluto) vuela a su fila/slot.
export const TierItem: React.FC<{
  from: number;
  flyAt: number;
  row: number; // 0 = S … 4 = D
  slot: number;
  title: string;
  imgs: Pic[];
  color?: string;
  y?: number;
  small?: number;
  nrows?: number;
}> = ({ from, flyAt, row, slot, title, imgs, color = "#d61f1f", y = 0.855, small = 0.6, nrows = 5 }) => {
  const ROW_H = BOARD_H / nrows;
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const W = 620;
  const pop = spring({ frame, fps, config: { damping: 11, stiffness: 170 } });
  const f0 = (flyAt - from) * fps;
  const k = interpolate(frame, [f0, f0 + 0.45 * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const x0 = width / 2;
  const y0 = y * height;
  const slotW = W * small + 14;
  const x1 = LETTER_W + 14 + slotW / 2 + slot * slotW;
  const y1 = (row + 0.5) * ROW_H;
  const x = x0 + (x1 - x0) * k;
  const yy = y0 + (y1 - y0) * k - Math.sin(k * Math.PI) * 120;
  const s = (1 + (small - 1) * k) * (k > 0 ? 1 : pop);
  // pequeño rebote al aterrizar
  const land = spring({ frame: frame - f0 - 0.45 * fps, fps, config: { damping: 9, stiffness: 220 } });
  const bounce = k >= 1 ? 1 + 0.08 * Math.sin(land * Math.PI) : 1;
  return (
    <div style={{ position: "absolute", left: x, top: yy, transform: `translate(-50%,-50%) scale(${s * bounce})`, transformOrigin: "50% 50%" }}>
      <Badge title={title} imgs={imgs} color={color} w={W} />
    </div>
  );
};

export const TierBoard: React.FC<{ tiers?: string[] }> = ({ tiers = DEFAULT_TIERS }) => {
  const ROW_H = BOARD_H / tiers.length;
  return (
  <div style={{ position: "absolute", top: 0, left: 0, width: "100%", height: BOARD_H, background: "#0b0b0b" }}>
    {tiers.map((l, i) => [l, TIER_COLORS[l] ?? "#888"]).map(([l, c], i) => (
      <div key={l} style={{ position: "absolute", top: i * ROW_H, height: ROW_H, width: "100%", borderBottom: "6px solid #000", boxSizing: "border-box", background: "#141414" }}>
        <div
          style={{
            width: LETTER_W,
            height: "100%",
            background: c,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: MONT,
            fontWeight: 800,
            fontSize: 92,
            color: "black",
            borderRight: "6px solid #000",
            boxSizing: "border-box",
          }}
        >
          {l}
        </div>
      </div>
    ))}
  </div>
  );
};

// Imagen(es) de apoyo que aparecen sobre él mientras explica (pop + flotación suave), con etiqueta opcional.
export const Pop: React.FC<{ imgs: Pic[]; h?: number; x?: number; y?: number; label?: string; labelColor?: string }> = ({
  imgs,
  h = 190,
  x = 0.5,
  y = 0.86,
  label,
  labelColor = "#ffffff",
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const p = spring({ frame, fps, config: { damping: 11, stiffness: 170 } });
  const bob = Math.sin(frame / 9) * 5;
  return (
    <div style={{ position: "absolute", left: x * width, top: y * height + bob, transform: `translate(-50%,-50%) scale(${p})`, display: "flex", flexDirection: "column", alignItems: "center" }}>
      {imgs.length ? <Pics imgs={imgs} h={h} gap={6} /> : null}
      {label ? (
        <div
          style={{
            marginTop: 4,
            fontFamily: MONT,
            fontWeight: 800,
            fontStyle: "italic",
            fontSize: imgs.length ? 62 : 84,
            color: labelColor,
            whiteSpace: "nowrap",
            WebkitTextStroke: "3px rgba(0,0,0,0.85)",
            paintOrder: "stroke fill",
            textShadow: `0 0 10px ${labelColor}, 0 0 24px ${labelColor}, 0 4px 12px rgba(0,0,0,0.6)`,
          }}
        >
          {label}
        </div>
      ) : null}
    </div>
  );
};

// Tarjeta con borde blanco y glow (portada del recurso en el CTA, como la captura de la clase en R07).
export const GlowCard: React.FC<{ src: string; x?: number; y?: number; h?: number }> = ({ src, x = 0.5, y = 0.225, h = 0.4 }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const p = spring({ frame, fps, config: { damping: 12, stiffness: 160 } });
  return (
    <Img
      src={staticFile(src)}
      style={{
        position: "absolute",
        left: x * width,
        top: y * height,
        height: h * height,
        transform: `translate(-50%,-50%) scale(${p})`,
        borderRadius: 22,
        border: "6px solid white",
        boxShadow: "0 0 24px rgba(255,255,255,0.85), 0 0 60px rgba(255,255,255,0.35)",
      }}
    />
  );
};
