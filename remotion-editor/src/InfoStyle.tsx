// Estilo F11 "Infografía green screen": fondo claro, él recortado abajo y gráficos
// limpios arriba (etiquetas con borde negro, línea de tiempo, curvas que se dibujan,
// íconos en tarjetas, barras). Todos los tiempos de cada elemento son relativos a su `from`.
import React from "react";
import "@fontsource/anton/400.css";
import { Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

export const INK = "#141414";
export const PAPER = "#F3F1EC";
export const COLORS: Record<string, string> = {
  red: "#E5483B",
  orange: "#F08A24",
  yellow: "#F2C230",
  green: "#2FA35B",
  blue: "#2F5BEA",
  purple: "#8B5CF6",
  gray: "#8A8A8A",
  teal: "#1FA6A0",
};
const col = (c?: string) => (c ? COLORS[c] ?? c : COLORS.blue);
const FONT = "Inter, sans-serif";

// pop con rebote corto
const usePopAt = (delay = 0) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay * fps, fps, config: { damping: 14, stiffness: 210, mass: 0.7 } });
};
// 0..1 lineal entre a y b segundos
const useProg = (a: number, b: number, ease = true) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return interpolate(frame / fps, [a, b], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: ease ? Easing.inOut(Easing.cubic) : undefined,
  });
};

// ---------- Fondo ----------
export const PaperBg: React.FC<{ tint?: string }> = ({ tint }) => (
  <div style={{ position: "absolute", inset: 0, background: PAPER }}>
    {/* pliegues verticales suaves, como una tela/cortina clara */}
    <div
      style={{
        position: "absolute",
        inset: 0,
        background:
          "repeating-linear-gradient(90deg, rgba(0,0,0,0) 0px, rgba(0,0,0,0.035) 90px, rgba(255,255,255,0.5) 190px, rgba(0,0,0,0) 270px)",
      }}
    />
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: "radial-gradient(ellipse at 50% 35%, rgba(255,255,255,0.6), rgba(0,0,0,0.06) 90%)",
      }}
    />
    {tint ? <div style={{ position: "absolute", inset: 0, background: tint }} /> : null}
  </div>
);

// Lavado de color de transición entre secciones (aparece y se va)
export const Wash: React.FC<{ color: string; dur: number }> = ({ color, dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const o = interpolate(t, [0, 0.12, Math.max(0.13, dur - 0.25), dur], [0, 0.55, 0.55, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return <div style={{ position: "absolute", inset: 0, background: col(color), opacity: o * 0.35 }} />;
};

// ---------- Etiqueta (chip) ----------
export type ChipSize = "xl" | "lg" | "md" | "sm";
const CHIP: Record<ChipSize, { fs: number; pad: string; dot: number; r: number; b: number; sh: number }> = {
  xl: { fs: 50, pad: "14px 26px", dot: 24, r: 14, b: 4, sh: 6 },
  lg: { fs: 40, pad: "12px 22px", dot: 20, r: 12, b: 3.5, sh: 5 },
  md: { fs: 33, pad: "9px 18px", dot: 16, r: 10, b: 3, sh: 4 },
  sm: { fs: 26, pad: "7px 14px", dot: 13, r: 9, b: 2.5, sh: 3.5 },
};

export const ChipBox: React.FC<{ text: string; color?: string; size?: ChipSize; dim?: boolean }> = ({
  text,
  color,
  size = "md",
  dim,
}) => {
  const s = CHIP[size];
  return (
    <div
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: s.dot * 0.7,
        background: "white",
        border: `${s.b}px solid ${INK}`,
        borderRadius: s.r,
        padding: s.pad,
        boxShadow: `0 ${s.sh}px 0 ${INK}`,
        fontFamily: FONT,
        fontWeight: 800,
        fontSize: s.fs,
        letterSpacing: -0.4,
        color: INK,
        whiteSpace: "nowrap",
        opacity: dim ? 0.35 : 1,
      }}
    >
      {color !== "none" ? (
        <span style={{ width: s.dot, height: s.dot, borderRadius: 4, background: col(color ?? "blue"), flex: "none" }} />
      ) : null}
      <span>{text}</span>
    </div>
  );
};

export const Chip: React.FC<{ text: string; color?: string; size?: ChipSize; x: number; y: number; delay?: number }> = ({
  text,
  color,
  size,
  x,
  y,
  delay = 0,
}) => {
  const { width, height } = useVideoConfig();
  const p = usePopAt(delay);
  return (
    <div
      style={{
        position: "absolute",
        left: x * width,
        top: y * height,
        transform: `translate(-50%,-50%) translateY(${(1 - p) * 26}px) scale(${0.85 + 0.15 * p})`,
        opacity: Math.min(1, p * 1.4),
      }}
    >
      <ChipBox text={text} color={color} size={size} />
    </div>
  );
};

// ---------- Línea de tiempo por etapas ----------
export const Stepper: React.FC<{ steps: string[]; active: number; color?: string; y?: number; intro?: boolean }> = ({
  steps,
  active,
  color,
  y = 0.085,
  intro,
}) => {
  const { width, height } = useVideoConfig();
  const draw = useProg(0, intro ? 0.5 : 0.001);
  const pulse = usePopAt(0);
  const x0 = 0.1 * width;
  const x1 = 0.9 * width;
  const n = steps.length;
  const xs = steps.map((_, i) => x0 + ((x1 - x0) * i) / (n - 1));
  const c = col(color ?? "orange");
  return (
    <div style={{ position: "absolute", left: 0, top: y * height, width: "100%", height: 120 }}>
      <div style={{ position: "absolute", left: x0, top: 0, width: (x1 - x0) * draw, height: 4, background: INK, transform: "translateY(-50%)" }} />
      {xs.map((x, i) => {
        const on = i === active;
        const done = i < active;
        const s = on ? 0.8 + 0.2 * pulse : 1;
        return (
          <React.Fragment key={i}>
            <div
              style={{
                position: "absolute",
                left: x,
                top: 0,
                width: 38,
                height: 38,
                borderRadius: 99,
                border: `4px solid ${INK}`,
                background: on ? c : done ? "#d6d3cc" : "white",
                transform: `translate(-50%,-50%) scale(${s})`,
                boxShadow: on ? `0 0 0 8px ${c}33` : undefined,
                opacity: draw >= (i / (n - 1)) * 0.999 ? 1 : 0,
              }}
            />
            <div
              style={{
                position: "absolute",
                left: x,
                top: 34,
                transform: "translateX(-50%)",
                fontFamily: FONT,
                fontWeight: on ? 800 : 600,
                fontSize: 27,
                color: on ? INK : "#9b9890",
                whiteSpace: "nowrap",
                opacity: draw >= (i / (n - 1)) * 0.999 ? 1 : 0,
              }}
            >
              {steps[i]}
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

// ---------- Curva que se dibuja ----------
export type CurveShape = "peak" | "flat" | "rise" | "fall" | "wave" | "steady";
const curvePath = (shape: CurveShape, w: number, h: number) => {
  const P = (x: number, y: number) => `${(x * w).toFixed(1)},${((1 - y) * h).toFixed(1)}`;
  switch (shape) {
    case "peak":
      return `M${P(0, 0.12)} C${P(0.12, 0.12)} ${P(0.18, 0.92)} ${P(0.3, 0.92)} C${P(0.45, 0.92)} ${P(0.55, 0.2)} ${P(1, 0.12)}`;
    case "rise":
      return `M${P(0, 0.08)} C${P(0.35, 0.1)} ${P(0.6, 0.4)} ${P(1, 0.92)}`;
    case "fall":
      return `M${P(0, 0.9)} C${P(0.35, 0.88)} ${P(0.6, 0.4)} ${P(1, 0.1)}`;
    case "wave":
      return `M${P(0, 0.2)} C${P(0.1, 0.9)} ${P(0.2, 0.9)} ${P(0.28, 0.25)} C${P(0.36, 0.0)} ${P(0.45, 0.85)} ${P(0.55, 0.8)} C${P(0.65, 0.75)} ${P(0.7, 0.05)} ${P(0.8, 0.15)} C${P(0.9, 0.25)} ${P(0.95, 0.6)} ${P(1, 0.55)}`;
    case "steady":
      return `M${P(0, 0.42)} C${P(0.2, 0.52)} ${P(0.3, 0.46)} ${P(0.5, 0.5)} C${P(0.7, 0.54)} ${P(0.8, 0.46)} ${P(1, 0.5)}`;
    case "flat":
    default:
      return `M${P(0, 0.3)} L${P(1, 0.3)}`;
  }
};

export const Curve: React.FC<{
  shape: CurveShape;
  color?: string;
  axis?: string;
  x: number;
  y: number;
  w: number;
  h: number;
  draw?: number; // segundos que tarda en dibujarse
  shape2?: CurveShape; // segunda curva comparativa (gris punteada)
}> = ({ shape, color, axis, x, y, w, h, draw = 1.1, shape2 }) => {
  const { width, height } = useVideoConfig();
  const pa = useProg(0, 0.35);
  const pc = useProg(0.25, 0.25 + draw);
  const W = w * width;
  const H = h * height;
  const len = 2600;
  return (
    <div style={{ position: "absolute", left: x * width - W / 2, top: y * height - H / 2, width: W, height: H, opacity: pa }}>
      <svg width={W} height={H} style={{ overflow: "visible" }}>
        <defs>
          <marker id="arr" markerWidth="14" markerHeight="14" refX="8" refY="7" orient="auto">
            <path d="M2,2 L10,7 L2,12" fill="none" stroke={INK} strokeWidth="2.5" strokeLinecap="round" />
          </marker>
        </defs>
        <line x1={0} y1={H} x2={W * pa} y2={H} stroke={INK} strokeWidth={4} markerEnd="url(#arr)" />
        <line x1={0} y1={H} x2={0} y2={H - H * pa} stroke={INK} strokeWidth={4} markerEnd="url(#arr)" />
        {shape2 ? (
          <path
            d={curvePath(shape2, W - 30, H - 24)}
            transform="translate(8,4)"
            fill="none"
            stroke="#a8a59d"
            strokeWidth={6}
            strokeDasharray="10 12"
            strokeLinecap="round"
            opacity={pc}
          />
        ) : null}
        <path
          d={curvePath(shape, W - 30, H - 24)}
          transform="translate(8,4)"
          fill="none"
          stroke={col(color ?? "orange")}
          strokeWidth={8}
          strokeLinecap="round"
          strokeDasharray={len}
          strokeDashoffset={len * (1 - pc)}
        />
      </svg>
      {axis ? (
        <div style={{ position: "absolute", left: 18, top: -6, fontFamily: FONT, fontWeight: 700, fontSize: 24, color: "#77746c" }}>{axis}</div>
      ) : null}
    </div>
  );
};

// ---------- Íconos (trazo negro + relleno de color, estilo plano) ----------
const S = { stroke: INK, strokeWidth: 5, strokeLinejoin: "round" as const, strokeLinecap: "round" as const };
export const ICONS: Record<string, (c: string) => React.ReactNode> = {
  dumbbell: (c) => (
    <>
      <rect x="14" y="30" width="12" height="40" rx="3" fill={c} {...S} />
      <rect x="26" y="22" width="12" height="56" rx="3" fill={c} {...S} />
      <rect x="62" y="22" width="12" height="56" rx="3" fill={c} {...S} />
      <rect x="74" y="30" width="12" height="40" rx="3" fill={c} {...S} />
      <line x1="38" y1="50" x2="62" y2="50" {...S} strokeWidth={7} />
    </>
  ),
  bolt: (c) => <path d="M56 8 L24 56 L46 56 L40 92 L76 40 L54 40 Z" fill={c} {...S} />,
  chartUp: (c) => (
    <>
      <rect x="10" y="10" width="80" height="80" rx="10" fill="white" {...S} />
      <path d="M22 72 L42 50 L56 60 L78 32" fill="none" {...S} stroke={c} strokeWidth={7} />
      <path d="M64 30 L80 30 L80 46" fill="none" {...S} stroke={c} strokeWidth={7} />
    </>
  ),
  chartDown: (c) => (
    <>
      <rect x="10" y="10" width="80" height="80" rx="10" fill="white" {...S} />
      <path d="M22 30 L42 52 L56 42 L78 70" fill="none" {...S} stroke={c} strokeWidth={7} />
      <path d="M64 72 L80 72 L80 56" fill="none" {...S} stroke={c} strokeWidth={7} />
    </>
  ),
  bowl: (c) => (
    <>
      <path d="M16 46 Q50 22 84 46" fill="#f6e7c8" {...S} />
      <path d="M12 48 L88 48 Q86 82 50 82 Q14 82 12 48 Z" fill={c} {...S} />
    </>
  ),
  plate: (c) => (
    <>
      <ellipse cx="50" cy="56" rx="40" ry="26" fill="white" {...S} />
      <ellipse cx="50" cy="52" rx="24" ry="14" fill={c} {...S} />
    </>
  ),
  battery: (c) => (
    <>
      <rect x="28" y="16" width="44" height="74" rx="8" fill="white" {...S} />
      <rect x="40" y="8" width="20" height="8" rx="2" fill={INK} />
      <rect x="34" y="50" width="32" height="34" rx="4" fill={c} />
      <path d="M54 34 L42 54 L52 54 L46 72" fill="none" {...S} strokeWidth={4} />
    </>
  ),
  batteryFull: (c) => (
    <>
      <rect x="28" y="16" width="44" height="74" rx="8" fill="white" {...S} />
      <rect x="40" y="8" width="20" height="8" rx="2" fill={INK} />
      <rect x="34" y="22" width="32" height="62" rx="4" fill={c} />
      <path d="M54 34 L42 54 L52 54 L46 72" fill="none" {...S} strokeWidth={4} />
    </>
  ),
  batteryLow: (c) => (
    <>
      <rect x="28" y="16" width="44" height="74" rx="8" fill="white" {...S} />
      <rect x="40" y="8" width="20" height="8" rx="2" fill={INK} />
      <rect x="34" y="74" width="32" height="10" rx="3" fill={c} />
      <path d="M54 34 L42 54 L52 54 L46 72" fill="none" {...S} strokeWidth={4} />
    </>
  ),
  clock: (c) => (
    <>
      <circle cx="50" cy="52" r="38" fill="white" {...S} />
      <line x1="50" y1="52" x2="50" y2="28" {...S} />
      <line x1="50" y1="52" x2="68" y2="60" {...S} stroke={c} />
    </>
  ),
  fire: (c) => <path d="M50 92 C24 92 18 70 26 54 C32 42 40 40 40 24 C54 32 58 44 56 54 C62 50 64 44 64 38 C78 50 82 64 78 74 C74 86 64 92 50 92 Z" fill={c} {...S} />,
  drop: (c) => <path d="M50 10 C50 10 20 46 20 64 C20 80 34 92 50 92 C66 92 80 80 80 64 C80 46 50 10 50 10 Z" fill={c} {...S} />,
  scale: (c) => (
    <>
      <rect x="12" y="20" width="76" height="68" rx="14" fill={c} {...S} />
      <path d="M30 46 Q50 28 70 46" fill="white" {...S} />
      <line x1="50" y1="44" x2="58" y2="34" {...S} strokeWidth={4} />
    </>
  ),
  muscle: (c) => (
    <path
      d="M22 78 C14 60 18 40 30 30 L38 16 L52 16 L50 30 L42 34 C44 44 50 48 58 44 C70 38 84 46 84 62 C84 78 70 86 52 86 C38 86 28 86 22 78 Z"
      fill={c}
      {...S}
    />
  ),
  check: (c) => (
    <>
      <circle cx="50" cy="50" r="40" fill={c} {...S} />
      <path d="M32 52 L45 64 L70 38" fill="none" stroke="white" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
    </>
  ),
  cross: (c) => (
    <>
      <circle cx="50" cy="50" r="40" fill={c} {...S} />
      <path d="M34 34 L66 66 M66 34 L34 66" fill="none" stroke="white" strokeWidth={9} strokeLinecap="round" />
    </>
  ),
  egg: (c) => (
    // huevo frito: clara irregular + yema
    <>
      <path d="M22 58 C10 44 22 24 40 26 C50 12 74 16 78 32 C92 38 92 60 78 70 C70 86 44 88 34 78 C24 78 16 70 22 58 Z" fill="white" {...S} />
      <circle cx="52" cy="50" r="15" fill={c === COLORS.red ? COLORS.yellow : c} {...S} />
    </>
  ),
  shaker: (c) => (
    // vaso mezclador de proteína
    <>
      <path d="M34 8 L66 8 L66 20 L34 20 Z" fill={INK} {...S} />
      <path d="M28 22 L72 22 L66 92 L34 92 Z" fill="white" {...S} />
      <path d="M30.5 44 L69.5 44 L66 89 L34 89 Z" fill={c} />
      <path d="M28 22 L72 22 L66 92 L34 92 Z" fill="none" {...S} />
      <text x="50" y="76" textAnchor="middle" fontFamily="Inter, sans-serif" fontWeight={900} fontSize="26" fill="white">P</text>
    </>
  ),
  stomach: (c) => (
    // estómago lleno
    <>
      <path d="M40 8 L40 28 C24 30 14 46 18 62 C22 82 46 94 66 86 C84 78 90 56 78 44 C70 36 58 40 56 30 L56 8" fill={c} {...S} />
      <path d="M30 62 C38 70 52 72 64 66" fill="none" {...S} strokeWidth={4} />
    </>
  ),
  meat: (c) => (
    <>
      <path d="M20 60 C14 40 32 18 56 20 C80 22 90 44 80 62 C70 80 30 84 20 60 Z" fill={c} {...S} />
      <ellipse cx="56" cy="46" rx="10" ry="8" fill="white" {...S} strokeWidth={4} />
    </>
  ),
  rice: (c) => (
    <>
      <path d="M18 50 Q24 26 50 24 Q76 26 82 50 Z" fill="white" {...S} />
      <path d="M12 50 L88 50 Q86 84 50 84 Q14 84 12 50 Z" fill={c} {...S} />
    </>
  ),
  banana: (c) => <path d="M18 34 C22 70 54 86 84 70 L86 62 C62 70 38 60 30 30 Z" fill={c} {...S} />,
  bread: (c) => (
    <path d="M20 44 C12 40 14 22 32 20 L68 20 C86 22 88 40 80 44 L80 84 L20 84 Z" fill={c} {...S} />
  ),
  glass: (c) => (
    <>
      <path d="M26 12 L74 12 L68 90 L32 90 Z" fill="white" {...S} />
      <path d="M29 40 L71 40 L68 87 L32 87 Z" fill={c} />
      <path d="M26 12 L74 12 L68 90 L32 90 Z" fill="none" {...S} />
    </>
  ),
  pill: (c) => (
    <>
      <rect x="14" y="34" width="72" height="32" rx="16" fill="white" {...S} transform="rotate(-30 50 50)" />
      <path d="M50 34 L36 34 A16 16 0 0 0 36 66 L50 66 Z" fill={c} {...S} transform="rotate(-30 50 50)" />
    </>
  ),
  brain: (c) => (
    <path
      d="M50 18 C40 10 24 16 24 30 C12 34 12 52 20 58 C16 72 30 84 42 80 C46 88 54 88 58 80 C70 84 84 72 80 58 C88 52 88 34 76 30 C76 16 60 10 50 18 Z"
      fill={c}
      {...S}
    />
  ),
  sleep: (c) => (
    <>
      <path d="M62 14 C40 18 28 40 34 60 C40 80 64 90 84 80 C60 78 46 56 52 36 C54 26 58 20 62 14 Z" fill={c} {...S} />
    </>
  ),
  heart: (c) => <path d="M50 86 C20 64 10 48 14 32 C18 18 38 14 50 30 C62 14 82 18 86 32 C90 48 80 64 50 86 Z" fill={c} {...S} />,
  money: (c) => (
    <>
      <rect x="10" y="26" width="80" height="50" rx="8" fill={c} {...S} />
      <circle cx="50" cy="51" r="12" fill="white" {...S} strokeWidth={4} />
    </>
  ),
  calendar: (c) => (
    <>
      <rect x="14" y="20" width="72" height="66" rx="10" fill="white" {...S} />
      <path d="M14 30 Q14 20 24 20 L76 20 Q86 20 86 30 L86 40 L14 40 Z" fill={c} {...S} />
      <line x1="32" y1="12" x2="32" y2="26" {...S} />
      <line x1="68" y1="12" x2="68" y2="26" {...S} />
    </>
  ),
  person: (c) => (
    <>
      <circle cx="50" cy="30" r="16" fill="white" {...S} />
      <path d="M20 90 C20 64 32 54 50 54 C68 54 80 64 80 90 Z" fill={c} {...S} />
    </>
  ),
  thin: (c) => (
    <>
      <circle cx="50" cy="22" r="11" fill="white" {...S} />
      <path d="M40 90 L42 40 L58 40 L60 90 Z" fill={c} {...S} />
    </>
  ),
  question: (c) => (
    <>
      <circle cx="50" cy="50" r="40" fill={c} {...S} />
      <path d="M38 40 C38 26 62 26 62 40 C62 50 50 50 50 60" fill="none" stroke="white" strokeWidth={8} strokeLinecap="round" />
      <circle cx="50" cy="74" r="5" fill="white" />
    </>
  ),
  warning: (c) => (
    <>
      <path d="M50 12 L90 84 L10 84 Z" fill={c} {...S} />
      <line x1="50" y1="38" x2="50" y2="60" stroke={INK} strokeWidth={8} strokeLinecap="round" />
      <circle cx="50" cy="72" r="5" fill={INK} />
    </>
  ),
};

// name con "/" = foto real (regla del usuario: comidas siempre con foto, nunca ícono)
export const IconGlyph: React.FC<{ name: string; color?: string; size: number }> = ({ name, color, size }) =>
  name.includes("/") ? (
    <Img src={staticFile(name)} style={{ width: size, height: size, objectFit: name.endsWith(".png") ? "contain" : "cover", borderRadius: 10, display: "block" }} />
  ) : (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{ overflow: "visible", display: "block" }}>
    {(ICONS[name] ?? ICONS.question)(col(color ?? "red"))}
  </svg>
);

// ícono suelto o dentro de una tarjeta blanca, con etiqueta opcional debajo
export const IconItem: React.FC<{
  icon: string;
  color?: string;
  label?: string;
  labelColor?: string;
  card?: boolean;
  size?: number; // px del ícono
  labelSize?: ChipSize;
}> = ({ icon, color, label, labelColor, card = true, size = 110, labelSize = "sm" }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
    <div
      style={
        card
          ? {
              background: "white",
              border: `4px solid ${INK}`,
              borderRadius: 22,
              padding: size * 0.18,
              boxShadow: `0 6px 0 ${INK}`,
            }
          : undefined
      }
    >
      <IconGlyph name={icon} color={color} size={size} />
    </div>
    {label ? <ChipBox text={label} color={labelColor ?? color} size={labelSize} /> : null}
  </div>
);

export const Icon: React.FC<{
  icon: string;
  color?: string;
  label?: string;
  labelColor?: string;
  card?: boolean;
  size?: number;
  labelSize?: ChipSize;
  x: number;
  y: number;
}> = ({ x, y, ...rest }) => {
  const { width, height } = useVideoConfig();
  const p = usePopAt(0);
  return (
    <div
      style={{
        position: "absolute",
        left: x * width,
        top: y * height,
        transform: `translate(-50%,-50%) scale(${p})`,
      }}
    >
      <IconItem {...rest} />
    </div>
  );
};

// ---------- Flujo: ícono → ícono → ícono (aparecen de a uno) ----------
export type FlowItem = { icon: string; color?: string; label?: string; at: number };
export const FlowRow: React.FC<{ items: FlowItem[]; size?: number; base?: number }> = ({ items, size = 100, base = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return (
    <div style={{ display: "flex", justifyContent: "center", alignItems: "flex-start", gap: 14 }}>
      {items.map((it, i) => {
        const at = it.at - base;
        const p = spring({ frame: frame - at * fps, fps, config: { damping: 14, stiffness: 210, mass: 0.7 } });
        const shown = t >= at;
        return (
          <React.Fragment key={i}>
            {i > 0 ? (
              <div style={{ marginTop: size * 0.45, fontFamily: FONT, fontWeight: 900, fontSize: 54, color: INK, opacity: shown ? 1 : 0 }}>→</div>
            ) : null}
            <div style={{ transform: `scale(${shown ? p : 0})`, width: size * 1.9, display: "flex", justifyContent: "center" }}>
              <IconItem icon={it.icon} color={it.color} label={it.label} size={size} />
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

export const Flow: React.FC<{ items: FlowItem[]; y: number; size?: number }> = ({ items, y, size = 100 }) => {
  const { width, height } = useVideoConfig();
  return (
    <div style={{ position: "absolute", left: 0, top: y * height, width, transform: "translateY(-50%)" }}>
      <FlowRow items={items} size={size} />
    </div>
  );
};

// ---------- Barra: degradé con marcadores, o barra de progreso que se llena ----------
export const Meter: React.FC<{
  x: number;
  y: number;
  w: number;
  mode: "gradient" | "fill";
  value?: number; // fill: 0..1 final
  color?: string;
  label?: string; // fill: etiqueta a la izquierda
  markers?: { at: number; color?: string; label?: string; delay?: number }[]; // gradient: posiciones 0..1
  reverse?: boolean; // gradient: verde -> rojo (lo bueno a la izquierda)
}> = ({ x, y, w, mode, value = 1, color, label, markers = [], reverse }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const W = w * width;
  const fill = useProg(0.2, 1.3);
  const p = usePopAt(0);
  return (
    <div style={{ position: "absolute", left: x * width - W / 2, top: y * height, width: W, transform: `translateY(-50%) scaleX(${0.6 + 0.4 * p})`, opacity: p }}>
      {mode === "gradient" ? (
        <div style={{ position: "relative", height: 40 }}>
          <div
            style={{
              position: "absolute",
              inset: 0,
              borderRadius: 99,
              border: `4px solid ${INK}`,
              background: reverse
                ? `linear-gradient(90deg, ${COLORS.green}, ${COLORS.yellow} 40%, ${COLORS.orange} 62%, ${COLORS.red})`
                : `linear-gradient(90deg, ${COLORS.red}, ${COLORS.orange} 45%, ${COLORS.yellow} 65%, ${COLORS.green})`,
            }}
          />
          {markers.map((m, i) => {
            const mp = spring({ frame: frame - (m.delay ?? 0) * fps, fps, config: { damping: 13, stiffness: 200 } });
            return (
              <div key={i} style={{ position: "absolute", left: m.at * W, top: 20, transform: `translate(-50%,-50%) scale(${mp})` }}>
                <div style={{ width: 54, height: 54, borderRadius: 99, background: "white", border: `6px solid ${col(m.color ?? "red")}`, boxShadow: `0 0 0 4px ${INK}` }} />
                {m.label ? (
                  <div style={{ position: "absolute", top: 82, left: "50%", transform: "translateX(-50%)" }}>
                    <ChipBox text={m.label} color={m.color} size="sm" />
                  </div>
                ) : null}
              </div>
            );
          })}
        </div>
      ) : (
        <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
          {label ? <ChipBox text={label} color={color} size="sm" /> : null}
          <div style={{ flex: 1, height: 36, borderRadius: 99, border: `4px solid ${INK}`, background: "white", overflow: "hidden" }}>
            <div style={{ width: `${fill * value * 100}%`, height: "100%", background: col(color ?? "orange") }} />
          </div>
        </div>
      )}
    </div>
  );
};

// ---------- Tarjeta grande con título en mayúsculas (tipo lámina) ----------
export const Panel: React.FC<{
  title: string;
  subtitle?: string;
  x?: number;
  y: number;
  w?: number;
  h: number;
  children?: React.ReactNode;
}> = ({ title, subtitle, x = 0.5, y, w = 0.9, h, children }) => {
  const { width, height } = useVideoConfig();
  const p = usePopAt(0);
  const W = w * width;
  const H = h * height;
  return (
    <div
      style={{
        position: "absolute",
        left: x * width - W / 2,
        top: y * height - H / 2,
        width: W,
        height: H,
        background: "white",
        border: `5px solid ${INK}`,
        borderRadius: 26,
        boxShadow: `0 8px 0 ${INK}`,
        transform: `scale(${0.9 + 0.1 * p})`,
        opacity: p,
        boxSizing: "border-box",
        padding: "30px 30px",
        fontFamily: FONT,
        textAlign: "center",
      }}
    >
      <div style={{ fontWeight: 900, fontSize: 58, letterSpacing: -1.5, color: INK, textTransform: "uppercase" }}>{title}</div>
      {subtitle ? <div style={{ fontWeight: 600, fontSize: 26, color: "#77746c", marginTop: 4 }}>{subtitle}</div> : null}
      <div style={{ position: "relative", marginTop: 20 }}>{children}</div>
    </div>
  );
};

// ---------- Número grande que cuenta ----------
export const BigNumber: React.FC<{
  from?: number;
  to: number;
  prefix?: string;
  suffix?: string;
  color?: string;
  x: number;
  y: number;
  size?: number;
  decimals?: number; // decimales con coma (1,2)
  text?: string; // texto fijo en lugar de contar
}> = ({
  decimals = 0,
  text,
  from = 0,
  to,
  prefix = "",
  suffix = "",
  color,
  x,
  y,
  size = 150,
}) => {
  const { width, height } = useVideoConfig();
  const p = usePopAt(0);
  const c = useProg(0, 0.9);
  const v = text ?? (from + (to - from) * c).toFixed(decimals).replace(".", ",");
  return (
    <div
      style={{
        position: "absolute",
        left: x * width,
        top: y * height,
        transform: `translate(-50%,-50%) scale(${0.7 + 0.3 * p})`,
        fontFamily: FONT,
        fontWeight: 900,
        fontSize: size,
        letterSpacing: -4,
        color: color ? col(color) : INK,
        WebkitTextStroke: color ? `4px ${INK}` : undefined,
        paintOrder: "stroke fill",
        textShadow: `0 7px 0 ${INK}`,
        whiteSpace: "nowrap",
      }}
    >
      {prefix}
      {v}
      {suffix}
    </div>
  );
};

// ---------- Foto en tarjeta (borde negro, sombra dura) con etiqueta y cruz opcional ----------
export const PhotoTile: React.FC<{
  src: string;
  x: number;
  y: number;
  w: number;
  h?: number; // alto en fracción de pantalla (por defecto cuadrada)
  label?: string;
  color?: string;
  cross?: number; // segundos (relativos) en que aparece una cruz roja encima
  check?: number; // idem, tilde verde
  rotate?: number;
}> = ({ src, x, y, w, h, label, color, cross, check, rotate = 0 }) => {
  const { width, height } = useVideoConfig();
  const p = usePopAt(0);
  const pc = usePopAt(cross ?? 9999);
  const pk = usePopAt(check ?? 9999);
  const W = w * width;
  const H = h ? h * height : W;
  return (
    <div
      style={{
        position: "absolute",
        left: x * width - W / 2,
        top: y * height - H / 2,
        width: W,
        transform: `rotate(${rotate}deg) scale(${0.8 + 0.2 * p})`,
        opacity: Math.min(1, p * 1.4),
      }}
    >
      <div style={{ position: "relative", width: W, height: H, background: "white", border: `5px solid ${INK}`, borderRadius: 22, boxShadow: `0 8px 0 ${INK}`, overflow: "hidden" }}>
        <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        {cross !== undefined ? (
          <svg viewBox="0 0 100 100" style={{ position: "absolute", inset: "12%", width: "76%", height: "76%", transform: `scale(${pc})`, overflow: "visible" }}>
            <path d="M18 18 L82 82 M82 18 L18 82" stroke={INK} strokeWidth={22} strokeLinecap="round" />
            <path d="M18 18 L82 82 M82 18 L18 82" stroke={COLORS.red} strokeWidth={13} strokeLinecap="round" />
          </svg>
        ) : null}
        {check !== undefined ? (
          <svg viewBox="0 0 100 100" style={{ position: "absolute", inset: "15%", width: "70%", height: "70%", transform: `scale(${pk})`, overflow: "visible" }}>
            <path d="M14 54 L40 78 L88 22" fill="none" stroke={INK} strokeWidth={22} strokeLinecap="round" strokeLinejoin="round" />
            <path d="M14 54 L40 78 L88 22" fill="none" stroke={COLORS.green} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        ) : null}
      </div>
      {label ? (
        <div style={{ display: "flex", justifyContent: "center", marginTop: 22 }}>
          <ChipBox text={label} color={color} size="sm" />
        </div>
      ) : null}
    </div>
  );
};

// ---------- Barras verticales que suben/bajan (comparar cantidades, p. ej. macros) ----------
export type BarItem = { label: string; color?: string; from: number; to: number; at?: number; tag?: string };
export const Bars: React.FC<{ items: BarItem[]; x?: number; y: number; w?: number; h: number; change?: number }> = ({
  items,
  x = 0.5,
  y,
  w = 0.8,
  h,
  change = 1.2,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;
  const W = w * width;
  const H = h * height;
  const p = usePopAt(0);
  const bw = Math.min(170, (W / items.length) * 0.55);
  return (
    <div style={{ position: "absolute", left: x * width - W / 2, top: y * height - H / 2, width: W, height: H, opacity: p }}>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 5, background: INK, borderRadius: 4 }} />
      {items.map((it, i) => {
        const at = it.at ?? change;
        const k = interpolate(t, [at, at + 0.7], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.6)) });
        const grow = interpolate(t, [0, 0.5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
        const v = (it.from + (it.to - it.from) * k) * grow;
        const cx = (W / items.length) * (i + 0.5);
        const tagP = spring({ frame: frame - (at + 0.4) * fps, fps, config: { damping: 13, stiffness: 200 } });
        return (
          <React.Fragment key={i}>
            <div
              style={{
                position: "absolute",
                left: cx - bw / 2,
                bottom: 0,
                width: bw,
                height: Math.max(0, v) * (H - 70),
                background: col(it.color),
                border: `5px solid ${INK}`,
                borderBottom: "none",
                borderRadius: "16px 16px 0 0",
                boxSizing: "border-box",
              }}
            />
            {it.tag ? (
              <div style={{ position: "absolute", left: cx, bottom: Math.max(0, v) * (H - 70) + 18, transform: `translateX(-50%) scale(${tagP})` }}>
                <ChipBox text={it.tag} color={it.color} size="sm" />
              </div>
            ) : null}
            <div style={{ position: "absolute", left: cx, top: H + 22, transform: "translateX(-50%)" }}>
              <ChipBox text={it.label} color={it.color} size="md" />
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

// ---------- Portada del recurso del CTA (lead magnet) ----------
// Regla del usuario: en el CTA final SIEMPRE mostrar una portada del recurso (sube el valor percibido).
// Si el usuario manda una portada, usar `src`; si no, se inventa con este diseño (oscuro, borde amarillo con glow).
export const ResourceCover: React.FC<{
  x: number;
  y: number;
  w: number; // ancho en fracción de pantalla (alto = 1.6 × ancho)
  src?: string; // portada real del usuario (reemplaza el diseño)
  kicker?: string; // "RECETARIO PDF"
  big?: string; // "30"
  title?: string; // "RECETAS"
  pill?: string; // "DE +700 KCAL"
  subtitle?: string; // "PARA SUBIR DE PESO"
  images?: string[]; // fotos de comida (assets/banco) abajo
  accent?: string;
}> = ({ x, y, w, src, kicker, big, title, pill, subtitle, images = [], accent = "yellow" }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const p = usePopAt(0);
  const W = w * width;
  const H = W * 1.6;
  const u = W / 100; // unidad relativa al ancho
  const a = col(accent);
  const float = Math.sin((frame / fps) * 2.4) * u * 0.8;
  return (
    <div
      style={{
        position: "absolute",
        left: x * width - W / 2,
        top: y * height - H / 2,
        width: W,
        height: H,
        transform: `translateY(${float + (1 - p) * 40}px) scale(${0.7 + 0.3 * p}) rotate(${(1 - p) * -6}deg)`,
        opacity: Math.min(1, p * 1.4),
        borderRadius: u * 4,
        border: `${u * 1.6}px solid ${a}`,
        boxShadow: `0 0 ${u * 6}px ${a}, 0 ${u * 2}px 0 ${INK}`,
        overflow: "hidden",
        background: "linear-gradient(180deg, #121212 0%, #1c1714 55%, #3a2614 100%)",
        fontFamily: "Anton, Inter, sans-serif",
        color: "white",
        textAlign: "center",
      }}
    >
      {src ? (
        <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      ) : (
        <>
          {kicker ? (
            <div style={{ marginTop: u * 7, fontFamily: FONT, fontWeight: 800, fontSize: u * 5.2, letterSpacing: u * 0.5, color: "#bdb8ae" }}>
              {kicker}
              <div style={{ margin: `${u * 2}px auto 0`, width: u * 34, height: u * 0.9, background: "#7d8a3a" }} />
            </div>
          ) : null}
          {big ? <div style={{ fontSize: u * 40, lineHeight: 1, marginTop: u * 4 }}>{big}</div> : null}
          {title ? <div style={{ fontSize: u * 15, lineHeight: 1, marginTop: u * 1 }}>{title}</div> : null}
          {pill ? (
            <div
              style={{
                display: "inline-block",
                marginTop: u * 4,
                padding: `${u * 1.2}px ${u * 5}px`,
                borderRadius: 99,
                background: a,
                color: INK,
                fontSize: u * 8,
                lineHeight: 1.15,
              }}
            >
              {pill}
            </div>
          ) : null}
          {subtitle ? <div style={{ marginTop: u * 4, fontFamily: FONT, fontWeight: 800, fontSize: u * 4.8, letterSpacing: u * 0.2 }}>{subtitle}</div> : null}
          <div style={{ position: "absolute", left: 0, right: 0, bottom: u * 4, display: "flex", justifyContent: "center", gap: u * 3 }}>
            {images.slice(0, 2).map((im, i) => (
              <Img
                key={i}
                src={staticFile(im)}
                style={{ width: u * 40, height: u * 40, objectFit: "cover", borderRadius: 999, border: `${u * 1.2}px solid white` }}
              />
            ))}
          </div>
        </>
      )}
    </div>
  );
};

// ---------- Tabla de franjas (reel11): se arma, resalta un grupo y hace foco en él ----------
export type TableZone = { from: number; to: number; label: string; color?: string; at: number; top?: boolean }; // filas incluidas; top: etiqueta a la altura de la primera fila
export type TableStep = { at: number; hl?: [number, number]; zoom?: boolean }; // hl: filas resaltadas; zoom: sólo esas filas, más grandes
export const RowTable: React.FC<{
  rows: string[];
  x?: number; // borde izquierdo
  y: number; // borde superior
  w?: number;
  h: number; // alto total de la tabla completa
  zoomY?: number;
  zoomH?: number;
  zoomW?: number;
  zones?: TableZone[]; // tiempos relativos a `from`
  steps?: TableStep[];
}> = ({ rows, x = 0.04, y, w = 0.56, h, zoomY = 0.13, zoomH = 0.44, zoomW = 0.62, zones = [], steps = [] }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;
  const n = rows.length;
  const rect = (i: number, s?: TableStep) => {
    const on = !s?.hl || (i >= s.hl[0] && i <= s.hl[1]);
    if (s?.zoom && s.hl) {
      const k = s.hl[1] - s.hl[0] + 1;
      // tope: con franjas más altas el nombre más largo no entra en el ancho
      const p = Math.min((zoomH * height) / k, zoomW * width * 0.17);
      return { top: zoomY * height + (i - s.hl[0]) * p, h: p * 0.9, w: zoomW * width, o: on ? 1 : 0 };
    }
    const p = (h * height) / n;
    return { top: y * height + i * p, h: p * 0.9, w: w * width, o: on ? 1 : 0.28 };
  };
  let cur: TableStep | undefined;
  let prev: TableStep | undefined;
  for (const s of steps) if (s.at <= t + 1e-6) [prev, cur] = [cur, s];
  const m = cur ? spring({ frame: frame - cur.at * fps, fps, config: { damping: 20, stiffness: 170, mass: 0.7 } }) : 1;
  const mix = (a: number, b: number) => a + (b - a) * m;
  return (
    <>
      {rows.map((src, i) => {
        const a = rect(i, prev);
        const b = rect(i, cur);
        const p = spring({ frame: frame - i * 0.045 * fps, fps, config: { damping: 15, stiffness: 190, mass: 0.7 } });
        const H = mix(a.h, b.h);
        return (
          <div
            key={src}
            style={{
              position: "absolute",
              left: x * width,
              top: mix(a.top, b.top),
              width: mix(a.w, b.w),
              height: H,
              borderRadius: H * 0.2,
              overflow: "hidden",
              border: `3px solid ${INK}`,
              boxSizing: "border-box",
              boxShadow: `0 4px 0 ${INK}`,
              opacity: mix(a.o, b.o) * Math.min(1, p * 1.3),
              transform: `translateX(${(1 - p) * -260}px)`,
            }}
          >
            <Img src={staticFile(src)} style={{ height: "104%", width: "auto", maxWidth: "none", position: "absolute", left: 0, top: "-2%" }} />
          </div>
        );
      })}
      {zones.map((z, i) => {
        const p = spring({ frame: frame - z.at * fps, fps, config: { damping: 14, stiffness: 200, mass: 0.7 } });
        const pitch = (h * height) / n;
        const top = y * height + z.from * pitch;
        const H = (z.to - z.from + 1) * pitch * 0.96;
        const c = col(z.color);
        // con foco (zoom) las llaves no tienen sentido: se van
        const vis = cur?.zoom ? 1 - m : 1;
        if (t < z.at) return null;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: (x + w) * width + 14, top, height: H * p, width: 20, border: `7px solid ${c}`, borderLeft: "none", borderRadius: "0 14px 14px 0", boxSizing: "border-box", opacity: vis }} />
            <div style={{ position: "absolute", left: (x + w) * width + 48, top: top + (z.top ? pitch * 0.5 : H / 2), transform: `translateY(-50%) scale(${p})`, transformOrigin: "0% 50%", opacity: vis }}>
              <ChipBox text={z.label} color={z.color} size="md" />
            </div>
          </React.Fragment>
        );
      })}
    </>
  );
};

// ---------- Barra del día: qué carbohidrato va en cada ventana (reel11) ----------
export type DaySeg = { label: string; color?: string; flex: number; at: number; sub?: string }; // at relativo
export const DayBar: React.FC<{ segs: DaySeg[]; x?: number; y: number; w?: number; hh?: number }> = ({ segs, x = 0.5, y, w = 0.9, hh = 120 }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const p0 = usePopAt(0);
  return (
    <div style={{ position: "absolute", left: (x - w / 2) * width, top: y * height, width: w * width, transform: `translateY(-50%) scale(${0.9 + 0.1 * p0})`, opacity: p0 }}>
      <div style={{ display: "flex", height: hh, border: `5px solid ${INK}`, borderRadius: 24, overflow: "hidden", background: "white", boxShadow: `0 7px 0 ${INK}` }}>
        {segs.map((s, i) => {
          const p = spring({ frame: frame - s.at * fps, fps, config: { damping: 18, stiffness: 170 } });
          return (
            <div key={i} style={{ flex: s.flex, position: "relative", borderLeft: i ? `4px solid ${INK}` : undefined }}>
              <div style={{ position: "absolute", inset: 0, background: col(s.color), transform: `scaleY(${p})`, transformOrigin: "50% 100%" }} />
              <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", whiteSpace: "pre-line", lineHeight: 1.05, fontFamily: FONT, fontWeight: 800, fontSize: 30, color: "white", opacity: p, textShadow: "0 2px 4px rgba(0,0,0,0.45)" }}>
                {s.label}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
