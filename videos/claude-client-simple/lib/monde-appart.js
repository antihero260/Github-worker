// « Claude au bureau — Mais faire un site, c'est simple ! » : appartement de nuit (Léa, freelance), Victor le client,
// Marc le colocataire, la mascotte Claude. Visages dessinés en direct (expressions + bouche calée sur la voix),
// poses par images clés, caméra qui bouge à chaque plan.
// Tout est une fonction du temps : rendu(t) ne dépend que de t (HyperFrames rend les images dans le désordre).
import * as THREE from "./three.module.min.js";

const W = 1080, H = 1920, FPS = 30;
const lisse = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const doux = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const mix = (a, b, k) => a + (b - a) * k;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
function prng(seed) {
  return function () {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------------------------------------------------------------- expressions (visages humains)
const NEUTRE = { bL: 0, bR: 0, tL: 0, tR: 0, eye: 1, sq: 0, lid: 0.12, smile: 0.08, asym: 0, w: 1, open: 0, round: 0, press: 0, blush: 0, sweat: 0, pupil: 1, puff: 0 };
const EXP = {
  neutre: {},
  smug: { bL: 0.55, bR: -0.1, tR: -0.25, eye: 0.85, lid: 0.38, sq: 0.2, smile: 0.55, asym: 0.65 },
  whisper: { bL: 0.35, bR: 0.35, smile: 0.4, asym: 0.35, lid: 0.2 },
  restrained: { bL: -0.2, bR: -0.2, tL: -0.25, tR: -0.25, eye: 0.95, smile: -0.12, press: 0.85 },
  casual: { bL: 0.1, bR: 0.1, lid: 0.28, smile: 0.25 },
  confused: { bL: 0.65, bR: -0.3, tL: 0.3, tR: -0.35, eye: 1.08, smile: -0.25, asym: -0.45 },
  unbothered: { bL: 0.25, bR: 0.25, lid: 0.52, smile: 0.32, asym: 0.25 },
  enthusiastic: { bL: 0.85, bR: 0.85, tL: 0.2, tR: 0.2, eye: 1.22, smile: 0.95, w: 1.2 },
  skeptical: { bL: 0.75, bR: -0.4, tR: -0.45, eye: 0.85, sq: 0.45, smile: -0.12, asym: 0.45 },
  confident: { bL: 0.3, bR: 0.3, lid: 0.25, smile: 0.65, w: 1.1 },
  focused: { bL: -0.3, bR: -0.3, tL: -0.3, tR: -0.3, eye: 0.85, sq: 0.3, press: 0.3 },
  calm: { bL: 0.1, bR: 0.1, lid: 0.3, smile: 0.28 },
  dismissive: { bL: 0.45, bR: 0.45, lid: 0.55, smile: 0.22, asym: 0.5 },
  surprised: { bL: 1, bR: 1, tL: 0.2, tR: 0.2, eye: 1.32, pupil: 0.8, open: 0.45, round: 0.8, smile: 0 },
  firm: { bL: -0.38, bR: -0.38, tL: -0.35, tR: -0.35, eye: 0.95, smile: -0.05, press: 0.45 },
  incredulous: { bL: 0.95, bR: 0.95, tL: 0.45, tR: 0.45, eye: 1.25, open: 0.3, smile: -0.2, w: 1.1 },
  panicking: { bL: 0.95, bR: 0.95, tL: 0.95, tR: 0.95, eye: 1.36, pupil: 0.6, open: 0.4, w: 1.25, smile: -0.45, sweat: 1 },
  amused: { bL: 0.3, bR: 0.3, eye: 0.8, sq: 0.55, smile: 0.78, asym: 0.2 },
  distressed: { bL: 0.75, bR: 0.75, tL: 0.95, tR: 0.95, eye: 1.12, smile: -0.75, open: 0.15, sweat: 0.7 },
  mocking: { bL: 0.65, bR: 0, eye: 0.8, sq: 0.45, smile: 0.62, asym: 0.75 },
  embarrassed: { bL: 0.45, bR: 0.45, tL: 0.85, tR: 0.85, eye: 0.9, lid: 0.22, smile: 0.15, asym: -0.35, blush: 1 },
  hopeful: { bL: 0.75, bR: 0.75, tL: 0.65, tR: 0.65, eye: 1.2, pupil: 1.22, smile: 0.48 },
  patient: { bL: 0.2, bR: 0.2, lid: 0.36, smile: 0.36 },
  agacee: { bL: -0.42, bR: -0.42, tL: -0.42, tR: -0.42, eye: 0.9, lid: 0.28, press: 0.75, smile: -0.22 },
  bouchebee: { bL: 0.85, bR: 0.85, eye: 1.26, open: 0.6, round: 0.5 },
  rire: { bL: 0.42, bR: 0.42, tL: 0.3, tR: 0.3, eye: 0.6, sq: 0.75, smile: 0.72, press: 0.6, puff: 1 },
  triste: { bL: 0.2, bR: 0.2, tL: 0.8, tR: 0.8, lid: 0.4, smile: -0.42 },
  fier: { bL: 0.4, bR: 0.4, lid: 0.3, smile: 0.7, w: 1.12 },
  blasee: { bL: 0.1, bR: 0.3, lid: 0.55, smile: -0.05, asym: 0.2 },
};
const exprDe = (n) => ({ ...NEUTRE, ...(EXP[n] || {}) });

// expressions de Claude (yeux sur l'écran du cube)
const C_NEUTRE = { h: 1, lid: 0, tilt: 0, dy: 0, arc: 0, rec: 0, w: 1 };
const C_EXP = {
  neutre: {}, deadpan: { lid: 0.48 }, calm: { lid: 0.2 }, triste: { dy: -0.12, tilt: 0.35, lid: 0.32, h: 0.85 },
  rec: { lid: 0.45, rec: 1 }, content: { arc: 1 }, concentre: { lid: 0.3, tilt: -0.3 }, surpris: { h: 1.25, w: 1.15 },
};
const cExprDe = (n) => ({ ...C_NEUTRE, ...(C_EXP[n] || {}) });

// ---------------------------------------------------------------- visèmes (bouche) : [ouverture, largeur, arrondi, morsure]
const VIS = { A: [1, 1.05, 0, 0], E: [0.55, 1.22, 0, 0], O: [0.78, 0.82, 0.75, 0], U: [0.38, 0.7, 1, 0], M: [0, 0.95, 0, 0], F: [0.12, 1, 0, 1], N: [0.32, 1, 0.1, 0], S: [0, 1, 0, 0] };

export function creerMonde(canvas, DATA) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color("#081030");
  scene.fog = new THREE.Fog("#0A1238", 18, 70);
  const camera = new THREE.PerspectiveCamera(32, W / H, 0.03, 200);

  const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.7, metalness: 0, ...o });
  const plat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, flatShading: true, ...o });
  const ombre = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };
  function boite(w, h, d, m, x = 0, y = 0, z = 0, parent = scene) {
    const g = ombre(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m)); g.position.set(x, y, z); parent.add(g); return g;
  }
  function arrondi(w, h, d, r, m, x = 0, y = 0, z = 0, parent = scene) {
    // boîte aux arêtes arrondies (coussins, meubles)
    const s = new THREE.Shape(); const a = w / 2 - r, b = h / 2 - r;
    s.moveTo(-a, -h / 2); s.lineTo(a, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -b); s.lineTo(w / 2, b);
    s.quadraticCurveTo(w / 2, h / 2, a, h / 2); s.lineTo(-a, h / 2); s.quadraticCurveTo(-w / 2, h / 2, -w / 2, b);
    s.lineTo(-w / 2, -b); s.quadraticCurveTo(-w / 2, -h / 2, -a, -h / 2);
    const geo = new THREE.ExtrudeGeometry(s, { depth: d - 2 * r * 0.6, bevelEnabled: true, bevelThickness: r * 0.6, bevelSize: r * 0.6, bevelSegments: 3, curveSegments: 6 });
    geo.translate(0, 0, -(d - 2 * r * 0.6) / 2);
    const g = ombre(new THREE.Mesh(geo, m)); g.position.set(x, y, z); parent.add(g); return g;
  }
  const cyl = (rt, rb, h, m, x, y, z, parent = scene, seg = 16) => { const g = ombre(new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m)); g.position.set(x, y, z); parent.add(g); return g; };
  const sphere = (r, m, x, y, z, parent = scene, s = 16) => { const g = ombre(new THREE.Mesh(new THREE.SphereGeometry(r, s, Math.max(8, s * 0.75)), m)); g.position.set(x, y, z); parent.add(g); return g; };
  const capsule = (r, l, m, parent) => { const g = ombre(new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 6, 12), m)); parent.add(g); return g; };

  // ---------------------------------------------------------------- lumières
  scene.add(new THREE.HemisphereLight("#8796E8", "#3A2418", 0.55));
  const cle = new THREE.DirectionalLight("#FFD9B0", 1.25);
  cle.position.set(3.5, 6, 6); cle.castShadow = true; cle.shadow.mapSize.set(2048, 2048);
  cle.shadow.bias = -0.0006; cle.shadow.normalBias = 0.03;
  Object.assign(cle.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 25 });
  cle.target.position.set(0, 0.8, -0.5); scene.add(cle, cle.target);
  const lune = new THREE.DirectionalLight("#7E9BFF", 0.9); lune.position.set(-4, 7, -10); scene.add(lune);
  const suspensions = [];
  for (const [x, z, c, i] of [[0.1, -2.7, "#FFB46B", 5], [1.0, -2.7, "#FFB46B", 5], [-1.2, 0.4, "#FFC27E", 7], [1.7, -0.3, "#FFD2A0", 6]]) {
    const l = new THREE.PointLight(c, i, 5.5, 1.7); l.position.set(x, 2.1, z); scene.add(l); suspensions.push(l);
  }
  suspensions[2].castShadow = true; suspensions[2].shadow.mapSize.set(2048, 2048); suspensions[2].shadow.bias = -0.004; suspensions[2].shadow.normalBias = 0.06;
  const neon = new THREE.PointLight("#5B6CFF", 3.5, 6, 1.5); neon.position.set(-3.6, 1.2, -1.5); scene.add(neon);

  // ---------------------------------------------------------------- ville de nuit derrière la baie vitrée
  function texVille(seed) {
    const r = prng(seed), c = document.createElement("canvas"); c.width = 256; c.height = 512;
    const x = c.getContext("2d"); x.fillStyle = "#0D1436"; x.fillRect(0, 0, 256, 512);
    for (let j = 0; j < 32; j++) for (let i = 0; i < 12; i++) {
      const on = r() < 0.42; x.fillStyle = on ? (r() < 0.72 ? "#FFD49A" : "#B9D0FF") : "#161F48";
      x.fillRect(8 + i * 20.5, 8 + j * 15.7, 11, 8);
    }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }
  const texs = [texVille(11), texVille(12), texVille(13)];
  const alea = prng(5);
  for (let k = 0; k < 80; k++) {
    const w = 2.5 + alea() * 5, h = 5 + alea() * 30, d = 2.5 + alea() * 4;
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ map: texs[k % 3] }));
    b.position.set(-45 + alea() * 90, h / 2 - 14, -14 - alea() * 40); scene.add(b);
  }
  {
    const c = document.createElement("canvas"); c.width = 4; c.height = 256; const x = c.getContext("2d");
    const g = x.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, "#050822"); g.addColorStop(0.55, "#16247A"); g.addColorStop(1, "#3B3FA0");
    x.fillStyle = g; x.fillRect(0, 0, 4, 256);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const ciel = new THREE.Mesh(new THREE.PlaneGeometry(300, 90), new THREE.MeshBasicMaterial({ map: t, fog: false }));
    ciel.position.set(0, 18, -60); scene.add(ciel);
    const luneDisque = new THREE.Mesh(new THREE.CircleGeometry(1.6, 32), new THREE.MeshBasicMaterial({ color: "#FFF3D6", fog: false }));
    luneDisque.position.set(-14, 16, -58); scene.add(luneDisque);
  }

  // ---------------------------------------------------------------- appartement
  const P = new THREE.Group(); scene.add(P);
  // parquet chaud (texture de lames)
  {
    const c = document.createElement("canvas"); c.width = 512; c.height = 512; const x = c.getContext("2d"); const r = prng(3);
    for (let j = 0; j < 16; j++) {
      let off = r() * 200;
      for (let i = -1; i < 4; i++) {
        const v = 0.85 + r() * 0.25;
        x.fillStyle = `rgb(${Math.round(150 * v)},${Math.round(98 * v)},${Math.round(62 * v)})`;
        x.fillRect(i * 200 + off, j * 32, 198, 30);
      }
    }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3);
    const sol = new THREE.Mesh(new THREE.PlaneGeometry(14, 12), new THREE.MeshStandardMaterial({ map: t, roughness: 0.45, metalness: 0.05 }));
    sol.rotation.x = -Math.PI / 2; sol.receiveShadow = true; sol.position.z = -1; P.add(sol);
  }
  boite(14, 0.1, 12, plat("#1A1A2A"), 0, 3.0, -1, P).castShadow = false; // plafond
  // baie vitrée (fond) avec montants fins noirs
  for (let i = -6; i <= 6; i++) boite(0.06, 3.0, 0.08, mat("#101018", { roughness: 0.3 }), i * 1.05, 1.5, -4.6, P);
  boite(14, 0.08, 0.12, mat("#101018"), 0, 0.04, -4.6, P); boite(14, 0.1, 0.12, mat("#101018"), 0, 2.97, -4.6, P);
  boite(14, 0.05, 0.1, mat("#101018"), 0, 2.2, -4.6, P);
  // murs latéraux : gauche bleu nuit avec bibliothèque, droit beige avec tableaux
  boite(0.1, 3, 12, mat("#1F2552"), -4.4, 1.5, -1, P);
  boite(0.1, 3, 12, mat("#D7C3A8"), 4.4, 1.5, -1, P);
  // rideaux
  for (const x of [-4.0, 4.0]) {
    const rid = arrondi(0.5, 2.9, 0.12, 0.05, mat("#C9B8A0", { roughness: 0.95 }), x, 1.5, -4.4, P);
  }
  // tapis berbère
  {
    const c = document.createElement("canvas"); c.width = 512; c.height = 360; const x = c.getContext("2d");
    x.fillStyle = "#EDE3D2"; x.fillRect(0, 0, 512, 360);
    x.strokeStyle = "#2B2B33"; x.lineWidth = 6;
    for (let i = 0; i < 6; i++) { x.beginPath(); for (let k = 0; k <= 8; k++) x.lineTo(30 + k * 57, 50 + i * 52 + (k % 2 ? 22 : 0)); x.stroke(); }
    x.strokeStyle = "#C46A3C"; x.lineWidth = 14; x.strokeRect(10, 10, 492, 340);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const tapis = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 2.6), new THREE.MeshStandardMaterial({ map: t, roughness: 1 }));
    tapis.rotation.x = -Math.PI / 2; tapis.position.set(0, 0.006, 0.35); tapis.receiveShadow = true; P.add(tapis);
  }
  // fauteuil de Victor (cuir cognac)
  const cuir = mat("#8A4A26", { roughness: 0.5 }), cuirF = mat("#6E3A1E", { roughness: 0.5 });
  const fauteuil = new THREE.Group(); fauteuil.position.set(-1.25, 0, 0.25); P.add(fauteuil);
  arrondi(0.9, 0.22, 0.82, 0.08, cuir, 0, 0.36, 0, fauteuil);
  arrondi(0.9, 0.72, 0.2, 0.08, cuirF, 0, 0.7, -0.36, fauteuil);
  for (const s of [-1, 1]) arrondi(0.16, 0.5, 0.82, 0.07, cuirF, 0.47 * s, 0.45, 0, fauteuil);
  for (const [a, b] of [[-0.38, -0.33], [0.38, -0.33], [-0.38, 0.33], [0.38, 0.33]]) cyl(0.025, 0.02, 0.22, mat("#1A1A1A"), a, 0.11, b, fauteuil, 8);
  // canapé (fond gauche)
  const tissu = mat("#3D4A7A", { roughness: 0.95 });
  const canape = new THREE.Group(); canape.position.set(-2.9, 0, -2.2); canape.rotation.y = 0.5; P.add(canape);
  arrondi(2.2, 0.25, 0.85, 0.08, tissu, 0, 0.32, 0, canape); arrondi(2.2, 0.6, 0.22, 0.08, tissu, 0, 0.62, -0.36, canape);
  for (const s of [-1, 1]) arrondi(0.2, 0.42, 0.85, 0.08, tissu, 1.1 * s, 0.42, 0, canape);
  arrondi(0.45, 0.4, 0.14, 0.06, mat("#E2A23B", { roughness: 1 }), -0.6, 0.62, -0.2, canape).rotation.z = 0.15;
  arrondi(0.45, 0.4, 0.14, 0.06, mat("#E8E1D3", { roughness: 1 }), 0.5, 0.62, -0.2, canape).rotation.z = -0.1;
  // table basse ronde (bois + marbre)
  const tableBasse = new THREE.Group(); tableBasse.position.set(-0.05, 0, 0.75); P.add(tableBasse);
  cyl(0.42, 0.42, 0.05, mat("#EFEAE2", { roughness: 0.25 }), 0, 0.38, 0, tableBasse, 32);
  cyl(0.05, 0.08, 0.36, mat("#2A1E16"), 0, 0.18, 0, tableBasse, 10);
  cyl(0.18, 0.2, 0.03, mat("#2A1E16"), 0, 0.015, 0, tableBasse, 16);
  boite(0.2, 0.04, 0.15, mat("#2D5BFF"), 0.27, 0.425, -0.22, tableBasse).rotation.y = 0.5;
  const vase = cyl(0.04, 0.055, 0.14, mat("#C46A3C", { roughness: 0.4 }), -0.05, 0.47, -0.33, tableBasse, 12);
  for (let i = 0; i < 3; i++) { const f = sphere(0.03, mat("#F2D04A"), -0.05 + (i - 1) * 0.03, 0.59 + i * 0.02, -0.33, tableBasse, 8); }
  // bureau de Léa (bois clair, pieds noirs), écran externe, lampe
  const bureau = new THREE.Group(); bureau.position.set(1.85, 0, -0.75); bureau.rotation.y = -0.35; P.add(bureau);
  arrondi(1.5, 0.05, 0.7, 0.02, mat("#D9B48A", { roughness: 0.5 }), 0, 0.75, 0, bureau);
  for (const [a, b] of [[-0.7, -0.3], [0.7, -0.3], [-0.7, 0.3], [0.7, 0.3]]) cyl(0.02, 0.02, 0.75, mat("#151515"), a, 0.375, b, bureau, 8);
  const ecranExt = arrondi(0.62, 0.38, 0.03, 0.015, mat("#16161C", { roughness: 0.3 }), 0.25, 1.12, -0.22, bureau);
  cyl(0.015, 0.015, 0.16, mat("#16161C"), 0.25, 0.86, -0.24, bureau, 8);
  const ecranExtLum = new THREE.Mesh(new THREE.PlaneGeometry(0.58, 0.34), new THREE.MeshBasicMaterial({ color: "#1E2B5C" }));
  ecranExtLum.position.set(0, 0, 0.017); ecranExt.add(ecranExtLum);
  const lampeB = new THREE.Group(); lampeB.position.set(-0.55, 0.78, -0.2); bureau.add(lampeB);
  cyl(0.008, 0.008, 0.42, mat("#111"), 0, 0.21, 0, lampeB, 6);
  const abat = cyl(0.09, 0.12, 0.12, mat("#F2EDE4", { roughness: 0.9, emissive: "#FFB46B", emissiveIntensity: 0.35 }), 0, 0.45, 0, lampeB, 16);
  // tasse + plante sur le bureau
  cyl(0.035, 0.03, 0.08, mat("#FFFFFF"), -0.3, 0.815, 0.12, bureau, 12);
  cyl(0.06, 0.05, 0.1, mat("#2B2B33"), 0.65, 0.825, -0.2, bureau, 10);
  for (let i = 0; i < 5; i++) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.22, 5), mat("#2E8B57")); f.position.set(0.65 + Math.sin(i * 1.3) * 0.04, 0.95, -0.2 + Math.cos(i * 1.3) * 0.04); f.rotation.z = Math.sin(i * 2.1) * 0.4; bureau.add(f); }
  // chaise de Léa
  const chaise = new THREE.Group(); chaise.position.set(1.3, 0, -0.05); P.add(chaise);
  arrondi(0.5, 0.08, 0.48, 0.03, mat("#2B2B33"), 0, 0.46, 0, chaise);
  arrondi(0.48, 0.5, 0.06, 0.03, mat("#2B2B33"), 0, 0.75, -0.24, chaise);
  cyl(0.025, 0.025, 0.4, mat("#888", { metalness: 0.7, roughness: 0.3 }), 0, 0.23, 0, chaise, 8);
  // îlot de cuisine (fond) + tabourets + suspensions
  const ilot = new THREE.Group(); ilot.position.set(0.55, 0, -2.75); P.add(ilot);
  arrondi(2.1, 0.88, 0.7, 0.04, mat("#1E2238", { roughness: 0.6 }), 0, 0.44, 0, ilot);
  arrondi(2.25, 0.05, 0.8, 0.02, mat("#F1EDE6", { roughness: 0.2 }), 0, 0.9, 0, ilot);
  for (const x of [-0.6, 0.6]) { cyl(0.16, 0.16, 0.05, mat("#C98B55"), x, 0.68, 0.55, ilot, 16); cyl(0.015, 0.015, 0.66, mat("#151515"), x, 0.33, 0.55, ilot, 6); }
  for (const x of [-0.45, 0.45]) {
    cyl(0.004, 0.004, 0.8, mat("#111"), x, 2.6, 0, ilot, 4);
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.13, 18, 12, 0, Math.PI * 2, 0, Math.PI / 2), mat("#E8C27A", { side: THREE.DoubleSide, metalness: 0.6, roughness: 0.3, emissive: "#FFB46B", emissiveIntensity: 0.4 }));
    s.position.set(x, 2.2, 0); s.rotation.x = Math.PI; ilot.add(s);
  }
  // cuisine murale derrière l'îlot (placards + crédence lumineuse)
  arrondi(3.4, 0.9, 0.55, 0.03, mat("#2A2F55"), 0.4, 0.45, -4.0, P);
  boite(3.4, 0.03, 0.02, new THREE.MeshBasicMaterial({ color: "#FFCF8A" }), 0.4, 1.0, -4.27, P);
  // bibliothèque murale gauche + livres colorés
  const biblio = new THREE.Group(); biblio.position.set(-4.25, 0, -0.6); biblio.rotation.y = Math.PI / 2; P.add(biblio);
  for (let k = 0; k < 5; k++) boite(2.2, 0.04, 0.3, mat("#D9B48A"), 0, 0.35 + k * 0.48, 0, biblio);
  for (const s of [-1, 1]) boite(0.04, 2.3, 0.3, mat("#D9B48A"), 1.1 * s, 1.3, 0, biblio);
  { const r = prng(9); const coul = ["#C46A3C", "#2D5BFF", "#E2A23B", "#E8E1D3", "#2E8B57", "#8A4A26", "#5B6CFF"];
    for (let k = 0; k < 4; k++) { let x = -1.0; while (x < 0.95) { const w = 0.04 + r() * 0.05, h = 0.25 + r() * 0.15;
      if (r() < 0.85) boite(w, h, 0.22, mat(coul[Math.floor(r() * coul.length)]), x + w / 2, 0.37 + k * 0.48 + h / 2, 0, biblio); x += w + 0.008; } } }
  // ruban LED bleu sous la bibliothèque
  boite(0.03, 0.02, 2.2, new THREE.MeshBasicMaterial({ color: "#6E7BFF" }), -4.18, 0.32, -0.6, P);
  // grande plante (monstera) et lampadaire arc
  const pot = cyl(0.22, 0.17, 0.42, mat("#EFEAE2", { roughness: 0.6 }), 3.6, 0.21, -3.6, P, 20);
  for (let i = 0; i < 9; i++) {
    const tige = new THREE.Group(); tige.position.set(3.6, 0.42, -3.6); tige.rotation.set(Math.sin(i * 1.7) * 0.6, i * 0.7, Math.cos(i * 2.3) * 0.5); P.add(tige);
    cyl(0.008, 0.01, 0.9 + (i % 3) * 0.25, mat("#2E6B3F"), 0, 0.45, 0, tige, 5);
    const f = new THREE.Mesh(new THREE.CircleGeometry(0.2, 9), mat("#2E8B57", { side: THREE.DoubleSide, roughness: 0.6 }));
    f.position.set(0, 0.95 + (i % 3) * 0.25, 0.06); f.rotation.x = -0.6; f.castShadow = true; tige.add(f);
  }
  const arc = new THREE.Mesh(new THREE.TorusGeometry(1.0, 0.018, 8, 40, Math.PI * 0.75), mat("#C9A35A", { metalness: 0.8, roughness: 0.25 }));
  arc.position.set(-2.3, 1.2, 0.9); arc.rotation.set(0, 0.6, Math.PI * 0.12); P.add(arc);
  cyl(0.16, 0.16, 0.03, mat("#1A1A1A"), -2.95, 0.015, 0.45, P, 16); cyl(0.012, 0.012, 1.25, mat("#C9A35A", { metalness: 0.8 }), -2.95, 0.62, 0.45, P, 6);
  // tableaux (mur droit) : une affiche abstraite et un néon « IDÉES »
  for (const [z, c1, c2] of [[-2.4, "#E2A23B", "#2D5BFF"], [-1.1, "#C46A3C", "#1F2552"]]) {
    const c = document.createElement("canvas"); c.width = 200; c.height = 260; const x = c.getContext("2d");
    x.fillStyle = "#F4EFE6"; x.fillRect(0, 0, 200, 260); x.fillStyle = c1; x.beginPath(); x.arc(100, 110, 60, 0, 7); x.fill();
    x.fillStyle = c2; x.fillRect(30, 170, 140, 40);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const cadre = boite(0.04, 0.95, 0.75, mat("#111"), 4.33, 1.75, z, P);
    const toile = new THREE.Mesh(new THREE.PlaneGeometry(0.68, 0.88), new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 }));
    toile.position.set(4.3, 1.75, z); toile.rotation.y = -Math.PI / 2; P.add(toile);
  }
  {
    const c = document.createElement("canvas"); c.width = 512; c.height = 160; const x = c.getContext("2d");
    x.font = "bold 110px sans-serif"; x.textAlign = "center"; x.shadowColor = "#FF5FA2"; x.shadowBlur = 30; x.fillStyle = "#FFC3DD";
    x.fillText("idées", 256, 115);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const n = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.38), new THREE.MeshBasicMaterial({ map: t, transparent: true }));
    n.position.set(-4.32, 2.35, -0.6); n.rotation.y = Math.PI / 2; P.add(n);
  }

  // ---------------------------------------------------------------- visage dessiné (canvas → texture sur l'avant de la tête)
  function visage(peau, levre, iris, sourcil) {
    const c = document.createElement("canvas"); c.width = 512; c.height = 512;
    const x = c.getContext("2d");
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    function oeil(cx, cy, e, cote) {
      const rw = 40, rh = 46 * clamp(e.eye, 0.3, 1.5);
      const ouvert = clamp(1 - e.lid - e.cligne, 0, 1);
      x.save();
      x.beginPath(); x.ellipse(cx, cy, rw, rh, 0, 0, Math.PI * 2); x.clip();
      x.fillStyle = "#FFFFFF"; x.fillRect(cx - rw, cy - rh, rw * 2, rh * 2);
      const px = cx + e.px * 16, py = cy + e.py * 14;
      x.fillStyle = iris; x.beginPath(); x.arc(px, py, 25, 0, 7); x.fill();
      x.fillStyle = "#0B0B12"; x.beginPath(); x.arc(px, py, 14 * e.pupil, 0, 7); x.fill();
      x.fillStyle = "#FFFFFF"; x.beginPath(); x.arc(px + 8, py - 9, 6.5, 0, 7); x.fill(); x.beginPath(); x.arc(px - 7, py + 7, 3, 0, 7); x.fill();
      // paupière haute (penchée selon le sourcil : colère / tristesse)
      const t = (cote < 0 ? e.tL : e.tR);
      const haut = cy - rh + (2 * rh) * (1 - ouvert);
      x.fillStyle = peau;
      x.beginPath(); x.moveTo(cx - rw - 2, cy - rh - 4);
      x.lineTo(cx + rw + 2, cy - rh - 4);
      x.lineTo(cx + rw + 2, haut + (cote < 0 ? -t : t) * 10 * (1 - ouvert + 0.4));
      x.lineTo(cx - rw - 2, haut - (cote < 0 ? -t : t) * 10 * (1 - ouvert + 0.4)); x.closePath(); x.fill();
      // trait de cils sur le bord de la paupière
      x.strokeStyle = "#1B1214"; x.lineWidth = 6; x.beginPath();
      x.moveTo(cx - rw, haut - (cote < 0 ? -t : t) * 10 * (1 - ouvert + 0.4)); x.lineTo(cx + rw, haut + (cote < 0 ? -t : t) * 10 * (1 - ouvert + 0.4)); x.stroke();
      // paupière basse (sourire des yeux / plissement)
      const bas = cy + rh - 2 * rh * clamp(e.sq * 0.55, 0, 0.9);
      x.fillStyle = peau; x.beginPath(); x.moveTo(cx - rw - 2, cy + rh + 4); x.quadraticCurveTo(cx, bas - 10 * e.sq, cx + rw + 2, cy + rh + 4); x.closePath(); x.fill();
      x.restore();
      x.strokeStyle = "rgba(40,20,20,0.55)"; x.lineWidth = 3; x.beginPath(); x.ellipse(cx, cy, rw, rh, 0, Math.PI * 1.05, Math.PI * 1.95); x.stroke();
    }
    function dessiner(e) {
      x.clearRect(0, 0, 512, 512);
      // joues rosées (gêne) et joues gonflées (rire retenu)
      if (e.blush > 0.01) {
        for (const s of [-1, 1]) { const g = x.createRadialGradient(256 + s * 120, 330, 5, 256 + s * 120, 330, 70);
          g.addColorStop(0, `rgba(235,80,90,${0.55 * e.blush})`); g.addColorStop(1, "rgba(235,80,90,0)"); x.fillStyle = g; x.fillRect(256 + s * 120 - 75, 255, 150, 150); }
      }
      const ey = 222;
      oeil(256 - 92, ey, e, -1); oeil(256 + 92, ey, e, 1);
      // sourcils épais arrondis
      x.strokeStyle = sourcil; x.lineCap = "round"; x.lineWidth = 17;
      for (const s of [-1, 1]) {
        const b = s < 0 ? e.bL : e.bR, t = s < 0 ? e.tL : e.tR;
        const cx = 256 + s * 92, cy = ey - 66 - b * 26;
        const inner = cy - t * 16, outer = cy + t * 10;
        x.beginPath(); x.moveTo(cx - s * 44, inner); x.quadraticCurveTo(cx, Math.min(inner, outer) - 12, cx + s * 42, outer + 6); x.stroke();
      }
      // bouche
      const mx = 256 + e.asym * 6, my = 392;
      const w = 72 * e.w * (1 - 0.35 * e.round) * (e.puff ? 0.85 : 1);
      const op = clamp(e.open, 0, 1.2) * (1 - 0.85 * e.press);
      const sm = e.smile;
      const cl = my - sm * 22 - e.asym * 14, cr = my - sm * 22 + e.asym * 14;   // coins gauche / droit
      const hOuv = op * 58;
      if (op < 0.06) {
        // bouche fermée : un trait expressif (lèvres pincées = plus fin)
        x.strokeStyle = levre; x.lineWidth = 9 - e.press * 3; x.lineCap = "round";
        x.beginPath(); x.moveTo(mx - w, cl); x.quadraticCurveTo(mx, my + sm * 26, mx + w, cr); x.stroke();
        if (e.bite > 0.3) { x.fillStyle = "#FFFFFF"; x.fillRect(mx - w * 0.45, my - 6, w * 0.9, 8); }
      } else {
        const r = e.round;
        x.beginPath();
        x.moveTo(mx - w, cl);
        x.bezierCurveTo(mx - w * 0.5, my - hOuv * 0.25 - 6 * (1 - r), mx + w * 0.5, my - hOuv * 0.25 - 6 * (1 - r), mx + w, cr);
        x.bezierCurveTo(mx + w * (0.8 - 0.3 * r), my + hOuv * (1.05 + 0.2 * r) + sm * 18, mx - w * (0.8 - 0.3 * r), my + hOuv * (1.05 + 0.2 * r) + sm * 18, mx - w, cl);
        x.closePath();
        x.fillStyle = "#4A1420"; x.fill();
        x.save(); x.clip();
        // dents du haut, langue en bas
        x.fillStyle = "#FBF7F2"; x.fillRect(mx - w, my - hOuv * 0.4 - 12, w * 2, 12 + hOuv * 0.28);
        x.fillStyle = "#C2475A"; x.beginPath(); x.ellipse(mx, my + hOuv * 1.05, w * 0.6, hOuv * 0.45, 0, 0, 7); x.fill();
        if (e.bite > 0.3) { x.fillStyle = "#FBF7F2"; x.fillRect(mx - w, my - 4, w * 2, 10); }
        x.restore();
        x.strokeStyle = levre; x.lineWidth = 7; x.stroke();
      }
      // fossettes des coins (sourire)
      if (sm > 0.3) { x.strokeStyle = "rgba(90,40,40,0.35)"; x.lineWidth = 4;
        for (const [s, cy] of [[-1, cl], [1, cr]]) { x.beginPath(); x.arc(mx + s * (w + 8), cy - 4, 9, s < 0 ? -0.9 : Math.PI - 0.9 + 1.8, s < 0 ? 0.9 : Math.PI + 0.9 - 1.8 + 1.8); x.stroke(); } }
      // goutte de sueur (panique)
      if (e.sweat > 0.05) {
        const yy = 120 + ((e.temps * 90) % 80);
        x.fillStyle = `rgba(150,215,255,${0.9 * e.sweat})`; x.beginPath(); x.moveTo(420, yy - 30); x.quadraticCurveTo(445, yy + 6, 420, yy + 12); x.quadraticCurveTo(395, yy + 6, 420, yy - 30); x.fill();
        x.fillStyle = `rgba(255,255,255,${0.8 * e.sweat})`; x.beginPath(); x.arc(414, yy + 2, 4, 0, 7); x.fill();
      }
      tex.needsUpdate = true;
    }
    return { tex, dessiner, canvas: c };
  }

  // ---------------------------------------------------------------- personnages humains (proportions cartoon)
  function humain({ haut, bas, peau, cheveux, iris, coiffure, barbe, taille = 1, chaussures = "#1B1B22", veste }) {
    const g = new THREE.Group();
    const corps = new THREE.Group(); g.add(corps);
    const mPeau = mat(peau, { roughness: 0.55 }), mHaut = mat(haut, { roughness: 0.85 }), mBas = mat(bas, { roughness: 0.8 }), mCh = mat(cheveux, { roughness: 0.6 });
    const jambes = [];
    for (const s of [-1, 1]) {
      const hanche = new THREE.Group(); hanche.position.set(0.1 * s, 0.86, 0); corps.add(hanche);
      const cuisse = capsule(0.075, 0.3, mBas, hanche); cuisse.position.y = -0.2;
      const genou = new THREE.Group(); genou.position.set(0, -0.42, 0); hanche.add(genou);
      const mollet = capsule(0.065, 0.3, mBas, genou); mollet.position.y = -0.2;
      const pied = arrondi(0.13, 0.08, 0.26, 0.035, mat(chaussures, { roughness: 0.5 }), 0, -0.42, 0.05, genou);
      jambes.push({ hanche, genou });
    }
    const buste = new THREE.Group(); buste.position.set(0, 0.86, 0); corps.add(buste);
    const bassin = ombre(new THREE.Mesh(new THREE.SphereGeometry(0.17, 18, 12), mBas)); bassin.scale.set(1.1, 0.6, 0.85); bassin.position.y = 0.02; buste.add(bassin);
    const torse = ombre(new THREE.Mesh(new THREE.CapsuleGeometry(0.19, 0.3, 6, 16), mHaut)); torse.position.y = 0.3; torse.scale.set(1.12, 1, 0.82); buste.add(torse);
    if (veste) {  // blazer ouvert de Victor
      for (const s of [-1, 1]) { const pan = arrondi(0.17, 0.5, 0.05, 0.02, mat(veste, { roughness: 0.7 }), 0.11 * s, 0.3, 0.15, buste); pan.rotation.y = -0.25 * s; }
      const col = arrondi(0.34, 0.06, 0.24, 0.02, mat(veste), 0, 0.55, 0.0, buste);
    }
    const bras = [];
    for (const s of [-1, 1]) {
      const epaule = new THREE.Group(); epaule.position.set(0.25 * s, 0.5, 0); buste.add(epaule);
      sphere(0.075, veste ? mat(veste) : mHaut, 0, 0, 0, epaule, 12);
      const hb = capsule(0.06, 0.22, veste ? mat(veste) : mHaut, epaule); hb.position.y = -0.16;
      const coude = new THREE.Group(); coude.position.set(0, -0.31, 0); epaule.add(coude);
      const ab = capsule(0.052, 0.2, veste ? mat(veste) : mHaut, coude); ab.position.y = -0.14;
      const main = new THREE.Group(); main.position.set(0, -0.3, 0); coude.add(main);
      const paume = sphere(0.055, mPeau, 0, -0.02, 0, main, 12); paume.scale.set(0.85, 1.05, 0.6);
      const doigts = [];
      for (let k = 0; k < 2; k++) { const d = capsule(0.014, 0.06, mPeau, main); d.position.set((k - 0.5) * 0.025 * s, -0.1, 0.01); d.visible = false; doigts.push(d); }
      bras.push({ epaule, coude, main, doigts });
    }
    const cou = new THREE.Group(); cou.position.set(0, 0.6, 0); buste.add(cou);
    cyl(0.055, 0.06, 0.1, mPeau, 0, 0.03, 0, cou, 12);
    const tete = new THREE.Group(); tete.position.set(0, 0.24, 0); cou.add(tete);
    const R = 0.2;
    const crane = ombre(new THREE.Mesh(new THREE.SphereGeometry(R, 40, 30), mPeau)); crane.scale.set(1, 1.08, 1); tete.add(crane);
    // visage dessiné : calotte avant légèrement au-dessus de la peau
    const vis = visage(peau, "#7A2E35", iris, cheveux);
    const masque = new THREE.Mesh(new THREE.SphereGeometry(R * 1.006, 48, 36, Math.PI / 2 - 0.9, 1.8, 0.75, 1.6),
      new THREE.MeshStandardMaterial({ map: vis.tex, transparent: true, roughness: 0.6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
    masque.scale.set(1, 1.08, 1); masque.renderOrder = 2; tete.add(masque);
    // nez et oreilles en volume
    const nez = sphere(0.021, mPeau, 0, -0.012, R * 0.985, tete, 12); nez.scale.set(0.95, 1.1, 0.9);
    for (const s of [-1, 1]) { const o = sphere(0.04, mPeau, R * 0.97 * s, -0.01, -0.01, tete, 10); o.scale.set(0.5, 1, 0.8); }
    // coiffures
    if (coiffure === "chignon") {
      const cal = ombre(new THREE.Mesh(new THREE.SphereGeometry(R * 1.06, 32, 20, 0, Math.PI * 2, 0, Math.PI * 0.52), mCh)); cal.position.set(0, 0.02, -0.02); cal.rotation.x = -0.68; tete.add(cal);
      sphere(0.1, mCh, 0, 0.17, -0.15, tete, 16);
      const frange = ombre(new THREE.Mesh(new THREE.SphereGeometry(R * 1.07, 28, 12, Math.PI / 2 - 0.25, 1.0, 0.3, 0.6), mCh)); frange.rotation.y = 0; tete.add(frange);
      for (const s of [-1, 1]) { const m = capsule(0.03, 0.14, mCh, tete); m.position.set(0.19 * s, -0.06, 0.06); m.rotation.z = 0.15 * s; }
    } else if (coiffure === "banane") {   // Victor : cheveux plaqués + mèche relevée
      const cal = ombre(new THREE.Mesh(new THREE.SphereGeometry(R * 1.05, 32, 20, 0, Math.PI * 2, 0, Math.PI * 0.45), mCh)); cal.position.set(0, 0.03, -0.03); cal.rotation.x = -0.5; tete.add(cal);
      const meche = ombre(new THREE.Mesh(new THREE.SphereGeometry(0.12, 20, 14), mCh)); meche.scale.set(1.25, 0.6, 0.9); meche.position.set(0.02, 0.2, 0.08); meche.rotation.z = -0.15; tete.add(meche);
      for (const s of [-1, 1]) { const f = ombre(new THREE.Mesh(new THREE.SphereGeometry(0.08, 12, 10), mCh)); f.scale.set(0.5, 1, 1); f.position.set(0.185 * s, 0.03, -0.03); tete.add(f); }
    } else {   // Marc : cheveux courts bouclés
      const cal = ombre(new THREE.Mesh(new THREE.SphereGeometry(R * 1.05, 32, 20, 0, Math.PI * 2, 0, Math.PI * 0.5), mCh)); cal.position.set(0, 0.02, -0.02); cal.rotation.x = -0.6; tete.add(cal);
      const r = prng(4); for (let k = 0; k < 18; k++) { const a = r() * Math.PI * 2, b = r() * 0.9; sphere(0.035, mCh, Math.cos(a) * Math.sin(b) * R, 0.06 + Math.cos(b) * R * 0.95, Math.sin(a) * Math.sin(b) * R - 0.02, tete, 8); }
    }
    if (barbe) {
      const bb = ombre(new THREE.Mesh(new THREE.SphereGeometry(R * 1.01, 32, 16, Math.PI / 2 - 1.1, 2.2, 2.1, 0.65), mat(barbe, { roughness: 0.9 }))); bb.rotation.y = 0; bb.scale.set(1, 1.08, 1.02); tete.add(bb);
    }
    g.scale.setScalar(taille);
    return { g, corps, buste, bras, jambes, cou, tete, vis, R: R * taille };
  }

  function claude() {
    const g = new THREE.Group();
    const orange = mat("#D97757", { roughness: 0.45, emissive: "#B8502A", emissiveIntensity: 0.35 });
    const corps = new THREE.Group(); g.add(corps);
    const cube = arrondi(0.52, 0.38, 0.36, 0.06, orange, 0, 0.3, 0, corps);
    const bras = [];
    for (const s of [-1, 1]) { const b = new THREE.Group(); b.position.set(0.27 * s, 0.3, 0); corps.add(b); const m = arrondi(0.12, 0.1, 0.14, 0.035, orange, 0.06 * s, 0, 0, b); bras.push(b); }
    const pattes = [];
    for (const a of [-0.19, -0.065, 0.065, 0.19]) { const p = arrondi(0.06, 0.13, 0.08, 0.02, orange, a, 0.065, 0.06, corps); pattes.push(p); }
    // yeux dessinés sur la face avant
    const c = document.createElement("canvas"); c.width = 256; c.height = 192; const x = c.getContext("2d");
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
    const face = new THREE.Mesh(new THREE.PlaneGeometry(0.44, 0.33), new THREE.MeshBasicMaterial({ map: tex, transparent: true }));
    face.position.set(0, 0.3, 0.182); corps.add(face);
    function dessiner(e, temps) {
      x.clearRect(0, 0, 256, 192);
      for (const s of [-1, 1]) {
        const cx = 128 + s * 46, cy = 92 - e.dy * 120, w = 22 * e.w, h = 62 * e.h * (1 - e.cligne * 0.88);
        x.save(); x.translate(cx, cy); x.rotate(s * e.tilt * 0.35);
        if (e.arc > 0.5) { x.strokeStyle = "#1A0E0A"; x.lineWidth = 14; x.lineCap = "round"; x.beginPath(); x.arc(0, 14, 24, Math.PI * 1.15, Math.PI * 1.85); x.stroke(); }
        else {
          x.fillStyle = "#1A0E0A"; x.beginPath(); x.roundRect(-w / 2, -h / 2, w, h, w / 2); x.fill();
          if (e.lid > 0.02) { x.fillStyle = "#D97757"; x.fillRect(-w, -h / 2 - 4, w * 2, h * e.lid + 4); }
        }
        x.restore();
      }
      if (e.rec > 0.05) { x.globalAlpha = e.rec * (Math.sin(temps * 8) > 0 ? 1 : 0.35); x.fillStyle = "#FF2E43"; x.beginPath(); x.arc(30, 24, 11, 0, 7); x.fill();
        x.font = "bold 22px sans-serif"; x.fillText("REC", 48, 32); x.globalAlpha = 1; }
      tex.needsUpdate = true;
    }
    return { g, corps, bras, pattes, dessiner };
  }

  const lea = humain({ haut: "#2D5BFF", bas: "#1C2340", peau: "#E8B48A", cheveux: "#4A2A1C", iris: "#5A3A22", coiffure: "chignon", chaussures: "#F2EDE4" });
  const victor = humain({ haut: "#FFFFFF", bas: "#2B2233", peau: "#D69A70", cheveux: "#22160F", iris: "#3A2716", coiffure: "banane", veste: "#9E2B3A", taille: 1.04, chaussures: "#5A2E14" });
  const marc = humain({ haut: "#1E3A8A", bas: "#3A3A44", peau: "#B98060", cheveux: "#1E1A18", iris: "#2A1A10", coiffure: "boucles", barbe: "#2A1E18", taille: 1.06 });
  const cl = claude();
  scene.add(lea.g, victor.g, marc.g, cl.g);
  const PERSOS = { LEA: lea, VICTOR: victor, MARC: marc };

  // accessoires : ordinateur portable de Léa (écran = canvas), portrait de Victor, tasse de Marc, carnet de Léa
  const ecranC = document.createElement("canvas"); ecranC.width = 1024; ecranC.height = 640;
  const ecranX = ecranC.getContext("2d");
  const ecranTex = new THREE.CanvasTexture(ecranC); ecranTex.colorSpace = THREE.SRGBColorSpace; ecranTex.anisotropy = 8;
  const portable = new THREE.Group(); scene.add(portable);
  arrondi(0.42, 0.018, 0.29, 0.008, mat("#B9BCC6", { metalness: 0.7, roughness: 0.3 }), 0, 0.009, 0, portable);
  boite(0.36, 0.002, 0.15, mat("#2A2D36"), 0, 0.02, 0.03, portable).castShadow = false;
  const charniere = new THREE.Group(); charniere.position.set(0, 0.018, -0.14); portable.add(charniere);
  const capot = arrondi(0.42, 0.28, 0.012, 0.008, mat("#B9BCC6", { metalness: 0.7, roughness: 0.3 }), 0, 0.14, 0, charniere);
  const dalle = new THREE.Mesh(new THREE.PlaneGeometry(0.39, 0.244), new THREE.MeshBasicMaterial({ map: ecranTex, toneMapped: false }));
  dalle.position.set(0, 0.14, 0.0075); charniere.add(dalle);
  charniere.rotation.x = -0.32;
  const lueurEcran = new THREE.PointLight("#8FB0FF", 0.9, 1.6, 2); lueurEcran.position.set(0, 0.2, 0.15); portable.add(lueurEcran);

  // portrait encadré de Victor (dessiné avec le même visage, sourire de vainqueur)
  const portraitC = document.createElement("canvas"); portraitC.width = 360; portraitC.height = 460;
  const portraitTex = new THREE.CanvasTexture(portraitC); portraitTex.colorSpace = THREE.SRGBColorSpace;
  function peindrePortrait(cv, x) {
    const g = x.createLinearGradient(0, 0, 0, cv.height); g.addColorStop(0, "#F6D38A"); g.addColorStop(1, "#E08A4A");
    x.fillStyle = g; x.fillRect(0, 0, cv.width, cv.height);
    const s = cv.width / 360;
    x.fillStyle = "#9E2B3A"; x.beginPath(); x.ellipse(180 * s, 470 * s, 170 * s, 130 * s, 0, 0, 7); x.fill();
    x.fillStyle = "#FFFFFF"; x.beginPath(); x.moveTo(140 * s, 345 * s); x.lineTo(180 * s, 420 * s); x.lineTo(220 * s, 345 * s); x.fill();
    x.fillStyle = "#D69A70"; x.beginPath(); x.ellipse(180 * s, 200 * s, 105 * s, 120 * s, 0, 0, 7); x.fill();
    x.fillStyle = "#22160F"; x.beginPath(); x.ellipse(180 * s, 105 * s, 112 * s, 52 * s, -0.1, Math.PI, 0); x.fill();
    x.beginPath(); x.ellipse(195 * s, 92 * s, 70 * s, 34 * s, -0.25, 0, 7); x.fill();
    x.fillStyle = "#1B1214";
    for (const d of [-1, 1]) { x.beginPath(); x.ellipse((180 + d * 42) * s, 190 * s, 10 * s, 13 * s, 0, 0, 7); x.fill(); }
    x.lineWidth = 9 * s; x.strokeStyle = "#22160F"; x.lineCap = "round";
    x.beginPath(); x.moveTo(125 * s, 152 * s); x.lineTo(160 * s, 145 * s); x.moveTo(200 * s, 140 * s); x.lineTo(238 * s, 132 * s); x.stroke();
    x.strokeStyle = "#7A2E35"; x.lineWidth = 8 * s; x.beginPath(); x.moveTo(130 * s, 252 * s); x.quadraticCurveTo(185 * s, 300 * s, 240 * s, 238 * s); x.stroke();
    x.fillStyle = "#FFFFFF"; x.font = `bold ${30 * s}px sans-serif`; x.textAlign = "center";
    x.fillStyle = "rgba(0,0,0,0.35)"; x.fillRect(0, cv.height - 52 * s, cv.width, 52 * s);
    x.fillStyle = "#FFFFFF"; x.fillText("VICTOR · CEO", 180 * s, cv.height - 16 * s);
  }
  peindrePortrait(portraitC, portraitC.getContext("2d")); portraitTex.needsUpdate = true;
  const portrait = new THREE.Group(); scene.add(portrait);
  boite(0.27, 0.34, 0.025, mat("#C9A35A", { metalness: 0.75, roughness: 0.25 }), 0, 0, 0, portrait);
  const toileP = new THREE.Mesh(new THREE.PlaneGeometry(0.23, 0.295), new THREE.MeshStandardMaterial({ map: portraitTex, roughness: 0.5 }));
  toileP.position.z = 0.0135; portrait.add(toileP);

  const tasse = new THREE.Group(); scene.add(tasse);
  cyl(0.04, 0.035, 0.1, mat("#F2D04A", { roughness: 0.4 }), 0, 0, 0, tasse, 14);
  const anse = new THREE.Mesh(new THREE.TorusGeometry(0.025, 0.007, 6, 12), mat("#F2D04A")); anse.position.set(0.045, 0, 0); anse.rotation.y = Math.PI / 2; tasse.add(anse);

  const carnet = new THREE.Group(); scene.add(carnet);
  boite(0.16, 0.022, 0.22, mat("#1F2552"), 0, 0, 0, carnet);
  boite(0.15, 0.024, 0.21, mat("#F4EFE6"), 0.004, 0, 0, carnet).castShadow = false;

  // ---------------------------------------------------------------- placements de base
  const POS = {
    VICTOR: [-1.25, 0.03, 0.27], LEA: [1.3, 0.0, -0.05], MARC: [0.95, 0, -2.2],
    CLAUDE: [0.08, 0.405, 0.8],
  };
  const versXZ = (a, b) => Math.atan2(b[0] - a[0], b[2] - a[2]);
  // repères utiles (monde) pour la caméra et les regards
  const REP = {
    ECRAN: new THREE.Vector3(), PORTRAIT: new THREE.Vector3(), MILIEU: new THREE.Vector3(0.05, 1.0, 0.1),
    CAMERA: camera.position,
  };

  // ---------------------------------------------------------------- outils d'images clés
  // liste triée [[t, valeur], ...] → valeur courante et précédente avec un mélange doux sur `fondu` secondes
  function clef(liste, t, fondu = 0.3) {
    let i = -1;
    for (let k = 0; k < liste.length; k++) if (liste[k][0] <= t) i = k; else break;
    if (i < 0) return { a: liste[0][1], b: liste[0][1], k: 1, t0: liste[0][0] };
    const cur = liste[i], prev = i > 0 ? liste[i - 1] : cur;
    return { a: prev[1], b: cur[1], k: lisse((t - cur[0]) / fondu), t0: cur[0] };
  }
  function mixObj(A, B, k) { const o = {}; for (const n in A) o[n] = mix(A[n], B[n] ?? A[n], k); return o; }

  // voix : pour chaque personnage, intervalles parlés [a, b, ligne]
  const PAROLE = { LEA: [], VICTOR: [], MARC: [], CLAUDE: [] };
  DATA.T.forEach(([a, b], i) => PAROLE[DATA.qui[i]].push([a, b, i]));
  function levres(qui, t) {
    for (const [a, b, i] of PAROLE[qui]) {
      if (t >= a - 0.02 && t <= b + 0.05) {
        const s = DATA.levres[i]; const f = Math.floor((t - a) * FPS);
        if (f < 0 || 2 * f + 1 >= s.length) return { v: "S", o: 0, env: 0, parle: true };
        const v = s[2 * f], o = +s[2 * f + 1] / 9;
        // ouverture lissée avec l'image suivante (anticipation)
        const f2 = Math.min(s.length / 2 - 1, f + 1); const o2 = +s[2 * f2 + 1] / 9; const fr = (t - a) * FPS - f;
        return { v, o: mix(o, o2, fr), env: o, parle: true };
      }
    }
    return { v: "S", o: 0, env: 0, parle: false };
  }

  // ---------------------------------------------------------------- poses (angles en radians)
  // bras : [épaule x, épaule y, épaule z, coude x] pour le bras A (côté x<0) puis B (côté x>0)
  const POSES = {
    debout: { A: [0.05, 0, -0.12, -0.15], B: [0.05, 0, 0.12, -0.15], dos: 0 },
    assis: { A: [-0.32, 0.25, -0.06, -1.05], B: [-0.32, -0.25, 0.06, -1.05], dos: 0.05 },
    detendu: { A: [-2.75, 0.2, -0.55, -2.25], B: [-2.75, -0.2, 0.55, -2.25], dos: -0.22 },
    pointe: { A: [-0.5, 0.15, -0.2, -0.7], B: [-1.45, -0.25, 0.15, -0.08], dos: 0.12 },
    pointeG: { A: [-1.45, 0.3, -0.15, -0.08], B: [-0.5, -0.15, 0.2, -0.7], dos: 0.12 },
    epaules: { A: [-0.35, 0.3, -0.55, -1.35], B: [-0.35, -0.3, 0.55, -1.35], dos: 0, haut: 0.04 },
    portrait: { A: [-1.05, -0.35, -0.12, -0.95], B: [-1.05, 0.35, 0.12, -0.95], dos: 0.05 },
    admire: { A: [-1.35, -0.35, -0.12, -1.05], B: [-1.35, 0.35, 0.12, -1.05], dos: -0.05 },
    bouche: { A: [0.05, 0, -0.12, -0.2], B: [-0.55, -0.55, 0.35, -2.35], dos: 0.06 },
    doigt1: { A: [0.05, 0, -0.12, -0.2], B: [-2.3, -0.2, 0.25, -0.35], dos: 0, doigts: 1 },
    doigt2: { A: [0.05, 0, -0.12, -0.2], B: [-2.3, -0.2, 0.25, -0.35], dos: 0, doigts: 2 },
    tape: { A: [-0.75, 0.3, -0.12, -1.0], B: [-0.75, -0.3, 0.12, -1.0], dos: 0.18, tape: 1 },
    clique: { A: [-0.8, 0.35, -0.1, -1.05], B: [-0.8, -0.35, 0.1, -1.05], dos: 0.3, tape: 2.5 },
    balaye: { A: [-0.5, 0.15, -0.2, -0.7], B: [-0.9, -0.2, 0.45, -1.45], dos: -0.05, vague: 1 },
    redresse: { A: [-0.45, 0.1, -0.2, -0.6], B: [-0.45, -0.1, 0.2, -0.6], dos: 0.32 },
    croises: { A: [-0.5, 0.55, -0.15, -1.95], B: [-0.6, -0.55, 0.15, -1.9], dos: -0.04 },
    tend: { A: [-1.2, 0.2, -0.12, -0.35], B: [-1.2, -0.2, 0.12, -0.35], dos: 0.28 },
    panique: { A: [-2.6, 0.3, -0.75, -2.15], B: [-2.6, -0.3, 0.75, -2.15], dos: 0.15, tremble: 1 },
    carnet: { A: [-0.5, 0.15, -0.2, -0.7], B: [-0.85, -0.2, 0.18, -1.15], dos: 0.06 },
    pose_carnet: { A: [-0.5, 0.15, -0.2, -0.7], B: [-1.1, -0.1, 0.12, -0.4], dos: 0.3 },
    tasse: { A: [0.02, 0, -0.12, -0.2], B: [-0.45, -0.1, 0.12, -1.55], dos: 0, appui: 1 },
    gorgee: { A: [0.02, 0, -0.12, -0.2], B: [-0.9, -0.5, 0.3, -2.3], dos: 0, appui: 1 },
    explique: { A: [-0.45, 0.2, -0.2, -0.9], B: [-0.7, -0.25, 0.3, -1.1], dos: 0.08 },
    recule: { A: [-0.5, 0.15, -0.3, -0.7], B: [-0.5, -0.15, 0.3, -0.7], dos: -0.25 },
    rend: { A: [-1.0, 0.15, -0.12, -0.5], B: [-1.0, -0.15, 0.12, -0.5], dos: 0.2 },
  };
  const poseDe = (n) => POSES[n] || POSES.debout;

  function appliquerPose(p, nomA, nomB, k, t, assis, parle, env, seed) {
    const A = poseDe(nomA), B = poseDe(nomB);
    const ph = seed * 1.7;
    const resp = Math.sin(t * 1.5 + ph) * 0.012;
    for (const [j, cote] of [[0, "A"], [1, "B"]]) {
      const a = A[cote], b = B[cote], br = p.bras[j];
      let ex = mix(a[0], b[0], k), ey = mix(a[1], b[1], k), ez = mix(a[2], b[2], k), co = mix(a[3], b[3], k);
      const tape = mix(A.tape || 0, B.tape || 0, k);
      if (tape) { ex += Math.max(0, Math.sin(t * 16 * tape + j * 2)) * 0.06; co += Math.sin(t * 13 * tape + j) * 0.05; }
      const vague = mix(A.vague || 0, B.vague || 0, k);
      if (vague && j === 1) { ey += Math.sin(t * 9) * 0.35; co += Math.sin(t * 9 + 1) * 0.15; }
      const tremble = mix(A.tremble || 0, B.tremble || 0, k);
      if (tremble) { ex += Math.sin(t * 31 + j) * 0.05; ez += Math.sin(t * 27 + j * 3) * 0.04; }
      // gestes de parole (main B surtout), pilotés par l'énergie de la voix
      if (parle && !tape && !vague) {
        const amp = (j === 1 ? 0.22 : 0.1) * (0.4 + env);
        ex += Math.sin(t * 3.1 + ph + j) * amp * 0.6 - amp * 0.3; co += Math.sin(t * 4.3 + ph + j * 1.3) * amp * 0.8;
        ey += Math.sin(t * 2.2 + ph + j) * amp * 0.4;
      }
      br.epaule.rotation.set(ex + resp, ey, ez); br.coude.rotation.set(co, 0, 0);
      const nd = Math.round(mix(A.doigts || 0, B.doigts || 0, k >= 0.5 ? 1 : 0));
      br.doigts.forEach((d, i) => (d.visible = j === 1 && i < nd));
      br.main.rotation.set(nd ? 0 : 0.2, 0, 0);
      if (nd) br.doigts.forEach((d, i) => { d.position.set((i - (nd - 1) / 2) * 0.03, -0.09, 0.01); d.rotation.z = (i - (nd - 1) / 2) * 0.25; });
    }
    p.buste.rotation.x = mix(A.dos, B.dos, k) + resp + (parle ? env * 0.03 : 0);
    p.buste.position.y = 0.86 + mix(A.haut || 0, B.haut || 0, k);
    if (assis) {
      p.corps.position.y = -0.4;
      p.jambes.forEach((jb, i) => { jb.hanche.rotation.set(-1.52, 0, (i ? 1 : -1) * 0.06); jb.genou.rotation.set(1.45, 0, 0); });
    } else {
      p.corps.position.y = 0;
      const appui = mix(A.appui || 0, B.appui || 0, k);
      p.jambes.forEach((jb, i) => { jb.hanche.rotation.set(i === 0 ? -0.05 * appui : 0, 0, (i ? 1 : -1) * (0.03 + 0.05 * appui)); jb.genou.rotation.set(0, 0, 0); });
      p.corps.rotation.z = 0.04 * appui;
    }
  }

  // regarde une cible (monde) : la tête tourne (limitée), les pupilles complètent
  const _v = new THREE.Vector3(), _q = new THREE.Quaternion();
  function regarder(p, cible, t, extra) {
    p.g.updateMatrixWorld(true);
    const tp = new THREE.Vector3(); p.tete.getWorldPosition(tp);
    const d = cible.clone().sub(tp);
    const yawMonde = Math.atan2(d.x, d.z);
    let yaw = yawMonde - p.g.rotation.y; while (yaw > Math.PI) yaw -= 2 * Math.PI; while (yaw < -Math.PI) yaw += 2 * Math.PI;
    const pitch = -Math.atan2(d.y, Math.hypot(d.x, d.z));
    const yawT = clamp(yaw, -1.05, 1.05), pitchT = clamp(pitch - p.buste.rotation.x, -0.5, 0.5);
    return { yaw: yawT, pitch: pitchT, px: clamp((yaw - yawT) * 2.2 + yawT * 0.35, -1, 1), py: clamp((pitch - pitchT) * 2 + pitchT * 0.4, -1, 1) };
  }

  // ---------------------------------------------------------------- écran du portable (états)
  const r9 = prng(21);
  function ecranSite(x, rouge) {
    x.fillStyle = "#F7F8FC"; x.fillRect(0, 0, 1024, 640);
    x.fillStyle = rouge ? "#D7263D" : "#2D5BFF"; x.fillRect(0, 0, 1024, 70);
    x.fillStyle = "#FFFFFF"; x.font = "bold 34px sans-serif"; x.textAlign = "left"; x.fillText("VICTOR MEUBLES", 36, 47);
    x.font = "24px sans-serif"; x.fillText("Catalogue   À propos   Contact", 600, 45);
    x.fillStyle = "#14182E"; x.font = "bold 58px sans-serif"; x.fillText("Des meubles qui", 60, 190); x.fillText("vous ressemblent.", 60, 258);
    x.fillStyle = rouge ? "#D7263D" : "#2D5BFF"; x.beginPath(); x.roundRect(60, 300, 260, 70, 35); x.fill();
    x.fillStyle = "#FFF"; x.font = "bold 28px sans-serif"; x.fillText("Voir le catalogue", 82, 345);
    // canapé dessiné
    x.fillStyle = rouge ? "#F2B8C0" : "#C9D6FF"; x.beginPath(); x.roundRect(600, 170, 360, 240, 30); x.fill();
    x.fillStyle = rouge ? "#D7263D" : "#2D5BFF"; x.beginPath(); x.roundRect(640, 270, 280, 80, 22); x.fill(); x.beginPath(); x.roundRect(630, 220, 300, 70, 22); x.fill();
    for (let i = 0; i < 3; i++) { x.fillStyle = "#E6E9F2"; x.beginPath(); x.roundRect(60 + i * 310, 450, 280, 150, 18); x.fill();
      x.fillStyle = "#9AA3C2"; x.fillRect(80 + i * 310, 560, 160, 16); }
  }
  function ecranEtat(etat, tl) {
    const x = ecranX; x.textAlign = "left";
    if (etat === "site" || etat === "rouge") ecranSite(x, etat === "rouge");
    else if (etat === "conv") {
      x.fillStyle = "#EEF1F8"; x.fillRect(0, 0, 1024, 640);
      x.fillStyle = "#14182E"; x.font = "bold 34px sans-serif"; x.fillText("Victor — client", 40, 60);
      x.fillStyle = "#FFFFFF"; x.beginPath(); x.roundRect(40, 110, 600, 110, 26); x.fill(); x.fillStyle = "#14182E"; x.font = "34px sans-serif"; x.fillText("Le bleu, c'est parfait. Je valide 👍", 70, 178);
      x.fillStyle = "#7A84A8"; x.font = "24px sans-serif"; x.fillText("hier, 18:42", 50, 250);
      const k = clamp(tl * 2, 0, 1);
      x.globalAlpha = k; x.fillStyle = "#2D5BFF"; x.beginPath(); x.roundRect(560, 300, 420, 100, 26); x.fill(); x.fillStyle = "#FFF"; x.font = "bold 36px sans-serif"; x.fillText("VALIDÉ ✓", 680, 365); x.globalAlpha = 1;
    } else if (etat === "code") {
      x.fillStyle = "#0E1220"; x.fillRect(0, 0, 1024, 640);
      const lignes = ["<form id=\"contact\">", "  <input name=\"email\">", "  <button>Envoyer</button>", "</form>", "", "form.onsubmit = envoyer;", "// TODO : connecter", "async function envoyer(e) {", "  await fetch(\"/api/contact\", …)"];
      x.font = "30px monospace";
      lignes.forEach((l, i) => { x.fillStyle = l.startsWith("//") ? "#E2A23B" : i < 4 ? "#7FB2FF" : "#D6DEFF"; x.fillText(l, 40, 70 + i * 52); });
      const k = clamp(tl / 1.5, 0, 1);
      x.fillStyle = k > 0.6 ? "#2FD07A" : "#FF4D5E"; x.font = "bold 30px sans-serif"; x.fillText(k > 0.6 ? "● Formulaire connecté" : "● Formulaire : aucun envoi", 40, 600);
    } else if (etat === "prompt") {
      x.fillStyle = "#FFFFFF"; x.fillRect(0, 0, 1024, 640);
      x.fillStyle = "#14182E"; x.font = "bold 46px sans-serif"; x.textAlign = "center"; x.fillText("Que voulez-vous créer ?", 512, 200);
      x.strokeStyle = "#C8CDE0"; x.lineWidth = 4; x.beginPath(); x.roundRect(140, 270, 744, 110, 55); x.stroke();
      const txt = "Fais-moi un site"; const n = Math.floor(clamp(tl / 1.1, 0, 1) * txt.length);
      x.textAlign = "left"; x.font = "40px sans-serif"; x.fillText(txt.slice(0, n) + (Math.sin(tl * 12) > 0 ? "|" : ""), 190, 340);
    } else if (etat === "victore") {
      const flash = Math.sin(tl * 14) > 0;
      x.fillStyle = flash ? "#FF4FD8" : "#FF9BE9"; x.fillRect(0, 0, 1024, 640);
      x.fillStyle = flash ? "#FFF200" : "#00E5FF"; x.font = "bold 200px Impact, sans-serif"; x.textAlign = "center"; x.fillText("VICTORE", 512 + Math.sin(tl * 30) * 6, 360);
      x.font = "bold 40px Comic Sans MS, sans-serif"; x.fillStyle = "#14182E"; x.fillText("★ Bienvenue sur mon site web ★", 512, 470);
    } else if (etat === "chiens") {
      x.fillStyle = "#FFF4D6"; x.fillRect(0, 0, 1024, 640);
      x.fillStyle = "#FF4FD8"; x.fillRect(0, 0, 1024, 80); x.fillStyle = "#FFF"; x.font = "bold 40px sans-serif"; x.textAlign = "center"; x.fillText("🐩 Salon de toilettage VICTORE 🐩", 512, 55);
      x.font = "120px sans-serif"; const off = (tl * 260) % 220;
      for (let i = -1; i < 6; i++) x.fillText(["🐶", "🐕", "🐩", "🐶", "🦮", "🐕"][(i + 6) % 6], i * 220 + off, 300);
      for (let i = -1; i < 6; i++) x.fillText(["🐩", "🐶", "🐕", "🦮", "🐶", "🐩"][(i + 6) % 6], i * 220 - off + 110, 500);
    } else if (etat === "photo") {
      const z = 1 + clamp(tl * 2, 0, 1) * 0.15;
      x.fillStyle = "#000"; x.fillRect(0, 0, 1024, 640);
      x.save(); x.translate(512, 320); x.scale(z, z); x.drawImage(portraitC, -250, -320, 500, 640); x.restore();
      x.fillStyle = "#D7263D"; x.fillRect(0, 0, 1024, 60); x.fillStyle = "#FFF"; x.font = "bold 30px sans-serif"; x.textAlign = "left"; x.fillText("Contact", 30, 42);
    } else if (etat === "correction") {
      ecranSite(x, false);
      x.fillStyle = "rgba(14,18,32,0.92)"; x.beginPath(); x.roundRect(520, 380, 470, 230, 20); x.fill();
      x.font = "26px monospace"; ["✓ Formulaire testé", "✓ Version mobile", "✓ Mentions légales", "✓ Photo : page À propos"].forEach((l, i) => {
        x.fillStyle = tl > i * 0.6 ? "#2FD07A" : "#3A4466"; x.fillText(l, 550, 430 + i * 48); });
    } else { x.fillStyle = "#0E1220"; x.fillRect(0, 0, 1024, 640); }
    ecranTex.needsUpdate = true;
  }

  // ---------------------------------------------------------------- caméra
  const vise = new THREE.Vector3();
  function pointDe(nom) {
    if (Array.isArray(nom)) return new THREE.Vector3(...nom);
    if (nom === "ECRAN") return REP.ECRAN.clone();
    if (nom === "PORTRAIT") return REP.PORTRAIT.clone();
    if (nom === "MILIEU") return REP.MILIEU.clone();
    if (nom === "CLAUDE") { const v = new THREE.Vector3(); cl.g.getWorldPosition(v); v.y += 0.27; return v; }
    const p = PERSOS[nom]; const v = new THREE.Vector3(); p.tete.getWorldPosition(v); return v;
  }
  function placerCamera(plan, t) {
    const k = (plan.ease === "lin" ? clamp : doux)((t - plan.t0) / Math.max(0.01, plan.t1 - plan.t0), 0, 1);
    const c = pointDe(plan.cible);
    const o0 = plan.o0, o1 = plan.o1 || plan.o0;
    const base = plan.abs ? 0 : plan.cible === "ECRAN" ? portable.rotation.y : plan.cible === "CLAUDE" ? cl.g.rotation.y + cl.corps.rotation.y * 0.7 : plan.cible === "PORTRAIT" ? portrait.rotation.y : PERSOS[plan.cible] ? PERSOS[plan.cible].g.rotation.y : 0;
    const d = mix(o0[0], o1[0], k), az = mix(o0[1], o1[1], k) * Math.PI / 180 + base, el = mix(o0[2], o1[2], k) * Math.PI / 180;
    const v0 = plan.v0 || [0, 0, 0], v1 = plan.v1 || v0;
    vise.set(c.x + mix(v0[0], v1[0], k), c.y + mix(v0[1], v1[1], k), c.z + mix(v0[2], v1[2], k));
    camera.position.set(vise.x + Math.sin(az) * Math.cos(el) * d, vise.y + Math.sin(el) * d, vise.z + Math.cos(az) * Math.cos(el) * d);
    // tremblé « caméra à l'épaule » léger et permanent, plus fort si demandé
    const s = (plan.shake || 0) * Math.max(0.15, 1 - (t - plan.t0) * 1.5) + 0.0035;
    camera.position.x += Math.sin(t * 1.3) * 0.012 + Math.sin(t * 23) * s * 0.4;
    camera.position.y += Math.sin(t * 1.7 + 1) * 0.008 + Math.sin(t * 19) * s * 0.3;
    camera.fov = mix(plan.f0 || 30, plan.f1 || plan.f0 || 30, k); camera.updateProjectionMatrix();
    camera.lookAt(vise);
    camera.rotateZ(((plan.roll || 0) + Math.sin(t * 0.7) * 0.4) * Math.PI / 180);
  }

  // ---------------------------------------------------------------- rendu à l'instant t
  function rendu(t, plan) {
    // placements de base
    victor.g.position.set(...POS.VICTOR); victor.g.rotation.y = versXZ(POS.VICTOR, POS.LEA) - 0.15;
    lea.g.position.set(...POS.LEA);
    const pivot = clef(DATA.chaise, t, 0.5); lea.g.rotation.y = mix(pivot.a, pivot.b, pivot.k);
    chaise.rotation.y = lea.g.rotation.y; chaise.position.set(POS.LEA[0], 0, POS.LEA[2] - 0.03);
    marc.g.position.set(...POS.MARC); marc.g.rotation.y = versXZ(POS.MARC, [0, 0, 0.6]) - 0.2;
    cl.g.position.set(...POS.CLAUDE); cl.g.rotation.y = 0.15; cl.g.scale.setScalar(0.85);

    // poses
    for (const [nom, p, assis, seed] of [["VICTOR", victor, true, 1], ["LEA", lea, true, 2], ["MARC", marc, false, 3]]) {
      const q = clef(DATA.poses[nom], t, 0.32);
      const lv = levres(nom, t);
      appliquerPose(p, q.a, q.b, q.k, t, assis, lv.parle && lv.env > 0.05, lv.env, seed);
    }
    // Victor se redresse / s'enfonce : petit glissement sur l'assise
    const qv = clef(DATA.poses.VICTOR, t, 0.32);
    victor.corps.position.z = (qv.b === "detendu" ? -0.05 : 0.05) * qv.k + (qv.a === "detendu" ? -0.05 : 0.05) * (1 - qv.k);

    // accessoires : portable (bureau → Victor → bureau), portrait, tasse, carnet
    victor.g.updateMatrixWorld(true); lea.g.updateMatrixWorld(true); marc.g.updateMatrixWorld(true);
    const PL = {
      bureau: { p: [1.68, 0.778, -0.62], r: -0.59 },
      genoux: (() => { const v = new THREE.Vector3(0, 0.56, 0.3).applyMatrix4(victor.g.matrixWorld); return { p: [v.x, v.y, v.z], r: victor.g.rotation.y + Math.PI }; })(),
      tendu: (() => { const v = new THREE.Vector3(0, 0.75, 0.55).applyMatrix4(lea.g.matrixWorld); return { p: [v.x, v.y, v.z], r: lea.g.rotation.y }; })(),
    };
    const lp = clef(DATA.portable, t, 0.7);
    const pa = PL[lp.a], pb = PL[lp.b];
    portable.position.set(mix(pa.p[0], pb.p[0], lp.k), mix(pa.p[1], pb.p[1], lp.k) + Math.sin(lp.k * Math.PI) * 0.12, mix(pa.p[2], pb.p[2], lp.k));
    portable.rotation.y = mix(pa.r, pb.r, lp.k);
    portable.updateMatrixWorld(true); dalle.getWorldPosition(REP.ECRAN);
    // portrait : dans les mains de Victor, posé sur l'accoudoir, ou caché
    const pr = clef(DATA.portrait, t, 0.45);
    const placePortrait = (n) => {
      if (n === "mains" || n === "admire") { const v = new THREE.Vector3(0, n === "admire" ? 1.12 : 0.98, n === "admire" ? 0.42 : 0.4).applyMatrix4(victor.g.matrixWorld); return { p: v, ry: victor.g.rotation.y + (n === "admire" ? Math.PI : 0), rx: n === "admire" ? 0.15 : -0.2 }; }
      if (n === "montre") { const v = new THREE.Vector3(0.05, 1.05, 0.45).applyMatrix4(victor.g.matrixWorld); return { p: v, ry: victor.g.rotation.y, rx: -0.05 }; }
      const v = new THREE.Vector3(-0.47, 0.75, 0.05).applyMatrix4(victor.g.matrixWorld); return { p: v, ry: victor.g.rotation.y + 0.4, rx: -0.6 };
    };
    if (pr.b === "cache" && pr.k >= 1) portrait.visible = false;
    else {
      portrait.visible = !(pr.a === "cache" && pr.b === "cache");
      const A = placePortrait(pr.a === "cache" ? pr.b : pr.a), B = placePortrait(pr.b === "cache" ? pr.a : pr.b);
      const kk = pr.a === "cache" ? 1 : pr.k;
      portrait.position.lerpVectors(A.p, B.p, kk); portrait.rotation.set(mix(A.rx, B.rx, kk), mix(A.ry, B.ry, kk), 0);
      if (pr.a === "cache") portrait.scale.setScalar(lisse((t - pr.t0) / 0.3)); else portrait.scale.setScalar(1);
    }
    portrait.getWorldPosition(REP.PORTRAIT);
    // tasse de Marc dans sa main
    marc.bras[1].main.updateMatrixWorld(true);
    const mm = new THREE.Vector3(); marc.bras[1].main.getWorldPosition(mm);
    tasse.position.set(mm.x, mm.y - 0.03, mm.z + 0.03); tasse.rotation.set(0, marc.g.rotation.y, 0);
    tasse.visible = clef(DATA.poses.MARC, t, 0.3).b === "tasse" || clef(DATA.poses.MARC, t, 0.3).b === "gorgee";
    // carnet de Léa
    const ca = clef(DATA.carnet, t, 0.5);
    const placeCarnet = (n) => {
      if (n === "main") { lea.bras[1].main.updateMatrixWorld(true); const v = new THREE.Vector3(); lea.bras[1].main.getWorldPosition(v); return { p: v, rx: -1.2 }; }
      if (n === "table") return { p: new THREE.Vector3(-0.36, 0.425, 0.68), rx: 0 };
      return { p: new THREE.Vector3(1.4, 0.79, -0.85), rx: 0 };
    };
    const C0 = placeCarnet(ca.a), C1 = placeCarnet(ca.b);
    carnet.position.lerpVectors(C0.p, C1.p, ca.k); carnet.rotation.set(mix(C0.rx, C1.rx, ca.k), lea.g.rotation.y, 0);

    // regards
    const rg = (nom) => { const r = clef(DATA.regards[nom], t, 0.25); return [r.a, r.b, r.k]; };
    for (const [nom, p] of [["VICTOR", victor], ["LEA", lea], ["MARC", marc]]) {
      const [a, b, k] = rg(nom);
      const ca_ = a === "CAMERA" ? camera.position.clone() : pointDe(a), cb = b === "CAMERA" ? camera.position.clone() : pointDe(b);
      const cible = ca_.lerp(cb, k);
      p.cou.rotation.set(0, 0, 0); p.tete.rotation.set(0, 0, 0);
      const r = regarder(p, cible, t);
      const lv = levres(nom, t);
      const ex = clef(DATA.expr[nom], t, 0.22);
      // tête : regard + hochements avec la voix + tic d'expression
      let yaw = r.yaw, pitch = r.pitch, roll = Math.sin(t * 0.6 + (nom === "LEA" ? 1 : 2)) * 0.04;
      if (lv.parle) { pitch += Math.sin(t * 6.5) * 0.05 * (0.3 + lv.env) - lv.env * 0.03; roll += Math.sin(t * 3.3) * 0.05 * lv.env; }
      const secoue = (DATA.secoue[nom] || []).some(([a2, b2]) => t >= a2 && t <= b2);
      if (secoue) yaw += Math.sin(t * 18) * 0.45;
      if (ex.b === "embarrassed") pitch += 0.18 * ex.k;
      if (ex.b === "confused" || ex.b === "skeptical") roll += 0.12 * ex.k;
      if (ex.b === "smug" || ex.b === "fier" || ex.b === "confident") pitch -= 0.1 * ex.k;
      p.cou.rotation.set(pitch * 0.35, yaw * 0.35, 0);
      p.tete.rotation.set(pitch * 0.65, yaw * 0.65, roll);
      // visage
      const e = mixObj(exprDe(ex.a), exprDe(ex.b), ex.k);
      const vis = VIS[lv.v] || VIS.S;
      const o = lv.parle ? lv.o : 0;
      e.open = Math.max(e.open * (lv.parle ? 0.3 : 1), o * vis[0] * 0.95);
      if (lv.parle && o > 0.05) { e.w = mix(e.w, vis[1], 0.7); e.round = Math.max(e.round, vis[2] * Math.min(1, o * 2)); e.press *= 0.2; }
      e.bite = lv.parle ? vis[3] : 0;
      if (lv.parle && lv.v === "M") e.open = 0;
      const cy = (t * 0.33 + p.g.position.x * 0.7) % 3.4; e.cligne = cy < 0.13 ? Math.sin(cy / 0.13 * Math.PI) : 0;
      e.px = r.px; e.py = r.py; e.temps = t;
      if (ex.b === "dismissive") { e.py = -0.8 * ex.k; e.px = 0.5 * ex.k; }
      if (ex.b === "embarrassed") e.py = 0.6 * ex.k;
      p.vis.dessiner(e);
    }
    // Claude
    {
      const lv = levres("CLAUDE", t);
      const ex = clef(DATA.expr.CLAUDE, t, 0.2);
      const e = mixObj(cExprDe(ex.a), cExprDe(ex.b), ex.k);
      const cy = (t * 0.41) % 2.9; e.cligne = cy < 0.12 ? Math.sin(cy / 0.12 * Math.PI) : 0;
      const b = lv.parle ? lv.o * 0.045 : Math.abs(Math.sin(t * 2)) * 0.008;
      const saut = (DATA.sauts || []).reduce((s, a) => s + (t >= a && t < a + 0.5 ? Math.sin((t - a) / 0.5 * Math.PI) * 0.18 : 0), 0);
      cl.corps.position.y = b + saut;
      cl.corps.scale.set(1 + b * 0.8, 1 - b * 1.3, 1 + b * 0.8);
      cl.corps.rotation.z = lv.parle ? Math.sin(t * 4) * 0.05 : 0;
      const reg = clef(DATA.regards.CLAUDE, t, 0.3);
      const cib = reg.b === "CAMERA" ? camera.position.clone() : pointDe(reg.b);
      const cp = new THREE.Vector3(); cl.g.getWorldPosition(cp);
      cl.corps.rotation.y = clamp(Math.atan2(cib.x - cp.x, cib.z - cp.z) - cl.g.rotation.y, -1.2, 1.2) * Math.min(1, reg.k + 0.5);
      cl.bras[0].rotation.z = lv.parle ? Math.sin(t * 9) * 0.45 * (0.3 + lv.o) : 0;
      cl.bras[1].rotation.z = lv.parle ? -Math.sin(t * 9 + 1) * 0.45 * (0.3 + lv.o) : 0;
      if (ex.b === "triste") cl.corps.rotation.x = 0.15 * ex.k; else cl.corps.rotation.x = 0;
      cl.dessiner(e, t);
    }
    // écran du portable
    const et = clef(DATA.ecran, t, 0.01);
    ecranEtat(et.b, t - et.t0);
    lueurEcran.color.set(et.b === "victore" || et.b === "chiens" ? "#FF7FE0" : "#8FB0FF");
    lueurEcran.intensity = et.b === "victore" ? 1.6 + Math.sin(t * 14) * 0.6 : 0.9;
    ecranExtLum.material.color.setHSL(0.63, 0.6, 0.22 + 0.03 * Math.sin(t * 2));
    // lumière vivante (les suspensions respirent très légèrement)
    suspensions.forEach((l, i) => (l.intensity = [5, 5, 7, 6][i] * (1 + Math.sin(t * 0.9 + i) * 0.03)));

    for (const [n, p] of Object.entries(PERSOS)) p.g.visible = !(plan.cacher || []).includes(n);
    scene.updateMatrixWorld(true);
    placerCamera(plan, t);
    renderer.render(scene, camera);
  }
  return { rendu };
}
