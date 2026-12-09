// props.js - realistic props for the Black Book Shorts. Every shape is turned (lathe), extruded from a drawn profile,
// beveled or swept along a curve, at real scale (metres). No box/sphere toys (owner, 2026-12-09).
import * as THREE from 'three';
import { mesh, bevelBox, smoothLathe, woodTex, paperTex, canvasTex, glassMat, rnd, reseed, V2, V3, ss, cl } from './lib.js';

// ---------- materials ----------
export const M = {
  enamel: () => new THREE.MeshPhysicalMaterial({ color: '#0d0d0e', roughness: .32, clearcoat: .8, clearcoatRoughness: .25 }),
  nickel: () => new THREE.MeshStandardMaterial({ color: '#b9b6ae', metalness: .9, roughness: .28 }),
  brass: () => new THREE.MeshStandardMaterial({ color: '#9a7434', metalness: .85, roughness: .35 }),
  copper: () => new THREE.MeshStandardMaterial({ color: '#94532e', metalness: .85, roughness: .4 }),
  iron: () => new THREE.MeshStandardMaterial({ color: '#2b2622', metalness: .6, roughness: .7 }),
  rubber: () => new THREE.MeshStandardMaterial({ color: '#141312', roughness: .75 }),
};
const tube = (pts, r, seg = 40, rs = 10) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => V3(...p))), seg, r, rs);
const cyl = (r, h, s = 24) => new THREE.CylinderGeometry(r, r, h, s);
function extrudeShape(pts, depth, bevel = .002, seg = 2, curve = 12) {
  const sh = new THREE.Shape(pts.map(p => V2(p[0], p[1])));
  const g = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: seg, curveSegments: curve });
  g.translate(0, 0, -depth / 2); return g;
}

// ---------- table with turned legs, apron, worn top ----------
export function makeTable({ w = 1.4, d = .8, h = .76, seed = 3 } = {}) {
  const g = new THREE.Group(); const wood = new THREE.MeshStandardMaterial({ map: woodTex([96, 64, 40], seed, 1024, 512, 5), roughness: .62 });
  const top = mesh(bevelBox(w, .045, d, .012, 3), wood, g, 0, h - .0225, 0); top.rotation.x = 0;
  const legP = [[.0, 0], [.022, 0], [.02, .03], [.016, .12], [.022, .14], [.018, .16], [.026, .3], [.024, .5], [.028, .56], [.03, .6], [.03, h - .045], [0, h - .045]];
  const legG = smoothLathe(legP, 80, 24); const dark = new THREE.MeshStandardMaterial({ map: wood.map, color: '#cbb8a8', roughness: .6 });
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) mesh(legG, dark, g, x * (w / 2 - .07), 0, z * (d / 2 - .07));
  mesh(bevelBox(w - .12, .09, .022, .005), dark, g, 0, h - .09, d / 2 - .07); mesh(bevelBox(w - .12, .09, .022, .005), dark, g, 0, h - .09, -d / 2 + .07);
  mesh(bevelBox(.022, .09, d - .12, .005), dark, g, w / 2 - .07, h - .09, 0); mesh(bevelBox(.022, .09, d - .12, .005), dark, g, -w / 2 + .07, h - .09, 0);
  return g;
}
// ---------- a wooden chair: turned legs, saddle seat, curved back slats ----------
export function makeChair(seed = 4) {
  const g = new THREE.Group(); const wood = new THREE.MeshStandardMaterial({ map: woodTex([84, 54, 34], seed, 512, 512, 1), roughness: .55 });
  const leg = smoothLathe([[0, 0], [.014, 0], [.017, .05], [.015, .2], [.019, .23], [.016, .26], [.018, .45], [0, .45]], 60, 16);
  for (const [x, z] of [[-.19, -.18], [.19, -.18], [-.19, .19], [.19, .19]]) { const l = mesh(leg, wood, g, x, 0, z); l.rotation.set(z * .25, 0, -x * .2); }
  const seatSh = [[-.22, -.2], [.22, -.2], [.23, .12], [.18, .22], [0, .245], [-.18, .22], [-.23, .12]];
  const seat = mesh(extrudeShape(seatSh, .025, .008, 3), wood, g, 0, .46, 0); seat.rotation.x = -Math.PI / 2;
  for (const s of [-1, 1]) mesh(tube([[s * .19, .46, -.18], [s * .2, .7, -.23], [s * .19, .95, -.27]], .014, 20, 8), wood, g);
  for (let k = 0; k < 3; k++) { const y = .66 + k * .12, z = -.235 - k * .016;
    mesh(tube([[-.19, y, z], [-.1, y, z - .035], [0, y, z - .045], [.1, y, z - .035], [.19, y, z]], .011, 24, 8), wood, g).scale.set(1, 1.6, .7); }
  mesh(tube([[-.2, .96, -.27], [0, .985, -.33], [.2, .96, -.27]], .018, 24, 8), wood, g);
  for (const z of [-.15, .16]) mesh(tube([[-.2, .16, z], [0, .155, z], [.2, .16, z]], .008, 8, 6), wood, g);
  return g;
}
// ---------- paper: a sheet that curls, stacks in bunches ----------
export function sheetGeo(w = .21, h = .297, curl = .01, seg = 8) {
  const g = new THREE.PlaneGeometry(w, h, seg, seg); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, curl * ((x / w) ** 2 * 2 + Math.max(0, y / h - .2) ** 2 * 3)); }
  g.computeVertexNormals(); return g;
}
export function makePaperStack(n = 14, seed = 5, w = .21, h = .297) {
  reseed(seed); const g = new THREE.Group(); const tex = [paperTex(seed), paperTex(seed + 1), paperTex(seed + 2, false)];
  const mats = tex.map(t => new THREE.MeshStandardMaterial({ map: t, roughness: .9, side: THREE.DoubleSide }));
  for (let i = 0; i < n; i++) { const s = mesh(sheetGeo(w, h, .004 + rnd() * .01), mats[i % 3], g, (rnd() - .5) * .012, .0012 * i + .001, (rnd() - .5) * .012, -Math.PI / 2, 0, 0);
    s.rotation.z = (rnd() - .5) * .12; }
  const edge = mesh(new THREE.BoxGeometry(w * .985, .0012 * n, h * .985), new THREE.MeshStandardMaterial({ color: '#cfc4aa', roughness: 1 }), g, 0, .0006 * n, 0);
  return g;
}

// ---------- the antique typewriter (front-strike, 1910s-style: open sides, four rows of round keys, type-bar basket) ----------
export function makeTypewriter(paperTexture) {
  const g = new THREE.Group(); const en = M.enamel(), ni = M.nickel(), rub = M.rubber();
  // the body: side frames drawn as a profile (front low, rising to the carriage), extruded across, with a bevel
  const side = [[.15, 0], [.15, .028], [.115, .05], [.02, .1], [-.02, .125], [-.075, .135], [-.12, .12], [-.135, .09], [-.135, 0]];
  for (const s of [-1, 1]) { const f = mesh(extrudeShape(side, .012, .004, 3), en, g, s * .138, 0, 0); f.rotation.y = Math.PI / 2; }
  mesh(bevelBox(.29, .022, .28, .006), en, g, 0, .011, 0);                              // base
  // the curved front deck (shield) over the type-bar basket
  const shield = new THREE.Mesh(new THREE.CylinderGeometry(.13, .13, .27, 40, 1, true, -.25, 1.2), en); shield.rotation.z = Math.PI / 2; shield.rotation.x = .1;
  shield.position.set(0, .002, -.03); shield.material.side = THREE.DoubleSide; g.add(shield);
  mesh(bevelBox(.27, .012, .1, .004), en, g, 0, .128, -.05);                            // top plate
  // type-bar basket: a half-ring of thin steel bars fanning to the printing point
  for (let i = 0; i < 38; i++) { const a = Math.PI * (.08 + .84 * i / 37); const r0 = .1;
    const b = mesh(new THREE.BoxGeometry(.0016, .0035, .07), ni, g, Math.cos(a) * r0, .1 + Math.sin(a) * .015, -.02 - Math.sin(a) * .015);
    b.lookAt(0, .12, -.06); }
  // keyboard: four stepped rows of round glass-topped keys with nickel rims on thin levers
  const capG = smoothLathe([[0, .004], [.0068, .004], [.0072, .0025], [.0068, 0], [0, 0]], 20, 20), rimG = new THREE.TorusGeometry(.0069, .0009, 6, 20);
  const capM = new THREE.MeshPhysicalMaterial({ color: '#efe9dc', roughness: .2, clearcoat: 1 }), legM = ni;
  const rows = [11, 11, 10, 9], keys = [];
  rows.forEach((nk, r) => { const z = .125 - r * .023, y = .045 + r * .016, x0 = -(nk - 1) * .0105 + (r % 2) * .004;
    for (let k = 0; k < nk; k++) { const x = x0 + k * .021; const kg = new THREE.Group(); kg.position.set(x, y, z); g.add(kg); keys.push(kg);
      mesh(capG, capM, kg); const rim = mesh(rimG, ni, kg, 0, .002, 0); rim.rotation.x = Math.PI / 2;
      mesh(cyl(.0012, .03, 6), legM, kg, 0, -.016, -.004).rotation.x = -.3; } });
  mesh(bevelBox(.15, .006, .012, .003), ni, g, 0, .035, .145);                           // space bar
  // the carriage: platen roller with knobs, paper table, bail bar, rails, return lever (it slides: one step per letter)
  const car = new THREE.Group(); g.add(car);
  const plat = mesh(cyl(.021, .33, 32), rub, car, 0, .158, -.085); plat.rotation.z = Math.PI / 2;
  const knob = smoothLathe([[0, 0], [.018, 0], [.02, .006], [.02, .018], [.016, .024], [0, .025]], 30, 32);
  for (const s of [-1, 1]) { const k = mesh(knob, rub, car, s * .165, .158, -.085); k.rotation.z = -s * Math.PI / 2;
    mesh(cyl(.004, .03, 10), ni, car, s * .175, .158, -.085).rotation.z = Math.PI / 2; }
  for (const z of [-.06, -.115]) { const rl = mesh(cyl(.0035, .36, 10), ni, g, 0, .135, z); rl.rotation.z = Math.PI / 2; }
  const bail = mesh(cyl(.0022, .3, 8), ni, car, 0, .182, -.07); bail.rotation.z = Math.PI / 2;
  for (const x of [-.05, .05]) { const rr = mesh(cyl(.006, .012, 12), rub, car, x, .182, -.07); rr.rotation.z = Math.PI / 2; }
  mesh(tube([[-.168, .17, -.07], [-.19, .19, -.04], [-.2, .2, .0], [-.195, .205, .03]], .0035, 16, 8), ni, car);   // carriage return lever
  mesh(bevelBox(.012, .004, .03, .002), ni, car, -.195, .206, .04);
  // ribbon spools (left and right) under round covers
  const spool = smoothLathe([[0, 0], [.032, 0], [.034, .004], [.03, .009], [0, .01]], 20, 32);
  for (const s of [-1, 1]) mesh(spool, en, g, s * .095, .135, -.02);
  // the page: rolled into the platen, curling up and back
  const pg = new THREE.PlaneGeometry(.21, .24, 6, 24); const pp = pg.attributes.position;
  for (let i = 0; i < pp.count; i++) { const v = (pp.getY(i) + .12) / .24, x = pp.getX(i); const a = v * 1.2;
    pp.setXYZ(i, x, .158 + Math.sin(a) * .024 + v * v * .2, -.085 + .024 - (1 - Math.cos(a)) * .024 - v * .05 * v); }
  pg.computeVertexNormals();
  const page = mesh(pg, new THREE.MeshStandardMaterial({ map: paperTexture, roughness: .9, side: THREE.DoubleSide }), car); page.castShadow = true;
  // the type bar that flies up to the printing point when a key is struck
  const barPivot = new THREE.Group(); barPivot.position.set(0, .1, -.02); g.add(barPivot);
  const bar = mesh(new THREE.BoxGeometry(.0018, .004, .075), ni, barPivot, 0, 0, .0375); mesh(new THREE.BoxGeometry(.004, .006, .006), ni, barPivot, 0, .002, .074);
  g.userData = { keys, car, bar: barPivot, page };
  // pose(key index or -1, press 0..1, carriage offset in m): a key goes down, its bar swings up to the platen
  g.pose = (ki, press, carX) => { keys.forEach((k, i) => { k.position.y = k.userData.y0 ?? (k.userData.y0 = k.position.y); k.position.y = k.userData.y0 - (i === ki ? press * .006 : 0); });
    barPivot.rotation.x = -.2 - press * 1.55; barPivot.visible = press > .02; car.position.x = carX; };
  return g;
}

// ---------- gears: true toothed profiles with spokes, extruded and beveled ----------
export function gearGeo(teeth = 24, r = .05, th = .008, spokes = 5) {
  const sh = new THREE.Shape(), rr = r - .007, rt = r + .004, n = teeth;
  for (let i = 0; i < n; i++) { const a0 = i / n * Math.PI * 2, da = Math.PI * 2 / n;
    const pts = [[rr, a0], [rr, a0 + da * .18], [rt, a0 + da * .32], [rt, a0 + da * .56], [rr, a0 + da * .7], [rr, a0 + da]];
    pts.forEach(([R, A], j) => { const x = R * Math.cos(A), y = R * Math.sin(A); (i === 0 && j === 0) ? sh.moveTo(x, y) : sh.lineTo(x, y); }); }
  const hub = new THREE.Path(); hub.absarc(0, 0, r * .12, 0, Math.PI * 2, true); sh.holes.push(hub);
  if (spokes) for (let s = 0; s < spokes; s++) { const a0 = s / spokes * Math.PI * 2 + .22, a1 = (s + 1) / spokes * Math.PI * 2 - .22, ri = r * .3, ro = rr - r * .14;
    const p = new THREE.Path(); p.absarc(0, 0, ro, a0, a1, false); p.absarc(0, 0, ri, a1, a0, true); p.closePath(); sh.holes.push(p); }
  const g = new THREE.ExtrudeGeometry(sh, { depth: th, bevelEnabled: true, bevelThickness: .0012, bevelSize: .0008, bevelSegments: 2, curveSegments: 16 });
  g.translate(0, 0, -th / 2); return g;
}
// ---------- the strange machine: an uncapped bottle with a pipe and a cone, copper pipes, a glass section that shows steam,
// a small turbine, meshing gears, green hydrogen cartridges ----------
export function makeMachine(env) {
  const g = new THREE.Group(); const cu = M.copper(), br = M.brass(), ir = M.iron();
  const glass = glassMat(env, '#b8d8c8', .2);
  // the bottle (empty, no cap): blown-glass profile
  const bottle = mesh(smoothLathe([[0, .002], [.036, .002], [.04, .012], [.041, .13], [.036, .16], [.018, .19], [.0135, .215], [.0135, .245], [.016, .25], [.0115, .252]], 90, 40), glass, g, 0, 0, 0);
  bottle.castShadow = false; bottle.renderOrder = 2;
  mesh(new THREE.TorusGeometry(.0145, .003, 8, 24), new THREE.MeshStandardMaterial({ color: '#2a1d14', roughness: .9 }), g, 0, .246, 0).rotation.x = Math.PI / 2;   // a rubber collar where the pipe goes in
  // the pipe rises out of the neck, bends once, and carries the cone (a funnel, mouth up)
  mesh(tube([[0, .235, 0], [0, .31, 0], [.004, .36, .0], [.0, .4, 0]], .0055, 24, 10), cu, g);
  const cone = mesh(smoothLathe([[.0062, 0], [.008, .008], [.03, .045], [.05, .07], [.052, .074], [.049, .075]], 30, 40), cu, g, 0, .395, 0);
  cone.material = cu.clone(); cone.material.side = THREE.DoubleSide;
  mesh(new THREE.TorusGeometry(.0505, .0025, 8, 40), br, g, 0, .4695, 0).rotation.x = Math.PI / 2;
  // copper pipe from the bottle's shoulder down to the turbine, then up and over to the typewriter's back
  const P1 = [[.035, .15, 0], [.07, .15, 0], [.1, .12, .02], [.12, .06, .04], [.15, .05, .06]];
  mesh(tube(P1, .006, 40, 10), cu, g);
  for (const p of [P1[1], P1[3]]) { const c = mesh(cyl(.0085, .016, 14), br, g, ...p); c.rotation.z = Math.PI / 2; }
  // the glass section: steam is seen moving inside it
  const gl = mesh(tube([[.15, .05, .06], [.2, .05, .07], [.25, .055, .08]], .0085, 20, 16), glass, g); gl.castShadow = false;
  const steamTube = new THREE.Mesh(tube([[.15, .05, .06], [.2, .05, .07], [.25, .055, .08]], .007, 20, 12), new THREE.ShaderMaterial({ transparent: true, depthWrite: false,
    uniforms: { uTime: { value: 0 }, uOn: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float uTime, uOn; varying vec2 vUv; float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
      void main(){ float s = n(vec2(vUv.x*14.0 - uTime*6.0, vUv.y*6.0)) * n(vec2(vUv.x*5.0 - uTime*3.5, vUv.y*3.0 + 2.0));
        gl_FragColor = vec4(vec3(.85,.9,.92), smoothstep(.15,.6,s)*.55*uOn); }` }));
  g.add(steamTube);
  for (const p of [[.15, .05, .06], [.25, .055, .08]]) { const c = mesh(cyl(.011, .014, 16), br, g, ...p); c.rotation.z = Math.PI / 2; }
  // turbine: a squat brass drum, open at the front, a rotor of curved blades inside
  const tb = new THREE.Group(); tb.position.set(.3, .075, .085); g.add(tb);
  const drum = mesh(smoothLathe([[.048, -.022], [.052, -.02], [.052, .02], [.048, .022], [.046, .022], [.046, -.018], [.0, -.018]], 20, 40), br, tb); drum.rotation.x = Math.PI / 2;
  drum.material = br.clone(); drum.material.side = THREE.DoubleSide;
  const rotor = new THREE.Group(); tb.add(rotor);
  const blade = extrudeShape([[.008, -.003], [.042, -.006], [.043, .0], [.03, .004], [.008, .003]], .016, .0008, 1);
  for (let i = 0; i < 14; i++) { const b = mesh(blade, M.nickel(), rotor); b.rotation.z = i / 14 * Math.PI * 2; b.rotation.y = .35; }
  mesh(smoothLathe([[0, -.01], [.011, -.01], [.012, .0], [.009, .012], [0, .016]], 16, 24), br, rotor).rotation.x = Math.PI / 2;
  mesh(cyl(.0035, .09, 10), M.nickel(), tb, 0, 0, -.045).rotation.x = Math.PI / 2;     // the shaft out the back to the gears
  // gears on an iron bracket, meshing (ratio 24:14), turned by the turbine shaft
  const gearA = mesh(gearGeo(24, .042, .008, 5), br, g, .3, .075, .03), gearB = mesh(gearGeo(14, .026, .008, 0), br, g, .3 + .067, .075 + .018, .03);
  mesh(bevelBox(.012, .12, .01, .003), ir, g, .3, .06, .018); mesh(bevelBox(.012, .11, .01, .003), ir, g, .367, .06, .018);
  // second pipe: turbine to the back of the typewriter (left), copper, with a valve wheel
  mesh(tube([[.3, .12, .085], [.28, .2, .05], [.2, .24, -.02], [.0, .22, .02], [-.12, .15, .06]], .005, 50, 10), cu, g);
  const vw = mesh(new THREE.TorusGeometry(.016, .0025, 8, 24), ir, g, .27, .205, .04); vw.rotation.x = .6;
  for (let i = 0; i < 3; i++) { const s = mesh(cyl(.0015, .03, 6), ir, vw); s.rotation.z = i / 3 * Math.PI; }
  // green hydrogen cartridges in a little wire rack, one hosed to the bottle
  const cart = smoothLathe([[0, 0], [.017, 0], [.019, .004], [.019, .095], [.016, .108], [.008, .115], [.006, .122], [.0065, .13], [0, .13]], 60, 28);
  const lab = canvasTex((c, w, h) => { c.fillStyle = '#29573a'; c.fillRect(0, 0, w, h); c.fillStyle = '#d8cfb2'; c.fillRect(0, h * .35, w, h * .3);
    c.fillStyle = '#1d2a22'; c.font = 'bold 40px Arial'; for (let x = 10; x < w; x += 128) c.fillText('H2', x, h * .58);
    for (let i = 0; i < 600; i++) { c.fillStyle = `rgba(20,30,20,${rnd() * .25})`; c.fillRect(rnd() * w, rnd() * h, 3, 2); } }, 512, 128);
  const greenM = new THREE.MeshStandardMaterial({ map: lab, metalness: .5, roughness: .45 });
  const carts = [];
  for (let i = 0; i < 4; i++) { const c = mesh(cart, greenM, g, -.07 - (i % 2) * .042, 0, -.07 - (i >> 1) * .045); c.rotation.y = i * 1.3; carts.push(c);
    mesh(cyl(.0045, .012, 10), br, c, 0, .136, 0); }
  mesh(tube([[-.07, .14, -.07], [-.05, .2, -.04], [-.02, .17, -.01], [-.0, .21, .0]], .003, 24, 8), M.rubber(), g);
  for (const y of [.03, .085]) mesh(new THREE.TorusGeometry(.06, .0015, 6, 40), ir, g, -.09, y, -.09).rotation.x = Math.PI / 2;
  // steam puffs from the valve (soft billboards; drift up and fade)
  const puffTex = canvasTex((c, w, h) => { const gr = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, 'rgba(255,255,255,.55)'); gr.addColorStop(.5, 'rgba(255,255,255,.18)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, w, h); }, 64, 64);
  const puffs = []; for (let i = 0; i < 16; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex, transparent: true, depthWrite: false, opacity: 0, color: '#d8e0e4' })); g.add(s); puffs.push(s); }
  g.userData = { rotor, gearA, gearB, steamTube, puffs, CONE: V3(0, .44, 0) };
  g.update = (t, run, steam) => {   // run: turns of the turbine since start (closed-form), steam 0..1
    rotor.rotation.z = run * Math.PI * 2; gearA.rotation.z = run * Math.PI * 2 * .5; gearB.rotation.z = -run * Math.PI * 2 * .5 * 24 / 14 + .1;
    steamTube.material.uniforms.uTime.value = t; steamTube.material.uniforms.uOn.value = steam;
    puffs.forEach((p, i) => { const ph = ((t * .5 + i / puffs.length) % 1); p.position.set(.27 + ph * .03 + Math.sin(i * 7 + t) * .01, .21 + ph * .18, .04 + ph * .02);
      p.scale.setScalar(.02 + ph * .09); p.material.opacity = steam * Math.sin(ph * Math.PI) * .5; });
  };
  return g;
}

// ---------- the door-sized old mirror: a heavy molded frame (extruded, beveled), the glass desilvered and rusty ----------
export function rustTex(seed = 8) { reseed(seed); return canvasTex((c, w, h) => { c.fillStyle = '#2a2018'; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) { const x = rnd() * w, y = rnd() * h, r = 4 + rnd() * 40; const gr = c.createRadialGradient(x, y, 0, x, y, r);
    const col = rnd() < .5 ? '120,62,24' : rnd() < .5 ? '70,40,22' : '50,44,36'; gr.addColorStop(0, `rgba(${col},.5)`); gr.addColorStop(1, `rgba(${col},0)`); c.fillStyle = gr; c.fillRect(x - r, y - r, 2 * r, 2 * r); }
  for (let i = 0; i < 4000; i++) { c.fillStyle = `rgba(${rnd() < .5 ? '160,90,40' : '20,14,10'},${rnd() * .4})`; c.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 3, 1 + rnd() * 3); } }, 512, 1024); }
export function desilverTex(seed = 9) { reseed(seed); return canvasTex((c, w, h) => {   // r: how much silver is left; dark/brown blooms at the edges
  c.fillStyle = '#fff'; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 160; i++) { const edge = rnd() < .7; const x = edge ? (rnd() < .5 ? rnd() * w * .18 : w - rnd() * w * .18) : rnd() * w, y = edge ? rnd() * h : rnd() * h, r = 6 + rnd() * (edge ? 70 : 30);
    const gr = c.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${40 + rnd() * 60 | 0},${30 + rnd() * 30 | 0},20,${.5 + rnd() * .5})`); gr.addColorStop(1, 'rgba(60,40,20,0)'); c.fillStyle = gr; c.fillRect(x - r, y - r, 2 * r, 2 * r); }
  const v = c.createLinearGradient(0, h, 0, 0); v.addColorStop(0, 'rgba(70,45,20,.7)'); v.addColorStop(.25, 'rgba(70,45,20,0)'); c.fillStyle = v; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 3000; i++) { c.fillStyle = `rgba(30,20,10,${rnd() * .5})`; c.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2, 1 + rnd() * 2); } }, 512, 1024, false); }
export function makeMirrorFrame(w = .95, h = 2.1, seed = 8) {
  const g = new THREE.Group(); const rust = new THREE.MeshStandardMaterial({ map: rustTex(seed), metalness: .55, roughness: .75, color: '#b8a898' });
  const ring = (ow, oh, iw, ih, depth, bev) => { const s = new THREE.Shape(); s.moveTo(-ow / 2, -oh / 2); s.lineTo(ow / 2, -oh / 2); s.lineTo(ow / 2, oh / 2); s.lineTo(-ow / 2, oh / 2); s.closePath();
    const hl = new THREE.Path(); hl.moveTo(-iw / 2, -ih / 2); hl.lineTo(-iw / 2, ih / 2); hl.lineTo(iw / 2, ih / 2); hl.lineTo(iw / 2, -ih / 2); hl.closePath(); s.holes.push(hl);
    const geo = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelSegments: 4, curveSegments: 4 });
    const p = geo.attributes.position, uv = geo.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / ow + .5, p.getY(i) / oh + .5); return geo; };
  mesh(ring(w + .16, h + .16, w + .02, h + .02, .03, .02), rust, g, 0, 0, -.03);           // outer heavy molding
  mesh(ring(w + .03, h + .03, w - .02, h - .02, .02, .008), rust, g, 0, 0, .005);         // inner lip
  // a crest on top (a curved pediment), and two feet
  const crest = new THREE.Shape(); crest.moveTo(-w / 2 - .08, 0); crest.lineTo(w / 2 + .08, 0); crest.bezierCurveTo(w / 2, .06, w * .2, .16, 0, .19); crest.bezierCurveTo(-w * .2, .16, -w / 2, .06, -w / 2 - .08, 0);
  mesh(new THREE.ExtrudeGeometry(crest, { depth: .03, bevelEnabled: true, bevelThickness: .012, bevelSize: .012, bevelSegments: 3 }), rust, g, 0, h / 2 + .07, -.03);
  return g;
}

// ---------- curtains: cloth with real folds (pleats) that billows in gusts; moonlight shows through it ----------
export function makeCurtain(w = .7, h = 1.7, seed = 1) {
  const geo = new THREE.PlaneGeometry(w, h, 28, 40); const base = geo.attributes.position.array.slice();
  const tex = canvasTex((c, W2, H2) => { c.fillStyle = '#d9d4c6'; c.fillRect(0, 0, W2, H2); reseed(seed);
    for (let i = 0; i < 3000; i++) { c.fillStyle = `rgba(90,80,60,${rnd() * .08})`; c.fillRect(rnd() * W2, rnd() * H2, 1, 4); }
    for (let y = 0; y < H2; y += 3) { c.fillStyle = 'rgba(0,0,0,.03)'; c.fillRect(0, y, W2, 1); }
    const gr = c.createLinearGradient(0, H2, 0, 0); gr.addColorStop(0, 'rgba(110,90,50,.25)'); gr.addColorStop(.3, 'rgba(110,90,50,0)'); c.fillStyle = gr; c.fillRect(0, 0, W2, H2); }, 256, 512);
  const m = new THREE.MeshStandardMaterial({ map: tex, roughness: 1, side: THREE.DoubleSide, emissive: new THREE.Color('#8fa6d6'), emissiveMap: tex, emissiveIntensity: 0, transparent: true, opacity: .93 });
  const o = new THREE.Mesh(geo, m); o.castShadow = true; o.receiveShadow = true;
  o.update = (t, wind, inward = 1) => {   // wind 0..1; inward: billow toward the room (local +z)
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) { const x0 = base[i * 3], y0 = base[i * 3 + 1]; const v = Math.max(0, (h / 2 - y0) / h), u = x0 / w + .5;   // v: 0 at rod, 1 at hem
      const pleat = Math.sin(u * Math.PI * 11) * .018 * (1 - v * .4);
      const gust = wind * (.55 + .45 * Math.sin(t * 1.3 + seed) * Math.sin(t * .7 + 2));
      const bil = gust * inward * Math.pow(v, 1.6) * (.45 + .12 * Math.sin(t * 3.1 + u * 4 + seed)) + Math.sin(t * 4.3 + v * 5 + u * 3) * .025 * gust * v;
      const sway = gust * Math.pow(v, 2) * (.1 * Math.sin(t * 2.2 + seed * 2) + .06 * Math.sin(t * 5.1 + u * 6));
      p.setXYZ(i, x0 + sway * .6, y0 + bil * .25 * v, pleat + bil); }
    p.needsUpdate = true; geo.computeVertexNormals(); };
  return o;
}

// ---------- the cat: a true profile drawn with bezier curves (sitting: ears, brow, muzzle, chest, haunch, tail round the paws),
// extruded and heavily beveled so it is rounded like a body, not a cut-out. Kept small, backlit, never close. ----------
export function catSitting() {
  const s = new THREE.Shape();   // units: cm, facing +x, base at y=0
  s.moveTo(7.5, 0);
  s.bezierCurveTo(8.6, 2.5, 8.2, 8, 9.2, 12.5);            // front leg up to the chest
  s.bezierCurveTo(10.2, 16.5, 10.6, 19, 10.2, 20.6);        // chest, throat
  s.bezierCurveTo(11.4, 21.0, 12.6, 21.6, 13.2, 22.6);      // chin, mouth
  s.bezierCurveTo(13.9, 23.4, 14.0, 24.3, 13.7, 25.0);      // muzzle, nose
  s.bezierCurveTo(13.2, 26.0, 12.6, 26.6, 11.9, 27.4);      // the stop, brow
  s.bezierCurveTo(11.6, 28.2, 11.3, 29.4, 11.0, 31.6);      // front edge of the near ear
  s.lineTo(10.6, 32.4);                                      // ear tip (slightly rounded)
  s.bezierCurveTo(9.9, 31.2, 9.2, 29.8, 8.6, 28.9);          // back edge of the ear
  s.bezierCurveTo(8.2, 29.0, 7.8, 29.1, 7.4, 29.1);          // crown between the ears
  s.bezierCurveTo(7.1, 30.2, 6.8, 31.0, 6.5, 31.6);          // far ear, peeking behind
  s.bezierCurveTo(6.0, 30.6, 5.6, 29.4, 5.4, 28.2);
  s.bezierCurveTo(4.6, 27.2, 3.8, 25.6, 3.2, 23.6);          // back of the head, the nape
  s.bezierCurveTo(1.2, 21.2, -2.0, 18.2, -4.2, 14.6);        // the back slopes down
  s.bezierCurveTo(-6.6, 11.4, -8.4, 8.0, -8.2, 4.6);         // the haunch, round
  s.bezierCurveTo(-8.0, 2.0, -6.4, .4, -4.6, 0);              // down to the seat
  s.lineTo(7.5, 0);
  return s;
}
export function catLeaping() {   // mid-air, stretched: forelegs reaching forward-down, hind legs pushing back, tail streaming
  const s = new THREE.Shape();
  s.moveTo(17, 4.5);
  s.bezierCurveTo(16, 6, 14.5, 8.5, 13.5, 10.4);            // forelegs reaching (front edge)
  s.bezierCurveTo(14.6, 11.2, 15.6, 12.0, 16.2, 13.0);      // chin, muzzle
  s.bezierCurveTo(16.5, 13.8, 16.2, 14.6, 15.6, 15.2);
  s.bezierCurveTo(15.4, 16.2, 15.0, 17.4, 14.4, 18.4);      // ear
  s.bezierCurveTo(13.6, 17.4, 13.0, 16.6, 12.4, 16.2);
  s.bezierCurveTo(10, 16.4, 4, 15.6, -2, 14.4);             // the long back
  s.bezierCurveTo(-6, 13.6, -9, 12.4, -11.5, 10.8);         // rump
  s.bezierCurveTo(-14.5, 11.6, -18.5, 13.4, -22, 14.4);     // tail streaming up-back
  s.bezierCurveTo(-22.4, 13.8, -22.2, 13.2, -21.6, 13.0);
  s.bezierCurveTo(-18, 11.6, -15, 9.8, -12.8, 8.2);
  s.bezierCurveTo(-14.5, 6.0, -17, 3.2, -19, .8);           // hind legs pushing back
  s.bezierCurveTo(-18.4, .2, -17.6, 0, -17.0, .3);
  s.bezierCurveTo(-14, 2.8, -10.4, 5.4, -7.6, 6.6);
  s.bezierCurveTo(-3, 7.0, 4, 7.4, 9.2, 7.6);               // belly
  s.bezierCurveTo(11.5, 6.4, 13.6, 4.6, 15.6, 3.2);         // forelegs underside
  s.bezierCurveTo(16.4, 3.0, 17.2, 3.6, 17, 4.5);
  return s;
}
export function catGeo(shape, width = 7) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: width * .35, bevelEnabled: true, bevelThickness: width * .32, bevelSize: 1.1, bevelSegments: 6, curveSegments: 24 });
  g.translate(0, 0, -width * .175); g.scale(.01, .01, .01); g.computeVertexNormals(); return g;
}
export function catTail() {   // a sitting cat's tail lying round its paws: a tapered sweep
  const c = new THREE.CatmullRomCurve3([V3(-.06, .012, -.01), V3(-.02, .008, .035), V3(.04, .007, .04), V3(.085, .01, .03), V3(.1, .02, .022)]);
  const g = new THREE.TubeGeometry(c, 30, .011, 10); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const k = Math.floor(i / 11) / 30; const P = c.getPoint(k), r = 1 - k * .55;
    p.setXYZ(i, P.x + (p.getX(i) - P.x) * r, P.y + (p.getY(i) - P.y) * r, P.z + (p.getZ(i) - P.z) * r); }
  g.computeVertexNormals(); return g;
}

// ---------- glass ink bottle (old square-shouldered "umbrella"/cylinder ink, thick glass, a lip for the cork) ----------
export function inkBottleGeo(kind = 0) {
  const prof = kind === 0
    ? [[0, .002], [.022, .002], [.025, .006], [.026, .045], [.024, .055], [.014, .064], [.0105, .068], [.0105, .078], [.0125, .08], [.0122, .084], [.009, .085]]
    : [[0, .002], [.03, .002], [.032, .005], [.032, .03], [.026, .038], [.012, .045], [.0095, .048], [.0095, .056], [.0115, .058], [.011, .061], [.008, .062]];
  return smoothLathe(prof, 70, 36);
}
