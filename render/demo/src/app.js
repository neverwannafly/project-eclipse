// Eclipse 42 Rev B - interactive 3D demo (three.js r169, ES modules, no build step needed).
// Assets come from window.ECLIPSE_ASSETS (inlined data: URLs in index.html, or relative URLs in index-modules.html).
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/RoomEnvironment.js';
import { toCreasedNormals } from 'three/addons/BufferGeometryUtils.js';

const A = window.ECLIPSE_ASSETS;
const Q = new URLSearchParams(location.search);
const SHOT = Q.has('shot');
const DEG = Math.PI / 180;
const $ = (id) => document.getElementById(id);

const state = {
  dark: Q.get('dark') === '1' || Q.get('view') === 'hero-dark',
  exploded: Q.get('exploded') === '1',
  internals: Q.get('internals') === '1',
  labels: Q.get('labels') === '1',
  layer: Math.max(0, ['BASE', 'LOWER', 'RAISE', 'ADJ'].indexOf((Q.get('layer') || 'BASE').toUpperCase())),
  sound: true,
  explodeT: 0,
  showT: 1,
};
state.explodeT = state.exploded ? 1 : 0;

// ------------------------------------------------------------------ renderer / scene
const W = SHOT ? +(Q.get('w') || 1920) : innerWidth;
const H = SHOT ? +(Q.get('h') || 1080) : innerHeight;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: SHOT, powerPreference: 'high-performance' });
renderer.setPixelRatio(SHOT ? +(Q.get('dpr') || 1) : Math.min(devicePixelRatio, 2));
renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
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

// lights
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

// root: keyboard centred on the origin (CAD glb is mm, Y up, z toward the user)
const CX = 161.25, CZ = 46;
const root = new THREE.Group();
root.position.set(-CX, 0, -CZ);
scene.add(root);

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

// ------------------------------------------------------------------ desk + mat + contact shadow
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

function applyTheme() {
  const d = state.dark;
  desk.material.map = woodTex(d); desk.material.map.repeat.set(3, 5); desk.material.color.set(d ? 0x6a6a70 : 0xffffff); desk.material.needsUpdate = true;
  mat.material.map = matTex(d); mat.material.needsUpdate = true;
  scene.background = new THREE.Color(d ? 0x050608 : 0x2a2420);
  scene.fog = new THREE.Fog(d ? 0x050608 : 0x2a2420, 900, 2600);
  key.intensity = d ? 0 : 2.8; key.visible = !d; spot.intensity = d ? 9 : 0; spot.visible = d; key.color.set(d ? 0xd8e4ff : 0xfffaf4);
  rim.intensity = d ? 1.6 : 0.6; fill.intensity = d ? 0.12 : 0.5;
  hemi.intensity = d ? 0.08 : 0.25;
  scene.environmentIntensity = d ? 0.16 : 0.42;
  renderer.toneMappingExposure = d ? 1.15 : 1.0;
  document.body.classList.toggle('dark', d);
  for (const o of Object.values(oled)) o.glow.material.opacity = d ? 1 : 0.35;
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
  const rings = []; // [w, d, r, y, uvMode]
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
const M = {
  tray: new THREE.MeshPhysicalMaterial({ color: 0x151518, roughness: 0.62, metalness: 0, clearcoat: 0.08, clearcoatRoughness: 0.6 }),
  frame: new THREE.MeshPhysicalMaterial({ color: 0x18181b, roughness: 0.62, metalness: 0, clearcoat: 0.12, clearcoatRoughness: 0.5 }),
  plate: new THREE.MeshPhysicalMaterial({ color: 0x2a2e33, roughness: 0.4, envMapIntensity: 0.5, transparent: true, opacity: 0.7, depthWrite: false, side: THREE.DoubleSide }),
  'oled-cover': new THREE.MeshPhysicalMaterial({ color: 0x08080c, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.34, clearcoat: 0.25, clearcoatRoughness: 0.04, envMapIntensity: 0.08, depthWrite: false }),
  pcb: new THREE.MeshStandardMaterial({ color: 0x111114, roughness: 0.4, metalness: 0.1 }),
  socket: new THREE.MeshStandardMaterial({ color: 0x2a2a2c, roughness: 0.6 }),
  'switch-housing': new THREE.MeshPhysicalMaterial({ color: 0x2c2c33, roughness: 0.35, transparent: true, opacity: 0.92 }),
  'switch-stem': new THREE.MeshStandardMaterial({ color: 0xc42222, roughness: 0.45 }),
  controller: new THREE.MeshStandardMaterial({ color: 0x0c1433, roughness: 0.45, metalness: 0.1 }),
  'usb-c': new THREE.MeshStandardMaterial({ color: 0xc9ccd4, roughness: 0.25, metalness: 1 }),
  header: new THREE.MeshStandardMaterial({ color: 0x08080a, roughness: 0.6 }),
  'oled-pcb': new THREE.MeshStandardMaterial({ color: 0x0c2672, roughness: 0.5 }),
  'oled-glass': new THREE.MeshStandardMaterial({ color: 0x020203, roughness: 0.35, envMapIntensity: 0.25 }),
  battery: new THREE.MeshStandardMaterial({ color: 0x8e96a0, roughness: 0.38, metalness: 0.7 }),
  'power-switch': new THREE.MeshStandardMaterial({ color: 0x45454d, roughness: 0.4, metalness: 0.5 }),
  gasket: new THREE.MeshStandardMaterial({ color: 0xe8822a, roughness: 0.9 }),
  foot: new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.95 }),
};
const CAP = 0x0c0d0f;
const capMatBase = { color: CAP, roughness: 0.62, metalness: 0, bumpMap: pbtBump, bumpScale: 0.35 };

// exploded offsets (mm along +Y), bottom -> top
const EXPLODE = {
  foot: -12, tray: 0, battery: 24, 'power-switch': 24, socket: 46, pcb: 48, header: 68, controller: 76, 'usb-c': 76,
  'oled-pcb': 98, 'oled-glass': 98, 'oled-screen': 98, gasket: 122, plate: 140, 'switch-housing': 170, 'switch-stem': 170,
  frame: 208, 'oled-cover': 228, keycap: 252,
};
const HIDE_INTERNALS = new Set(['frame', 'keycap', 'oled-cover']);

// ------------------------------------------------------------------ build keyboard
const parts = [];      // {obj, kind, half, baseY}
const caps = {};       // id -> {mesh, stem, press:0..1, t0}
let oled = {};         // half -> {canvas, ctx, tex, sheets}

function legendTexture(text, dim, u) {
  const c = canvas(u === 1 ? 256 : 384, 256), g = c.getContext('2d');
  g.fillStyle = '#0c0c0d'; g.fillRect(0, 0, c.width, c.height);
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
  const L = A.keys.layers[state.layer].legends, B = A.keys.layers[0].legends;
  for (const [id, cap] of Object.entries(caps)) {
    const m = cap.mesh.material;
    if (state.labels) {
      const own = L[id];
      m.map = legendTexture(own === null ? B[id] : own, own === null || own === '', cap.u);
      m.color.set(0xffffff);
    } else { m.map = null; m.color.set(CAP); }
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

let lastDrawn = -1;
function drawOLED(force, frame) {
  const f = frame ?? (SHOT ? +(Q.get('frame') || 5) : Math.floor(performance.now() / 125) % 24);
  if (!force && f === lastDrawn) return;
  lastDrawn = f;
  for (const half of ['L', 'R']) {
    const o = oled[half]; if (!o) continue;
    const sh = half === 'L' ? o.sheets[A.keys.layers[state.layer].name] : o.sheets.LINK;
    const { ctx, S } = o;
    ctx.fillStyle = '#05070a'; ctx.fillRect(0, 0, 32 * S, 128 * S);
    ctx.fillStyle = '#c6efff';
    for (let y = 0; y < 128; y++) for (let x = 0; x < 32; x++) if (sh.px[y * sh.w + f * 32 + x]) ctx.fillRect(x * S + 0.5, y * S + 0.5, S - 1, S - 1);
    o.tex.needsUpdate = true;
  }
}

async function build() {
  const nodes = await loadGLB(A.glb);
  const info = Object.fromEntries(A.assembly.parts.map((p) => [p.name, p]));
  for (const { name, geometry } of nodes) {
    const p = info[name]; if (!p) continue;
    const kind = p.kind, half = p.half;
    if (kind === 'oled-screen') {
      const o = makeOLED(half, geometry); oled[half] = o;
      root.add(o.mesh, o.glow);
      parts.push({ obj: o.mesh, kind, half, baseY: o.mesh.position.y }, { obj: o.glow, kind, half, baseY: o.glow.position.y });
      continue;
    }
    if (kind === 'keycap') {
      const id = name.replace('keycap-', ''), k = A.keys.keys[id];
      geometry.computeBoundingBox();
      const bb = geometry.boundingBox;
      const u = k.w > 1.2 ? 1.5 : 1;
      const mesh = new THREE.Mesh(dsaCap(u), new THREE.MeshPhysicalMaterial(capMatBase));
      mesh.position.set((bb.min.x + bb.max.x) / 2, bb.min.y, (bb.min.z + bb.max.z) / 2);
      mesh.rotation.y = -k.rot * DEG;
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.userData.capId = id;
      root.add(mesh);
      caps[id] = Object.assign(caps[id] || {}, { mesh, u, press: 0, dir: 0 });
      parts.push({ obj: mesh, kind, half, baseY: mesh.position.y, cap: id });
      continue;
    }
    const g = toCreasedNormals(geometry, 32 * DEG);
    const mesh = new THREE.Mesh(g, M[kind] || M.socket);
    mesh.castShadow = !['plate', 'oled-cover'].includes(kind);
    mesh.receiveShadow = true;
    if (kind === 'oled-cover') mesh.renderOrder = 3;
    if (kind === 'plate') mesh.renderOrder = 1;
    root.add(mesh);
    const part = { obj: mesh, kind, half, baseY: 0 };
    if (kind === 'switch-stem') { const id = name.replace('stem-', ''); caps[id] = Object.assign(caps[id] || {}, { stem: mesh }); part.cap = id; }
    parts.push(part);
  }
  // OLED sheets
  const sheets = {};
  for (const [k, src] of Object.entries(A.oled)) sheets[k] = sheetPixels(await loadImg(src));
  for (const half of ['L', 'R']) if (oled[half]) oled[half].sheets = sheets;
  // contact shadow (blurred case outline) under each half
  const ol = A.keys.case_outline_left, mx = A.keys.mirror_x;
  for (const half of ['L', 'R']) {
    const pts = ol.map(([x, y]) => [half === 'L' ? x : 2 * mx - x, y]);
    const M_ = 28, x0 = Math.min(...pts.map((p) => p[0])) - M_, x1 = Math.max(...pts.map((p) => p[0])) + M_;
    const z0 = Math.min(...pts.map((p) => p[1])) - M_, z1 = Math.max(...pts.map((p) => p[1])) + M_;
    const PX = 3, c = canvas(Math.round((x1 - x0) * PX), Math.round((z1 - z0) * PX)), g = c.getContext('2d');
    g.filter = 'blur(16px)'; g.fillStyle = 'rgba(0,0,0,0.9)'; g.beginPath();
    pts.forEach(([x, z], i) => (i ? g.lineTo((x - x0) * PX, (z - z0) * PX) : g.moveTo((x - x0) * PX, (z - z0) * PX)));
    g.closePath(); g.fill();
    const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, opacity: 0.8 }));
    m.rotation.x = -Math.PI / 2;
    m.position.set((x0 + x1) / 2, -1.9, (z0 + z1) / 2);
    m.renderOrder = -1;
    root.add(m);
    parts.push({ obj: m, kind: 'contact', half, baseY: -1.9 });
  }
  applyLabels();
}

// ------------------------------------------------------------------ cameras
const T0 = new THREE.Vector3(0, 12, 6);
const VIEWS = {
  hero: { pos: [-125, 205, 385], target: [4, 0, 6] },
  'hero-dark': { pos: [150, 262, 350], target: [12, 0, 4] },
  top: { pos: [0, 500, 1], target: [0, 0, 0] },
  side: { pos: [0, 70, 560], target: [0, 14, 0] },
  exploded: { pos: [-150, 420, 780], target: [-8, 128, 0] },
  internals: { pos: [-150, 330, 300], target: [0, 4, 8] },
  oled: { pos: [-50, 124, 42], target: [-37.5, 26, -12] },
  'oled-r': { pos: [50, 124, 42], target: [37.5, 26, -12] },
  'oled-both': { pos: [0, 158, 84], target: [0, 24, -14] },
  turn: { pos: [0, 230, 420], target: [0, 0, 4] },
};
let camAnim = null;
function setView(name, instant) {
  const v = VIEWS[name] || VIEWS.hero;
  const to = { p: new THREE.Vector3(...v.pos), t: new THREE.Vector3(...v.target) };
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
function press(id) {
  const c = caps[id]; if (!c) return;
  c.dir = 1; click(true);
  setTimeout(() => { c.dir = -1; click(false); }, 140);
  const lg = A.keys.layers[0].legends[id];
  if (lg === 'LOWER' || lg === 'RAISE') { state.layer = lg === 'LOWER' ? 1 : 2; syncLayerUI(); applyLabels(); }
}
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
let downXY = null;
renderer.domElement.addEventListener('pointerdown', (e) => { downXY = [e.clientX, e.clientY]; });
renderer.domElement.addEventListener('pointerup', (e) => {
  if (!downXY || Math.hypot(e.clientX - downXY[0], e.clientY - downXY[1]) > 6) return;
  const r = renderer.domElement.getBoundingClientRect();
  ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  const targets = Object.values(caps).flatMap((c) => [c.mesh, c.stem]).filter((m) => m && m.visible);
  const hit = ray.intersectObjects(targets, false)[0];
  if (hit) press(hit.object.userData.capId || Object.keys(caps).find((k) => caps[k].stem === hit.object));
});
const KEYMAP = { ' ': 'SPACE', Enter: 'ENTER', Tab: 'TAB', Backspace: 'BSPC', Escape: 'ESC', Shift: 'SHIFT', Control: 'CTRL', Meta: '⌘', Alt: '⌥' };
addEventListener('keydown', (e) => {
  if (e.repeat || !A.keys) return;
  const want = KEYMAP[e.key] || e.key.toUpperCase();
  const B = A.keys.layers[0].legends, id = Object.keys(B).find((k) => B[k] === want);
  if (id) { press(id); if (e.key === ' ' || e.key === 'Tab') e.preventDefault(); }
});

// ------------------------------------------------------------------ UI
function syncLayerUI() { document.querySelectorAll('[data-layer]').forEach((b) => b.classList.toggle('on', +b.dataset.layer === state.layer)); }
function syncUI() {
  $('bExplode').classList.toggle('on', state.exploded);
  $('bInternals').classList.toggle('on', state.internals);
  $('bLabels').classList.toggle('on', state.labels);
  $('bDark').classList.toggle('on', state.dark);
  $('bSound').classList.toggle('on', state.sound);
  $('layers').classList.toggle('show', state.labels);
  syncLayerUI();
}
$('bExplode').onclick = () => { state.exploded = !state.exploded; if (state.exploded) setView('exploded'); syncUI(); };
$('bInternals').onclick = () => { state.internals = !state.internals; syncUI(); };
$('bLabels').onclick = () => { state.labels = !state.labels; if (!state.labels) state.layer = 0; applyLabels(); syncUI(); };
$('bDark').onclick = () => { state.dark = !state.dark; applyTheme(); syncUI(); };
$('bSound').onclick = () => { state.sound = !state.sound; syncUI(); };
document.querySelectorAll('[data-view]').forEach((b) => (b.onclick = () => setView(b.dataset.view)));
document.querySelectorAll('[data-layer]').forEach((b) => (b.onclick = () => { state.layer = +b.dataset.layer; applyLabels(); syncUI(); }));
addEventListener('resize', () => { if (SHOT) return; camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); });

// ------------------------------------------------------------------ exploded-view callouts (HTML overlay)
const CALLOUTS = [ // [text, explode kind, assembled y (mm), anchor x (CAD), side]
  ['Keycaps (DSA PBT, 40 x 1u + 2 x 1.5u)', 'keycap', 25, -10, 'l'],
  ['Top frame + smoked acrylic OLED window', 'frame', 19, -10, 'l'],
  ['Switches (LEOBOG Reaper, hot-swap)', 'switch-housing', 17, -10, 'l'],
  ['Plate (1.5 mm)', 'plate', 14, -10, 'l'],
  ['Gasket strips', 'gasket', 14, -10, 'l'],
  ['PCB (Corne Cherry v3) + hot-swap sockets', 'pcb', 9, -10, 'l'],
  ['Battery + power switch', 'battery', 4, -10, 'l'],
  ['Bottom tray + rubber feet', 'tray', 6, -10, 'l'],
  ['OLED 128x32', 'oled-pcb', 23, 161.25, 'c'],
  ['nRF52840 controller', 'controller', 19, 161.25, 'c'],
];
const callEls = CALLOUTS.map(([t, , , , side]) => { const d = document.createElement('div'); d.className = 'callout ' + side; d.textContent = t; $('callouts').appendChild(d); return d; });
const _v = new THREE.Vector3();
function updateCallouts() {
  const e = ease(Math.min(1, Math.max(0, state.explodeT)));
  const on = e > 0.85;
  $('callouts').style.opacity = on ? Math.min(1, (e - 0.85) / 0.15) : 0;
  if (!on) return;
  const r = renderer.domElement.getBoundingClientRect();
  CALLOUTS.forEach(([, kind, y0, x, side], i) => {
    _v.set(x, y0 + (EXPLODE[kind] ?? 0) * e, 46).add(root.position).project(camera);
    callEls[i].style.left = ((_v.x + 1) / 2) * r.width + 'px';
    callEls[i].style.top = ((1 - _v.y) / 2) * r.height + 'px';
  });
}

// ------------------------------------------------------------------ frame update
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
let last = performance.now();
function update(now, dt) {
  // explode / internals tweens
  const k = Math.min(1, dt * 3.2);
  state.explodeT += ((state.exploded ? 1 : 0) - state.explodeT) * (SHOT ? 1 : k);
  state.showT += ((state.internals ? 0 : 1) - state.showT) * (SHOT ? 1 : k);
  const e = ease(Math.min(1, Math.max(0, state.explodeT)));
  for (const p of parts) {
    let y = p.baseY + (EXPLODE[p.kind] ?? 0) * e;
    if (p.cap && caps[p.cap]) y -= 4 * caps[p.cap].press;
    p.obj.position.y = y;
    if (HIDE_INTERNALS.has(p.kind)) p.obj.visible = state.showT > 0.02;
    if (p.kind === 'gasket') p.obj.visible = e > 0.02 || state.showT < 0.98;
  }
  M.frame.transparent = state.showT < 0.99; M.frame.opacity = state.showT;
  Object.values(caps).forEach((c) => { if (c.mesh) { c.mesh.material.transparent = state.showT < 0.99; c.mesh.material.opacity = state.showT; } });
  M.plate.opacity = state.internals ? 0.35 : 0.5;
  // key travel: 4 mm, ~60 ms down / ~90 ms up
  for (const c of Object.values(caps)) {
    if (c.dir > 0) c.press = Math.min(1, c.press + dt / 0.06);
    else if (c.dir < 0) { c.press = Math.max(0, c.press - dt / 0.09); if (c.press === 0) c.dir = 0; }
  }
  if (camAnim) {
    const t = Math.min(1, (now - camAnim.t0) / camAnim.dur), s = ease(t);
    camera.position.lerpVectors(camAnim.from.p, camAnim.to.p, s); controls.target.lerpVectors(camAnim.from.t, camAnim.to.t, s);
    if (t >= 1) camAnim = null;
  }
  controls.update();
  drawOLED(false);
  updateCallouts();
}
function loop(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  update(now, dt);
  renderer.render(scene, camera);
  requestAnimationFrame(loop);
}

// ------------------------------------------------------------------ go
applyTheme();
const view = Q.get('view') || 'hero';
if (view === 'exploded') state.exploded = state.explodeT = 1;
if (view === 'internals') state.internals = true, state.showT = 0;
setView(view, true);
if (Q.has('az')) { // turntable: orbit the camera about the vertical axis by az degrees
  const off = camera.position.clone().sub(controls.target); off.applyAxisAngle(new THREE.Vector3(0, 1, 0), +Q.get('az') * DEG);
  camera.position.copy(controls.target).add(off); controls.update();
}
if (SHOT) { document.body.classList.add('shot'); document.documentElement.style.setProperty('--shotscale', W / 1280); }
syncUI();
build().then(() => {
  $('loading').remove();
  if (Q.has('pressed')) Q.get('pressed').split(',').forEach((id) => caps[id] && (caps[id].press = 1));
  if (SHOT) {
    update(performance.now(), 0); update(performance.now(), 0);
    renderer.render(scene, camera);
    document.title = 'READY';
  } else requestAnimationFrame(loop);
}).catch((err) => { $('loading').textContent = 'Could not load the model: ' + err; console.error(err); });
