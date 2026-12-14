// Eclipse 42 Rev C + RGB - interactive 3D demo (three.js r169, ES modules, no build step needed).
// Assets come from window.ECLIPSE_ASSETS (inlined data: URLs in index.html, or relative URLs in index-modules.html).
// Two builds: Rev C printed case (tub + translucent light ring) and option A "naked sandwich" (clear acrylic bottom).
// Lights: 27 LEDs per half (6 WS2812B underglow facing down + 21 SK6812MINI-E per-key facing up), positions from the GLB.
// No three.js lights are used for the LEDs: a shared uniform array (54 positions + colours) is read by a small
// emissive shader chunk on the caps, switch housings, plate, light ring and clear parts, plus an additive desk decal
// and an HDR bloom pass.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/RoomEnvironment.js';
import { toCreasedNormals } from 'three/addons/BufferGeometryUtils.js';

const A = window.ECLIPSE_ASSETS;
const Q = new URLSearchParams(location.search);
const SHOT = Q.has('shot');
const DEG = Math.PI / 180;
const $ = (id) => document.getElementById(id);
const qn = (k, d) => (Q.has(k) ? +Q.get(k) : d);

const EFFECTS = ['solid', 'breathe', 'spectrum', 'swirl', 'reactive'];
const state = {
  build: Q.get('build') === 'sandwich' ? 'sandwich' : 'revc',
  dark: Q.get('dark') === '1' || ['hero-dark', 'hero-rgb'].includes(Q.get('view')),
  exploded: Q.get('exploded') === '1',
  internals: Q.get('internals') === '1',
  xray: Q.get('xray') === '1',
  labels: Q.get('labels') === '1',
  caps: Q.get('caps') === 'accent' ? 'accent' : 'black',
  layer: Math.max(0, ['BASE', 'LOWER', 'RAISE', 'ADJ'].indexOf((Q.get('layer') || 'BASE').toUpperCase())),
  sound: true,
  explodeT: 0, showT: 1, xrayT: 0,
  rgb: {
    on: Q.get('rgb') !== '0',
    ug: Q.get('ug') !== '0',
    effect: EFFECTS.includes(Q.get('effect')) ? Q.get('effect') : 'solid',
    hue: qn('hue', 200),          // ZMK CONFIG_ZMK_RGB_UNDERGLOW_HUE_START=200
    bri: Math.min(40, qn('bri', 10)), // real %, firmware: BRT_START 25 % of BRT_MAX 40 % = 10 %
    spd: qn('spd', 3),            // ZMK default SPD_START = 3
  },
};
state.explodeT = state.exploded ? 1 : 0;

// ------------------------------------------------------------------ renderer / scene
const W = SHOT ? +(Q.get('w') || 1920) : innerWidth;
const H = SHOT ? +(Q.get('h') || 1080) : innerHeight;
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: SHOT, powerPreference: 'high-performance' });
const DPR = SHOT ? +(Q.get('dpr') || 1) : Math.min(devicePixelRatio, 2);
renderer.setPixelRatio(DPR);
renderer.setSize(W, H);
renderer.toneMapping = THREE.NoToneMapping; // tone mapping (ACES) + sRGB happen in the composite pass
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
$('stage').appendChild(renderer.domElement);
window.__eclipseStarted = true;

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(28, W / H, 10, 6000);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 90;
controls.maxDistance = 1600;
controls.maxPolarAngle = 88 * DEG;

// lights (scene lights only; the LEDs are emissive, see GLOW below)
const hemi = new THREE.HemisphereLight(0xffffff, 0x303034, 0.35);
scene.add(hemi);
const key = new THREE.DirectionalLight(0xfff4e8, 2.4);
key.position.set(-220, 520, -160);
key.castShadow = true;
key.shadow.mapSize.set(SHOT ? 4096 : 2048, SHOT ? 4096 : 2048);
Object.assign(key.shadow.camera, { left: -300, right: 300, top: 220, bottom: -220, near: 100, far: 1400 });
key.shadow.bias = -0.0004;
key.shadow.normalBias = 0.35;
key.shadow.radius = 4;
scene.add(key);
const spot = new THREE.SpotLight(0xe8efff, 0, 0, 15 * DEG, 0.8, 0);
spot.position.set(-140, 760, 420);
spot.castShadow = true;
spot.shadow.mapSize.set(SHOT ? 4096 : 2048, SHOT ? 4096 : 2048);
spot.shadow.bias = -0.0003; spot.shadow.normalBias = 0.35;
spot.shadow.camera.near = 300; spot.shadow.camera.far = 1600;
scene.add(spot, spot.target);
const rim = new THREE.DirectionalLight(0x9fd8ff, 0.0);
rim.position.set(380, 160, -420);
scene.add(rim);
const fill = new THREE.DirectionalLight(0xdfe8ff, 0.5);
fill.position.set(300, 240, 420);
scene.add(fill);

const CZ = 46; // keyboard centred on the origin (CAD glb is mm, Y up, z toward the user)

// ------------------------------------------------------------------ post: HDR target + bloom + ACES composite
const post = (() => {
  const vs = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
  const opts = { type: THREE.HalfFloatType, depthBuffer: false };
  const rt = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 });
  const NM = 6, mips = Array.from({ length: NM }, () => new THREE.WebGLRenderTarget(1, 1, opts));
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false;
  const qs = new THREE.Scene(); qs.add(quad);
  const qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const sm = (fs, u) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: fs, depthTest: false, depthWrite: false, toneMapped: false });
  const pre = sm(`uniform sampler2D t; uniform vec2 px; uniform float th; varying vec2 vUv;
    vec3 f(vec2 o){ vec3 c = min(texture2D(t, vUv + o * px).rgb, vec3(24.0)); float l = max(c.r, max(c.g, c.b)); return c * max(l - th, 0.0) / max(l, 1e-4); }
    void main(){ gl_FragColor = vec4((f(vec2(-1.0,-1.0)) + f(vec2(1.0,-1.0)) + f(vec2(-1.0,1.0)) + f(vec2(1.0,1.0))) * 0.25, 1.0); }`,
  { t: { value: null }, px: { value: new THREE.Vector2() }, th: { value: 1 } });
  const down = sm(`uniform sampler2D t; uniform vec2 px; varying vec2 vUv;
    void main(){ vec3 c = texture2D(t, vUv).rgb * 4.0 + texture2D(t, vUv + vec2(-px.x,-px.y)).rgb + texture2D(t, vUv + vec2(px.x,-px.y)).rgb
      + texture2D(t, vUv + vec2(-px.x,px.y)).rgb + texture2D(t, vUv + vec2(px.x,px.y)).rgb; gl_FragColor = vec4(c / 8.0, 1.0); }`,
  { t: { value: null }, px: { value: new THREE.Vector2() } });
  const up = sm(`uniform sampler2D t; uniform vec2 px; uniform float k; varying vec2 vUv;
    void main(){ vec3 c = texture2D(t, vUv + vec2(-2.0*px.x, 0.0)).rgb + texture2D(t, vUv + vec2(2.0*px.x, 0.0)).rgb
      + texture2D(t, vUv + vec2(0.0, -2.0*px.y)).rgb + texture2D(t, vUv + vec2(0.0, 2.0*px.y)).rgb
      + 2.0 * (texture2D(t, vUv + px).rgb + texture2D(t, vUv - px).rgb + texture2D(t, vUv + vec2(px.x,-px.y)).rgb + texture2D(t, vUv + vec2(-px.x,px.y)).rgb);
      gl_FragColor = vec4(c / 12.0 * k, 1.0); }`,
  { t: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 1 } });
  up.blending = THREE.AdditiveBlending; up.transparent = true;
  const comp = sm(`uniform sampler2D t; uniform sampler2D b; uniform float s; uniform float ex; uniform vec2 seed; varying vec2 vUv;
    vec3 RRT(vec3 v){ vec3 a = v * (v + 0.0245786) - 0.000090537; vec3 bb = v * (0.983729 * v + 0.4329510) + 0.238081; return a / bb; }
    vec3 aces(vec3 c){
      const mat3 I = mat3(vec3(0.59719, 0.07600, 0.02840), vec3(0.35458, 0.90834, 0.13383), vec3(0.04823, 0.01566, 0.83777));
      const mat3 O = mat3(vec3(1.60475, -0.10208, -0.00327), vec3(-0.53108, 1.10813, -0.07276), vec3(-0.07367, -0.00605, 1.07602));
      c *= ex / 0.6; c = O * RRT(I * c); return clamp(c, 0.0, 1.0); }
    vec3 srgb(vec3 c){ return mix(pow(c, vec3(0.41666)) * 1.055 - 0.055, c * 12.92, vec3(lessThanEqual(c, vec3(0.0031308)))); }
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ vec3 c = texture2D(t, vUv).rgb + s * texture2D(b, vUv).rgb;
      vec3 o = srgb(aces(c)) + (h(gl_FragCoord.xy + seed) - 0.5) / 255.0; gl_FragColor = vec4(o, 1.0); }`,
  { t: { value: null }, b: { value: null }, s: { value: 0.6 }, ex: { value: 1 }, seed: { value: new THREE.Vector2() } });
  let w = 0, h = 0;
  function size() {
    const v = renderer.getDrawingBufferSize(new THREE.Vector2());
    if (v.x === w && v.y === h) return; w = v.x; h = v.y;
    rt.setSize(w, h);
    let mw = Math.max(1, w >> 1), mh = Math.max(1, h >> 1);
    for (const m of mips) { m.setSize(mw, mh); mw = Math.max(1, mw >> 1); mh = Math.max(1, mh >> 1); }
  }
  function pass(mat, target) { quad.material = mat; renderer.setRenderTarget(target); renderer.render(qs, qc); }
  return {
    bloom: { th: 1.0, s: 0.6 },
    render() {
      size();
      renderer.setRenderTarget(rt); renderer.render(scene, camera);
      pre.uniforms.t.value = rt.texture; pre.uniforms.px.value.set(0.5 / w, 0.5 / h); pre.uniforms.th.value = this.bloom.th;
      pass(pre, mips[0]);
      for (let i = 1; i < NM; i++) { down.uniforms.t.value = mips[i - 1].texture; down.uniforms.px.value.set(1 / mips[i - 1].width, 1 / mips[i - 1].height); pass(down, mips[i]); }
      renderer.autoClear = false;
      for (let i = NM - 1; i > 0; i--) { up.uniforms.t.value = mips[i].texture; up.uniforms.px.value.set(0.5 / mips[i].width, 0.5 / mips[i].height); up.uniforms.k.value = 1; pass(up, mips[i - 1]); }
      renderer.autoClear = true;
      comp.uniforms.t.value = rt.texture; comp.uniforms.b.value = mips[0].texture; comp.uniforms.s.value = this.bloom.s;
      comp.uniforms.ex.value = renderer.toneMappingExposure; comp.uniforms.seed.value.set(Math.random() * 100, Math.random() * 100);
      if (SHOT) comp.uniforms.seed.value.set(1, 2);
      pass(comp, null);
    },
  };
})();

// ------------------------------------------------------------------ LED glow: shared uniforms + shader chunk
// Slot layout (= data chain index per half): half L = 0..26, half R = 27..53.
// Slots 0..5 = underglow in chain order LED3, LED2, LED1, LED4, LED5, LED6; slots 6..26 = per-key snake (see CHAIN_KEYS).
const NL = 54;
const GLOW = {
  uLedP: { value: Array.from({ length: NL }, () => new THREE.Vector3(0, -999, 0)) },
  uLedC: { value: Array.from({ length: NL }, () => new THREE.Vector3()) },
  uRoot: { value: new THREE.Vector3() },
  uFade: { value: 1 },
};
const GLOW_PARS = `
uniform vec3 uLedP[54]; uniform vec3 uLedC[54]; uniform vec3 uRoot; uniform int uBase; uniform float uK; uniform float uFade;
varying vec3 vGW; varying vec3 vGN; varying float vGH;
vec3 ledGlow() {
  vec3 p = vGW - uRoot; vec3 acc = vec3(0.0);
#if GLOW_MODE == 1
  // keycap: light reflected up from the plate and through the switch reaches the lower skirt; the dished top stays dark
  for (int i = 6; i < 27; i++) { vec2 d = p.xz - uLedP[uBase + i].xz; acc += uLedC[uBase + i] * exp(-dot(d, d) / 150.0); }
  acc *= exp(-max(vGH, 0.0) / 1.5) * (0.55 + 0.45 * clamp(1.0 - vGN.y, 0.0, 1.0));
#elif GLOW_MODE == 2
  // switch top housing (PC, milky): lit from the LED under its front edge
  for (int i = 6; i < 27; i++) { vec3 d = p - uLedP[uBase + i]; acc += uLedC[uBase + i] * exp(-dot(d.xz, d.xz) / 40.0 - max(d.y, 0.0) / 5.0); }
#elif GLOW_MODE == 3
  // plate top: light escaping through the switch cut-out around each housing
  for (int i = 6; i < 27; i++) { vec2 d = p.xz - uLedP[uBase + i].xz; acc += uLedC[uBase + i] * exp(-dot(d, d) / 90.0); }
  acc *= clamp(vGN.y, 0.0, 1.0);
#elif GLOW_MODE == 4
  // translucent PETG light ring: lit from inside by the 6 underglow LEDs of its half
  vec3 avg = vec3(0.0);
  for (int i = 0; i < 6; i++) { vec2 d = p.xz - uLedP[uBase + i].xz; acc += uLedC[uBase + i] * exp(-dot(d, d) / 1100.0); avg += uLedC[uBase + i]; }
  acc += avg * 0.012;
#elif GLOW_MODE == 5
  // clear acrylic / clear PETG: light caught at the cut edges, a little in the faces
  for (int i = 0; i < 6; i++) { vec2 d = p.xz - uLedP[uBase + i].xz; acc += uLedC[uBase + i] * exp(-dot(d, d) / 1400.0); }
  acc *= 0.25 + 1.6 * (1.0 - abs(vGN.y));
#endif
  acc *= uK * uFade;
  return acc / (1.0 + 0.35 * max(acc.r, max(acc.g, acc.b)));
}
`;
function addGlow(material, mode, half, k) {
  const uBase = { value: half === 'R' ? 27 : 0 }, uK = { value: k };
  material.userData.glowK = uK;
  material.defines = Object.assign({}, material.defines, { GLOW_MODE: mode });
  material.customProgramCacheKey = () => 'glow' + mode;
  material.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, { uLedP: GLOW.uLedP, uLedC: GLOW.uLedC, uRoot: GLOW.uRoot, uFade: GLOW.uFade, uBase, uK });
    sh.vertexShader = 'varying vec3 vGW; varying vec3 vGN; varying float vGH;\n' + sh.vertexShader.replace('#include <project_vertex>',
      '#include <project_vertex>\n vGW = (modelMatrix * vec4(transformed, 1.0)).xyz; vGN = normalize(mat3(modelMatrix) * objectNormal); vGH = position.y;');
    sh.fragmentShader = GLOW_PARS + sh.fragmentShader.replace('#include <emissivemap_fragment>',
      '#include <emissivemap_fragment>\n totalEmissiveRadiance += ledGlow();');
  };
  return material;
}

// ------------------------------------------------------------------ procedural textures
function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function rand(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

function noiseTex(size, amp, seed) {
  const c = canvas(size, size), g = c.getContext('2d'), img = g.createImageData(size, size), r = rand(seed);
  for (let i = 0; i < size * size; i++) { const v = 128 + (r() - 0.5) * amp; img.data.set([v, v, v, 255], i * 4); }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

function woodTex(dark) {
  const c = canvas(2048, 1024), g = c.getContext('2d'), r = rand(7);
  g.fillStyle = dark ? '#121214' : '#3b2618'; g.fillRect(0, 0, 2048, 1024);
  for (let i = 0; i < 520; i++) {
    const y0 = r() * 1024, a = 3 + r() * 14, f = 0.0008 + r() * 0.0025, ph = r() * 6;
    const l = dark ? 10 + r() * 14 : 40 + r() * 45;
    g.strokeStyle = dark ? `rgba(${l},${l},${l + 3},${0.25 + r() * 0.35})` : `rgba(${l + 50},${l + 22},${l},${0.05 + r() * 0.14})`;
    g.lineWidth = 1.5 + r() * 7; g.beginPath();
    for (let x = 0; x <= 2048; x += 16) { const y = y0 + Math.sin(x * f + ph) * a + Math.sin(x * f * 3.1 + ph * 2) * a * 0.3; x ? g.lineTo(x, y) : g.moveTo(x, y); }
    g.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = renderer.capabilities.getMaxAnisotropy(); return t;
}

function matTex(dark) {
  const c = canvas(1024, 512), g = c.getContext('2d'), r = rand(11);
  g.fillStyle = dark ? '#0d0e11' : '#45464a'; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 60000; i++) { const v = (dark ? 14 : 58) + r() * 26; g.fillStyle = `rgba(${v},${v},${v + 4},0.35)`; g.fillRect(r() * 1024, r() * 512, 1.3, 1.3); }
  g.strokeStyle = dark ? 'rgba(90,110,130,0.35)' : 'rgba(150,150,155,0.45)'; g.setLineDash([7, 6]); g.lineWidth = 2.2;
  g.beginPath(); g.roundRect(14, 14, 996, 484, 26); g.stroke();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = renderer.capabilities.getMaxAnisotropy(); return t;
}

function roundRectShape(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s;
}

// ------------------------------------------------------------------ desk + mat
const desk = new THREE.Mesh(new THREE.PlaneGeometry(7000, 7000), new THREE.MeshStandardMaterial({ roughness: 0.55, metalness: 0 }));
desk.rotation.x = -Math.PI / 2; desk.position.y = -4.2; desk.receiveShadow = true; scene.add(desk);
const mat = new THREE.Mesh(new THREE.ShapeGeometry(roundRectShape(820, 400, 28), 12), new THREE.MeshStandardMaterial({ roughness: 0.95, metalness: 0 }));
{ // planar UVs for the mat
  const p = mat.geometry.attributes.position, uv = mat.geometry.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 820 + 0.5, p.getY(i) / 400 + 0.5);
}
mat.rotation.x = -Math.PI / 2; mat.position.y = -2.0; mat.receiveShadow = true; scene.add(mat);
const matEdge = new THREE.Mesh(new THREE.ExtrudeGeometry(roundRectShape(820, 400, 28), { depth: 2.0, bevelEnabled: false, curveSegments: 12 }),
  new THREE.MeshStandardMaterial({ color: 0x18191c, roughness: 0.9 }));
matEdge.rotation.x = -Math.PI / 2; matEdge.position.y = -4.15; matEdge.receiveShadow = true; scene.add(matEdge);

// Underglow on the desk: an additive decal on the mat. It reads the same LED uniforms (underglow slots only).
// Sandwich: the LEDs shine straight down through clear acrylic, ~16 mm above the mat -> bright, fairly tight pools.
// Rev C: light only escapes through the translucent ring -> a faint, wide halo around the case edge.
const deskGlowMat = new THREE.ShaderMaterial({
  uniforms: { uLedP: GLOW.uLedP, uLedC: GLOW.uLedC, uRoot: GLOW.uRoot, uS2: { value: 700 }, uK: { value: 1 }, uAlb: { value: 1 } },
  vertexShader: 'varying vec3 vP; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
  fragmentShader: `uniform vec3 uLedP[54]; uniform vec3 uLedC[54]; uniform vec3 uRoot; uniform float uS2; uniform float uK; varying vec3 vP;
    void main(){ vec3 p = vP - uRoot; vec3 acc = vec3(0.0);
      for (int h = 0; h < 2; h++) for (int i = 0; i < 6; i++) { int j = h * 27 + i; vec2 d = p.xz - uLedP[j].xz;
        float r2 = dot(d, d); acc += uLedC[j] * (exp(-r2 / uS2) + 0.18 * exp(-r2 / (uS2 * 6.0))); }
      gl_FragColor = vec4(acc * uK, 1.0); }`,
  transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false,
});
const deskGlow = new THREE.Mesh(new THREE.PlaneGeometry(760, 360), deskGlowMat);
deskGlow.rotation.x = -Math.PI / 2; deskGlow.position.y = -1.96; deskGlow.renderOrder = 0; scene.add(deskGlow);

function applyTheme() {
  const d = state.dark;
  desk.material.map = woodTex(d); desk.material.map.repeat.set(3, 5); desk.material.color.set(d ? 0x6a6a70 : 0xffffff); desk.material.roughness = d ? 0.85 : 0.55; desk.material.needsUpdate = true;
  mat.material.map = matTex(d); mat.material.needsUpdate = true;
  scene.background = new THREE.Color(d ? 0x050608 : 0x2a2420);
  scene.fog = new THREE.Fog(d ? 0x050608 : 0x2a2420, 900, 2600);
  key.intensity = d ? 0 : 2.8; key.visible = !d; spot.intensity = d ? 6.5 : 0; spot.visible = d; key.color.set(d ? 0xd8e4ff : 0xfffaf4);
  rim.intensity = d ? 1.1 : 0.6; fill.intensity = d ? 0.08 : 0.5;
  hemi.intensity = d ? 0.05 : 0.25;
  scene.environmentIntensity = d ? 0.11 : 0.42;
  renderer.toneMappingExposure = d ? 1.15 : 1.0;
  post.bloom.th = d ? 0.85 : 1.6; post.bloom.s = d ? 0.75 : 0.45;
  document.body.classList.toggle('dark', d);
  for (const b of Object.values(builds)) for (const o of Object.values(b.oled)) o.glow.material.opacity = d ? 1 : 0.35;
}

// ------------------------------------------------------------------ GLB parse (positions + indices only; no loader needed)
async function loadGLB(url) {
  const buf = await (await fetch(url)).arrayBuffer();
  const dv = new DataView(buf);
  const jlen = dv.getUint32(12, true);
  const json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, jlen)));
  const binOff = 20 + jlen + 8;
  const acc = (i) => {
    const a = json.accessors[i], bv = json.bufferViews[a.bufferView];
    const off = binOff + (bv.byteOffset || 0) + (a.byteOffset || 0);
    const n = a.count * ({ SCALAR: 1, VEC3: 3 }[a.type]);
    const T = { 5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array }[a.componentType];
    return new T(buf.slice(off, off + n * T.BYTES_PER_ELEMENT));
  };
  return json.nodes.map((node) => {
    const prim = json.meshes[node.mesh].primitives[0];
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(acc(prim.attributes.POSITION), 3));
    g.setIndex(new THREE.BufferAttribute(acc(prim.indices), 1));
    return { name: node.name, geometry: g };
  });
}

// ------------------------------------------------------------------ DSA keycap (procedural; same footprint as the CAD cap)
function rrRing(w, d, r, C, E = 6) { // rounded-rect ring: per corner C arc steps + E straight-edge steps (even shading)
  const pts = [], cs = [[w / 2 - r, d / 2 - r, 0], [-w / 2 + r, d / 2 - r, 90], [-w / 2 + r, -d / 2 + r, 180], [w / 2 - r, -d / 2 + r, 270]];
  cs.forEach(([cx, cz, a0], k) => {
    for (let i = 0; i < C; i++) { const a = (a0 + (90 * i) / C) * DEG; pts.push([cx + r * Math.cos(a), cz + r * Math.sin(a)]); }
    const a = (a0 + 90) * DEG, p0 = [cx + r * Math.cos(a), cz + r * Math.sin(a)];
    const [nx, nz, na] = cs[(k + 1) % 4], q = [nx + r * Math.cos(na * DEG), nz + r * Math.sin(na * DEG)];
    for (let i = 0; i < E; i++) pts.push([p0[0] + (q[0] - p0[0]) * i / E, p0[1] + (q[1] - p0[1]) * i / E]);
  });
  return pts;
}
const capCache = {};
function dsaCap(u) {
  if (capCache[u]) return capCache[u];
  const Hh = 7.6, bw = u === 1 ? 18 : 27.5, bd = 18, tw = bw - 5.3, td = 12.7, C = 8, fr = 1.1, dish = 0.7;
  const R2 = (tw / 2 + fr) ** 2 + (td / 2 + fr) ** 2;
  const rings = []; // [w, d, r, y]
  const WALL = 6;
  for (let i = 0; i <= WALL; i++) { const t = i / WALL, e = t; rings.push([bw + (tw + 2 * fr - bw) * e, bd + (td + 2 * fr - bd) * e, 1.2 + 1.6 * t, (Hh - fr) * t * (1 + 0.02 * Math.sin(Math.PI * t))]); }
  for (let i = 1; i <= 5; i++) { const a = (i / 5) * 90 * DEG; rings.push([tw + 2 * fr * Math.cos(a), td + 2 * fr * Math.cos(a), 2.8 - 0.4 * (i / 5), Hh - fr + fr * Math.sin(a)]); }
  const TOP = 12;
  for (let i = 1; i <= TOP; i++) { const s = 1 - i / TOP * 0.98; rings.push([tw * s, td * s, Math.max(0.2, 2.4 * s), Hh]); }
  const pos = [], uv = [], idx = [];
  const P = 4 * (C + 6);
  rings.forEach(([w, d, r, y], k) => {
    const top = k > WALL + 5 - 1;
    for (const [x, z] of rrRing(w, d, Math.min(r, w / 2 - 0.01, d / 2 - 0.01), C)) {
      const wgt = Math.min(1, Math.max(0, (y - (Hh - fr)) / fr));
      pos.push(x, y - wgt * dish * Math.max(0, 1 - (x * x + z * z) / R2), z);
      // top surface (incl. fillet end) maps onto the legend texture; walls sample the blank border
      uv.push(top ? 0.5 + x / (tw + 1) : 0.01, top ? 0.5 - z / (td + 1) : 0.01);
    }
  });
  for (let k = 0; k < rings.length - 1; k++) for (let i = 0; i < P; i++) {
    const a = k * P + i, b = k * P + ((i + 1) % P), c = (k + 1) * P + i, d = (k + 1) * P + ((i + 1) % P);
    idx.push(a, c, b, b, c, d);
  }
  const centre = pos.length / 3; pos.push(0, Hh - dish, 0); uv.push(0.5, 0.5);
  const last = (rings.length - 1) * P;
  for (let i = 0; i < P; i++) idx.push(last + i, centre, last + ((i + 1) % P));
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals();
  return (capCache[u] = g);
}

// ------------------------------------------------------------------ materials
const pbtBump = noiseTex(256, 120, 3); pbtBump.repeat.set(3, 3);
const BASE_MAT = {
  tray: () => new THREE.MeshPhysicalMaterial({ color: 0x151518, roughness: 0.62, metalness: 0, clearcoat: 0.08, clearcoatRoughness: 0.6 }),
  ring: () => new THREE.MeshPhysicalMaterial({ color: 0x4f565d, roughness: 0.42, metalness: 0, transparent: true, opacity: 0.78, clearcoat: 0.2, clearcoatRoughness: 0.5 }),
  frame: () => new THREE.MeshPhysicalMaterial({ color: 0x18181b, roughness: 0.62, metalness: 0, clearcoat: 0.12, clearcoatRoughness: 0.5 }),
  plate: () => new THREE.MeshPhysicalMaterial({ color: 0x2a2e33, roughness: 0.4, envMapIntensity: 0.5, transparent: true, opacity: 0.7, depthWrite: false, side: THREE.DoubleSide }),
  'switch-plate': () => new THREE.MeshPhysicalMaterial({ color: 0x17171a, roughness: 0.45, metalness: 0.05, clearcoat: 0.3, clearcoatRoughness: 0.35 }),
  'bottom-plate': () => new THREE.MeshPhysicalMaterial({ color: 0xdfeefa, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.2, clearcoat: 0.35, clearcoatRoughness: 0.05, envMapIntensity: 0.55, depthWrite: false, side: THREE.DoubleSide }),
  'clear-petg': () => new THREE.MeshPhysicalMaterial({ color: 0xd8e0ea, roughness: 0.5, transparent: true, opacity: 0.5, depthWrite: false }),
  standoff: () => new THREE.MeshStandardMaterial({ color: 0xc69e4c, roughness: 0.32, metalness: 1 }),
  'oled-cover': () => new THREE.MeshPhysicalMaterial({ color: 0x08080c, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.34, clearcoat: 0.25, clearcoatRoughness: 0.04, envMapIntensity: 0.08, depthWrite: false }),
  pcb: () => new THREE.MeshStandardMaterial({ color: 0x111114, roughness: 0.4, metalness: 0.1 }),
  socket: () => new THREE.MeshStandardMaterial({ color: 0x2a2a2c, roughness: 0.6 }),
  'switch-housing': () => new THREE.MeshPhysicalMaterial({ color: 0x2c2c33, roughness: 0.35, transparent: true, opacity: 0.92 }),
  'switch-stem': () => new THREE.MeshStandardMaterial({ color: 0xc42222, roughness: 0.45 }),
  controller: () => new THREE.MeshStandardMaterial({ color: 0x0c1433, roughness: 0.45, metalness: 0.1 }),
  'usb-c': () => new THREE.MeshStandardMaterial({ color: 0xc9ccd4, roughness: 0.25, metalness: 1 }),
  header: () => new THREE.MeshStandardMaterial({ color: 0x08080a, roughness: 0.6 }),
  'oled-pcb': () => new THREE.MeshStandardMaterial({ color: 0x0c2672, roughness: 0.5 }),
  'oled-glass': () => new THREE.MeshStandardMaterial({ color: 0x020203, roughness: 0.35, envMapIntensity: 0.25 }),
  battery: () => new THREE.MeshStandardMaterial({ color: 0x8e96a0, roughness: 0.38, metalness: 0.7 }),
  'power-switch': () => new THREE.MeshStandardMaterial({ color: 0x45454d, roughness: 0.4, metalness: 0.5 }),
  gasket: () => new THREE.MeshStandardMaterial({ color: 0xe8822a, roughness: 0.9 }),
  foot: () => new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.95 }),
};
const KIND_MAT = { 'oled-cover-sw': 'oled-cover', 'battery-stop-rear': 'clear-petg', 'battery-stop-front': 'clear-petg', 'switch-holder': 'clear-petg' };
// [glow mode, strength] per kind (strength is per unit of LED output, i.e. at 10 % brightness multiply by 0.1)
const GLOW_KIND = { 'switch-housing': [2, 4.5], plate: [3, 1.8], 'switch-plate': [3, 1.4], ring: [4, 2.5], 'bottom-plate': [5, 4.0], 'clear-petg': [5, 2.0] };
const matCache = {};
function partMat(kind, half, build) {
  const base = KIND_MAT[kind] || kind;
  const id = build + ':' + base + ':' + half;
  if (matCache[id]) return matCache[id];
  const m = (BASE_MAT[base] || BASE_MAT.socket)();
  const g = GLOW_KIND[base];
  if (g) addGlow(m, g[0], half, g[1]);
  return (matCache[id] = m);
}
const CAPC = { black: 0x0c0d0f, grey: 0x5d6064, orange: 0xd24a17 };
const capMatBase = { color: CAPC.black, roughness: 0.62, metalness: 0, bumpMap: pbtBump, bumpScale: 0.35 };
const ghostMat = new THREE.MeshStandardMaterial({ color: 0x9fb6cc, roughness: 0.6, transparent: true, opacity: 0.06, depthWrite: false, side: THREE.DoubleSide });
const ghostMatSolid = new THREE.MeshStandardMaterial({ color: 0x7f93a8, roughness: 0.6, transparent: true, opacity: 0.12, depthWrite: false });
const batteryXray = new THREE.MeshStandardMaterial({ color: 0xd99a3a, roughness: 0.45, metalness: 0.1, emissive: 0x2a1604, emissiveIntensity: 1 });

// accent scheme: grey outer columns (C0 and C11 = 6 caps per half side), orange 1u middle thumbs (Lower / Raise)
function capColour(id) {
  if (state.caps !== 'accent') return CAPC.black;
  if (/C(0|11)$/.test(id)) return CAPC.grey;
  if (id === 'L_R3C4' || id === 'R_R3C7') return CAPC.orange;
  return CAPC.black;
}

// exploded offsets (mm along +Y), bottom -> top
const EXPLODE_REVC = {
  foot: -12, tray: 0, 'power-switch': 0, battery: 40, ring: 76, socket: 100, pcb: 102, led: 102, header: 122, controller: 130, 'usb-c': 130,
  'oled-pcb': 152, 'oled-glass': 152, 'oled-screen': 152, gasket: 176, plate: 194, 'switch-housing': 224, 'switch-stem': 224,
  frame: 262, 'oled-cover': 282, keycap: 306,
};
const EXPLODE_SW = {
  foot: -12, 'bottom-plate': 0, battery: 22, 'battery-stop-rear': 22, 'battery-stop-front': 22, 'switch-holder': 22, 'power-switch': 22,
  standoff: 44, socket: 70, pcb: 72, led: 72, header: 92, controller: 100, 'usb-c': 100, 'oled-pcb': 122, 'oled-glass': 122, 'oled-screen': 122,
  'switch-plate': 146, 'switch-housing': 176, 'switch-stem': 176, 'oled-cover-sw': 212, keycap: 236,
};
const HIDE_INTERNALS = new Set(['frame', 'keycap', 'oled-cover', 'oled-cover-sw']);
const GHOST = new Set(['tray', 'ring', 'frame', 'plate', 'gasket', 'pcb', 'socket', 'switch-housing', 'keycap', 'oled-cover', 'oled-cover-sw',
  'bottom-plate', 'switch-plate', 'battery-stop-rear', 'battery-stop-front', 'switch-holder', 'header', 'foot']);

// chain order (per-key part), from docs/handoff/rgb.md: Space, B, G, T, R, F, V, Lower, GUI, C, D, E, W, S, X, Z, A, Q, Tab, Ctrl, Shift
const CHAIN_KEYS = ['R3C5', 'R2C5', 'R1C5', 'R0C5', 'R0C4', 'R1C4', 'R2C4', 'R3C4', 'R3C3', 'R2C3', 'R1C3', 'R0C3',
  'R0C2', 'R1C2', 'R2C2', 'R2C1', 'R1C1', 'R0C1', 'R0C0', 'R1C0', 'R2C0'];
const CHAIN_UG = [3, 2, 1, 4, 5, 6];
function keySlot(id) {
  const m = /^([LR])_R(\d)C(\d+)$/.exec(id); if (!m) return -1;
  const half = m[1], r = +m[2], c = half === 'L' ? +m[3] : 11 - +m[3];
  const i = CHAIN_KEYS.indexOf(`R${r}C${c}`);
  return i < 0 ? -1 : (half === 'R' ? 27 : 0) + 6 + i;
}
function ugSlot(name) { const m = /^led-ug-([LR])(\d)$/.exec(name); return m ? (m[1] === 'R' ? 27 : 0) + CHAIN_UG.indexOf(+m[2]) : -1; }

// ------------------------------------------------------------------ builds
const builds = {};   // name -> {group, parts, caps, oled, ledPos, ledMesh, mx, ...}
let B = null;        // current build

function legendTexture(text, dim, u, bg) {
  const c = canvas(u === 1 ? 256 : 384, 256), g = c.getContext('2d');
  g.fillStyle = '#' + new THREE.Color(bg).getHexString(); g.fillRect(0, 0, c.width, c.height);
  if (text) {
    const n = [...text].length;
    const size = n === 1 ? 112 : n <= 2 ? 84 : n <= 3 ? 70 : n <= 4 ? 58 : n <= 5 ? 48 : 38;
    g.font = `600 ${size}px "SF Pro Display", "Helvetica Neue", Helvetica, Arial, "Apple Symbols", sans-serif`;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = dim ? 'rgba(200,205,212,0.38)' : '#dfe3e8';
    g.fillText(text, c.width / 2, c.height / 2 + size * 0.04);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

function applyLabels() {
  if (!B) return;
  const L = A.keys.layers[state.layer].legends, BL = A.keys.layers[0].legends;
  for (const [id, cap] of Object.entries(B.caps)) {
    if (!cap.mesh) continue;
    const m = cap.mesh.material, col = capColour(id);
    if (m.map) m.map.dispose();
    if (state.labels) {
      const own = L[id];
      m.map = legendTexture(own === null ? BL[id] : own, own === null || own === '', cap.u, col);
      m.color.set(0xffffff);
    } else { m.map = null; m.color.set(col); }
    m.roughness = col === CAPC.black ? 0.62 : 0.66;
    m.needsUpdate = true;
  }
  drawOLED(true);
}

function makeOLED(half, screenGeom) {
  screenGeom.computeBoundingBox();
  const bb = screenGeom.boundingBox, w = bb.max.x - bb.min.x, d = bb.max.z - bb.min.z;
  const S = 6; // canvas px per OLED pixel (pixel grid look)
  const c = canvas(32 * S, 128 * S), ctx = c.getContext('2d');
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace; tex.magFilter = THREE.NearestFilter; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
  m.material.color.setScalar(1.35); // HDR target + ACES in the composite: lift so it reads like before
  m.rotation.x = -Math.PI / 2;
  m.position.set((bb.min.x + bb.max.x) / 2, bb.max.y - 0.04, (bb.min.z + bb.max.z) / 2);
  // soft glow halo in the smoked window
  const gc = canvas(64, 256), gg = gc.getContext('2d');
  const grad = gg.createRadialGradient(32, 128, 10, 32, 128, 128); grad.addColorStop(0, 'rgba(120,200,255,0.30)'); grad.addColorStop(1, 'rgba(120,200,255,0)');
  gg.fillStyle = grad; gg.fillRect(0, 0, 64, 256);
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(w * 2.2, d * 1.25), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(gc), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
  glow.rotation.x = -Math.PI / 2; glow.position.copy(m.position); glow.position.y = bb.max.y + 1.6; glow.renderOrder = 2;
  glow.material.opacity = state.dark ? 1 : 0.35;
  return { mesh: m, glow, canvas: c, ctx, tex, S };
}

function sheetPixels(img) {
  const c = canvas(img.width, img.height), g = c.getContext('2d'); g.drawImage(img, 0, 0);
  const d = g.getImageData(0, 0, img.width, img.height).data, out = new Uint8Array(img.width * img.height);
  for (let i = 0; i < out.length; i++) out[i] = d[i * 4] > 127 ? 1 : 0;
  return { px: out, w: img.width };
}
const loadImg = (src) => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = src; });
let sheets = null;

let lastDrawn = -1;
function drawOLED(force, frame) {
  const f = frame ?? (SHOT ? +(Q.get('frame') || 5) : Math.floor(performance.now() / 125) % 24);
  if (!force && f === lastDrawn) return;
  lastDrawn = f;
  if (!B || !sheets) return;
  for (const half of ['L', 'R']) {
    const o = B.oled[half]; if (!o) continue;
    const sh = half === 'L' ? sheets[A.keys.layers[state.layer].name] : sheets.LINK;
    const { ctx, S } = o;
    ctx.fillStyle = '#05070a'; ctx.fillRect(0, 0, 32 * S, 128 * S);
    ctx.fillStyle = '#c6efff';
    for (let y = 0; y < 128; y++) for (let x = 0; x < 32; x++) if (sh.px[y * sh.w + f * 32 + x]) ctx.fillRect(x * S + 0.5, y * S + 0.5, S - 1, S - 1);
    o.tex.needsUpdate = true;
  }
}

function contactShadow(group, parts, outline, mx, opacity, y) {
  for (const half of ['L', 'R']) {
    const pts = outline.map(([x, z]) => [half === 'L' ? x : 2 * mx - x, z]);
    const M_ = 28, x0 = Math.min(...pts.map((p) => p[0])) - M_, x1 = Math.max(...pts.map((p) => p[0])) + M_;
    const z0 = Math.min(...pts.map((p) => p[1])) - M_, z1 = Math.max(...pts.map((p) => p[1])) + M_;
    const PX = 3, c = canvas(Math.round((x1 - x0) * PX), Math.round((z1 - z0) * PX)), g = c.getContext('2d');
    g.filter = 'blur(16px)'; g.fillStyle = 'rgba(0,0,0,0.9)'; g.beginPath();
    pts.forEach(([x, z], i) => (i ? g.lineTo((x - x0) * PX, (z - z0) * PX) : g.moveTo((x - x0) * PX, (z - z0) * PX)));
    g.closePath(); g.fill();
    const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, opacity }));
    m.rotation.x = -Math.PI / 2;
    m.position.set((x0 + x1) / 2, y, (z0 + z1) / 2);
    m.renderOrder = -1;
    group.add(m);
    parts.push({ obj: m, kind: 'contact', half, baseY: y });
  }
}

async function buildModel(name) {
  if (builds[name]) return builds[name];
  const sw = name === 'sandwich';
  const nodes = await loadGLB(A.glb[name]);
  const asm = A.assembly[name];
  const info = Object.fromEntries(asm.parts.map((p) => [p.name, p]));
  const mx = asm.demo_mirror_x;
  const yOff = sw ? 1 : 0; // sandwich feet reach z = -3; Rev C feet z = -2 (mat top)
  const group = new THREE.Group();
  group.position.set(-mx, yOff, -CZ);
  const b = { name, group, parts: [], caps: {}, oled: {}, mx, yOff, explode: sw ? EXPLODE_SW : EXPLODE_REVC, ledPos: [], ledBox: [] };
  const leds = [];
  for (const { name: nn, geometry } of nodes) {
    const p = info[nn]; if (!p) continue;
    const kind = p.kind, half = p.half;
    if (kind === 'led-perkey' || kind === 'led-underglow') {
      geometry.computeBoundingBox();
      const bb = geometry.boundingBox, slot = kind === 'led-perkey' ? keySlot(nn.replace('led-key-', '')) : ugSlot(nn);
      if (slot < 0) continue;
      const c = new THREE.Vector3(); bb.getCenter(c);
      // emitting face: per-key LED lens faces up (top of the body), underglow LED faces down (bottom of the body)
      b.ledPos[slot] = new THREE.Vector3(c.x, kind === 'led-perkey' ? bb.max.y : bb.min.y, c.z);
      leds[slot] = bb.clone();
      continue;
    }
    if (kind === 'oled-screen') {
      const o = makeOLED(half, geometry); b.oled[half] = o;
      group.add(o.mesh, o.glow);
      b.parts.push({ obj: o.mesh, kind, half, baseY: o.mesh.position.y }, { obj: o.glow, kind, half, baseY: o.glow.position.y });
      continue;
    }
    if (kind === 'keycap') {
      const id = nn.replace('keycap-', ''), k = A.keys.keys[id];
      geometry.computeBoundingBox();
      const bb = geometry.boundingBox;
      const u = k.w > 1.2 ? 1.5 : 1;
      const m = addGlow(new THREE.MeshPhysicalMaterial(capMatBase), 1, half, 3.4);
      const mesh = new THREE.Mesh(dsaCap(u), m);
      mesh.position.set((bb.min.x + bb.max.x) / 2, bb.min.y, (bb.min.z + bb.max.z) / 2);
      mesh.rotation.y = -k.rot * DEG;
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.userData.capId = id;
      group.add(mesh);
      b.caps[id] = Object.assign(b.caps[id] || {}, { mesh, u, press: 0, dir: 0 });
      b.parts.push({ obj: mesh, kind, half, baseY: mesh.position.y, cap: id, mat: m });
      continue;
    }
    const g = toCreasedNormals(geometry, 32 * DEG);
    const m = partMat(kind, half, name);
    const mesh = new THREE.Mesh(g, m);
    const clear = ['plate', 'oled-cover', 'oled-cover-sw', 'bottom-plate', 'ring', 'battery-stop-rear', 'battery-stop-front', 'switch-holder'].includes(kind);
    mesh.castShadow = !clear || kind === 'ring';
    mesh.receiveShadow = true;
    if (kind === 'oled-cover' || kind === 'oled-cover-sw') mesh.renderOrder = 3;
    if (kind === 'plate' || kind === 'bottom-plate') mesh.renderOrder = 1;
    group.add(mesh);
    const part = { obj: mesh, kind, half, baseY: 0, mat: m };
    if (kind === 'switch-stem') { const id = nn.replace('stem-', ''); b.caps[id] = Object.assign(b.caps[id] || {}, { stem: mesh }); part.cap = id; }
    b.parts.push(part);
  }
  // LED bodies: one instanced mesh (54 instances), colour per instance = what the LED emits
  const ledMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }), NL);
  const mtx = new THREE.Matrix4(), sz = new THREE.Vector3(), ce = new THREE.Vector3();
  for (let i = 0; i < NL; i++) {
    const bb = leds[i];
    if (!bb) { mtx.makeScale(0, 0, 0); ledMesh.setMatrixAt(i, mtx); b.ledPos[i] = new THREE.Vector3(0, -999, 0); continue; }
    bb.getSize(sz); bb.getCenter(ce); mtx.compose(ce, new THREE.Quaternion(), sz); ledMesh.setMatrixAt(i, mtx);
    ledMesh.setColorAt(i, new THREE.Color(0.2, 0.2, 0.2));
  }
  group.add(ledMesh);
  b.ledMesh = ledMesh;
  b.parts.push({ obj: ledMesh, kind: 'led', half: '', baseY: 0 });
  b.ledCount = leds.filter(Boolean).length;
  // contact shadow (blurred outline) under each half; the clear acrylic plate casts a lighter shadow
  if (sw) contactShadow(group, b.parts, A.keys.sandwich_outline_left, mx, 0.45, -2.9);
  else contactShadow(group, b.parts, A.keys.case_outline_left, mx, 0.8, -1.9);
  b.ghostable = b.parts.filter((p) => GHOST.has(p.kind));
  builds[name] = b;
  return b;
}

function useBuild(name) {
  const b = builds[name];
  for (const o of Object.values(builds)) { o.group.visible = o === b; if (o.group.parent !== scene) scene.add(o.group); }
  B = b; state.build = name;
  GLOW.uRoot.value.copy(b.group.position);
  for (let i = 0; i < NL; i++) GLOW.uLedP.value[i].copy(b.ledPos[i]);
  // desk decal: sandwich = clear plate -> bright pools; Rev C = only the ring halo
  deskGlowMat.uniforms.uS2.value = name === 'sandwich' ? 520 : 1500;
  deskGlowMat.uniforms.uK.value = name === 'sandwich' ? 2.6 : 0.42;
  deskGlow.position.x = 0;
  $('brandRev').textContent = name === 'sandwich' ? 'sandwich' : 'Rev C';
  $('brandText').textContent = name === 'sandwich'
    ? 'Option A: official Corne plates, clear 3 mm acrylic bottom, brass standoffs. The underglow lights the desk below.'
    : 'Rev C printed case: black tub, translucent PETG light ring lit by the underglow, 27 RGB LEDs per half, one OLED per half.';
  buildCallouts();
  applyLabels();
  state.xrayApplied = null;
}

// ------------------------------------------------------------------ cameras
const VIEWS = {
  hero: { pos: [-125, 205, 385], target: [4, 0, 6] },
  'hero-dark': { pos: [150, 262, 350], target: [12, 0, 4] },
  'hero-rgb': { pos: [-175, 150, 265], target: [-62, 6, 10] },
  sandwich: { pos: [165, 215, 395], target: [8, 4, 4] },
  top: { pos: [0, 500, 1], target: [0, 0, 0] },
  side: { pos: [0, 70, 560], target: [0, 14, 0] },
  exploded: { pos: [-150, 440, 860], target: [-8, 150, 0] },
  'exploded-sw': { pos: [-150, 400, 800], target: [-8, 118, 0] },
  internals: { pos: [-150, 330, 300], target: [0, 4, 8] },
  accent: { pos: [-70, 290, 350], target: [0, 0, 8] },
  turn: { pos: [0, 230, 420], target: [0, 0, 4] },
  // OLED presets are relative to the screen centre (they follow the build)
  oled: { rel: 'L', pos: [-12.5, 98, 54], target: [0, 0, 0] },
  'oled-r': { rel: 'R', pos: [12.5, 98, 54], target: [0, 0, 0] },
  'oled-both': { rel: 'LR', pos: [0, 134, 98], target: [0, -2, 0] },
};
function viewVectors(name) {
  const v = VIEWS[name] || VIEWS.hero;
  const p = new THREE.Vector3(...v.pos), t = new THREE.Vector3(...v.target);
  if (v.rel && B) {
    const c = new THREE.Vector3(), tmp = new THREE.Vector3();
    const hs = v.rel === 'LR' ? ['L', 'R'] : [v.rel];
    for (const h of hs) if (B.oled[h]) c.add(B.oled[h].mesh.getWorldPosition(tmp));
    c.multiplyScalar(1 / hs.length);
    p.add(c); t.add(c);
  }
  return { p, t };
}
let camAnim = null;
function setView(name, instant) {
  const to = viewVectors(name);
  document.querySelectorAll('[data-view]').forEach((b) => b.classList.toggle('on', b.dataset.view === name));
  if (instant) { camera.position.copy(to.p); controls.target.copy(to.t); controls.update(); return; }
  camAnim = { from: { p: camera.position.clone(), t: controls.target.clone() }, to, t0: performance.now(), dur: 900 };
}

// ------------------------------------------------------------------ interaction: press keys
let audio = null;
function click(down) {
  if (!state.sound || SHOT) return;
  audio = audio || new (window.AudioContext || window.webkitAudioContext)();
  const t = audio.currentTime, out = audio.createGain(); out.connect(audio.destination);
  // "thock": short low sine sweep
  const o = audio.createOscillator(), og = audio.createGain();
  o.type = 'sine'; o.frequency.setValueAtTime(down ? 210 : 320, t); o.frequency.exponentialRampToValueAtTime(down ? 85 : 160, t + 0.05);
  og.gain.setValueAtTime(down ? 0.35 : 0.12, t); og.gain.exponentialRampToValueAtTime(0.001, t + (down ? 0.09 : 0.05));
  o.connect(og).connect(out); o.start(t); o.stop(t + 0.12);
  // soft filtered noise tick
  const n = audio.createBufferSource(), buf = audio.createBuffer(1, audio.sampleRate * 0.04, audio.sampleRate), d = buf.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 3);
  n.buffer = buf; const bp = audio.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = down ? 1900 : 2600; bp.Q.value = 0.9;
  const ng = audio.createGain(); ng.gain.value = down ? 0.22 : 0.09; n.connect(bp).connect(ng).connect(out); n.start(t);
}
const react = new Float32Array(NL); // reactive effect: per-slot flash level
function press(id) {
  const c = B && B.caps[id]; if (!c) return;
  c.dir = 1; click(true);
  setTimeout(() => { c.dir = -1; click(false); }, 140);
  const s = keySlot(id); if (s >= 0) react[s] = 1;
  const lg = A.keys.layers[0].legends[id];
  if (lg === 'LOWER' || lg === 'RAISE') { state.layer = lg === 'LOWER' ? 1 : 2; syncLayerUI(); applyLabels(); }
}
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
let downXY = null;
renderer.domElement.addEventListener('pointerdown', (e) => { downXY = [e.clientX, e.clientY]; });
renderer.domElement.addEventListener('pointerup', (e) => {
  if (!B || !downXY || Math.hypot(e.clientX - downXY[0], e.clientY - downXY[1]) > 6) return;
  const r = renderer.domElement.getBoundingClientRect();
  ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  const targets = Object.values(B.caps).flatMap((c) => [c.mesh, c.stem]).filter((m) => m && m.visible);
  const hit = ray.intersectObjects(targets, false)[0];
  if (hit) press(hit.object.userData.capId || Object.keys(B.caps).find((k) => B.caps[k].stem === hit.object));
});
const KEYMAP = { ' ': 'SPACE', Enter: 'ENTER', Tab: 'TAB', Backspace: 'BSPC', Escape: 'ESC', Shift: 'SHIFT', Control: 'CTRL', Meta: '⌘', Alt: '⌥' };
addEventListener('keydown', (e) => {
  if (e.repeat || !A.keys || e.target.tagName === 'INPUT') return;
  const want = KEYMAP[e.key] || e.key.toUpperCase();
  const BL = A.keys.layers[0].legends, id = Object.keys(BL).find((k) => BL[k] === want);
  if (id) { press(id); if (e.key === ' ' || e.key === 'Tab') e.preventDefault(); }
});

// ------------------------------------------------------------------ RGB effects (ZMK v0.3 app/src/rgb_underglow.c)
// ZMK ticks every 50 ms. Per tick: breathe step += 10*speed (0..2400, b = |step-1200|/12, scaled 0..BRT_MAX, so breathe
// ignores the brightness setting and peaks at the 40 % cap), spectrum hue = step, step += speed; swirl hue = 13*i + step,
// step += 2*speed (i = position in the chain, 360/27 = 13 in integer maths). Spectrum and swirl ignore the hue setting.
// Speed 3: breathe 4 s, spectrum 6 s, swirl 3 s per cycle. "reactive" is a demo-only extra.
const _c = new THREE.Color();
function hsv(h, s, v, out) { // ZMK hsb_to_rgb: values go to the LED PWM, i.e. linear light
  h = ((h % 360) + 360) % 360; const i = Math.floor(h / 60), f = h / 60 - i, p = v * (1 - s), q = v * (1 - s * f), t = v * (1 - s * (1 - f));
  const [r, g, b] = [[v, t, p], [q, v, p], [p, v, t], [p, q, v], [t, p, v], [v, p, q]][i];
  return out.setRGB(r, g, b, THREE.LinearSRGBColorSpace);
}
function neighbours(s) { // per-key slots within one key pitch (+ a little) of slot s, same half
  B.nb = B.nb || [];
  if (!B.nb[s]) { const h = s < 27 ? 0 : 27; B.nb[s] = [];
    for (let j = h + 6; j < h + 27; j++) if (j !== s && B.ledPos[j].distanceTo(B.ledPos[s]) < 23) B.nb[s].push(j); }
  return B.nb[s];
}
function updateLEDs(t, dt) {
  const R = state.rgb, spd = R.spd;
  const bReal = !R.on ? 0 : R.effect === 'breathe' ? 0.40 : R.bri / 100; // breathe uses hsb_scale_zero_max -> up to BRT_MAX
  for (let s = 0; s < NL; s++) react[s] = Math.max(0, react[s] - dt / 0.7);
  for (let s = 0; s < NL; s++) {
    const i = s % 27, isUg = i < 6;
    let hue = R.hue, val = 1;
    switch (R.effect) {
      case 'breathe': { const per = 12 / spd, ph = (t % per) / per; val = Math.abs(1 - 2 * ph); break; }
      case 'spectrum': hue = t * 20 * spd; break;
      case 'swirl': hue = 13 * i + t * 40 * spd; break;
      case 'reactive': { // demo only: pressed key flashes to the 40 % cap, its neighbours get a softer ripple
        if (isUg) { val = 0.5; break; }
        let r = react[s];
        if (B) for (const n of neighbours(s)) r = Math.max(r, 0.35 * react[n]);
        val = (0.1 + 0.9 * Math.pow(r, 0.7)) * Math.max(1, 0.40 / Math.max(bReal, 0.01) * Math.pow(r, 0.7)); break;
      }
    }
    if (isUg && !R.ug) val = 0;
    hsv(hue, 1, val * bReal, _c);
    GLOW.uLedC.value[s].set(_c.r, _c.g, _c.b);
    if (B) {
      // body: bright when lit (feeds the bloom), white-ish plastic when dark
      const k = 22, lit = val * bReal > 0;
      B.ledMesh.setColorAt(s, lit ? _c.multiplyScalar(k) : _c.setRGB(0.25, 0.25, 0.23));
    }
  }
  if (B) B.ledMesh.instanceColor.needsUpdate = true;
  const sw = new THREE.Color(); hsv(R.hue, 1, 1, sw);
  $('swatch').style.background = $('swatch').style.color = R.on ? `hsl(${R.hue},100%,55%)` : '#444';
}

// ------------------------------------------------------------------ UI
function syncLayerUI() { document.querySelectorAll('[data-layer]').forEach((b) => b.classList.toggle('on', +b.dataset.layer === state.layer)); }
function syncUI() {
  const R = state.rgb;
  $('bExplode').classList.toggle('on', state.exploded);
  $('bInternals').classList.toggle('on', state.internals);
  $('bXray').classList.toggle('on', state.xray);
  $('bLabels').classList.toggle('on', state.labels);
  $('bSound').classList.toggle('on', state.sound);
  $('bRgb').classList.toggle('on', R.on);
  $('bUg').classList.toggle('on', R.ug);
  $('layers').classList.toggle('show', state.labels);
  document.querySelectorAll('[data-build]').forEach((b) => b.classList.toggle('on', b.dataset.build === state.build));
  document.querySelectorAll('[data-scene]').forEach((b) => b.classList.toggle('on', (b.dataset.scene === 'dark') === state.dark));
  document.querySelectorAll('[data-caps]').forEach((b) => b.classList.toggle('on', b.dataset.caps === state.caps));
  document.querySelectorAll('[data-effect]').forEach((b) => b.classList.toggle('on', b.dataset.effect === R.effect));
  $('hue').value = R.hue; $('hueOut').textContent = R.hue + '°';
  $('bri').value = R.bri; $('briOut').textContent = R.bri + ' %';
  $('spd').value = R.spd; $('spdOut').textContent = R.spd + ' / 5';
  syncLayerUI();
}
$('bExplode').onclick = () => { state.exploded = !state.exploded; if (state.exploded) setView(state.build === 'sandwich' ? 'exploded-sw' : 'exploded'); syncUI(); };
$('bInternals').onclick = () => { state.internals = !state.internals; syncUI(); };
$('bXray').onclick = () => { state.xray = !state.xray; syncUI(); };
$('bLabels').onclick = () => { state.labels = !state.labels; if (!state.labels) state.layer = 0; applyLabels(); syncUI(); };
$('bSound').onclick = () => { state.sound = !state.sound; syncUI(); };
$('bRgb').onclick = () => { state.rgb.on = !state.rgb.on; syncUI(); };
$('bUg').onclick = () => { state.rgb.ug = !state.rgb.ug; syncUI(); };
$('sideToggle').onclick = () => $('side').classList.toggle('open');
$('hue').oninput = (e) => { state.rgb.hue = +e.target.value; syncUI(); };
$('bri').oninput = (e) => { state.rgb.bri = Math.min(40, +e.target.value); syncUI(); };
$('spd').oninput = (e) => { state.rgb.spd = +e.target.value; syncUI(); };
document.querySelectorAll('[data-effect]').forEach((b) => (b.onclick = () => { state.rgb.effect = b.dataset.effect; syncUI(); }));
document.querySelectorAll('[data-scene]').forEach((b) => (b.onclick = () => { state.dark = b.dataset.scene === 'dark'; applyTheme(); syncUI(); }));
document.querySelectorAll('[data-caps]').forEach((b) => (b.onclick = () => { state.caps = b.dataset.caps; applyLabels(); syncUI(); }));
document.querySelectorAll('[data-build]').forEach((b) => (b.onclick = async () => {
  const name = b.dataset.build; if (name === state.build && B) return;
  $('loading') && ($('loading').textContent = 'LOADING MODEL');
  await buildModel(name); applyTheme(); useBuild(name); syncUI();
}));
document.querySelectorAll('[data-view]').forEach((b) => (b.onclick = () => setView(b.dataset.view)));
document.querySelectorAll('[data-layer]').forEach((b) => (b.onclick = () => { state.layer = +b.dataset.layer; applyLabels(); syncUI(); }));
addEventListener('resize', () => { if (SHOT) return; camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); });

// ------------------------------------------------------------------ exploded-view callouts (HTML overlay)
const CALLOUTS = {
  revc: [ // [text, explode kind, assembled y (mm), anchor x (CAD), side, highlight]
    ['Keycaps (DSA PBT, blank black)', 'keycap', 25, -10, 'l'],
    ['Top frame + smoked acrylic OLED window', 'frame', 19, -10, 'l'],
    ['Switches (LEOBOG Reaper, hot-swap)', 'switch-housing', 17, -10, 'l'],
    ['Plate (1.5 mm)', 'plate', 14, -10, 'l'],
    ['Gasket strips', 'gasket', 12, -10, 'l'],
    ['PCB + sockets + 27 LEDs on the underside', 'pcb', 9, -10, 'l'],
    ['Translucent PETG light ring', 'ring', 9, -10, 'l'],
    ['Battery 603048, ~900 mAh (under column 4)', 'battery', 4, -10, 'l', 1],
    ['Black tub + rubber feet', 'tray', 2, -10, 'l'],
    ['OLED 128x32', 'oled-pcb', 23, null, 'c'],
    ['nRF52840 controller', 'controller', 19, null, 'c'],
  ],
  sandwich: [
    ['Keycaps (DSA PBT, blank black)', 'keycap', 28, -10, 'l'],
    ['Switches (LEOBOG Reaper, hot-swap)', 'switch-housing', 20, -10, 'l'],
    ['Switch plate (FR4, official Corne outline)', 'switch-plate', 18, -10, 'l'],
    ['PCB + sockets + 27 LEDs on the underside', 'pcb', 12, -10, 'l'],
    ['M2 x 15 brass standoffs', 'standoff', 10, -10, 'l'],
    ['Battery 603048 + clear PETG stops (under column 2)', 'battery', 6, -10, 'l', 1],
    ['Clear 3 mm acrylic bottom plate + feet', 'bottom-plate', 1, -10, 'l'],
    ['Smoked acrylic OLED cover (2 mm)', 'oled-cover-sw', 31, -10, 'l'],
    ['OLED 128x32', 'oled-pcb', 22, null, 'c'],
    ['nRF52840 controller', 'controller', 19, null, 'c'],
  ],
};
let callEls = [], callList = [];
function buildCallouts() {
  $('callouts').innerHTML = '';
  callList = CALLOUTS[state.build];
  callEls = callList.map(([t, , , , side, hl]) => { const d = document.createElement('div'); d.className = 'callout ' + side + (hl ? ' hl' : ''); d.textContent = t; $('callouts').appendChild(d); return d; });
}
const _v = new THREE.Vector3();
function updateCallouts() {
  const e = ease(Math.min(1, Math.max(0, state.explodeT)));
  const on = e > 0.85 && B;
  $('callouts').style.opacity = on ? Math.min(1, (e - 0.85) / 0.15) : 0;
  if (!on) return;
  const r = renderer.domElement.getBoundingClientRect();
  callList.forEach(([, kind, y0, x, side], i) => {
    _v.set(x ?? B.mx, y0 + (B.explode[kind] ?? 0) * e, 46).add(B.group.position).project(camera);
    callEls[i].style.left = ((_v.x + 1) / 2) * r.width + 'px';
    callEls[i].style.top = ((1 - _v.y) / 2) * r.height + 'px';
  });
}

// ------------------------------------------------------------------ frame update
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
let last = performance.now();
const T_SHOT = qn('t', 0);
function applyXray(on) {
  if (state.xrayApplied === on) return;
  state.xrayApplied = on;
  for (const p of B.parts) {
    if (p.kind === 'battery') { p.obj.material = on ? batteryXray : p.mat; continue; }
    if (!GHOST.has(p.kind)) continue;
    p.obj.material = on ? (['pcb', 'switch-housing', 'socket', 'header'].includes(p.kind) ? ghostMatSolid : ghostMat) : p.mat;
    p.obj.castShadow = !on && p.kind !== 'plate';
  }
}
function update(now, dt) {
  if (!B) return;
  const k = Math.min(1, dt * 3.2);
  state.explodeT += ((state.exploded ? 1 : 0) - state.explodeT) * (SHOT ? 1 : k);
  state.showT += ((state.internals ? 0 : 1) - state.showT) * (SHOT ? 1 : k);
  const e = ease(Math.min(1, Math.max(0, state.explodeT)));
  applyXray(state.xray);
  for (const p of B.parts) {
    let y = p.baseY + (B.explode[p.kind] ?? 0) * e;
    if (p.cap && B.caps[p.cap]) y -= 4 * B.caps[p.cap].press;
    p.obj.position.y = y;
    if (HIDE_INTERNALS.has(p.kind)) p.obj.visible = state.showT > 0.02;
    if (p.kind === 'gasket') p.obj.visible = e > 0.02 || state.showT < 0.98 || state.xray;
  }
  const fr = B.parts.filter((p) => p.kind === 'frame');
  for (const p of fr) if (!state.xray) { p.mat.transparent = state.showT < 0.99; p.mat.opacity = state.showT; }
  for (const c of Object.values(B.caps)) if (c.mesh && !state.xray) { c.mesh.material.transparent = state.showT < 0.99; c.mesh.material.opacity = state.showT; }
  for (const p of B.parts) if (p.kind === 'plate' && p.mat) p.mat.opacity = state.internals ? 0.35 : 0.6;
  // LEDs: glow on nearby parts fades out as the stack comes apart (light no longer reaches them)
  GLOW.uFade.value = 1 - 0.9 * e;
  deskGlow.visible = !state.xray;
  const t = SHOT ? T_SHOT : now / 1000;
  updateLEDs(t, SHOT ? 0 : dt);
  deskGlowMat.uniforms.uAlb.value = 1;
  deskGlow.material.uniforms.uK.value = (state.build === 'sandwich' ? 2.6 : 0.42) * (1 - 0.85 * e) * (state.dark ? 1 : 0.6);
  // key travel: 4 mm, ~60 ms down / ~90 ms up
  for (const c of Object.values(B.caps)) {
    if (c.dir > 0) c.press = Math.min(1, c.press + dt / 0.06);
    else if (c.dir < 0) { c.press = Math.max(0, c.press - dt / 0.09); if (c.press === 0) c.dir = 0; }
  }
  if (camAnim) {
    const tt = Math.min(1, (now - camAnim.t0) / camAnim.dur), s = ease(tt);
    camera.position.lerpVectors(camAnim.from.p, camAnim.to.p, s); controls.target.lerpVectors(camAnim.from.t, camAnim.to.t, s);
    if (tt >= 1) camAnim = null;
  }
  controls.update();
  drawOLED(false);
  updateCallouts();
}
let fpsN = 0, fpsT = performance.now();
function loop(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  update(now, dt);
  post.render();
  if (++fpsN === 60) { $('fps').textContent = Math.round(60000 / (now - fpsT)) + ' fps'; fpsN = 0; fpsT = now; }
  requestAnimationFrame(loop);
}

// ------------------------------------------------------------------ self test (?selftest=1): clicks through the UI, result in <body data-selftest>
async function selftest() {
  const log = [], wait = (ms) => new Promise((r) => setTimeout(r, ms)), clickq = (q) => document.querySelector(q).click();
  try {
    for (const e of EFFECTS) { clickq(`[data-effect="${e}"]`); await wait(150); }
    press('L_R1C1'); $('bXray').click(); await wait(200); $('bXray').click(); $('bExplode').click(); await wait(400); $('bExplode').click();
    $('bLabels').click(); clickq('[data-layer="3"]'); clickq('[data-caps="accent"]'); clickq('[data-scene="dark"]'); await wait(200);
    clickq('[data-build="sandwich"]'); for (let i = 0; i < 100 && state.build !== 'sandwich'; i++) await wait(100);
    await wait(500); log.push('build=' + state.build, 'leds=' + B.ledCount, 'caps=' + Object.keys(B.caps).length);
    clickq('[data-build="revc"]'); for (let i = 0; i < 50 && state.build !== 'revc'; i++) await wait(100);
    await wait(300); log.push('back=' + state.build, 'leds=' + B.ledCount, 'frames=' + fpsN);
    const err = renderer.getContext().getError(); log.push('glError=' + err);
    document.body.dataset.selftest = 'OK ' + log.join(' ');
  } catch (e) { document.body.dataset.selftest = 'FAIL ' + e; }
}

// ------------------------------------------------------------------ go
let view = Q.get('view') || (state.build === 'sandwich' ? 'sandwich' : 'hero');
if (view === 'exploded' && state.build === 'sandwich') view = 'exploded-sw';
if (view.startsWith('exploded')) state.exploded = state.explodeT = 1;
if (view === 'internals') state.internals = true, state.showT = 0;
if (SHOT) { document.body.classList.add('shot'); document.documentElement.style.setProperty('--shotscale', W / 1280); }
syncUI();
(async () => {
  const sh = {};
  for (const [k, src] of Object.entries(A.oled)) sh[k] = sheetPixels(await loadImg(src));
  sheets = sh;
  await buildModel(state.build);
  applyTheme();
  useBuild(state.build);
  setView(view, true);
  if (Q.has('az')) { // turntable: orbit the camera about the vertical axis by az degrees
    const off = camera.position.clone().sub(controls.target); off.applyAxisAngle(new THREE.Vector3(0, 1, 0), +Q.get('az') * DEG);
    camera.position.copy(controls.target).add(off); controls.update();
  }
  if (Q.has('zoom')) { const off = camera.position.clone().sub(controls.target).multiplyScalar(1 / +Q.get('zoom')); camera.position.copy(controls.target).add(off); controls.update(); }
  $('loading').remove();
  if (Q.has('pressed')) Q.get('pressed').split(',').forEach((id) => { if (B.caps[id]) B.caps[id].press = 1; const s = keySlot(id); if (s >= 0) react[s] = 1; });
  if (Q.has('typing')) { // shots of the reactive effect: a fixed typing sequence ("hello world"), sampled at time t
    const seq = ['R_R1C6', 'L_R0C3', 'R_R1C10', 'R_R1C10', 'R_R0C9', 'L_R3C5', 'L_R0C2', 'R_R0C9', 'L_R0C4', 'R_R1C10', 'L_R1C3'];
    seq.forEach((id, n) => { const tp = n * 0.17, dt0 = T_SHOT - tp; if (dt0 < 0) return; const s = keySlot(id);
      if (s >= 0) react[s] = Math.max(react[s], 1 - dt0 / 0.7); if (dt0 < 0.14 && B.caps[id]) B.caps[id].press = 1; });
  }
  syncUI();
  if (SHOT) {
    update(performance.now(), 0); update(performance.now(), 0);
    post.render();
    document.title = 'READY';
  } else {
    requestAnimationFrame(loop);
    if (Q.has('selftest')) selftest();
    // warm the other build in the background so the toggle is instant
    setTimeout(() => buildModel(state.build === 'revc' ? 'sandwich' : 'revc').then((b) => { b.group.visible = false; scene.add(b.group); }), 1500);
  }
})().catch((err) => { const l = $('loading'); if (l) l.textContent = 'Could not load the model: ' + err; console.error(err); });
