import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  OffthreadVideo,
  random,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {
  BODY,
  Big,
  C,
  DISPLAY,
  EASE,
  FPS,
  Label,
  SourceTag,
  ext,
  clamp,
  f,
  fmtIN,
  hemicycle,
  prog,
} from "./lib";
import { n2o } from "./timemap";

/** global frame inside a Sequence that starts at t0 seconds */
const useG = (t0: number) => n2o((useCurrentFrame() + f(t0)) / FPS) * FPS;
const sp = (g: number, at: number, fps: number, damping = 11) =>
  spring({
    frame: g - f(at),
    fps,
    config: { damping, stiffness: 190, mass: 0.7 },
  });

const SEATS = hemicycle();

const Hemicycle: React.FC<{
  colorAt: (i: number) => string;
  appear: number; // 0..1 sweep-in
  cx?: number;
  cy?: number;
  r?: number;
  tilt?: number;
}> = ({ colorAt, appear, cx = 540, cy = 1100, r = 9.5, tilt = 40 }) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        transform: `perspective(1300px) rotateX(${tilt}deg) rotateZ(${Math.sin(frame / 50) * 3}deg)`,
        transformOrigin: `${cx}px ${cy}px`,
      }}
    >
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        <ellipse cx={cx} cy={cy + 10} rx={520 * appear} ry={40 * appear} fill="rgba(0,0,0,0.35)" />
        {SEATS.map((st, i) => {
          const t = i / SEATS.length;
          const v = interpolate(appear, [t * 0.8, t * 0.8 + 0.2], [0, 1], clamp);
          const col = colorAt(i);
          return (
            <g key={i}>
              <circle cx={cx + st.x} cy={cy + st.y + 5} r={r * v} fill="rgba(0,0,0,0.55)" />
              <circle cx={cx + st.x} cy={cy + st.y} r={r * v} fill={col} />
              <circle cx={cx + st.x - r * 0.3} cy={cy + st.y - r * 0.35} r={r * 0.35 * v} fill="rgba(255,255,255,0.35)" />
            </g>
          );
        })}
      </svg>
    </div>
  );
};

/* ───────────── S1: 2014 · 2.3 crore votes · zero MPs ───────────── */
export const S1: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const yearPop = sp(g, 0.1, fps, 9);
  const toTop = prog(g, 1.8, 2.3);
  const count = interpolate(g, [f(1.96), f(3.9)], [0, 22946182], {
    ...clamp,
    easing: EASE,
  });
  const countIn = sp(g, 1.9, fps);
  const onePop = sp(g, 4.6, fps);
  const bspPop = sp(g, 5.3, fps, 9);
  const up = prog(g, 5.8, 6.4);
  const hemi = prog(g, 5.9, 7.0);
  const zero = sp(g, 7.68, fps, 7);
  const shake =
    g > f(7.68) && g < f(8.1) ? Math.sin(g * 2.7) * 14 * (1 - (g - f(7.68)) / 12) : 0;
  const crowd = prog(g, 1.9, 4.0);
  return (
    <AbsoluteFill style={{ translate: `${shake}px 0px` }}>
      {/* crowd dots */}
      <svg width={1080} height={1920} style={{ position: "absolute", opacity: (1 - up) * 0.55 }}>
        {Array.from({ length: 360 }).map((_, i) => {
          const x = (i % 18) * 62 + 9;
          const y = Math.floor(i / 18) * 62 + 300;
          const on = random(`c${i}`) < crowd;
          return <circle key={i} cx={x} cy={y} r={on ? 7 : 3} fill={on ? C.blue : C.grey} opacity={on ? 0.9 : 0.5} />;
        })}
      </svg>
      {/* Year */}
      <div
        style={{
          position: "absolute",
          width: "100%",
          top: interpolate(toTop, [0, 1], [640, 190]),
          textAlign: "center",
          scale: String(yearPop * interpolate(toTop, [0, 1], [1, 0.42])),
          transformOrigin: "50% 0%",
        }}
      >
        <Label size={40} color={C.saffron} style={{ marginBottom: 10 }}>
          Lok Sabha Election
        </Label>
        <Big size={380}>2014</Big>
      </div>
      {/* Counter block */}
      <div
        style={{
          position: "absolute",
          width: "100%",
          top: 640,
          textAlign: "center",
          opacity: countIn,
          scale: String(interpolate(countIn, [0, 1], [0.7, 1]) * interpolate(up, [0, 1], [1, 0.62])),
          translate: `0px ${interpolate(up, [0, 1], [0, -250])}px`,
        }}
      >
        <Big size={170} color={C.white} style={{ fontVariantNumeric: "tabular-nums", textShadow: ext("#2B3245", 10) }}>
          {fmtIN(count)}
        </Big>
        <Label size={46} color={C.white} style={{ marginTop: 18 }}>
          Indians voted for
        </Label>
        <div style={{ display: "flex", justifyContent: "center", gap: 24, marginTop: 22, alignItems: "center" }}>
          <div style={{ scale: String(onePop), fontFamily: DISPLAY, fontSize: 96, color: C.white }}>ONE PARTY</div>
          <div
            style={{
              scale: String(bspPop),
              background: C.blue,
              color: C.white,
              fontFamily: BODY,
              fontWeight: 900,
              fontSize: 60,
              padding: "6px 26px",
              borderRadius: 18,
              boxShadow: `0 0 50px ${C.blue}`,
            }}
          >
            BSP
          </div>
        </div>
      </div>
      {/* Hemicycle: zero MPs */}
      <div style={{ opacity: hemi > 0 ? 1 : 0 }}>
        <Hemicycle
          appear={hemi}
          cy={1300}
          colorAt={() => (zero > 0.05 && g < f(8.3) ? C.red : "#3B4456")}
        />
        <div style={{ position: "absolute", width: "100%", top: 720, textAlign: "center" }}>
          <Label size={38} color={C.dim} style={{ opacity: prog(g, 6.9, 7.3), marginBottom: 150 }}>
            Their MPs in Parliament
          </Label>
          <Big
            size={330}
            color={C.red}
            style={{
              scale: String(interpolate(zero, [0, 1], [3, 1])),
              opacity: Math.min(1, zero * 2),
              textShadow: ext("#6E0E1C", 14, C.red),
            }}
          >
            0
          </Big>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ───────────── Face scenes (cut-out over designed background) ───────────── */
export const Face: React.FC<{
  t0: number;
  dur: number;
  behind: React.ReactNode;
  glow?: string;
  zoom?: [number, number];
}> = ({ t0, dur, behind, glow = C.saffron, zoom = [1, 1.07] }) => {
  const frame = useCurrentFrame();
  const punch = interpolate(frame, [0, 5], [1.12, 1], { ...clamp, easing: EASE });
  const z = interpolate(frame, [0, f(dur)], zoom, clamp);
  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 42%, ${glow}55 0%, ${glow}18 28%, transparent 60%)`,
        }}
      />
      {behind}
      <AbsoluteFill style={{ scale: String(punch * z), transformOrigin: "50% 45%" }}>
        <OffthreadVideo
          src={staticFile("me3.webm")}
          transparent
          muted
          trimBefore={f(t0)}
          style={{
            position: "absolute",
            width: 1450,
            height: 1566,
            left: -300,
            top: 360,
            filter: `drop-shadow(0 0 28px ${glow}88) drop-shadow(0 30px 40px rgba(0,0,0,0.6))`,
          }}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const BehindText: React.FC<{
  lines: { t: string; c: string; at: number }[];
  t0: number;
  size?: number;
  top?: number;
}> = ({ lines, t0, size = 230, top = 230 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  return (
    <div style={{ position: "absolute", width: "100%", top, textAlign: "center" }}>
      {lines.map((l, i) => {
        const p = sp(g, l.at, fps, 10);
        return (
          <div
            key={i}
            style={{
              fontFamily: DISPLAY,
              fontSize: size,
              lineHeight: 0.92,
              color: l.c,
              textTransform: "uppercase",
              opacity: Math.min(1, p * 1.5),
              scale: String(interpolate(p, [0, 1], [1.6, 1])),
              textShadow: `0 0 80px ${l.c}66`,
            }}
          >
            {l.t}
          </div>
        );
      })}
    </div>
  );
};

/* ───────────── S3: 31% votes → full majority ───────────── */
export const S3: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const fill = interpolate(g, [f(14.9), f(16.6)], [0, 282], { ...clamp, easing: EASE });
  const appear = prog(g, 10.2, 11.2);
  const votePop = sp(g, 12.68, fps);
  const majLine = prog(g, 15.9, 16.3);
  const majStamp = sp(g, 16.1, fps, 8);
  const govt = sp(g, 19.06, fps, 8);
  const bars = prog(g, 13.4, 14.2);
  const seatBar = prog(g, 16.1, 16.9);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", width: "100%", top: 180, textAlign: "center", opacity: prog(g, 10.9, 11.4) }}>
        <Label size={40} color={C.dim}>Same election · 2014</Label>
      </div>
      {/* vote pill */}
      <div style={{ position: "absolute", width: "100%", top: 270, textAlign: "center", scale: String(votePop) }}>
        <Big size={210} color={C.saffron} style={{ textShadow: ext("#7A3B00", 10, C.saffron + "66") }}>
          31% <span style={{ fontSize: 110, color: C.white }}>of votes</span>
        </Big>
      </div>
      <Hemicycle
        appear={appear}
        cy={1100}
        colorAt={(i) => (i < fill ? C.saffron : "#3B4456")}
      />
      {/* majority marker */}
      <div
        style={{
          position: "absolute",
          left: 538,
          top: 600,
          width: 4,
          height: 520 * majLine,
          background: `repeating-linear-gradient(${C.white} 0 12px, transparent 12px 22px)`,
        }}
      />
      <div style={{ position: "absolute", width: "100%", top: 990, textAlign: "center" }}>
        <Big size={150} color={C.white} style={{ fontVariantNumeric: "tabular-nums", opacity: fill > 0 ? 1 : 0, textShadow: ext("#2B3245", 8) }}>
          {Math.round(fill)}
        </Big>
        <Label size={32} style={{ opacity: fill > 0 ? 1 : 0 }}>seats of 543</Label>
      </div>
      <div
        style={{
          position: "absolute",
          left: 120,
          top: 560,
          rotate: "-8deg",
          scale: String(majStamp),
          border: `8px solid ${C.gold}`,
          color: C.gold,
          fontFamily: DISPLAY,
          fontSize: 82,
          padding: "4px 28px",
          borderRadius: 14,
        }}
      >
        FULL MAJORITY
      </div>
      {/* votes vs seats bars */}
      <div style={{ position: "absolute", left: 90, right: 90, top: 1200, opacity: bars }}>
        {[
          { k: "VOTES", v: 31, p: bars, c: C.saffron },
          { k: "SEATS", v: 52, p: seatBar, c: C.gold },
        ].map((b) => (
          <div key={b.k} style={{ display: "flex", alignItems: "center", gap: 20, marginBottom: 22 }}>
            <div style={{ width: 170, fontFamily: BODY, fontWeight: 900, fontSize: 38, color: C.dim }}>{b.k}</div>
            <div style={{ flex: 1, height: 64, background: "#1A2030", borderRadius: 12, overflow: "hidden" }}>
              <div style={{ width: `${b.v * b.p}%`, height: "100%", background: b.c, borderRadius: 12 }} />
            </div>
            <div style={{ width: 150, fontFamily: DISPLAY, fontSize: 64, color: b.c, textAlign: "right" }}>
              {Math.round(b.v * b.p)}%
            </div>
          </div>
        ))}
      </div>
      {/* formed government */}
      <div style={{ position: "absolute", width: "100%", top: 820, textAlign: "center", scale: String(govt), opacity: Math.min(1, govt * 2) }}>
        <div
          style={{
            display: "inline-block",
            background: C.saffron,
            color: C.bg,
            fontFamily: DISPLAY,
            fontSize: 92,
            padding: "8px 40px",
            borderRadius: 18,
            boxShadow: `0 20px 80px ${C.saffron}aa`,
          }}
        >
          ✓ FORMED THE GOVT
        </div>
      </div>
      <SourceTag text="Election Commission of India" />
    </AbsoluteFill>
  );
};

/* ───────────── S5: bar race, 35% wins, 65% elect nobody ───────────── */
const CANDS = [
  { k: "A", v: 35, c: C.saffron },
  { k: "B", v: 25, c: C.blue },
  { k: "C", v: 20, c: C.teal },
  { k: "D", v: 12, c: "#A970FF" },
  { k: "E", v: 8, c: "#FF5FA2" },
];
export const S5: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const grow = prog(g, 25.9, 28.0);
  const win = sp(g, 28.14, fps, 8);
  const pct35 = sp(g, 29.62, fps, 8);
  const greyOut = prog(g, 30.8, 31.3);
  const bracket = sp(g, 31.6, fps, 9);
  const stamp = sp(g, 33.96, fps, 7);
  const fall = prog(g, 34.05, 34.4);
  const maxW = 680;
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ transform: `perspective(1600px) rotateY(${-12 + Math.sin(frame / 40) * 3}deg) rotateX(7deg)`, transformOrigin: "40% 50%" }}>
      <div style={{ position: "absolute", width: "100%", top: 200, textAlign: "center", opacity: prog(g, 24.8, 25.4) }}>
        <Label size={40} color={C.dim}>One constituency · 5 candidates</Label>
        <Big size={120} style={{ marginTop: 12 }}>Most votes wins</Big>
      </div>
      {/* finish line */}
      <div
        style={{
          position: "absolute",
          left: 170 + (maxW * 35) / 35 + 6,
          top: 520,
          width: 10,
          height: 860,
          background: `repeating-linear-gradient(${C.white} 0 20px, ${C.bg} 20px 40px)`,
          opacity: prog(g, 25.3, 25.8) * 0.6,
        }}
      />
      {CANDS.map((c, i) => {
        const isA = i === 0;
        const speed = [1, 1.15, 1.05, 1.08, 1.12][i];
        const p = Math.min(1, grow * speed);
        const w = (maxW * c.v * p) / 35;
        const col = isA ? c.c : interpolate(greyOut, [0, 1], [0, 1]) > 0.5 ? "#3B4456" : c.c;
        const y = 560 + i * 165;
        const drop = isA ? 0 : fall;
        return (
          <div
            key={c.k}
            style={{
              position: "absolute",
              left: 60,
              top: y,
              display: "flex",
              alignItems: "center",
              gap: 20,
              translate: `0px ${drop * 900 * (1 + i * 0.2)}px`,
              rotate: `${drop * (i % 2 ? 14 : -12)}deg`,
              opacity: 1 - drop,
            }}
          >
            <div
              style={{
                width: 90,
                height: 90,
                borderRadius: 45,
                background: col,
                fontFamily: DISPLAY,
                fontSize: 58,
                color: C.bg,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              {c.k}
            </div>
            <div
              style={{
                width: w,
                height: 100,
                background: col,
                borderRadius: 14,
                backgroundImage: "linear-gradient(180deg, rgba(255,255,255,0.35) 0%, rgba(255,255,255,0) 45%, rgba(0,0,0,0.25) 100%)",
                boxShadow: `0 14px 0 rgba(0,0,0,0.45), 10px 14px 0 rgba(0,0,0,0.35)${isA && win > 0 ? `, 0 0 ${60 * win}px ${C.gold}` : ""}`,
              }}
            />
            <div style={{ fontFamily: DISPLAY, fontSize: 64, color: col }}>{Math.round(c.v * p)}%</div>
          </div>
        );
      })}
      {/* crown */}
      <div style={{ position: "absolute", left: 66, top: 450, fontSize: 90, scale: String(win), rotate: "-14deg" }}>👑</div>
      {/* winner tag */}
      <div
        style={{
          position: "absolute",
          left: 580,
          top: 420,
          scale: String(pct35),
          background: C.gold,
          color: C.bg,
          fontFamily: DISPLAY,
          fontSize: 70,
          padding: "4px 26px",
          borderRadius: 14,
        }}
      >
        WINS WITH 35%
      </div>
      {/* 65% bracket */}
      <div
        style={{
          position: "absolute",
          right: 40,
          top: 735,
          height: 640,
          width: 26,
          borderTop: `8px solid ${C.red}`,
          borderBottom: `8px solid ${C.red}`,
          borderRight: `8px solid ${C.red}`,
          opacity: bracket * (1 - fall),
          scale: `1 ${bracket}`,
        }}
      />
      <div
        style={{
          position: "absolute",
          right: 70,
          top: 1000,
          textAlign: "right",
          scale: String(bracket),
          opacity: 1 - fall * 0.7,
        }}
      >
        <Big size={130} color={C.red} style={{ textShadow: `0 0 60px ${C.red}88` }}>65%</Big>
        <Label size={30} color={C.white}>voted against</Label>
      </div>
      {/* stamp */}
      <div style={{ position: "absolute", width: "100%", top: 1030, textAlign: "center" }}>
        <div
          style={{
            display: "inline-block",
            scale: String(interpolate(stamp, [0, 1], [2.4, 1])),
            opacity: Math.min(1, stamp * 3),
            rotate: "-7deg",
            border: `10px solid ${C.red}`,
            color: C.red,
            background: "rgba(7,9,15,0.85)",
            fontFamily: DISPLAY,
            fontSize: 128,
            padding: "0px 40px",
            borderRadius: 16,
          }}
        >
          ELECT NOBODY
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ───────────── S8: 331 of 543 MPs won with < 50% ───────────── */
export const S8: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const appear = prog(g, 35.5, 36.6);
  const red = interpolate(g, [f(38.24), f(41.0)], [0, 331], { ...clamp, easing: EASE });
  const ofPop = sp(g, 40.04, fps);
  const banner = sp(g, 42.14, fps, 9);
  const toPie = prog(g, 44.9, 45.5);
  const pie = prog(g, 45.2, 46.6);
  const stamp = sp(g, 47.4, fps, 7);
  const cols = 23;
  // wave order: by distance from top-left
  const order = Array.from({ length: 543 }, (_, i) => i)
    .map((i) => ({ i, d: (i % cols) + Math.floor(i / cols) + random(`o${i}`) * 4 }))
    .sort((a, b) => a.d - b.d)
    .map((o, rank) => ({ ...o, rank }))
    .sort((a, b) => a.i - b.i);
  const R = 300;
  const circ = 2 * Math.PI * R;
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", width: "100%", top: 170, textAlign: "center" }}>
        <Label size={40} color={C.saffron} style={{ opacity: prog(g, 35.5, 36) }}>Lok Sabha 2014</Label>
        <div style={{ opacity: 1 - toPie }}>
          <Big size={230} color={C.red} style={{ fontVariantNumeric: "tabular-nums", textShadow: ext("#6E0E1C", 12, C.red + "66"), opacity: red > 0 ? 1 : 0.15 }}>
            {Math.round(red)}
            <span style={{ fontSize: 110, color: C.white, opacity: ofPop }}> / 543 MPs</span>
          </Big>
        </div>
      </div>
      {/* grid */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          opacity: 1 - toPie,
          scale: String(1 - toPie * 0.3),
          transform: `perspective(1400px) rotateX(${26 + Math.sin(g / 45) * 3}deg) rotateZ(${Math.sin(g / 60) * 2}deg)`,
          transformOrigin: "540px 1000px",
        }}
      >
        <svg width={1080} height={1920}>
          {order.map(({ i, rank }) => {
            const x = 100 + (i % cols) * 40;
            const y = 520 + Math.floor(i / cols) * 40;
            const v = interpolate(appear, [(i / 543) * 0.7, (i / 543) * 0.7 + 0.3], [0, 1], clamp);
            const isRed = rank < red;
            return (
              <g key={i}>
                <circle cx={x} cy={y + 5} r={(isRed ? 15 : 12) * v} fill="rgba(0,0,0,0.5)" />
                <circle cx={x} cy={isRed ? y - 4 : y} r={isRed ? 15 * v : 12 * v} fill={isRed ? C.red : "#3B4456"} />
              </g>
            );
          })}
        </svg>
      </div>
      <div style={{ position: "absolute", width: "100%", top: 1290, textAlign: "center", scale: String(banner), opacity: 1 - toPie }}>
        <div style={{ display: "inline-block", background: C.red, color: C.white, fontFamily: DISPLAY, fontSize: 84, padding: "6px 34px", borderRadius: 16 }}>
          WON WITH &lt; 50% OF VOTES
        </div>
      </div>
      {/* pie: their own seat */}
      <div style={{ position: "absolute", inset: 0, opacity: toPie }}>
        <div style={{ position: "absolute", width: "100%", top: 260, textAlign: "center" }}>
          <Label size={40} color={C.dim}>In their own seat</Label>
          <Big size={130} style={{ marginTop: 10 }}>Most voters said no</Big>
        </div>
        <svg width={1080} height={1920} style={{ position: "absolute" }}>
          <g transform="translate(540 930) rotate(-90)">
            <circle r={R} fill="none" stroke="#3B4456" strokeWidth={150} />
            <circle
              r={R}
              fill="none"
              stroke={C.red}
              strokeWidth={150}
              strokeDasharray={`${circ * 0.55 * pie} ${circ}`}
            />
          </g>
        </svg>
        <div style={{ position: "absolute", width: "100%", top: 860, textAlign: "center" }}>
          <Big size={150} color={C.red}>&gt;50%</Big>
        </div>
        <div style={{ position: "absolute", width: "100%", top: 1300, textAlign: "center", scale: String(stamp) }}>
          <div style={{ display: "inline-block", border: `9px solid ${C.red}`, color: C.red, rotate: "-6deg", fontFamily: DISPLAY, fontSize: 100, padding: "0 34px", borderRadius: 16, background: "rgba(7,9,15,.9)" }}>
            DID NOT WANT THEM
          </div>
        </div>
      </div>
      <SourceTag text="ADR, Lok Sabha 2014 analysis" />
    </AbsoluteFill>
  );
};

/* ───────────── S10: 30% votes = 30% seats ───────────── */
const Donut: React.FC<{ p: number; label: string; x: number }> = ({ p, label, x }) => {
  const R = 150;
  const circ = 2 * Math.PI * R;
  const frame = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: x - 200, top: 620, width: 400, textAlign: "center" }}>
      <svg width={400} height={400} style={{ overflow: "visible", transform: `perspective(1000px) rotateX(38deg) rotateY(${Math.sin(frame / 30) * 8}deg)` }}>
        {Array.from({ length: 10 }).map((_, k) => (
          <g key={k} transform={`translate(200 ${210 + (10 - k) * 3}) rotate(-90)`}>
            <circle r={R} fill="none" stroke="#0E131E" strokeWidth={70} />
            <circle r={R} fill="none" stroke="#0E8F6B" strokeWidth={70} strokeDasharray={`${circ * 0.3 * p} ${circ}`} />
          </g>
        ))}
        <g transform="translate(200 200) rotate(-90)">
          <circle r={R} fill="none" stroke="#1E2534" strokeWidth={70} />
          <circle r={R} fill="none" stroke={C.teal} strokeWidth={70} strokeDasharray={`${circ * 0.3 * p} ${circ}`} />
        </g>
        <text x={200} y={235} textAnchor="middle" fontFamily={DISPLAY} fontSize={100} fill={C.white}>
          {Math.round(30 * p)}%
        </text>
      </svg>
      <Label size={46} color={C.white} style={{ marginTop: 10 }}>{label}</Label>
    </div>
  );
};
export const S10: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const eq = sp(g, 54.4, fps, 8);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", width: "100%", top: 240, textAlign: "center" }}>
        <Label size={40} color={C.teal}>Proportional representation</Label>
        <Big size={130} style={{ marginTop: 12 }}>Votes = Seats</Big>
      </div>
      <Donut p={prog(g, 52.75, 53.7)} label="of the votes" x={265} />
      <Donut p={prog(g, 54.3, 55.2)} label="of the seats" x={815} />
      <div style={{ position: "absolute", width: "100%", textAlign: "center", top: 700, scale: String(eq), fontFamily: DISPLAY, fontSize: 160, color: C.teal }}>=</div>
      <div style={{ position: "absolute", width: "100%", top: 1240, textAlign: "center", opacity: prog(g, 54.9, 55.4) }}>
        <Label size={36} color={C.dim}>Nobody's vote is thrown away</Label>
      </div>
    </AbsoluteFill>
  );
};

/* ───────────── S11: Germany, New Zealand, Nepal ───────────── */
export const S11: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const list = [
    { n: "Germany", e: "🇩🇪", at: 55.75 },
    { n: "New Zealand", e: "🇳🇿", at: 56.05 },
    { n: "Nepal", e: "🇳🇵", at: 56.8 },
  ];
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", width: "100%", top: 240, textAlign: "center", opacity: prog(g, 55.6, 56) }}>
        <Label size={40} color={C.teal}>Already using it</Label>
      </div>
      {list.map((c, i) => {
        const p = sp(g, c.at, fps, 9);
        return (
          <div
            key={c.n}
            style={{
              position: "absolute",
              left: 110,
              right: 110,
              top: 400 + i * 300,
              height: 250,
              background: "linear-gradient(90deg,#141B2B,#0D1220)",
              border: `3px solid ${C.teal}55`,
              borderRadius: 30,
              display: "flex",
              alignItems: "center",
              gap: 40,
              padding: "0 50px",
              scale: String(0.6 + 0.4 * p),
              opacity: Math.min(1, p * 1.5),
              transform: `perspective(1200px) rotateY(${(1 - p) * (i % 2 ? -100 : 100)}deg)`,
              boxShadow: `0 20px 60px rgba(0,0,0,.5)`,
            }}
          >
            <div style={{ fontSize: 150 }}>{c.e}</div>
            <Big size={100}>{c.n}</Big>
            <div style={{ marginLeft: "auto", fontSize: 80, color: C.teal, opacity: prog(g, 57.2 + i * 0.12, 57.5 + i * 0.12) }}>✓</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/* ───────────── S12: Ambedkar quote ───────────── */
export const S12: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const kb = interpolate(g, [f(59.46), f(63.9)], [1.05, 1.18], clamp);
  const lines = [
    { t: "One man,", at: 61.36, c: C.white },
    { t: "One vote,", at: 62.44, c: C.white },
    { t: "One value.", at: 63.3, c: C.saffron },
  ];
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <Img
          src={staticFile("ambedkar.jpg")}
          style={{
            position: "absolute",
            width: 1080,
            top: 0,
            scale: String(kb),
            transformOrigin: "50% 30%",
            filter: "grayscale(1) contrast(1.1)",
            opacity: prog(g, 59.46, 60.0),
          }}
        />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(7,9,15,0) 25%, rgba(7,9,15,.85) 55%, #07090F 72%)" }} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 80, top: 880, opacity: prog(g, 59.7, 60.2) }}>
        <Label size={34} color={C.saffron}>Dr. B.R. Ambedkar · 25 Nov 1949</Label>
      </div>
      <div style={{ position: "absolute", left: 80, top: 950 }}>
        {lines.map((l) => {
          const p = sp(g, l.at, fps, 10);
          return (
            <div
              key={l.t}
              style={{
                fontFamily: DISPLAY,
                fontSize: 190,
                lineHeight: 1,
                color: l.c,
                textTransform: "uppercase",
                opacity: Math.min(1, p * 2),
                transform: `perspective(900px) rotateX(${(1 - p) * -85}deg)`,
                transformOrigin: "50% 100%",
                textShadow: l.c === C.saffron ? `0 0 70px ${C.saffron}99` : "none",
              }}
            >
              {l.t}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* ───────────── S13: what was the value of those votes? ───────────── */
export const S13: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const a = sp(g, 65.9, fps);
  const v = sp(g, 66.56, fps);
  const zero = sp(g, 70.0, fps, 6);
  const q = sp(g, 70.7, fps, 8);
  const shake = g > f(70) && g < f(70.4) ? Math.sin(g * 2.9) * 12 : 0;
  const count = interpolate(g, [f(67.6), f(69.9)], [0, 22946182], { ...clamp, easing: EASE });
  return (
    <AbsoluteFill style={{ translate: `${shake}px 0px` }}>
      <div style={{ position: "absolute", width: "100%", top: 330, textAlign: "center", scale: String(a) }}>
        <Label size={42} color={C.blue}>BSP votes · 2014</Label>
        <Big size={170} style={{ fontVariantNumeric: "tabular-nums", marginTop: 10, textShadow: ext("#2B3245", 10) }}>{fmtIN(count)}</Big>
      </div>
      <div style={{ position: "absolute", width: "100%", top: 700, textAlign: "center", scale: String(v) }}>
        <Big size={150} color={C.dim}>Value =</Big>
      </div>
      <div style={{ position: "absolute", width: "100%", top: 830, textAlign: "center" }}>
        <Big
          size={520}
          color={C.red}
          style={{
            scale: String(interpolate(zero, [0, 1], [3, 1])),
            opacity: Math.min(1, zero * 2),
            textShadow: ext("#6E0E1C", 18, C.red),
          }}
        >
          0<span style={{ color: C.white, fontSize: 300, opacity: q, marginLeft: 20 }}>?</span>
        </Big>
      </div>
    </AbsoluteFill>
  );
};

/* ───────────── 3D helpers & scenes that replaced the face shots ───────────── */
export const Extruded3D: React.FC<{
  text: string;
  size: number;
  color: string;
  side: string;
  layers?: number;
  step?: number;
  style?: React.CSSProperties;
}> = ({ text, size, color, side, layers = 18, step = 2.4, style }) => (
  <div style={{ position: "relative", transformStyle: "preserve-3d", display: "inline-block", ...style }}>
    {Array.from({ length: layers }).map((_, k) => {
      const back = layers - 1 - k; // draw back layers first
      return (
        <div
          key={k}
          style={{
            position: back === 0 ? "relative" : "absolute",
            left: 0,
            top: 0,
            fontFamily: DISPLAY,
            fontSize: size,
            lineHeight: 1,
            textTransform: "uppercase",
            whiteSpace: "nowrap",
            color: back === 0 ? color : side,
            filter: back === 0 ? undefined : `brightness(${1 - back / (layers * 1.6)})`,
            transform: `translateZ(${-back * step}px)`,
          }}
        >
          {text}
        </div>
      );
    })}
  </div>
);

const Stage: React.FC<{ children: React.ReactNode; rx?: number; ry?: number; z?: number }> = ({ children, rx = 0, ry = 0, z = 0 }) => (
  <AbsoluteFill style={{ perspective: 1400, perspectiveOrigin: "50% 45%" }}>
    <AbsoluteFill style={{ transformStyle: "preserve-3d", transform: `translateZ(${z}px) rotateX(${rx}deg) rotateY(${ry}deg)`, alignItems: "center", justifyContent: "center" }}>
      {children}
    </AbsoluteFill>
  </AbsoluteFill>
);

/* "Zero." */
export const Z0: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const p = sp(g, 9.36, fps, 13);
  const ring = prog(g, 9.4, 10.1);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, ${C.red}55 0%, transparent 55%)`, opacity: p }} />
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <circle cx={540} cy={860} r={200 + ring * 700} fill="none" stroke={C.red} strokeWidth={30 * (1 - ring)} opacity={1 - ring} />
      </svg>
      <Stage ry={interpolate(p, [0, 1], [320, -12]) + Math.sin(g / 8) * 4} rx={8} z={interpolate(p, [0, 1], [-900, 0])}>
        <div style={{ marginTop: -160 }}>
          <Extruded3D text="0" size={980} color={C.red} side="#5A0B17" layers={26} step={3} />
        </div>
      </Stage>
      <div style={{ position: "absolute", width: "100%", top: 1290, textAlign: "center", opacity: prog(g, 9.5, 9.75) }}>
        <Label size={46} color={C.white}>MPs for 2.3 crore voters</Label>
      </div>
    </AbsoluteFill>
  );
};

/* "And this is the first past the post system." */
export const FPTP3D: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const words = [
    { t: "First", at: 22.5, c: C.white, s: "#3A4256" },
    { t: "Past", at: 22.95, c: C.white, s: "#3A4256" },
    { t: "The Post", at: 23.6, c: C.saffron, s: "#7A3B00" },
  ];
  const lanes = ["#FF8A1F", "#2F7BFF", "#1FE0A8", "#A970FF", "#FF5FA2"];
  return (
    <AbsoluteFill>
      {/* 3D race track */}
      <div style={{ position: "absolute", left: -300, right: -300, top: 980, height: 1400, transform: "perspective(900px) rotateX(64deg)", transformOrigin: "50% 0%" }}>
        {lanes.map((c, i) => (
          <div key={i} style={{ position: "absolute", left: `${i * 20}%`, width: "20%", top: 0, bottom: 0, borderLeft: "5px solid rgba(255,255,255,0.55)", backgroundColor: `${c}14`, backgroundImage: `repeating-linear-gradient(0deg, transparent 0 60px, rgba(255,255,255,0.12) 60px 64px)`, backgroundPosition: `0px ${g * 9}px` }}>
            <div style={{ position: "absolute", left: "35%", width: "30%", top: 900 - ((g * 11 + i * 130) % 900), height: 120, background: c, borderRadius: 20, boxShadow: `0 0 50px ${c}` }} />
          </div>
        ))}
        <div style={{ position: "absolute", left: 0, right: 0, top: 120, height: 40, backgroundImage: `repeating-linear-gradient(90deg, #fff 0 40px, #000 40px 80px)` }} />
      </div>
      <div style={{ position: "absolute", width: "100%", top: 200, textAlign: "center", opacity: prog(g, 21.3, 21.7) }}>
        <Label size={44} color={C.dim}>This is called</Label>
      </div>
      <div style={{ position: "absolute", width: "100%", top: 290, textAlign: "center", perspective: 1200 }}>
        {words.map((w) => {
          const p = sp(g, w.at, fps, 11);
          return (
            <div key={w.t} style={{ transformStyle: "preserve-3d", transform: `rotateX(${(1 - p) * -95}deg) rotateY(${Math.sin(g / 20) * 6}deg)`, transformOrigin: "50% 100%", opacity: Math.min(1, p * 2), marginBottom: 6 }}>
              <Extruded3D text={w.t} size={200} color={w.c} side={w.s} layers={14} step={2.2} />
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* "And it's not rare." */
export const NotRare3D: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const a = sp(g, 34.55, fps, 10);
  const b = sp(g, 34.88, fps, 8);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, ${C.red}44 0%, transparent 60%)`, opacity: b }} />
      <Stage ry={-14 + Math.sin(g / 10) * 5} rx={10}>
        <div style={{ textAlign: "center", marginTop: -200 }}>
          <div style={{ transform: `translateZ(${(1 - a) * -800}px)`, opacity: a }}>
            <Extruded3D text="Not" size={330} color={C.white} side="#3A4256" layers={16} />
          </div>
          <div style={{ transform: `translateZ(${(1 - b) * 900}px)`, opacity: Math.min(1, b * 2) }}>
            <Extruded3D text="Rare" size={400} color={C.red} side="#5A0B17" layers={20} />
          </div>
        </div>
      </Stage>
    </AbsoluteFill>
  );
};

/* "The fix is proportional representation." — 3D card flip */
export const Fix3D: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const fix = sp(g, 48.95, fps, 10);
  const cross = prog(g, 49.2, 49.6);
  const flip = interpolate(g, [f(49.75), f(50.45)], [0, 180], { ...clamp, easing: EASE });
  const face: React.CSSProperties = {
    position: "absolute",
    inset: 0,
    borderRadius: 40,
    backfaceVisibility: "hidden",
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    justifyContent: "center",
    textAlign: "center",
  };
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", width: "100%", top: 210, textAlign: "center", scale: String(fix), opacity: Math.min(1, fix * 2) }}>
        <Extruded3D text="The Fix" size={170} color={C.white} side="#3A4256" layers={10} />
      </div>
      <div style={{ position: "absolute", left: 90, top: 560, width: 900, height: 720, perspective: 1600 }}>
        <div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `rotateY(${flip + Math.sin(g / 18) * 7}deg) rotateX(${6 + Math.cos(g / 22) * 4}deg)` }}>
          <div style={{ ...face, background: "linear-gradient(160deg,#1C2232,#0D111B)", border: `4px solid ${C.saffron}66` }}>
            <Label size={38} color={C.dim}>Today</Label>
            <Big size={150} color={C.saffron} style={{ marginTop: 10 }}>First past<br />the post</Big>
            <svg width={900} height={720} style={{ position: "absolute", left: 0, top: 0 }}>
              <line x1={120} y1={150} x2={120 + 660 * cross} y2={150 + 420 * cross} stroke={C.red} strokeWidth={26} strokeLinecap="round" />
              <line x1={780} y1={150} x2={780 - 660 * cross} y2={150 + 420 * cross} stroke={C.red} strokeWidth={26} strokeLinecap="round" />
            </svg>
          </div>
          <div style={{ ...face, transform: "rotateY(180deg)", background: "linear-gradient(160deg,#0F3B33,#08161A)", border: `4px solid ${C.teal}`, boxShadow: `0 0 120px ${C.teal}55` }}>
            <Label size={38} color={C.teal}>Instead</Label>
            <Big size={128} color={C.white} style={{ marginTop: 14 }}>Proportional</Big>
            <Big size={128} color={C.teal} style={{ textShadow: ext("#065C46", 8) }}>Representation</Big>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* "So tell me," */
export const TellMe3D: React.FC<{ t0: number }> = ({ t0 }) => {
  const g = useG(t0);
  const { fps } = useVideoConfig();
  const a = sp(g, 64.28, fps, 11);
  const b = sp(g, 64.42, fps, 10);
  return (
    <AbsoluteFill>
      <Stage ry={g * 3} rx={-6} z={-300}>
        <div style={{ opacity: 0.35 }}>
          <Extruded3D text="?" size={1300} color={C.gold} side="#6B4A00" layers={22} step={4} />
        </div>
      </Stage>
      <Stage ry={-8 + Math.sin(g / 12) * 5} rx={6}>
        <div style={{ textAlign: "center" }}>
          <div style={{ transform: `translateZ(${(1 - a) * -1200}px)`, opacity: a }}>
            <Extruded3D text="So" size={260} color={C.white} side="#3A4256" layers={14} />
          </div>
          <div style={{ transform: `translateZ(${(1 - b) * -1200}px)`, opacity: b }}>
            <Extruded3D text="Tell me" size={300} color={C.saffron} side="#7A3B00" layers={16} />
          </div>
        </div>
      </Stage>
    </AbsoluteFill>
  );
};
