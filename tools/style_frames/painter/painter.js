// painter.js - turns any rendered three.js frame into a moving oil painting (Van Gogh-like), by laying real strokes.
// 1) TENSOR: structure tensor of the (lifted) image at half res, then blurred -> a smooth "edge tangent flow".
// 2) UNDERPAINT: a soft, palette-shifted copy of the frame fills the canvas (no holes between strokes).
// 3) STROKES: three instanced layers of brush-stroke quads, coarse -> fine -> contour. Each stroke samples colour at its
//    centre, turns along the flow (or along a slow curl-noise SWIRL where the image is flat/dark: night, walls, sky),
//    gets its own hue lean (broken colour), bristle streaks and an impasto ridge lit from the top-left.
//    Detail strokes only where there is structure; dark-blue contour strokes only on strong edges.
// Usage: const P = makePainter(renderer, W, H); composer.renderToScreen = false; composer.render();
//        P.render(composer.readBuffer.texture, t, paintedFrameIndex);
import * as THREE from 'three';

export function makePainter(renderer, W, H, opt = {}) {
  const o = Object.assign({ gamma: 0.6, palette: 0.4, swirlScale: 1.5, layers: [
    { space: 9, len: 34, wid: 11, keep: -1.0 },        // body strokes everywhere
    { space: 5, len: 18, wid: 6, keep: 0.05 },          // detail where the image has structure
    { space: 4, len: 13, wid: 2.6, keep: 0.22, contour: 1 } ] }, opt);
  const hw = W / 2 | 0, hh = H / 2 | 0;
  const rtOpt = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
  const rtT = new THREE.WebGLRenderTarget(hw, hh, rtOpt), rtB = new THREE.WebGLRenderTarget(hw, hh, rtOpt);
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), qs = new THREE.Scene();
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; qs.add(quad);
  const vsq = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
  const lib = `
    float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
    float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
      return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
    float psi(vec2 p, float t){ return vn(p + vec2(t*.04, -t*.025)) + .45*vn(p*2.0 - vec2(t*.03, t*.05)); }
    float lum(vec3 c){ return dot(c, vec3(.3,.59,.11)); }
    vec3 lift(vec3 c){ return pow(max(c, 0.0), vec3(uGam)); }
    vec3 ramp(float l){
      vec3 c = mix(vec3(.025,.035,.08), vec3(.07,.13,.33), smoothstep(0.0,.1,l));
      c = mix(c, vec3(.15,.31,.6), smoothstep(.08,.3,l)); c = mix(c, vec3(.42,.6,.72), smoothstep(.28,.45,l));
      c = mix(c, vec3(.95,.82,.36), smoothstep(.42,.66,l)); c = mix(c, vec3(1.,.96,.8), smoothstep(.78,1.,l)); return c; }
    vec3 paintCol(vec3 c){ c = lift(c); float l = lum(c); return mix(mix(vec3(l), c, 1.6), ramp(l), uPal); }`;
  const U = { tColor: { value: null }, tT: { value: rtT.texture }, tB: { value: rtB.texture }, uRes: { value: new THREE.Vector2(W, H) },
    uTime: { value: 0 }, uSeed: { value: 0 }, uVort: { value: new THREE.Vector4(.5, .5, 0, .35) }, uSharp: { value: new THREE.Vector4(0, 0, 0, 0) }, uGam: { value: o.gamma }, uPal: { value: o.palette }, uSw: { value: o.swirlScale } };
  const head = `uniform sampler2D tColor, tT, tB; uniform vec2 uRes; uniform vec4 uVort, uSharp; uniform float uTime, uSeed, uGam, uPal, uSw;`;
  const tensorMat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: vsq, fragmentShader: head + lib + `
    varying vec2 vUv; float L(vec2 uv){ return lum(lift(texture2D(tColor, uv).rgb)); }
    void main(){ vec2 px = 1.0/uRes;
      float gx = (L(vUv+vec2(px.x*2.,0.)) - L(vUv-vec2(px.x*2.,0.)))*.5 + (L(vUv+vec2(px.x*2.,px.y*2.)) - L(vUv-vec2(px.x*2.,-px.y*2.)))*.25 + (L(vUv+vec2(px.x*2.,-px.y*2.)) - L(vUv-vec2(px.x*2.,px.y*2.)))*.25;
      float gy = (L(vUv+vec2(0.,px.y*2.)) - L(vUv-vec2(0.,px.y*2.)))*.5 + (L(vUv+vec2(px.x*2.,px.y*2.)) - L(vUv-vec2(-px.x*2.,px.y*2.)))*.25 + (L(vUv+vec2(-px.x*2.,px.y*2.)) - L(vUv-vec2(px.x*2.,px.y*2.)))*.25;
      gl_FragColor = vec4(gx*gx, gx*gy, gy*gy, sqrt(gx*gx+gy*gy)); }` });
  const blurMat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: vsq, fragmentShader: head + `
    varying vec2 vUv; void main(){ vec2 px = 2.0/uRes; vec4 s = vec4(0.); float ws = 0.;
      for (int i=-3;i<=3;i++) for (int j=-3;j<=3;j++){ float w = exp(-float(i*i+j*j)/6.0); s += texture2D(tT, vUv + vec2(float(i),float(j))*px*1.5)*w; ws += w; }
      gl_FragColor = s/ws; }` });
  const underMat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: vsq, fragmentShader: head + lib + `
    varying vec2 vUv; void main(){ vec2 px = 1.0/uRes; vec3 s = vec3(0.);
      for (int i=-2;i<=2;i++) for (int j=-2;j<=2;j++) s += texture2D(tColor, vUv + vec2(float(i),float(j))*px*4.0).rgb;
      vec2 e = min(vUv - uSharp.xy, uSharp.zw - vUv); float k = smoothstep(0.0, .012, min(e.x, e.y));
      gl_FragColor = vec4(mix(paintCol(s/25.0)*.85, paintCol(texture2D(tColor, vUv).rgb)*.95, k), 1.0); }` });
  quad.material = underMat;

  // ---- stroke layers ----
  const strokeScene = new THREE.Scene(); let sd = 12345; const rnd = () => (sd = (sd * 16807) % 2147483647, (sd - 1) / 2147483646);
  const base = new THREE.PlaneGeometry(1, 1);
  for (const [li, L] of o.layers.entries()) {
    const nx = Math.ceil(W / L.space), ny = Math.ceil(H / L.space), n = nx * ny, a = new Float32Array(n * 4), idx = [...Array(n).keys()];
    for (let i = n - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [idx[i], idx[j]] = [idx[j], idx[i]]; }   // random paint order
    idx.forEach((k, m) => { const gx = k % nx, gy = (k / nx) | 0;
      a.set([(gx + rnd()) * L.space / W, (gy + rnd()) * L.space / H, rnd(), rnd()], m * 4); });
    const g = new THREE.InstancedBufferGeometry(); g.index = base.index; g.setAttribute('position', base.attributes.position);
    g.setAttribute('aS', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = n;
    const m = new THREE.ShaderMaterial({ uniforms: Object.assign({}, U, { uLen: { value: L.len }, uWid: { value: L.wid }, uKeep: { value: L.keep }, uCont: { value: L.contour ? 1 : 0 } }),
      transparent: true, depthTest: false, depthWrite: false,
      vertexShader: head + lib + `
        uniform float uLen, uWid, uKeep, uCont; attribute vec4 aS;
        varying vec2 vQ; varying vec3 vCol; varying float vAng, vR;
        void main(){
          vec2 pos = aS.xy + (vec2(h(aS.zw + uSeed*.13), h(aS.wz + uSeed*.17)) - .5)*1.2/uRes;   // a slight re-paint each frame
          vec4 B = texture2D(tB, pos); float edgeRaw = texture2D(tT, pos).a;
          float tr = B.x+B.z, det = B.x*B.z-B.y*B.y, s = sqrt(max(tr*tr*.25-det, 0.0)), l1 = tr*.5+s, l2 = tr*.5-s;
          vec2 gdir = vec2(l1-B.z, B.y); vec2 tang = dot(gdir,gdir) > 1e-12 ? normalize(vec2(-gdir.y, gdir.x)) : vec2(1.,0.);
          float coh = tr > 1e-9 ? (l1-l2)/(l1+l2) : 0.0, w = clamp(coh*smoothstep(0.0, .004, l1)*1.4, 0.0, 1.0);
          vec2 p = pos*vec2(uRes.x/uRes.y, 1.0)*uSw; float e = .03;
          vec2 sw = vec2(psi(p+vec2(0.,e),uTime)-psi(p-vec2(0.,e),uTime), -(psi(p+vec2(e,0.),uTime)-psi(p-vec2(e,0.),uTime)));
          sw = dot(sw,sw) > 1e-12 ? normalize(sw) : vec2(1.,0.);
          // optional VORTEX (uVort = centre x, y in uv, strength 0..1, inward pull): strokes wheel around a point, like
          // Van Gogh's halos round a light, or water going out of a basin. Strength 0 = the painter as before.
          vec2 rv = (pos - uVort.xy)*vec2(uRes.x/uRes.y, 1.0); float vw = uVort.z*exp(-dot(rv,rv)*1.6);
          if (vw > 0.001) { vec2 vd = normalize(vec2(-rv.y, rv.x) - rv*uVort.w + 1e-5); sw = normalize(mix(sw, vd, clamp(vw*1.6, 0.0, 1.0)) + 1e-5); w *= 1.0 - clamp(vw, 0.0, .85); }
          if (dot(tang, sw) < 0.0) tang = -tang;
          vec2 d = normalize(mix(sw, tang, w) + 1e-5);
          float ang = atan(d.y, d.x) + (aS.z - .5)*.25;
          vec3 c = paintCol(texture2D(tColor, pos).rgb); float l = lum(c);
          vec3 lean = mix(vec3(.82,1.08,1.02), vec3(1.08,.86,1.12), aS.z);              // broken colour
          c *= lean*(.78 + .44*aS.w);
          c = mix(c, c*vec3(1.3,1.15,.6), step(.75, aS.w)*smoothstep(.2,.6,l)*.8);
          c = mix(c, c + vec3(.0,.04,.03), step(aS.z, .15)*(1.0 - smoothstep(.0,.2,l)));   // green-blue strokes in the dark    // yellow flecks in the light
          vec2 se = min(pos - uSharp.xy, uSharp.zw - pos); float keep = 1.0 - step(0.0, min(se.x, se.y) - aS.w*.012);   // OPTIONAL sharp rect (uSharp = x0,y0,x1,y1 in uv): no strokes there
          if (uKeep > 0.0) keep *= step(uKeep, uCont > .5 ? edgeRaw : sqrt(B.w*B.w + .0)*1.0);
          if (uCont > .5) c = mix(vec3(.05,.08,.2), c*.35, .35);
          vCol = c; vAng = ang; vR = aS.z*37.0 + aS.w*11.0;
          vQ = position.xy + .5;
          vec2 loc = vec2(position.x*uLen*(.75 + .5*aS.w), position.y*uWid);
          vec2 rot = vec2(loc.x*cos(ang) - loc.y*sin(ang), loc.x*sin(ang) + loc.y*cos(ang));
          vec2 px = pos*uRes + rot;
          gl_Position = keep > .5 ? vec4(px/uRes*2.0 - 1.0, 0.0, 1.0) : vec4(2.,2.,2.,1.);
        }`,
      fragmentShader: `varying vec2 vQ; varying vec3 vCol; varying float vAng, vR;
        float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
        void main(){ float u = vQ.x, v = vQ.y;
          float br = h(vec2(floor(v*7.0) + vR, vR*.3));                      // bristle lines run along the stroke
          float rag = h(vec2(floor(u*10.0), vR))*.18;
          float a = smoothstep(0.0, .16 + rag, u)*smoothstep(1.0, .72 - rag*.5, u)*smoothstep(0.0, .2 + br*.1, v)*smoothstep(1.0, .8 - br*.1, v);
          a *= .75 + .25*br; if (a < .06) discard;
          float dh = cos(3.14159*v)*(.6 + .4*br);
          vec2 n2 = vec2(-sin(vAng), cos(vAng))*(-dh*.45);
          float lit = dot(normalize(vec3(n2, 1.0)), normalize(vec3(-.5,.6,.65)));
          vec3 c = vCol*(.82 + .3*br) + (lit - .8)*.3*(.25 + vCol);
          gl_FragColor = vec4(c, min(1.0, a*1.15)); }` });
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = li; strokeScene.add(mesh);
  }
  return {
    uniforms: U,
    render(tex, t, frame) {
      U.tColor.value = tex; U.uTime.value = t; U.uSeed.value = frame;
      const ac = renderer.autoClear;
      quad.material = tensorMat; renderer.setRenderTarget(rtT); renderer.render(qs, cam);
      quad.material = blurMat; renderer.setRenderTarget(rtB); renderer.render(qs, cam);
      quad.material = underMat; renderer.setRenderTarget(null); renderer.render(qs, cam);
      renderer.autoClear = false; renderer.render(strokeScene, cam); renderer.autoClear = ac;
    }
  };
}
