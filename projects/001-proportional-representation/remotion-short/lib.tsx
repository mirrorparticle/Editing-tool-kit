import React from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

export const DISPLAY = "Anton";
export const BODY = "Inter";
loadFont({ family: "Anton", url: staticFile("fonts/anton-latin-400-normal.woff2"), weight: "400" });
for (const w of ["500", "700", "800", "900"]) {
  loadFont({ family: "Inter", url: staticFile(`fonts/inter-latin-${w}-normal.woff2`), weight: w });
}

export const FPS = 30;
export const f = (s: number) => Math.round(s * FPS);

export const C = {
  bg: "#07090F",
  bg2: "#111726",
  white: "#F5F7FA",
  dim: "#8A93A6",
  grey: "#2A3140",
  saffron: "#FF8A1F",
  blue: "#2F7BFF",
  red: "#FF3B4E",
  teal: "#1FE0A8",
  gold: "#FFC83D",
};

export const EASE = Easing.bezier(0.16, 1, 0.3, 1);
export const clamp = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

/** 0→1 eased progress between two local seconds */
export const prog = (frame: number, a: number, b: number, easing = EASE) =>
  interpolate(frame, [f(a), f(b)], [0, 1], { ...clamp, easing });

export const usePop = (atSec: number, damping = 11) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({
    frame: frame - f(atSec),
    fps,
    config: { damping, stiffness: 190, mass: 0.7 },
  });
};

/** Extruded 3D text: stacked shadows */
export const ext = (color: string, depth = 10, glow?: string) =>
  Array.from({ length: depth }, (_, i) => `${i + 1}px ${i + 1}px 0 ${color}`).join(", ") +
  `, ${depth + 4}px ${depth + 10}px 24px rgba(0,0,0,0.6)` +
  (glow ? `, 0 0 70px ${glow}` : "");

/** Scene entrance: 3D swing-in, gentle camera sway, quick exit */
export const SceneIn: React.FC<{
  children: React.ReactNode;
  dur: number;
  exit?: boolean;
  seed?: number;
}> = ({ children, dur, exit = true, seed = 1 }) => {
  const frame = useCurrentFrame();
  const inP = interpolate(frame, [0, 9], [0, 1], { ...clamp, easing: EASE });
  const outP = exit ? interpolate(frame, [dur - 5, dur], [0, 1], { ...clamp }) : 0;
  const dir = seed % 2 ? 1 : -1;
  const swayY = Math.sin((frame + seed * 40) / 38) * 2.2;
  const swayX = Math.cos((frame + seed * 25) / 45) * 1.6;
  return (
    <AbsoluteFill style={{ perspective: 1700, perspectiveOrigin: "50% 45%" }}>
      <AbsoluteFill
        style={{
          transformStyle: "preserve-3d",
          transform: `translateZ(${(1 - inP) * -420 + outP * 260}px) rotateY(${(1 - inP) * 32 * dir + swayY - outP * 18 * dir}deg) rotateX(${swayX + (1 - inP) * 8}deg)`,
          filter: `blur(${(1 - inP) * 10 + outP * 8}px)`,
          opacity: Math.min(1, inP * 1.4) * (1 - outP * 0.7),
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Label: React.FC<{
  children: React.ReactNode;
  color?: string;
  size?: number;
  style?: React.CSSProperties;
}> = ({ children, color = C.dim, size = 34, style }) => (
  <div
    style={{
      fontFamily: BODY,
      fontWeight: 800,
      fontSize: size,
      letterSpacing: 4,
      textTransform: "uppercase",
      color,
      ...style,
    }}
  >
    {children}
  </div>
);

export const Big: React.FC<{
  children: React.ReactNode;
  color?: string;
  size?: number;
  style?: React.CSSProperties;
}> = ({ children, color = C.white, size = 200, style }) => (
  <div
    style={{
      fontFamily: DISPLAY,
      fontSize: size,
      lineHeight: 0.95,
      color,
      textTransform: "uppercase",
      ...style,
    }}
  >
    {children}
  </div>
);

export const SourceTag: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      position: "absolute",
      right: 40,
      top: 34,
      fontFamily: BODY,
      fontWeight: 600,
      fontSize: 24,
      color: "rgba(245,247,250,0.45)",
    }}
  >
    Source: {text}
  </div>
);

export const fmtIN = (n: number) => Math.round(n).toLocaleString("en-IN");

/** Seat positions of a 543-seat hemicycle, ordered left → right */
export const hemicycle = (n = 543, rows = 13, r0 = 150, r1 = 470) => {
  const radii = Array.from(
    { length: rows },
    (_, i) => r0 + ((r1 - r0) * i) / (rows - 1),
  );
  const sum = radii.reduce((a, b) => a + b, 0);
  const counts = radii.map((r) => Math.round((n * r) / sum));
  counts[rows - 1] += n - counts.reduce((a, b) => a + b, 0);
  const seats: { x: number; y: number; a: number }[] = [];
  radii.forEach((r, i) => {
    const k = counts[i];
    for (let j = 0; j < k; j++) {
      const a = Math.PI - (j / (k - 1)) * Math.PI;
      seats.push({ x: Math.cos(a) * r, y: -Math.sin(a) * r, a });
    }
  });
  return seats.sort((p, q) => q.a - p.a);
};
