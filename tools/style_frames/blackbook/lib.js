// lib.js - shared building blocks for the BLACK BOOK Shorts (9:16, 720x1280 render, painted with ../painter/painter.js).
// Owner's direction (2026-12-09): REALISM in appearance and shapes. No box/sphere toys: lathe / extruded / beveled
// geometry, real proportions, worn materials. Living things only as careful silhouettes, small, backlit, in motion.
// Captions: the owner's book is unpublished and this repo is public, so caption TEXT never lives in code. Pages read
// it at render time from captions.local.json (git-ignored); timing lives in timeline.json (committed, no text).
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { makePainter } from '../painter/painter.js';

export const PAINT = new URLSearchParams(location.search).get('paint') === '1';
export const W = 720, H = 1280;
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ss = (a, b, x) => { const u = cl((x - a) / (b - a)); return u * u * (3 - 2 * u); };
export const pulse = (t, a, b, c, d) => ss(a, b, t) * (1 - ss(c, d, t));
let _seed = 1; export const reseed = s => { _seed = s; };
export const rnd = () => (_seed = (_seed * 16807) % 2147483647, (_seed - 1) / 2147483646);
export const V2 = (x, y) => new THREE.Vector2(x, y), V3 = (x, y, z) => new THREE.Vector3(x, y, z);
// keyframes: [[t, [a,b,c]], ...] eased between keys
export const key = (t, ks) => { if (t <= ks[0][0]) return ks[0][1]; for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) {
  const [t0, a] = ks[i - 1], [t1, b] = ks[i], u = ss(t0, t1, t); return a.map((x, j) => x + (b[j] - x) * u); } return ks[ks.length - 1][1]; };

// ---------------- the stage: renderer, composer, grade pass, painter ----------------
export function makeStage({ fov = 50, shadows = true, bloom = [.5, .5, .85], exposure = 1.0, painterOpt = {} } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(W, H); renderer.setPixelRatio(1);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = exposure;
  renderer.shadowMap.enabled = shadows; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.getElementById('wrap').prepend(renderer.domElement);
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#000');
  const camera = new THREE.PerspectiveCamera(fov, W / H, 0.02, 300);
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const bl = new UnrealBloomPass(new THREE.Vector2(W, H), ...bloom); composer.addPass(bl);
  composer.addPass(new OutputPass());
  const grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uLid: { value: 1 }, uBlur: { value: 0 },
      uWhite: { value: 0 }, uWhiteC: { value: new THREE.Color(1, .97, .9) }, uBlack: { value: 0 }, uNoise: { value: 0 },
      uDrain: { value: 0 }, uDrainC: { value: new THREE.Vector2(.5, .5) }, uVig: { value: .55 }, uFlash: { value: 0 }, uGrain: { value: PAINT ? 0 : 1 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uTime, uLid, uBlur, uWhite, uBlack, uNoise, uDrain, uVig, uFlash, uGrain;
      uniform vec3 uWhiteC; uniform vec2 uDrainC; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
      void main(){
        vec2 uv = vUv;
        // DRAIN: the picture spirals into a point and is pulled down it, like water out of a basin
        vec2 a = vec2(.5625, 1.0), d = (uv - uDrainC)*a; float r = length(d);
        float ang = uDrain*9.0/(r*5.0 + .2) + uDrain*uDrain*6.0;
        float cs = cos(ang), sn = sin(ang); d = mat2(cs, -sn, sn, cs)*d; d *= 1.0 + uDrain*3.0*(1.0 - smoothstep(0.0, .9, r));
        uv = uDrainC + d/a;
        vec3 c = vec3(0.0); float tot = 0.0;
        for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) { vec2 o = vec2(float(i), float(j))*uBlur/vec2(720.,1280.)*3.0; float w = 1.0/(1.0+float(i*i+j*j));
          c += texture2D(tDiffuse, uv + o).rgb*w; tot += w; }
        c /= tot;
        float R = 1.15*pow(1.0 - uDrain, 1.4); c *= 1.0 - smoothstep(R*.35, R + .02, r)*smoothstep(.0, .15, uDrain);   // the light goes down the hole
        c = mix(c, uWhiteC*1.15 + c*.2, uWhite);
        c += vec3(.75,.8,1.0)*uFlash;
        float e = n(vUv*vec2(7.,12.) + uTime*.25)*n(vUv*vec2(3.,5.) - uTime*.15);                 // eigengrau: what you see in total dark
        c += (vec3(.06,.045,.1)*e + vec3(.03,.05,.045)*n(vUv*vec2(11.,19.) - uTime*.4)*e)*uNoise;
        c += (h(vUv*vec2(720.,1280.) + fract(uTime*7.31)*91.)-.5)*.035*uGrain;
        vec2 q = vUv - .5; q.x *= .5625;
        float lid = uLid >= .999 ? 1.0 : 1.0 - smoothstep(uLid*.55, uLid*.55 + .1, abs(vUv.y - .5) + .25*pow(q.x*3.0,2.0)*uLid);
        c *= lid;
        vec2 v = vUv - .5; v.x *= .6; c *= 1.0 - smoothstep(.2,.7,length(v))*uVig;
        c *= 1.0 - uBlack;
        gl_FragColor = vec4(c,1.0); }` });
  composer.addPass(grade);
  const painter = PAINT ? makePainter(renderer, W, H, painterOpt) : null;
  if (PAINT) composer.renderToScreen = false;
  const draw = (t) => { grade.uniforms.uTime.value = t; composer.render(); if (PAINT) painter.render(composer.readBuffer.texture, t, Math.round(t * 12)); };
  return { renderer, scene, camera, composer, bloom: bl, grade, painter, draw };
}

// ---------------- captions: cream Inter Bold, soft shadow, lower-middle, typed in letter by letter ----------------
export async function loadCues(short) {
  const tl = await (await fetch('timeline.json')).json();
  let text = {}; try { text = (await (await fetch('captions.local.json')).json())[short] || {}; } catch (e) { console.error('captions.local.json missing'); }
  return { tl: tl[short], text };
}
export function captionAt(el, t, cues, text, cps = 32) {
  let html = '', op = 0;
  for (const c of cues || []) { if (!c.cap || t < c.t0 || t >= c.t1) continue;
    const s = (text[c.id] || '').replace(/\s*\/\s*/g, '\n'); const nShow = Math.floor((t - c.t0) * cps);
    const shown = s.slice(0, nShow), hidden = s.slice(nShow);
    const esc = x => x.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\n/g, '<br>');
    html = esc(shown) + `<span style="opacity:0">${esc(hidden)}</span>`;            // hidden rest keeps the layout still
    op = 1 - ss(c.t1 - .3, c.t1, t); }
  el.innerHTML = html; el.style.opacity = op;
}

// ---------------- procedural textures (canvas) ----------------
export function canvasTex(fn, w = 512, h = 512, srgb = true) { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; }
// worn wood: long grain lines, knots, darker worn edges
export function woodTex(base = [92, 62, 40], s = 3, w = 512, h = 512, boards = 1) { reseed(s); return canvasTex((g) => {
  for (let b = 0; b < boards; b++) { const y0 = b * h / boards, bh = h / boards, k = .85 + rnd() * .3;
    g.fillStyle = `rgb(${base[0] * k | 0},${base[1] * k | 0},${base[2] * k | 0})`; g.fillRect(0, y0, w, bh);
    for (let i = 0; i < 90; i++) { const y = y0 + rnd() * bh, a = .05 + rnd() * .18, dk = rnd() < .5;
      g.strokeStyle = dk ? `rgba(25,14,6,${a})` : `rgba(200,160,110,${a * .5})`; g.lineWidth = .6 + rnd() * 1.8; g.beginPath(); g.moveTo(0, y);
      let yy = y; for (let x = 0; x <= w; x += 32) { yy += (rnd() - .5) * 3; g.lineTo(x, yy); } g.stroke(); }
    for (let i = 0; i < 2 * rnd(); i++) { const kx = rnd() * w, ky = y0 + bh * (.25 + rnd() * .5); for (let r = 2; r < 18; r += 2.5) { g.strokeStyle = `rgba(30,16,6,${.35 - r * .015})`; g.beginPath(); g.ellipse(kx, ky, r * 2.2, r * .7, 0, 0, 7); g.stroke(); } }
    if (boards > 1) { g.fillStyle = 'rgba(8,4,2,.85)'; g.fillRect(0, y0, w, 2.5); } }
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(0,0,0,0)'); g.fillStyle = gr; }, w, h); }
export function plasterTex(base = [128, 118, 104], s = 7, stains = true) { reseed(s); return canvasTex((g, w, h) => {
  g.fillStyle = `rgb(${base})`; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 12000; i++) { const v = (rnd() - .5) * 40; g.fillStyle = `rgba(${base[0] + v | 0},${base[1] + v | 0},${base[2] + v | 0},.25)`; g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 5, 1 + rnd() * 5); }
  if (stains) for (let i = 0; i < 7; i++) { const x = rnd() * w, y = rnd() * h * .6, r = 40 + rnd() * 120; const gr = g.createRadialGradient(x, y, 0, x, y + r * .8, r * 1.6);
    gr.addColorStop(0, 'rgba(60,48,30,.28)'); gr.addColorStop(1, 'rgba(60,48,30,0)'); g.fillStyle = gr; g.fillRect(x - r * 2, y - r, r * 4, r * 4); }
  for (let i = 0; i < 18; i++) { g.strokeStyle = `rgba(40,34,26,${.15 + rnd() * .2})`; g.lineWidth = .7; g.beginPath(); let x = rnd() * w, y = rnd() * h; g.moveTo(x, y);
    for (let k = 0; k < 10; k++) { x += (rnd() - .5) * 26; y += rnd() * 22; g.lineTo(x, y); } g.stroke(); } }, 1024, 1024); }
// paper: off-white, foxing, faint typed lines (no real words: these are props)
export function paperTex(s = 4, lines = true, w = 256, h = 340) { reseed(s); return canvasTex((g) => {
  g.fillStyle = '#d9cfb8'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(120,100,60,${rnd() * .06})`; g.fillRect(rnd() * w, rnd() * h, 2, 2); }
  for (let i = 0; i < 6; i++) { const x = rnd() * w, y = rnd() * h, r = 4 + rnd() * 16; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(140,100,40,.18)'); gr.addColorStop(1, 'rgba(140,100,40,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  if (lines) for (let y = 30; y < h - 30; y += 9) { let x = 22; while (x < w - 26) { const ww = 6 + rnd() * 26; if (rnd() > .12) { g.fillStyle = `rgba(30,25,25,${.45 + rnd() * .3})`; g.fillRect(x, y, Math.min(ww, w - 22 - x), 3); } x += ww + 5; } if (rnd() < .15) y += 9; } }, w, h); }

// ---------------- realistic props ----------------
const lathe = (pts, seg = 48) => new THREE.LatheGeometry(pts.map(p => V2(p[0], p[1])), seg);
// a smooth lathe profile through control points (CatmullRom), so silhouettes curve like turned wood / blown glass
export function smoothLathe(ctrl, n = 60, seg = 48) { const c = new THREE.SplineCurve(ctrl.map(p => V2(p[0], p[1]))); return new THREE.LatheGeometry(c.getPoints(n), seg); }

// A real candle: tapered wax with a melted rim, drips, a curled wick that glows at the tip, and a breathing flame.
export function makeCandle({ r = .022, h = .2, color = '#efe6d2', seed = 9 } = {}) {
  reseed(seed); const g = new THREE.Group();
  const prof = [[0, 0], [r * 1.02, 0], [r, h * .5], [r * .985, h * .93], [r * .96, h * .985], [r * .82, h * .97], [r * .35, h * .955], [0, h * .95]];
  const wg = smoothLathe(prof, 40, 40); const p = wg.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x);
    const drip = Math.max(0, Math.sin(a * 3 + 1.3)) ** 8 * .003 * ss(h * .5, h * .95, y) + Math.max(0, Math.sin(a * 5 + 4)) ** 10 * .002 * ss(h * .7, h, y);
    const k = 1 + (drip + Math.sin(y * 300 + a * 2) * .0002) / r * (Math.hypot(x, z) > r * .5 ? 1 : 0);
    const dip = Math.hypot(x, z) > r * .9 ? 0 : 0; p.setXYZ(i, x * k, y + dip, z * k); }
  wg.computeVertexNormals();
  // light glowing through the wax: only the top centimetres, fading down (lathe uv.y runs bottom -> top)
  const glow = canvasTex((g2, w2, h2) => { const gr = g2.createLinearGradient(0, h2, 0, 0); gr.addColorStop(0, '#000'); gr.addColorStop(.72, '#000');
    gr.addColorStop(.9, '#5a2a08'); gr.addColorStop(.97, '#ffb060'); gr.addColorStop(1, '#ffd090'); g2.fillStyle = gr; g2.fillRect(0, 0, w2, h2); }, 8, 256);
  const wax = new THREE.Mesh(wg, new THREE.MeshPhysicalMaterial({ color, roughness: .5, sheen: .5, sheenColor: new THREE.Color('#ffe2b8'),
    emissive: new THREE.Color('#ffffff'), emissiveMap: glow, emissiveIntensity: 0 }));
  wax.castShadow = wax.receiveShadow = true; g.add(wax);
  const wc = new THREE.CatmullRomCurve3([V3(0, h * .95, 0), V3(.0005, h * .95 + .006, 0), V3(.0018, h * .95 + .012, 0), V3(.0035, h * .95 + .016, .0005)]);
  const wick = new THREE.Mesh(new THREE.TubeGeometry(wc, 8, .0011, 6), new THREE.MeshStandardMaterial({ color: '#111', roughness: 1, emissive: new THREE.Color('#ff4a10'), emissiveIntensity: 0 }));
  g.add(wick);
  const flame = makeFlame(); flame.position.set(.0025, h * .95 + .011, 0); g.add(flame);
  const light = new THREE.PointLight('#ffb062', 0, 9, 2); light.position.set(0, h + .05, 0); g.add(light);
  const fill = new THREE.PointLight('#ff9e52', 0, 1.2, 2); fill.position.set(0, h * .55, .09); g.add(fill);   // the flame's light bouncing back onto the wax
  g.userData = { wax, wick, flame, light, fill, h };
  // update(t, on 0..1, cam): flame breathes, light flickers with it
  g.update = (t, on, cam, power = 1) => {
    const fl = .82 + .1 * Math.sin(t * 9.3) + .06 * Math.sin(t * 23.1 + 1) + .05 * Math.sin(t * 3.7);
    flame.visible = on > .001; flame.material.uniforms.uOn.value = on; flame.material.uniforms.uTime.value = t;
    if (cam) flame.quaternion.copy(cam.quaternion);                                         // the flame card faces the eye
    flame.scale.setScalar(.9 + .1 * on);
    light.intensity = on * fl * 1.6 * power; fill.intensity = on * fl * .05 * power; wax.material.emissiveIntensity = on * fl * .9; wick.material.emissiveIntensity = on * 2.5;
  };
  return g;
}
// The flame: a card facing the camera, shaded as a real flame - blue base, dark zone at the wick, yellow body, white core,
// a tip that licks and sways; plus a soft halo.
export function makeFlame(size = .055, tint = null) {
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
    uniforms: { uTime: { value: 0 }, uOn: { value: 1 }, uTint: { value: new THREE.Color(tint || '#000') }, uTintOn: { value: tint ? 1 : 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float uTime, uOn, uTintOn; uniform vec3 uTint; varying vec2 vUv;
      float h(float x){ return fract(sin(x*127.1)*43758.5); } float n1(float x){ float i=floor(x), f=fract(x); f=f*f*(3.0-2.0*f); return mix(h(i),h(i+1.0),f); }
      void main(){ vec2 p = vUv*vec2(2.0, 1.0) - vec2(1.0, 0.0);              // x -1..1, y 0..1 (wick at y .18)
        float y = (p.y - .18)/.8; float sway = (n1(uTime*3.1)-.5)*.35*y*y + sin(uTime*7.0 + y*4.0)*.04*y;
        float x = p.x - sway; float lick = 1.0 + (n1(uTime*6.0)-.5)*.18;
        float wdt = .34*pow(clamp(1.0 - y/lick, 0.0, 1.0), .7)*smoothstep(-.12, .12, y)*(y < 0.0 ? 1.0 : 1.0);
        wdt = max(wdt, 1e-4); float body = smoothstep(wdt, wdt*.35, abs(x))*step(-.15, y)*step(.0011, wdt);
        float core = smoothstep(wdt*.55, 0.0, abs(x))*smoothstep(.75, .1, y)*smoothstep(-.02, .12, y);
        float blue = smoothstep(.36, .05, abs(x))*smoothstep(.12, -.05, y)*smoothstep(-.18, -.05, y);
        vec3 c = vec3(1.0,.55,.16)*body*1.6 + vec3(1.0,.9,.62)*core*2.2 + vec3(.25,.4,1.0)*blue*.8;
        c *= 1.0 - .55*smoothstep(.08, .0, abs(x))*smoothstep(.06, -.02, y)*step(-.05, y);   // the dark zone round the wick
        float r = length(vec2(p.x*.9, (p.y - .45)*1.1)); c += vec3(1.0,.6,.25)*max(exp(-r*r*6.0) - .03, 0.0)*.25;   // halo, zero at the card's edge
        c *= smoothstep(1.0, .8, abs(p.x))*smoothstep(0.0, .1, p.y)*smoothstep(1.0, .9, p.y);
        c = mix(c, dot(c, vec3(.3,.6,.1))*uTint*1.4 + c*.12, uTintOn);
        gl_FragColor = vec4(c*uOn, 1.0); }` });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(size * 1.6, size * 2.4).translate(0, size * 2.4 * .32, 0), m);
  mesh.renderOrder = 10; return mesh;
}
// brass candlestick: dished drip-pan base, turned stem with knops, socket
export function makeCandlestick(scale = 1) {
  const m = new THREE.MeshStandardMaterial({ color: '#8a6a32', metalness: .85, roughness: .38 });
  const g = smoothLathe([[0, 0], [.075, 0], [.08, .006], [.074, .012], [.03, .02], [.018, .035], [.024, .05], [.014, .07], [.012, .14], [.02, .155], [.012, .17], [.016, .19], [.03, .2], [.028, .208], [.02, .21], [0, .21]].map(p => [p[0] * scale, p[1] * scale]), 80, 48);
  const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; return o;
}
// glass: transparent physical with strong reflections from an environment map
export function glassMat(env, tint = '#cfe0e0', opacity = .22) {
  return new THREE.MeshPhysicalMaterial({ color: tint, metalness: 0, roughness: .06, transparent: true, opacity, envMap: env, envMapIntensity: 1.4,
    clearcoat: 1, clearcoatRoughness: .05, specularIntensity: 1, ior: 1.5, side: THREE.DoubleSide, depthWrite: false });
}
// an environment map for reflections: a dark room with a bright window and a warm spot (so glass and brass catch something)
export function makeEnv(renderer, { window = '#7f98c8', warm = '#ffb070', wi = 2, ww = 1.5 } = {}) {
  const s = new THREE.Scene(); s.background = new THREE.Color('#05060a');
  const box = new THREE.Mesh(new THREE.BoxGeometry(10, 6, 10), new THREE.MeshBasicMaterial({ color: '#0b0c10', side: THREE.BackSide })); s.add(box);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(window).multiplyScalar(wi) })); win.position.set(-4.9, 1, -1); win.rotation.y = Math.PI / 2; s.add(win);
  const w2 = new THREE.Mesh(new THREE.PlaneGeometry(.6, .6), new THREE.MeshBasicMaterial({ color: new THREE.Color(warm).multiplyScalar(ww) })); w2.position.set(2, 1.5, 4.9); w2.rotation.y = Math.PI; s.add(w2);
  const pm = new THREE.PMREMGenerator(renderer); const env = pm.fromScene(s, .02).texture; pm.dispose(); return env;
}
// a beveled box (real furniture has rounded edges)
export function bevelBox(w, h, d, r = .006, seg = 2) {
  const sh = new THREE.Shape(); const x = w / 2 - r, y = h / 2 - r;
  sh.moveTo(-x, -h / 2); sh.lineTo(x, -h / 2); sh.quadraticCurveTo(w / 2, -h / 2, w / 2, -y); sh.lineTo(w / 2, y); sh.quadraticCurveTo(w / 2, h / 2, x, h / 2);
  sh.lineTo(-x, h / 2); sh.quadraticCurveTo(-w / 2, h / 2, -w / 2, y); sh.lineTo(-w / 2, -y); sh.quadraticCurveTo(-w / 2, -h / 2, -x, -h / 2);
  const g = new THREE.ExtrudeGeometry(sh, { depth: d - 2 * r, bevelEnabled: true, bevelThickness: r, bevelSize: 0, bevelSegments: seg, curveSegments: 3 });
  g.translate(0, 0, -(d - 2 * r) / 2); return boxUV(g, w, h, d);
}
function boxUV(g, w, h, d) { const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv; const s = Math.max(w, h, d);
  for (let i = 0; i < p.count; i++) { const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i)); const X = p.getX(i), Y = p.getY(i), Z = p.getZ(i);
    if (ay >= ax && ay >= az) uv.setXY(i, X / s + .5, Z / s + .5); else if (ax >= az) uv.setXY(i, Z / s + .5, Y / s + .5); else uv.setXY(i, X / s + .5, Y / s + .5); }
  return g; }
export const mesh = (geo, mat, parent, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); o.rotation.set(rx, ry, rz);
  o.castShadow = o.receiveShadow = true; parent.add(o); return o; };
