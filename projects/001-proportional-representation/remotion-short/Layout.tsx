import React from "react";
import {
  AbsoluteFill,
  interpolate,
  OffthreadVideo,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { C, FPS, clamp, f } from "./lib";
import { o2n } from "./timemap";
import { Extruded3D } from "./Scenes";

type Mode = "gfx" | "full" | "splitB" | "splitT";

/** Layout timeline, authored in first-edit seconds (mapped with o2n) */
const RAW: [number, Mode][] = [
  [0, "full"],
  [1.9, "splitB"],
  [9.35, "full"],
  [10.2, "splitB"],
  [16.6, "gfx"],
  [21.2, "splitT"],
  [24.7, "gfx"],
  [29.6, "splitB"],
  [34.4, "full"],
  [35.4, "splitB"],
  [44.9, "gfx"],
  [48.6, "splitT"],
  [52.25, "gfx"],
  [55.65, "splitB"],
  [59.46, "gfx"],
  [63.87, "full"],
  [65.8, "splitB"],
  [69.85, "gfx"],
];
const LAYOUT = RAW.map(([t, m]) => [o2n(t), m] as [number, Mode]);

/** where the jump cuts are in the face track (new-edit seconds) */
const CUTS = [0, 5.987, 7.816, 8.966, 9.395, 15.881, 16.774, 17.682, 22.628, 24.419, 28.962, 30.909, 32.909, 34.159, 41.24, 48.439, 49.969, 51.7, 53.436, 55.376, 59.762, 64.577, 65.83, 70.291];

const SEAM = 1160; // splitB: graphics above, face below
const SEAM_T = 760; // splitT: face above, graphics below

type P = { gk: number; gty: number; gop: number; fy: number; fh: number; fop: number; posY: number; cap: number };
const PARAMS: Record<Mode, P> = {
  gfx: { gk: 1, gty: 0, gop: 1, fy: 1920, fh: 760, fop: 0, posY: 62, cap: 1455 },
  full: { gk: 1, gty: 0, gop: 0, fy: 0, fh: 1920, fop: 1, posY: 50, cap: 1455 },
  splitB: { gk: 0.78, gty: -87, gop: 1, fy: SEAM, fh: 1920 - SEAM, fop: 1, posY: 62, cap: SEAM - 82 },
  splitT: { gk: 0.78, gty: 815, gop: 1, fy: 0, fh: SEAM_T, fop: 1, posY: 62, cap: SEAM_T - 40 },
};

export const useLayout = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  let i = 0;
  for (let k = 0; k < LAYOUT.length; k++) if (t >= LAYOUT[k][0]) i = k;
  const cur = PARAMS[LAYOUT[i][1]];
  const prev = PARAMS[LAYOUT[Math.max(0, i - 1)][1]];
  const p = i === 0 ? 1 : spring({ frame: frame - f(LAYOUT[i][0]), fps, config: { damping: 18, stiffness: 170 } });
  const mix = (k: keyof P) => prev[k] + (cur[k] - prev[k]) * p;
  return {
    mode: LAYOUT[i][1],
    prevMode: LAYOUT[Math.max(0, i - 1)][1],
    p,
    gk: mix("gk"),
    gty: mix("gty"),
    gop: interpolate(p, [0, 1], [prev.gop, cur.gop], clamp),
    fy: mix("fy"),
    fh: mix("fh"),
    fop: interpolate(p, [0, 1], [prev.fop, cur.fop], clamp),
    posY: mix("posY"),
    cap: mix("cap"),
  };
};

export const GfxLayer: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const L = useLayout();
  return (
    <AbsoluteFill
      style={{
        transform: `translateY(${L.gty}px) scale(${L.gk})`,
        transformOrigin: "50% 0%",
        opacity: L.gop,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

export const FaceLayer: React.FC = () => {
  const L = useLayout();
  const frame = useCurrentFrame();
  const t = frame / FPS;
  let seg = 0;
  for (let k = 0; k < CUTS.length; k++) if (t >= CUTS[k]) seg = k;
  const jump = seg % 2 ? 1.09 : 1.0; // punch-in on alternate jump cuts
  const drift = interpolate(frame, [0, f(72)], [1, 1.06]);
  if (L.fop <= 0.001) return null;
  const fx = t > o2n(63.6) && t < o2n(65.9) ? 100 : 58; // follow you when you lean right
  const isSplitT = L.mode === "splitT" || (L.prevMode === "splitT" && L.p < 1);
  return (
    <>
      <div
        style={{
          position: "absolute",
          left: 0,
          top: L.fy,
          width: 1080,
          height: L.fh,
          overflow: "hidden",
          opacity: L.fop,
          background: "#000",
        }}
      >
        <OffthreadVideo
          src={staticFile("face.mp4")}
          muted
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            objectPosition: `${fx}% ${L.posY}%`,
            scale: String(jump * drift),
            transformOrigin: `${fx}% ${L.posY + 8}%`,
          }}
        />
        {/* soft inner shadow so the footage sits in the design */}
        <AbsoluteFill style={{ boxShadow: "inset 0 0 120px rgba(0,0,0,0.65)", pointerEvents: "none" }} />
      </div>
      {/* glowing seam */}
      {L.fh < 1900 && (
        <div
          style={{
            position: "absolute",
            left: 0,
            width: 1080,
            top: isSplitT ? L.fy + L.fh - 4 : L.fy - 4,
            height: 8,
            background: `linear-gradient(90deg, transparent, ${C.saffron}, ${C.gold}, ${C.saffron}, transparent)`,
            boxShadow: `0 0 30px ${C.saffron}`,
            opacity: L.fop,
          }}
        />
      )}
    </>
  );
};

/** Big 3D text stickers shown while you're full-screen */
const STICKERS: { a: number; b: number; text: string; color: string; side: string; size: number; top: number }[] = [
  { a: 0.1, b: 1.9, text: "2014", color: C.white, side: "#3A4256", size: 300, top: 170 },
  { a: 9.38, b: 10.2, text: "ZERO", color: C.red, side: "#5A0B17", size: 340, top: 150 },
  { a: 34.55, b: 35.4, text: "Not rare", color: C.red, side: "#5A0B17", size: 260, top: 170 },
  { a: 64.25, b: 65.8, text: "So tell me", color: C.saffron, side: "#7A3B00", size: 220, top: 190 },
];
export const Stickers: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return (
    <>
      {STICKERS.map((s) => {
        const a = o2n(s.a);
        const b = o2n(s.b);
        if (t < a || t > b) return null;
        const p = spring({ frame: frame - f(a), fps, config: { damping: 10, stiffness: 200 } });
        const out = interpolate(t, [b - 0.12, b], [0, 1], clamp);
        return (
          <div
            key={s.text}
            style={{
              position: "absolute",
              width: "100%",
              top: s.top,
              textAlign: "center",
              perspective: 1200,
              opacity: 1 - out,
            }}
          >
            <div
              style={{
                display: "inline-block",
                transformStyle: "preserve-3d",
                transform: `translateZ(${(1 - p) * -900}px) rotateY(${-14 + Math.sin(frame / 9) * 6}deg) rotateX(8deg)`,
                filter: "drop-shadow(0 20px 30px rgba(0,0,0,0.7))",
              }}
            >
              <Extruded3D text={s.text} size={s.size} color={s.color} side={s.side} layers={16} />
            </div>
          </div>
        );
      })}
    </>
  );
};
