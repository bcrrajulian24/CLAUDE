import React from "react";
import {
  AbsoluteFill,
  Audio,
  Freeze,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import "@fontsource/inter/600.css";
import "@fontsource/inter/800.css";
import "@fontsource/inter/900.css";
import "@fontsource/montserrat/700.css";
import type { Overlay, Plan, Word } from "./types";
import { Board, Media, Outro, Split, Title, Watermark } from "./MediaStyle";
import { FoodSticker } from "./VerdictStyle";
import { GlowCard, Pop, TierBoard, TierItem } from "./TierStyle";
import { Bars, BigNumber, Chip, Curve, Flow, FlowRow, Icon, Meter, Panel, PaperBg, PhotoTile, ResourceCover, RowTable, DayBar, Stepper, Wash } from "./InfoStyle";

const FONT = "Inter, sans-serif";
const sec = (s: number, fps: number) => Math.round(s * fps);

// ---------- Video cortado (jump cuts) ----------
const CutVideo: React.FC<{ plan: Plan; src: string; style?: React.CSSProperties; transparent?: boolean }> = ({
  plan,
  src,
  style,
  transparent,
}) => {
  const { fps } = useVideoConfig();
  let t = 0;
  return (
    <>
      {plan.segments.map((seg, i) => {
        const from = sec(t, fps);
        const dur = Math.max(1, sec(t + seg.dur, fps) - from);
        t += seg.dur;
        return (
          <Sequence key={i} from={from} durationInFrames={dur} layout="none">
            <OffthreadVideo
              src={staticFile(src)}
              trimBefore={sec(seg.src, fps)}
              transparent={transparent}
              volume={plan.voiceVolume ?? 1}
              style={{
                width: "100%",
                height: "100%",
                objectFit: "cover",
                transform: `scale(${(seg.zoom ?? 1) * (plan.videoStyle?.zoom ?? 1)})`,
                ...style,
                filter: [plan.videoStyle?.filter, style?.filter].filter(Boolean).join(" ") || undefined,
              }}
            />
          </Sequence>
        );
      })}
    </>
  );
};

// ---------- Subtítulos ----------
const textShadow = "0 2px 6px rgba(0,0,0,0.85), 0 0 2px rgba(0,0,0,0.9)";

// x: centro horizontal (fracción) o lista de posiciones en el tiempo (sigue a la persona en F11)
const WordSubs: React.FC<{ words: Word[]; y: number; x?: number | { at: number; x: number }[]; font?: "inter" | "montserrat"; size?: number }> = ({
  words,
  y,
  x = 0.5,
  font = "inter",
  size = 64,
}) => {
  const frame = useCurrentFrame();
  const { fps, height, width } = useVideoConfig();
  const t = frame / fps;
  // la palabra se mantiene hasta que empieza la siguiente (sin huecos)
  let cur: Word | undefined;
  for (let i = 0; i < words.length; i++) {
    const next = words[i + 1];
    if (t >= words[i].s && (next ? t < next.s : t <= words[i].e + 0.3)) {
      cur = words[i];
      break;
    }
  }
  if (!cur) return null;
  let cx = 0.5;
  if (typeof x === "number") cx = x;
  else {
    const pos = x.filter((p) => p.at <= t + 1e-6);
    cx = pos.length ? pos[pos.length - 1].x : 0.5;
  }
  const mont = font === "montserrat";
  return (
    <div
      style={{
        position: "absolute",
        top: y * height,
        left: cx * width,
        transform: "translate(-50%,-50%)",
        whiteSpace: "nowrap",
        textAlign: "center",
        fontFamily: mont ? "Montserrat, sans-serif" : FONT,
        fontWeight: mont ? 700 : 800,
        fontSize: cur.size ?? size,
        letterSpacing: mont ? -0.5 : undefined,
        color: "white",
        // F11: contorno fino oscuro + sombra suave (como la versión corregida del usuario)
        WebkitTextStroke: mont ? "2.5px rgba(20,20,20,0.85)" : undefined,
        paintOrder: "stroke fill",
        textShadow: mont ? "0 3px 8px rgba(0,0,0,0.55)" : textShadow,
      }}
    >
      {cur.w.trim()}
    </div>
  );
};

const chunkWords = (words: Word[], maxWords: number) => {
  const chunks: Word[][] = [];
  let cur: Word[] = [];
  for (const w of words) {
    cur.push(w);
    const punct = /[.,?!:;]$/.test(w.w.trim());
    if (cur.length >= maxWords || punct) {
      chunks.push(cur);
      cur = [];
    }
  }
  if (cur.length) chunks.push(cur);
  return chunks;
};

const PhraseSubs: React.FC<{ words: Word[]; y: number; maxWords: number }> = ({ words, y, maxWords }) => {
  const frame = useCurrentFrame();
  const { fps, height } = useVideoConfig();
  const t = frame / fps;
  const chunks = React.useMemo(() => chunkWords(words, maxWords), [words, maxWords]);
  const idx = chunks.findIndex((c, i) => {
    const next = chunks[i + 1];
    return t >= c[0].s && (next ? t < next[0].s : t <= c[c.length - 1].e + 0.3);
  });
  if (idx < 0) return null;
  return (
    <div
      style={{
        position: "absolute",
        top: y * height,
        width: "100%",
        padding: "0 90px",
        boxSizing: "border-box",
        textAlign: "center",
        transform: "translateY(-50%)",
        fontFamily: FONT,
        fontWeight: 600,
        fontSize: 42,
        color: "white",
        textShadow,
      }}
    >
      {chunks[idx].map((w) => w.w.trim()).join(" ").toLowerCase()}
    </div>
  );
};

// ---------- Elementos gráficos ----------
const usePop = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame, fps, config: { damping: 12, stiffness: 180 } });
};

const Hook: React.FC<{ text: string; y: number; size: number }> = ({ text, y, size }) => {
  const { height } = useVideoConfig();
  const p = usePop();
  return (
    <div
      style={{
        position: "absolute",
        top: y * height,
        width: "100%",
        padding: "0 120px",
        boxSizing: "border-box",
        textAlign: "center",
        transform: `translateY(-50%) scale(${0.8 + 0.2 * p})`,
        opacity: p,
        fontFamily: FONT,
        fontWeight: 800,
        fontSize: size,
        lineHeight: 1.12,
        color: "white",
        WebkitTextStroke: "2px black",
        paintOrder: "stroke fill",
        textShadow: "0 3px 10px rgba(0,0,0,0.7)",
        whiteSpace: "pre-line",
      }}
    >
      {text}
    </div>
  );
};

const Card: React.FC<{ text: string; y: number }> = ({ text, y }) => {
  const { height } = useVideoConfig();
  const p = usePop();
  return (
    <div style={{ position: "absolute", top: y * height, width: "100%", display: "flex", justifyContent: "center" }}>
      <div
        style={{
          transform: `translateY(-50%) scale(${p})`,
          background: "white",
          borderRadius: 28,
          padding: "22px 34px",
          maxWidth: 820,
          textAlign: "center",
          fontFamily: FONT,
          fontWeight: 900,
          fontSize: 50,
          lineHeight: 1.15,
          color: "black",
          whiteSpace: "pre-line",
          boxShadow: "0 6px 24px rgba(0,0,0,0.35)",
        }}
      >
        {text}
      </div>
    </div>
  );
};

const Question: React.FC<{ title?: string; text: string }> = ({ title, text }) => {
  const p = usePop();
  return (
    <div style={{ position: "absolute", top: 180, width: "100%", display: "flex", justifyContent: "center" }}>
      <div
        style={{
          transform: `scale(${p})`,
          width: 760,
          borderRadius: 30,
          overflow: "hidden",
          fontFamily: FONT,
          textAlign: "center",
          boxShadow: "0 6px 24px rgba(0,0,0,0.35)",
        }}
      >
        <div style={{ background: "#111", color: "white", fontWeight: 800, fontSize: 34, padding: "16px 0" }}>
          {title ?? "Respondo todo ‼️"}
        </div>
        <div style={{ background: "white", color: "black", fontWeight: 800, fontSize: 38, padding: "22px 30px", lineHeight: 1.2 }}>
          {text}
        </div>
      </div>
    </div>
  );
};

const Section: React.FC<{ text: string; y: number }> = ({ text, y }) => {
  const { height } = useVideoConfig();
  const p = usePop();
  return (
    <div
      style={{
        position: "absolute",
        top: y * height,
        width: "100%",
        padding: "0 80px",
        boxSizing: "border-box",
        textAlign: "center",
        transform: "translateY(-50%)",
        opacity: p,
        fontFamily: FONT,
        fontWeight: 800,
        fontSize: 66,
        lineHeight: 1.1,
        color: "white",
        textTransform: "uppercase",
        textShadow: "0 3px 10px rgba(0,0,0,0.75), 0 0 3px rgba(0,0,0,0.9)",
      }}
    >
      {text}
    </div>
  );
};

const Sticker: React.FC<Extract<Overlay, { kind: "sticker" }>> = ({ src, x, y, h, outline = true, rotate = 0 }) => {
  const { width, height } = useVideoConfig();
  const p = usePop();
  const o = outline
    ? "drop-shadow(5px 0 0 white) drop-shadow(-5px 0 0 white) drop-shadow(0 5px 0 white) drop-shadow(0 -5px 0 white) drop-shadow(0 8px 18px rgba(0,0,0,0.45))"
    : "drop-shadow(0 8px 18px rgba(0,0,0,0.45))";
  return (
    <Img
      src={staticFile(src)}
      style={{
        position: "absolute",
        left: x * width,
        top: y * height,
        height: h * height,
        transform: `translate(-50%,-50%) scale(${p}) rotate(${rotate}deg)`,
        filter: o,
      }}
    />
  );
};

const Bg: React.FC<Extract<Overlay, { kind: "bg" }>> = ({ src, blurSrc, area = "full", video, zoom = true, from, to }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const z = zoom ? interpolate(frame, [0, Math.max(1, (to - from) * fps)], [1.0, 1.08]) : 1;
  const media = (style: React.CSSProperties) =>
    video ? <OffthreadVideo src={staticFile(src)} muted style={style} /> : <Img src={staticFile(src)} style={style} />;
  if (area === "upper") {
    return (
      <>
        {blurSrc ? (
          <Img src={staticFile(blurSrc)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", transform: "scale(1.2)" }} />
        ) : (
          media({ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: "blur(40px) brightness(0.38) saturate(0.8)", transform: "scale(1.2)" })
        )}
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            width: "100%",
            height: "64%",
            overflow: "hidden",
            WebkitMaskImage: "linear-gradient(to bottom, black 78%, transparent 100%)",
          }}
        >
          {media({ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${z})` })}
        </div>
        <div
          style={{
            position: "absolute",
            left: 0,
            top: "54%",
            width: "100%",
            height: "10%",
            background: "linear-gradient(to bottom, rgba(0,0,0,0), rgba(0,0,0,0.25))",
          }}
        />
      </>
    );
  }
  return media({
    position: "absolute",
    left: 0,
    top: 0,
    width: "100%",
    height: area === "top" ? "50%" : "100%",
    objectFit: "cover",
    transform: `scale(${z})`,
  });
};

const PhotoCard: React.FC<Extract<Overlay, { kind: "photoCard" }>> = ({ src, x, y, w, rotate = 0 }) => {
  const { width, height } = useVideoConfig();
  const p = usePop();
  return (
    <div
      style={{
        position: "absolute",
        left: x * width,
        top: y * height,
        width: w * width,
        transform: `translate(-50%,-50%) scale(${p}) rotate(${rotate}deg)`,
        background: "white",
        padding: 10,
        borderRadius: 26,
        boxShadow: "0 0 30px rgba(255,255,255,0.65), 0 10px 30px rgba(0,0,0,0.45)",
      }}
    >
      <Img src={staticFile(src)} style={{ width: "100%", aspectRatio: "1 / 1", objectFit: "cover", borderRadius: 18, display: "block" }} />
    </div>
  );
};

const Neon: React.FC<Extract<Overlay, { kind: "neon" }>> = ({ text, color = "#39ff5a", x = 0.5, y = 0.2, size = 110 }) => {
  const { width, height } = useVideoConfig();
  const p = usePop();
  return (
    <div
      style={{
        position: "absolute",
        left: x * width,
        top: y * height,
        transform: `translate(-50%,-50%) scale(${p})`,
        fontFamily: FONT,
        fontWeight: 900,
        fontSize: size,
        whiteSpace: "nowrap",
        color,
        WebkitTextStroke: "3px rgba(0,0,0,0.85)",
        paintOrder: "stroke fill",
        textShadow: `0 0 10px ${color}, 0 0 26px ${color}, 0 4px 14px rgba(0,0,0,0.6)`,
      }}
    >
      {text}
    </div>
  );
};

const Label: React.FC<Extract<Overlay, { kind: "label" }>> = ({ text, color, x, y, size = 40 }) => {
  const { width, height } = useVideoConfig();
  const p = usePop();
  return (
    <div
      style={{
        position: "absolute",
        left: x * width,
        top: y * height,
        transform: `translate(-50%,-50%) scale(${p})`,
        background: color === "red" ? "#ff1a1a" : "#22e33a",
        padding: "10px 18px",
        borderRadius: 8,
        fontFamily: FONT,
        fontWeight: 900,
        fontSize: size,
        lineHeight: 1.05,
        color: "white",
        textAlign: "center",
        whiteSpace: "pre",
        textShadow: "0 2px 4px rgba(0,0,0,0.35)",
      }}
    >
      {text}
    </div>
  );
};

// F13: mesa (textura) desde y hasta abajo, con platos vacíos que quedan fijos
const Table: React.FC<Extract<Overlay, { kind: "table" }>> = ({ y = 0.72, mesa = true, plates = [] }) => {
  const { width, height } = useVideoConfig();
  return (
    <>
      {mesa && <Img src={staticFile("assets/escena/mesa.png")} style={{ position: "absolute", left: 0, top: y * height, width, height: (1 - y) * height, objectFit: "cover" }} />}
      {plates.map((p, i) => (
        <Img
          key={i}
          src={staticFile("assets/escena/plato.png")}
          style={{ position: "absolute", left: p.x * width, top: p.y * height, width: p.w * width, transform: "translate(-50%,-50%)" }}
        />
      ))}
    </>
  );
};

const RedX: React.FC<Extract<Overlay, { kind: "redX" }>> = ({ x = 0.5, y = 0.3, size = 0.55 }) => {
  const { width, height } = useVideoConfig();
  const p = usePop();
  const s = size * width;
  return (
    <svg
      width={s}
      height={s}
      viewBox="0 0 100 100"
      style={{ position: "absolute", left: x * width - s / 2, top: y * height - s / 2, transform: `scale(${p})` }}
    >
      <line x1="8" y1="8" x2="92" y2="92" stroke="#ff1010" strokeWidth="9" strokeLinecap="round" />
      <line x1="92" y1="8" x2="8" y2="92" stroke="#ff1010" strokeWidth="9" strokeLinecap="round" />
    </svg>
  );
};

const Cta: React.FC<Extract<Overlay, { kind: "cta" }>> = ({ word, emoji = "👇", color = "white", y = 0.895 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const full = `“${word.toUpperCase()}”`;
  const n = Math.min(full.length, Math.floor(interpolate(frame, [0, 0.5 * fps], [1, full.length + 1], { extrapolateRight: "clamp" })));
  const blink = Math.floor(frame / (fps * 0.4)) % 2 === 0;
  return (
    <div
      style={{
        position: "absolute",
        top: y * 1920,
        width: "100%",
        textAlign: "center",
        transform: "translateY(-50%)",
        fontFamily: FONT,
        fontWeight: 900,
        fontSize: 104,
        color,
        letterSpacing: 1,
        textShadow: `0 0 18px rgba(255,255,255,0.55), 0 4px 12px rgba(0,0,0,0.6)`,
      }}
    >
      {full.slice(0, n)}
      {n >= full.length ? <span style={{ opacity: blink ? 1 : 0.35 }}>{emoji}</span> : null}
    </div>
  );
};

const renderOverlay = (o: Overlay) => {
  switch (o.kind) {
    case "hook":
      return <Hook text={o.text} y={o.y ?? 0.22} size={o.size ?? 66} />;
    case "tierItem":
      return <TierItem {...o} />;
    case "pop":
      return <Pop {...o} />;
    case "glowCard":
      return <GlowCard {...o} />;
    case "foodSticker":
      return <FoodSticker {...o} />;
    case "card":
      return <Card text={o.text} y={o.y ?? 0.2} />;
    case "question":
      return <Question title={o.title} text={o.text} />;
    case "section":
      return <Section text={o.text} y={o.y ?? 0.24} />;
    case "sticker":
      return <Sticker {...o} />;
    case "bg":
      return <Bg {...o} />;
    case "neon":
      return <Neon {...o} />;
    case "photoCard":
      return <PhotoCard {...o} />;
    case "table":
      return <Table {...o} />;
    case "label":
      return <Label {...o} />;
    case "redX":
      return <RedX {...o} />;
    case "cta":
      return <Cta {...o} />;
    case "chip":
      return <Chip text={o.text} color={o.color} size={o.size} x={o.x ?? 0.5} y={o.y} />;
    case "stepper":
      return <Stepper steps={o.steps} active={o.active} color={o.color} y={o.y} intro={o.intro} />;
    case "curve":
      return <Curve shape={o.shape} shape2={o.shape2} color={o.color} axis={o.axis} x={o.x ?? 0.5} y={o.y} w={o.w ?? 0.72} h={o.h ?? 0.13} draw={o.draw} />;
    case "icon":
      return <Icon {...o} />;
    case "flow":
      return <Flow items={o.items.map((it) => ({ ...it, at: it.at - o.from }))} y={o.y} size={o.size} />;
    case "meter":
      return <Meter mode={o.mode} x={o.x ?? 0.5} y={o.y} w={o.w ?? 0.78} value={o.value} color={o.color} label={o.label} markers={o.markers} reverse={o.reverse} />;
    case "panel":
      return (
        <Panel title={o.title} subtitle={o.subtitle} y={o.y} h={o.h}>
          {o.items ? <FlowRow items={o.items} base={o.from} size={o.size ?? 80} /> : null}
        </Panel>
      );
    case "bigNumber":
      return (
        <BigNumber to={o.value} from={o.start} prefix={o.prefix} suffix={o.suffix} color={o.color} x={o.x ?? 0.5} y={o.y} size={o.size} decimals={o.decimals} text={o.text} />
      );
    case "photo":
      return (
        <PhotoTile
          src={o.src}
          x={o.x}
          y={o.y}
          w={o.w}
          h={o.h}
          label={o.label}
          color={o.color}
          rotate={o.rotate}
          cross={o.cross !== undefined ? o.cross - o.from : undefined}
          check={o.check !== undefined ? o.check - o.from : undefined}
        />
      );
    case "resourceCover": {
      const { kind: _k, from: _f, to: _t, ...rc } = o;
      return <ResourceCover {...rc} />;
    }
    case "bars":
      return <Bars items={o.items.map((it) => ({ ...it, at: it.at !== undefined ? it.at - o.from : undefined }))} x={o.x} y={o.y} w={o.w} h={o.h} />;
    case "media":
      return <Media {...o} dur={o.to - o.from} />;
    case "split":
      return <Split left={o.left} right={o.right} h={o.h} delay={o.delay} />;
    case "board":
      return <Board h={o.h} title={o.title} subtitle={o.subtitle} />;
    case "title":
      return <Title text={o.text} y={o.y} size={o.size} color={o.color} />;
    case "watermark":
      return <Watermark handle={o.handle} x={o.x} y={o.y} align={o.align} />;
    case "outro":
      return <Outro handle={o.handle} y={o.y} />;
    case "rowTable":
      return (
        <RowTable
          {...o}
          zones={o.zones?.map((z) => ({ ...z, at: z.at - o.from }))}
          steps={o.steps?.map((z) => ({ ...z, at: z.at - o.from }))}
        />
      );
    case "dayBar":
      return <DayBar x={o.x} y={o.y} w={o.w} segs={o.segs.map((z) => ({ ...z, at: z.at - o.from }))} />;
    case "wash":
      return <Wash color={o.color} dur={o.to - o.from} />;
  }
};

// F11: persona recortada abajo; cambia de lugar en seco según layout.positions
const InfoPresenter: React.FC<{ plan: Plan }> = ({ plan }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const layout = plan.layout as Extract<Plan["layout"], { type: "infoGreen" }>;
  const t = frame / fps;
  const pos = (layout.positions ?? []).filter((p) => p.at <= t + 1e-6);
  const x = pos.length ? pos[pos.length - 1].x : 0.5;
  const scale = layout.scale ?? 0.6;
  return (
    <AbsoluteFill>
      <CutVideo
        plan={plan}
        src={plan.video}
        transparent
        style={{
          transformOrigin: "50% 100%",
          transform: `translateX(${(x - 0.5) * 100}%) scale(${scale})`,
          // los brazos tocan el borde del cuadro: se difuminan los laterales para que no quede un corte recto
          // (layout.fadeRight === false: el borde derecho coincide con el de la pantalla y no hace falta)
          WebkitMaskImage: `linear-gradient(to right, ${layout.edgeLeft ? `transparent ${layout.edgeLeft[0] * 100}%, black ${layout.edgeLeft[1] * 100}%` : "transparent 1%, black 9%"}, ${layout.fadeRight === false ? "black 100%" : "black 91%, transparent 99%"})`,
        }}
      />
    </AbsoluteFill>
  );
};

// Último fotograma congelado durante plan.tail (cierre con el logo) para layouts sin recorte
const TailFreeze: React.FC<{ plan: Plan; style?: React.CSSProperties }> = ({ plan, style }) => {
  const { fps } = useVideoConfig();
  const total = plan.segments.reduce((a, s) => a + s.dur, 0);
  const last = plan.segments[plan.segments.length - 1];
  return (
    <Sequence from={sec(total, fps)} durationInFrames={sec(plan.tail ?? 0, fps)} layout="none">
      <Freeze frame={0}>
        <OffthreadVideo
          src={staticFile(plan.video)}
          trimBefore={Math.max(0, sec(last.src + last.dur, fps) - 3)}
          muted
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", ...style }}
        />
      </Freeze>
    </Sequence>
  );
};

// F12: persona grande anclada abajo; al final (plan.tail) queda congelada para el cierre
const MediaPresenter: React.FC<{ plan: Plan }> = ({ plan }) => {
  const { fps } = useVideoConfig();
  const layout = plan.layout as Extract<Plan["layout"], { type: "mediaGreen" }>;
  const total = plan.segments.reduce((a, s) => a + s.dur, 0);
  const style: React.CSSProperties = {
    transformOrigin: "50% 100%",
    transform: `translateX(${(layout.shiftX ?? 0) * 100}%) scale(${layout.scale ?? 1.15})`,
  };
  const last = plan.segments[plan.segments.length - 1];
  return (
    <AbsoluteFill>
      <CutVideo plan={plan} src={plan.video} transparent style={style} />
      {plan.tail ? (
        <Sequence from={sec(total, fps)} durationInFrames={sec(plan.tail, fps)} layout="none">
          <Freeze frame={0}>
            <OffthreadVideo
              src={staticFile(plan.video)}
              trimBefore={Math.max(0, sec(last.src + last.dur, fps) - 3)}
              transparent
              muted
              style={{ width: "100%", height: "100%", objectFit: "cover", ...style }}
            />
          </Freeze>
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};

// ---------- Composición principal ----------
export const Reel: React.FC<{ plan: Plan }> = ({ plan }) => {
  const { fps } = useVideoConfig();
  const subY = plan.subtitles.y ?? (plan.subtitles.style === "word" ? 0.78 : 0.66);
  const BACK = ["bg", "media", "split", "board"];
  const bgs = plan.overlays.filter((o) => BACK.includes(o.kind) || (o as { back?: boolean }).back);
  const rest = plan.overlays.filter((o) => !bgs.includes(o));
  const layout = plan.layout;

  const seq = (o: Overlay, i: number) => (
    <Sequence key={i} from={sec(o.from, fps)} durationInFrames={Math.max(1, sec(o.to - o.from, fps))}>
      {renderOverlay(o)}
    </Sequence>
  );

  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      {layout.type === "full" && (
        <AbsoluteFill>
          <CutVideo plan={plan} src={plan.video} />
        </AbsoluteFill>
      )}
      {layout.type === "sideBySide" && (
        <>
          <div style={{ position: "absolute", left: 0, top: 0, width: "50%", height: "100%", overflow: "hidden" }}>
            <CutVideo plan={plan} src={plan.video} />
          </div>
          <div style={{ position: "absolute", left: "50%", top: 0, width: "50%", height: "100%", overflow: "hidden" }}>
            <CutVideo plan={plan} src={layout.second} />
          </div>
        </>
      )}
      {(layout.type === "splitTop" || layout.type === "tierList") && (
        <div
          style={{
            position: "absolute",
            left: 0,
            top: layout.type === "tierList" ? "45%" : `${(layout.top ?? 0.5) * 100}%`,
            width: "100%",
            bottom: 0,
            overflow: "hidden",
          }}
        >
          <CutVideo plan={plan} src={plan.video} style={layout.type === "splitTop" && layout.focus ? { objectPosition: layout.focus } : undefined} />
          {layout.type === "splitTop" && plan.tail ? <TailFreeze plan={plan} style={layout.focus ? { objectPosition: layout.focus } : undefined} /> : null}
        </div>
      )}
      {layout.type === "tierList" && <TierBoard tiers={layout.tiers} />}

      {layout.type === "greenScreen" && layout.baseBg && (
        <Img src={staticFile(layout.baseBg)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }} />
      )}
      {layout.type === "infoGreen" && <PaperBg tint={layout.tint} />}
      {bgs.map(seq)}
      {layout.type === "infoGreen" && <InfoPresenter plan={plan} />}
      {layout.type === "greenScreen" && (
        <AbsoluteFill>
          <CutVideo
            plan={plan}
            src={plan.video}
            transparent
            style={{
              transformOrigin: "50% 100%",
              transform: `scale(${layout.scale ?? 1}) translateX(${(layout.shiftX ?? 0) * 100}%)`,
              WebkitMaskImage: layout.edge
                ? `linear-gradient(to right, transparent ${layout.edge[0] * 100 + 0.5}%, black ${layout.edge[0] * 100 + 7}%, black ${layout.edge[1] * 100 - 7}%, transparent ${layout.edge[1] * 100 - 0.5}%)`
                : undefined,
              filter: "drop-shadow(0 0 18px rgba(0,0,0,0.35))",
            }}
          />
        </AbsoluteFill>
      )}
      {layout.type === "mediaGreen" && <MediaPresenter plan={plan} />}
      {rest.map(seq)}

      {plan.subtitles.style === "word" && (
        <WordSubs
          words={plan.words}
          y={subY}
          font={plan.subtitles.font}
          size={plan.subtitles.size}
          x={plan.subtitles.x ?? (layout.type === "infoGreen" ? (layout.positions ?? 0.5) : 0.5)}
        />
      )}
      {plan.subtitles.style === "phrase" && <PhraseSubs words={plan.words} y={subY} maxWords={plan.subtitles.maxWords ?? 4} />}

      {(plan.sfx ?? []).map((s, i) => (
        <Sequence key={`sfx${i}`} from={sec(s.at, fps)} layout="none">
          <Audio src={staticFile(s.src)} volume={s.volume} />
        </Sequence>
      ))}
      {plan.music && <Audio src={staticFile(plan.music.src)} volume={plan.music.volume} trimBefore={sec(plan.music.startAt ?? 0, fps)} loop />}
    </AbsoluteFill>
  );
};
