import React from "react";
import {
  AbsoluteFill,
  Composition,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { CHUNKS } from "./captions";
import { BODY, C, FPS, SceneIn, clamp, f } from "./lib";
import { FPTP3D, Fix3D, NotRare3D, S1, S10, S11, S12, S13, S3, S5, S8, TellMe3D, Z0 } from "./Scenes";
import { o2n } from "./timemap";
import { FaceLayer, GfxLayer, Stickers, useLayout } from "./Layout";

const OLD_END = 72.4;
const END = 72.1;

type Shot = { a: number; b: number; el: (t0: number) => React.ReactNode };

const SHOTS: Shot[] = [
  { a: 0, b: 9.35, el: (t0) => <S1 t0={t0} /> },
  { a: 9.35, b: 10.2, el: (t0) => <Z0 t0={t0} /> },
  { a: 10.2, b: 21.2, el: (t0) => <S3 t0={t0} /> },
  { a: 21.2, b: 24.7, el: (t0) => <FPTP3D t0={t0} /> },
  { a: 24.7, b: 34.4, el: (t0) => <S5 t0={t0} /> },
  { a: 34.4, b: 35.4, el: (t0) => <NotRare3D t0={t0} /> },
  { a: 35.4, b: 48.6, el: (t0) => <S8 t0={t0} /> },
  { a: 48.6, b: 52.25, el: (t0) => <Fix3D t0={t0} /> },
  { a: 52.25, b: 55.65, el: (t0) => <S10 t0={t0} /> },
  { a: 55.65, b: 59.46, el: (t0) => <S11 t0={t0} /> },
  { a: 59.46, b: 63.87, el: (t0) => <S12 t0={t0} /> },
  { a: 63.87, b: 65.8, el: (t0) => <TellMe3D t0={t0} /> },
  { a: 65.8, b: OLD_END, el: (t0) => <S13 t0={t0} /> },
];

const SFX: { src: string; at: number; v: number }[] = [
  ...[9.35, 10.2, 21.2, 24.7, 34.4, 35.4, 48.6, 52.25, 55.65, 59.46, 63.87, 65.8].map((at) => ({ src: "whoosh.wav", at: at - 0.12, v: 0.28 })),
  { src: "vine-boom.wav", at: 0.1, v: 0.35 },
  { src: "ding.wav", at: 3.9, v: 0.25 },
  { src: "mouse-click.wav", at: 4.6, v: 0.5 },
  { src: "mouse-click.wav", at: 5.3, v: 0.5 },
  { src: "shutter-modern.wav", at: 7.68, v: 0.45 },
  { src: "vine-boom.wav", at: 9.4, v: 0.55 },
  { src: "mouse-click.wav", at: 12.68, v: 0.5 },
  { src: "ding.wav", at: 16.1, v: 0.3 },
  { src: "shutter-modern.wav", at: 19.06, v: 0.4 },
  { src: "switch.wav", at: 22.5, v: 0.4 },
  { src: "switch.wav", at: 22.95, v: 0.4 },
  { src: "switch.wav", at: 23.6, v: 0.4 },
  { src: "ding.wav", at: 28.14, v: 0.3 },
  { src: "mouse-click.wav", at: 29.62, v: 0.5 },
  { src: "whip.wav", at: 31.55, v: 0.35 },
  { src: "shutter-modern.wav", at: 33.96, v: 0.5 },
  { src: "switch.wav", at: 34.88, v: 0.4 },
  { src: "mouse-click.wav", at: 40.04, v: 0.5 },
  { src: "whip.wav", at: 42.1, v: 0.3 },
  { src: "shutter-modern.wav", at: 47.4, v: 0.5 },
  { src: "switch.wav", at: 49.9, v: 0.4 },
  { src: "switch.wav", at: 51.28, v: 0.4 },
  { src: "ding.wav", at: 54.4, v: 0.3 },
  { src: "mouse-click.wav", at: 55.75, v: 0.5 },
  { src: "mouse-click.wav", at: 56.05, v: 0.5 },
  { src: "mouse-click.wav", at: 56.8, v: 0.5 },
  { src: "page-turn.wav", at: 59.5, v: 0.4 },
  { src: "switch.wav", at: 61.36, v: 0.35 },
  { src: "switch.wav", at: 62.44, v: 0.35 },
  { src: "switch.wav", at: 63.3, v: 0.35 },
  { src: "vine-boom.wav", at: 70.0, v: 0.55 },
];

const Background: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 30%, #18213A 0%, ${C.bg} 65%)` }}>
      {/* 3D floor grid flying toward camera */}
      <div
        style={{
          position: "absolute",
          left: -800,
          right: -800,
          top: 1150,
          height: 1600,
          transform: "perspective(700px) rotateX(72deg)",
          transformOrigin: "50% 0%",
          backgroundImage:
            "linear-gradient(rgba(255,138,31,0.22) 2px, transparent 2px), linear-gradient(90deg, rgba(255,138,31,0.22) 2px, transparent 2px)",
          backgroundSize: "90px 90px",
          backgroundPosition: `0px ${(frame * 3) % 90}px`,
          maskImage: "linear-gradient(180deg, transparent 0%, black 35%, black 100%)",
          WebkitMaskImage: "linear-gradient(180deg, transparent 0%, black 35%, black 100%)",
        }}
      />
      {/* ceiling grid */}
      <div
        style={{
          position: "absolute",
          left: -800,
          right: -800,
          bottom: 1300,
          height: 1400,
          transform: "perspective(700px) rotateX(-72deg)",
          transformOrigin: "50% 100%",
          backgroundImage:
            "linear-gradient(rgba(47,123,255,0.12) 2px, transparent 2px), linear-gradient(90deg, rgba(47,123,255,0.12) 2px, transparent 2px)",
          backgroundSize: "90px 90px",
          backgroundPosition: `0px ${-(frame * 3) % 90}px`,
          maskImage: "linear-gradient(0deg, transparent 0%, black 40%, black 100%)",
          WebkitMaskImage: "linear-gradient(0deg, transparent 0%, black 40%, black 100%)",
        }}
      />
    </AbsoluteFill>
  );
};

const Vignette: React.FC = () => (
  <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 50%, transparent 55%, rgba(0,0,0,0.55) 100%)", pointerEvents: "none" }} />
);

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const L = useLayout();
  if (t > o2n(59.4) && t < o2n(63.9)) return null; // quote scene shows the words itself
  let idx = -1;
  for (let i = 0; i < CHUNKS.length; i++) {
    const start = CHUNKS[i][0].s - 0.05;
    const next = i + 1 < CHUNKS.length ? CHUNKS[i + 1][0].s - 0.05 : CHUNKS[i][CHUNKS[i].length - 1].e + 0.6;
    if (t >= start && t < next) idx = i;
  }
  if (idx < 0) return null;
  const chunk = CHUNKS[idx];
  const inF = f(chunk[0].s - 0.05);
  const pop = spring({ frame: frame - inF, fps, config: { damping: 14, stiffness: 260 } });
  return (
    <div
      style={{
        position: "absolute",
        width: "100%",
        top: L.cap,
        display: "flex",
        justifyContent: "center",
        flexWrap: "wrap",
        gap: "0 22px",
        padding: "0 60px",
        boxSizing: "border-box",
        scale: String(interpolate(pop, [0, 1], [0.85, 1])),
      }}
    >
      {chunk.map((w, i) => {
        const active = t >= w.s - 0.03 && (i === chunk.length - 1 || t < chunk[i + 1].s - 0.03);
        const said = t >= w.s - 0.03;
        return (
          <span
            key={i}
            style={{
              fontFamily: BODY,
              fontWeight: 900,
              fontSize: 76,
              textTransform: "uppercase",
              color: active ? C.gold : C.white,
              opacity: said ? 1 : 0.55,
              WebkitTextStroke: "3px #000",
              paintOrder: "stroke fill",
              textShadow: "0 6px 0 #000, 0 0 30px rgba(0,0,0,.8)",
              scale: active ? "1.1" : "1",
              display: "inline-block",
            }}
          >
            {w.w}
          </span>
        );
      })}
    </div>
  );
};

const Progress: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <div style={{ position: "absolute", left: 0, top: 0, height: 10, width: `${interpolate(frame, [0, durationInFrames], [0, 100], clamp)}%`, background: C.saffron, boxShadow: `0 0 20px ${C.saffron}` }} />
  );
};

export const Short: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: C.bg }}>
    <Background />
    <GfxLayer>
    {SHOTS.map((s, k) => {
      const a = o2n(s.a);
      const b = k === SHOTS.length - 1 ? END : o2n(s.b);
      const dur = f(b) - f(a);
      return (
        <Sequence key={s.a} from={f(a)} durationInFrames={dur} name={`Shot ${a.toFixed(1)}s`}>
          <SceneIn dur={dur} exit={k < SHOTS.length - 1} seed={k}>
            {s.el(a)}
          </SceneIn>
        </Sequence>
      );
    })}
    </GfxLayer>
    <FaceLayer />
    <Stickers />
    <Vignette />
    <Captions />
    <Progress />
    <Audio src={staticFile("vo2.wav")} />
    {SFX.map((s, i) => (
      <Sequence key={i} from={Math.max(0, f(o2n(s.at)))} layout="none">
        <Audio src={staticFile(s.src)} volume={s.v} />
      </Sequence>
    ))}
  </AbsoluteFill>
);

export const MyComposition = () => (
  <Composition id="Short" component={Short} durationInFrames={f(END)} fps={FPS} width={1080} height={1920} />
);
