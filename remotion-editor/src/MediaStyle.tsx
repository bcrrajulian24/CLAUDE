// Estilo F12 "Green screen clásico" (reel de ejemplo del usuario, reel03/reel04):
// fondo NEGRO, él recortado grande abajo (cabeza a mitad de pantalla) y arriba una imagen/gráfico
// a todo el ancho que cambia en seco con cada idea. Título del gancho en blanco, subtítulos palabra
// por palabra al pecho, marca de agua de Instagram y cierre oscurecido con el logo.
import React from "react";
import { Img, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import "@fontsource/montserrat/700.css";
import "@fontsource/montserrat/800.css";
import { PAPER } from "./InfoStyle";

const MONT = "Montserrat, sans-serif";

// Imagen o clip arriba, a todo el ancho. fit "cover" llena 0..h; "contain" la muestra entera (infografías)
export const Media: React.FC<{
  src: string;
  h?: number; // alto de la zona (fracción de pantalla) — default 0.64
  y?: number; // borde superior (fracción)
  w?: number; // ancho (fracción) para contain
  fit?: "cover" | "contain";
  zoom?: boolean;
  dur: number;
  video?: boolean;
  focus?: string; // object-position, p.ej. "50% 30%"
  bg?: string; // fondo detrás de una imagen contain (default transparente = negro)
}> = ({ src, h = 0.64, y = 0, w = 1, fit = "cover", zoom = true, dur, video, focus, bg }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const z = zoom ? interpolate(frame, [0, Math.max(1, dur * fps)], [1.0, 1.06]) : 1;
  const style: React.CSSProperties = {
    width: "100%",
    height: "100%",
    objectFit: fit,
    objectPosition: focus ?? (fit === "contain" ? "50% 0%" : "50% 40%"),
    transform: `scale(${z})`,
    transformOrigin: "50% 40%",
  };
  return (
    <div
      style={{
        position: "absolute",
        left: ((1 - w) / 2) * width,
        top: y * height,
        width: w * width,
        height: h * height,
        overflow: "hidden",
        background: bg,
      }}
    >
      {video ? <OffthreadVideo src={staticFile(src)} muted style={style} /> : <Img src={staticFile(src)} style={style} />}
    </div>
  );
};

// Antes / después lado a lado arriba (como el CTA del ejemplo)
export const Split: React.FC<{ left: string; right: string; h?: number; delay?: number }> = ({ left, right, h = 0.5, delay = 0 }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const showR = frame >= delay * fps;
  const cell = (src: string, x: number): React.ReactNode => (
    <div style={{ position: "absolute", left: x, top: 0, width: width / 2, height: h * height, overflow: "hidden" }}>
      <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 25%" }} />
    </div>
  );
  return (
    <>
      {cell(left, 0)}
      {showR ? cell(right, width / 2) : null}
    </>
  );
};

// Lámina clara arriba (fondo papel) para gráficos hechos con los componentes de InfoStyle
export const Board: React.FC<{ h?: number; title?: string; subtitle?: string }> = ({ h = 0.5, title, subtitle }) => {
  const { height } = useVideoConfig();
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: "100%", height: h * height, background: PAPER, overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 30%, rgba(255,255,255,0.7), rgba(0,0,0,0.07) 95%)" }} />
      {title ? (
        <div
          style={{
            position: "absolute",
            top: 0.035 * height,
            width: "100%",
            textAlign: "center",
            fontFamily: "Anton, Inter, sans-serif",
            fontSize: 92,
            lineHeight: 1,
            color: "#141414",
            letterSpacing: 1,
          }}
        >
          {title}
          {subtitle ? <div style={{ fontFamily: MONT, fontWeight: 700, fontSize: 38, marginTop: 14, color: "#555", letterSpacing: 0 }}>{subtitle}</div> : null}
        </div>
      ) : null}
    </div>
  );
};

// Título del gancho: blanco, Montserrat bold, 2 líneas, sombra suave (palabra clave en mayúsculas en el texto)
export const Title: React.FC<{ text: string; y?: number; size?: number; color?: string }> = ({ text, y = 0.4, size = 70, color = "white" }) => {
  const frame = useCurrentFrame();
  const { fps, height } = useVideoConfig();
  const p = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });
  return (
    <div
      style={{
        position: "absolute",
        top: y * height,
        width: "100%",
        padding: "0 70px",
        boxSizing: "border-box",
        textAlign: "center",
        transform: `translateY(-50%) scale(${0.85 + 0.15 * p})`,
        opacity: Math.min(1, p * 1.5),
        fontFamily: MONT,
        fontWeight: 800,
        fontSize: size,
        lineHeight: 1.12,
        color,
        whiteSpace: "pre-line",
        WebkitTextStroke: "2px rgba(15,15,15,0.7)",
        paintOrder: "stroke fill",
        textShadow: "0 3px 12px rgba(0,0,0,0.7)",
      }}
    >
      {text}
    </div>
  );
};

const IgGlyph: React.FC<{ size: number; gradient?: number }> = ({ size, gradient = 0 }) => (
  <div style={{ position: "relative", width: size, height: size }}>
    <svg width={size} height={size} viewBox="0 0 100 100" style={{ position: "absolute", inset: 0 }}>
      <defs>
        <linearGradient id="igg" x1="0" y1="1" x2="1" y2="0">
          <stop offset="0%" stopColor="#FEDA75" />
          <stop offset="30%" stopColor="#FA7E1E" />
          <stop offset="55%" stopColor="#D62976" />
          <stop offset="80%" stopColor="#962FBF" />
          <stop offset="100%" stopColor="#4F5BD5" />
        </linearGradient>
      </defs>
      {[0, 1].map((k) => (
        <g key={k} opacity={k === 0 ? 1 - gradient : gradient} stroke={k === 0 ? "white" : "url(#igg)"} strokeWidth="8" fill="none">
          <rect x="8" y="8" width="84" height="84" rx="24" />
          <circle cx="50" cy="50" r="19" />
          <circle cx="74" cy="26" r="3" fill={k === 0 ? "white" : "#D62976"} stroke="none" />
        </g>
      ))}
    </svg>
  </div>
);

// Marca de agua: logo de Instagram + @usuario, chico
export const Watermark: React.FC<{ handle: string; x?: number; y?: number; align?: "left" | "right" }> = ({ handle, x = 0.05, y = 0.6, align = "left" }) => {
  const { width, height } = useVideoConfig();
  return (
    <div
      style={{
        position: "absolute",
        left: align === "left" ? x * width : undefined,
        right: align === "right" ? x * width : undefined,
        top: y * height,
        display: "flex",
        flexDirection: "column",
        alignItems: align === "left" ? "flex-start" : "flex-end",
        gap: 10,
        opacity: 0.9,
        filter: "drop-shadow(0 1px 3px rgba(0,0,0,0.6))",
      }}
    >
      <IgGlyph size={44} />
      <div style={{ fontFamily: MONT, fontWeight: 700, fontSize: 21, color: "white", letterSpacing: 0.5 }}>{handle}</div>
    </div>
  );
};

// Cierre: oscurece todo y aparece el logo grande (blanco -> degradé) con el @usuario
export const Outro: React.FC<{ handle: string; y?: number }> = ({ handle, y = 0.42 }) => {
  const frame = useCurrentFrame();
  const { fps, height } = useVideoConfig();
  const t = frame / fps;
  const dim = interpolate(t, [0, 0.5], [0, 0.72], { extrapolateRight: "clamp" });
  const p = spring({ frame: frame - 0.2 * fps, fps, config: { damping: 12, stiffness: 160 } });
  const g = interpolate(t, [0.8, 1.6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <>
      <div style={{ position: "absolute", inset: 0, background: `rgba(0,0,0,${dim})` }} />
      <div
        style={{
          position: "absolute",
          top: y * height,
          width: "100%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 22,
          transform: `scale(${0.6 + 0.4 * p})`,
          opacity: Math.min(1, p * 1.4),
        }}
      >
        <IgGlyph size={150} gradient={g} />
        <div style={{ fontFamily: MONT, fontWeight: 700, fontSize: 44, color: "white", letterSpacing: 1 }}>{handle}</div>
      </div>
    </>
  );
};
