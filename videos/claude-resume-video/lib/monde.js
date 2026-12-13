// Monde 3D low-poly de « Claude vs GPT » : bureau de nuit, ville, Léa, Marc, la mascotte Claude et le robot GPT.
// Tout est une fonction du temps : rendu(t) ne dépend que de t (HyperFrames rend les images dans le désordre).
import * as THREE from "./three.module.min.js";

const W = 1080, H = 1920;

function prng(seed) {
  return function () {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const alea = prng(7);
const lisse = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const mix = (a, b, k) => a + (b - a) * k;

export function creerMonde(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color("#0A1238");
  scene.fog = new THREE.Fog("#0A1238", 30, 90);
  const camera = new THREE.PerspectiveCamera(32, W / H, 0.05, 200);

  const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, flatShading: true, roughness: 0.75, metalness: 0, ...o });
  const boite = (w, h, d, m, x = 0, y = 0, z = 0, parent = scene) => {
    const g = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    g.position.set(x, y, z); g.castShadow = true; g.receiveShadow = true; parent.add(g); return g;
  };

  // ---------- lumières
  scene.add(new THREE.HemisphereLight("#7F95FF", "#2A1830", 0.9));
  // lumière principale chaude venant de la caméra (côté pièce) + contre-jour froid de la ville
  const cle = new THREE.DirectionalLight("#FFD2A8", 1.7);
  cle.position.set(4, 6, 8); cle.castShadow = true; cle.shadow.mapSize.set(2048, 2048);
  cle.shadow.bias = -0.0008; cle.shadow.normalBias = 0.03;
  Object.assign(cle.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 30 });
  scene.add(cle, cle.target);
  const lune = new THREE.DirectionalLight("#8FA8FF", 1.1);
  lune.position.set(-6, 10, -12); scene.add(lune);

  // ---------- ville (texture de fenêtres générée)
  function texVille(seed) {
    const r = prng(seed), c = document.createElement("canvas"); c.width = 256; c.height = 512;
    const x = c.getContext("2d"); x.fillStyle = "#0E1538"; x.fillRect(0, 0, 256, 512);
    for (let j = 0; j < 32; j++) for (let i = 0; i < 12; i++) {
      const on = r() < 0.38; x.fillStyle = on ? (r() < 0.7 ? "#FFD9A0" : "#BFD4FF") : "#18214A";
      x.fillRect(8 + i * 20.5, 8 + j * 15.7, 11, 8);
    }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }
  const texs = [texVille(1), texVille(2), texVille(3)];
  for (let k = 0; k < 70; k++) {
    const w = 3 + alea() * 5, h = 6 + alea() * 26, d = 3 + alea() * 4;
    const m = new THREE.MeshBasicMaterial({ map: texs[k % 3] });
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    b.position.set(-40 + alea() * 110, h / 2 - 8, -16 - alea() * 45); scene.add(b);
  }
  // ciel dégradé
  {
    const c = document.createElement("canvas"); c.width = 4; c.height = 256; const x = c.getContext("2d");
    const g = x.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, "#060A24"); g.addColorStop(0.6, "#14247A"); g.addColorStop(1, "#2A3FA8");
    x.fillStyle = g; x.fillRect(0, 0, 4, 256);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const ciel = new THREE.Mesh(new THREE.PlaneGeometry(400, 120), new THREE.MeshBasicMaterial({ map: t, fog: false }));
    ciel.position.set(15, 30, -80); scene.add(ciel);
  }

  // ---------- pièce : sol, mur vitré, plafond
  function piece(x0, couleurSol, couleurMur) {
    const g = new THREE.Group(); g.position.x = x0; scene.add(g);
    const sol = boite(14, 0.1, 12, mat(couleurSol), 0, -0.05, 0, g); sol.castShadow = false;
    boite(14, 0.1, 12, mat("#0B0F22"), 0, 4.2, 0, g);
    // baie vitrée : montants
    for (let i = -3; i <= 3; i++) boite(0.12, 4.2, 0.15, mat("#0B0E1C"), i * 2.2, 2.1, -6, g);
    boite(14, 0.15, 0.2, mat("#0B0E1C"), 0, 0.05, -6, g);
    boite(14, 0.15, 0.2, mat("#0B0E1C"), 0, 4.1, -6, g);
    boite(0.1, 4.2, 12, mat(couleurMur), -7, 2.1, 0, g);
    boite(0.1, 4.2, 12, mat(couleurMur), 7, 2.1, 0, g);
    return g;
  }
  const bureau = piece(0, "#3A2418", "#2A2F55");

  // bureau : table, ordinateur, lampe
  const table = new THREE.Group(); table.position.set(0.6, 0, -1.2); bureau.add(table);
  boite(2.6, 0.08, 1.1, mat("#C98B55"), 0, 0.95, 0, table);
  for (const [a, b] of [[-1.2, -0.45], [1.2, -0.45], [-1.2, 0.45], [1.2, 0.45]]) boite(0.07, 0.95, 0.07, mat("#1C1C24"), a, 0.47, b, table);
  boite(0.6, 0.03, 0.4, mat("#2A2D3A"), -0.5, 1.0, 0.1, table);
  const ecran = boite(0.6, 0.38, 0.03, mat("#2A2D3A"), -0.5, 1.2, -0.1, table);
  ecran.rotation.x = -0.25;
  const ecranLum = new THREE.Mesh(new THREE.PlaneGeometry(0.54, 0.32), new THREE.MeshBasicMaterial({ color: "#5B8BFF" }));
  ecranLum.position.set(0, 0, 0.017); ecran.add(ecranLum);
  const lampe = new THREE.PointLight("#FFB066", 9, 7, 1.6); lampe.position.set(1.0, 1.9, -1.2); lampe.castShadow = true;
  lampe.shadow.mapSize.set(1024, 1024); lampe.shadow.bias = -0.002; lampe.shadow.normalBias = 0.03; bureau.add(lampe);
  boite(0.05, 0.7, 0.05, mat("#111"), 1.6, 1.33, -1.3, bureau);
  const abat = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.25, 6, 1, true), mat("#222", { side: THREE.DoubleSide }));
  abat.position.set(1.6, 1.75, -1.3); bureau.add(abat);
  const ampoule = new THREE.Mesh(new THREE.SphereGeometry(0.06, 6, 4), new THREE.MeshBasicMaterial({ color: "#FFE2B0" }));
  ampoule.position.set(1.6, 1.68, -1.3); bureau.add(ampoule);
  // plantes / armoire pour remplir
  boite(1.2, 2.0, 0.5, mat("#3B3F6E"), -5.6, 1.0, -3.5, bureau);
  const pot = boite(0.4, 0.4, 0.4, mat("#C46A3C"), 5.4, 0.2, -4.6, bureau);
  const feuille = new THREE.Mesh(new THREE.IcosahedronGeometry(0.55, 0), mat("#2E7D4F")); feuille.position.set(5.4, 0.9, -4.6); bureau.add(feuille);
  // fond bureau : 2e rangée de bureaux
  for (let i = 0; i < 3; i++) {
    boite(2.0, 0.08, 0.9, mat("#B07A4C"), -4 + i * 4, 0.95, -4.2, bureau);
    const e = boite(0.55, 0.35, 0.03, mat("#2A2D3A"), -4 + i * 4, 1.2, -4.4, bureau);
    const l = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.3), new THREE.MeshBasicMaterial({ color: "#3E62D8" })); l.position.z = 0.017; e.add(l);
  }

  // ---------- personnages
  function humain({ pull, pantalon, peau, cheveux, chignon, barbe, taille = 1 }) {
    const g = new THREE.Group();
    const corps = new THREE.Group(); g.add(corps);
    const mPeau = mat(peau), mPull = mat(pull), mPant = mat(pantalon), mCh = mat(cheveux), mNoir = mat("#111111");
    // jambes avec genoux
    const jambes = [];
    for (const s of [-1, 1]) {
      const hanche = new THREE.Group(); hanche.position.set(0.11 * s, 0.9, 0); corps.add(hanche);
      boite(0.15, 0.46, 0.17, mPant, 0, -0.23, 0, hanche);
      const genou = new THREE.Group(); genou.position.set(0, -0.46, 0); hanche.add(genou);
      boite(0.14, 0.44, 0.16, mPant, 0, -0.22, 0, genou);
      boite(0.15, 0.08, 0.26, mat("#1B1B22"), 0, -0.45, 0.05, genou);
      jambes.push({ hanche, genou });
    }
    const buste = new THREE.Group(); buste.position.set(0, 0.9, 0); corps.add(buste);
    const torse = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.21, 0.62, 6), mPull);
    torse.position.y = 0.33; torse.castShadow = true; buste.add(torse);
    const bras = [];
    for (const s of [-1, 1]) {
      const epaule = new THREE.Group(); epaule.position.set(0.3 * s, 0.58, 0); buste.add(epaule);
      boite(0.12, 0.34, 0.13, mPull, 0, -0.17, 0, epaule);
      const coude = new THREE.Group(); coude.position.set(0, -0.34, 0); epaule.add(coude);
      boite(0.11, 0.3, 0.12, mPull, 0, -0.15, 0, coude);
      boite(0.1, 0.1, 0.1, mPeau, 0, -0.34, 0, coude);
      bras.push({ epaule, coude });
    }
    const cou = new THREE.Group(); cou.position.set(0, 0.68, 0); buste.add(cou);
    boite(0.1, 0.1, 0.1, mPeau, 0, 0.03, 0, cou);
    const tete = new THREE.Group(); tete.position.set(0, 0.2, 0); cou.add(tete);
    const crane = new THREE.Mesh(new THREE.IcosahedronGeometry(0.17, 1), mPeau); crane.scale.set(1, 1.15, 1); crane.castShadow = true; tete.add(crane);
    const yeux = [], sourcils = [];
    for (const s of [-1, 1]) yeux.push(boite(0.035, 0.045, 0.02, mNoir, 0.06 * s, 0.02, 0.16, tete));
    for (const s of [-1, 1]) { const b = boite(0.06, 0.014, 0.02, mCh, 0.06 * s, 0.075, 0.158, tete); b.rotation.z = -0.12 * s; sourcils.push(b); }
    boite(0.04, 0.06, 0.05, mPeau, 0, -0.03, 0.17, tete);
    const bouche = boite(0.07, 0.015, 0.02, mat("#6B2A2A"), 0, -0.1, 0.155, tete);
    const calotte = new THREE.Mesh(new THREE.SphereGeometry(0.185, 7, 5, 0, Math.PI * 2, 0, Math.PI * 0.55), mCh);
    calotte.position.set(0, 0.04, -0.015); calotte.rotation.x = -0.25; tete.add(calotte);
    if (chignon) { const c = new THREE.Mesh(new THREE.IcosahedronGeometry(0.09, 0), mCh); c.position.set(0, 0.17, -0.14); tete.add(c);
      boite(0.32, 0.22, 0.08, mCh, 0, -0.02, -0.15, tete); }
    if (barbe) { boite(0.2, 0.04, 0.07, mat("#3A2A22"), 0, -0.165, 0.11, tete); }
    g.scale.setScalar(taille);
    g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    return { g, corps, buste, bras, jambes, tete, yeux, bouche, sourcils };
  }
  function claude() {
    const g = new THREE.Group();
    const orange = mat("#D97757", { roughness: 0.5, emissive: "#C0582F", emissiveIntensity: 0.55 }), noir = mat("#1A0E0A");
    const corps = new THREE.Group(); g.add(corps);
    boite(0.62, 0.42, 0.4, orange, 0, 0.34, 0, corps);
    const bras = [];
    for (const s of [-1, 1]) { const b = new THREE.Group(); b.position.set(0.31 * s, 0.36, 0); corps.add(b); boite(0.14, 0.12, 0.16, orange, 0.07 * s, 0, 0, b); bras.push(b); }
    const pattes = [];
    for (const [a, b] of [[-0.22, 0.12], [-0.08, 0.12], [0.08, 0.12], [0.22, 0.12]]) pattes.push(boite(0.07, 0.15, 0.08, orange, a, 0.07, b * 0 + 0.05, corps));
    const yeux = [];
    for (const s of [-1, 1]) yeux.push(boite(0.06, 0.13, 0.02, noir, 0.12 * s, 0.4, 0.205, corps));
    g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    return { g, corps, bras, pattes, yeux };
  }


  function robotGPT() {
    const g = new THREE.Group();
    const corps = new THREE.Group(); g.add(corps);
    const blanc = mat("#EEF1F5", { roughness: 0.35, emissive: "#AFC6FF", emissiveIntensity: 0.12 });
    const boule = new THREE.Mesh(new THREE.IcosahedronGeometry(0.27, 2), blanc); boule.castShadow = true; corps.add(boule);
    // visage : écran sombre bombé
    const ecranG = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.05, 28), mat("#0A0F14", { roughness: 0.2 }));
    ecranG.rotation.x = Math.PI / 2; ecranG.position.set(0, 0.01, 0.255); corps.add(ecranG);
    const vert = "#10A37F", vertClair = "#6FF2CB";
    const yeux = [];
    for (const s of [-1, 1]) { const y = new THREE.Mesh(new THREE.SphereGeometry(0.03, 10, 8), new THREE.MeshBasicMaterial({ color: vertClair }));
      y.position.set(0.062 * s, 0.035, 0.282); corps.add(y); yeux.push(y); }
    const bouche = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.014, 0.01), new THREE.MeshBasicMaterial({ color: vertClair }));
    bouche.position.set(0, -0.05, 0.282); corps.add(bouche);
    // anneau lumineux incliné qui tourne
    const anneauPivot = new THREE.Group(); corps.add(anneauPivot);
    const matAnneau = new THREE.MeshStandardMaterial({ color: vert, emissive: vert, emissiveIntensity: 1.4, roughness: 0.3 });
    const anneau = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.028, 8, 56), matAnneau);
    anneau.rotation.x = Math.PI / 2 - 0.35; anneauPivot.add(anneau);
    const lueur = new THREE.PointLight(vert, 2.2, 2.6, 1.6); corps.add(lueur);
    // petits « dots » en orbite
    const dots = [];
    for (let i = 0; i < 3; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 8), new THREE.MeshBasicMaterial({ color: vertClair }));
      d.visible = false; g.add(d); dots.push(d); }
    // petits bras flottants
    const bras = [];
    for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), blanc); b.position.set(0.36 * s, -0.08, 0.02); corps.add(b); bras.push(b); }
    return { g, corps, yeux, bouche, anneauPivot, matAnneau, lueur, dots, bras };
  }

  const lea = humain({ pull: "#2D5BFF", pantalon: "#1C2340", peau: "#E8B48A", cheveux: "#4A2A1C", chignon: true });
  const marc = humain({ pull: "#1E3A8A", pantalon: "#2B2B33", peau: "#C98E6A", cheveux: "#1E1A18", barbe: true, taille: 1.06 });
  const cl = claude();
  const gp = robotGPT();
  scene.add(lea.g, marc.g, cl.g, gp.g);

  // placement (bureau de nuit)
  const GPT_BASE = [-0.05, 1.5, -1.05];
  function placer() {
    lea.g.position.set(-0.75, 0, -0.2); lea.g.rotation.y = 0.85;
    marc.g.position.set(2.2, 0, -0.2); marc.g.rotation.y = -0.95;
    cl.g.position.set(1.3, 0.99, -1.3); cl.g.rotation.y = -0.15; cl.g.scale.setScalar(1);
    gp.g.position.set(...GPT_BASE); gp.g.rotation.y = 0.15; gp.g.visible = false;
    cle.position.set(5, 6, 8); cle.target.position.set(0.6, 1, -1);
  }

  // posture : assis sur le lit ou debout
  function posture(p, assis, t, parle, geste, seed) {
    const ph = seed * 1.7;
    const resp = Math.sin(t * 1.6 + ph) * 0.015;
    p.buste.rotation.x = resp;
    if (assis) {
      p.corps.position.y = -0.42;
      for (const j of p.jambes) { j.hanche.rotation.x = -1.5; j.genou.rotation.x = 1.5; }
    } else {
      p.corps.position.y = 0;
      for (const j of p.jambes) { j.hanche.rotation.x = 0; j.genou.rotation.x = 0; }
    }
    // tête : hoche quand il parle, regard légèrement mobile
    p.tete.rotation.x = parle ? Math.sin(t * 7.5 + ph) * 0.06 : Math.sin(t * 0.7 + ph) * 0.03;
    p.tete.rotation.y = Math.sin(t * 0.5 + ph) * 0.12;
    p.bouche.scale.y = parle ? 1 + 2.2 * Math.abs(Math.sin(t * 11 + ph)) : 1;
    for (const s of p.sourcils) s.position.y = 0.075 + (parle ? 0.012 * Math.max(0, Math.sin(t * 2.3 + ph)) : 0);
    const cl = (t * 0.37 + seed * 0.21) % 3.1; const cligne = cl < 0.12 ? 0.15 : 1;
    for (const y of p.yeux) y.scale.y = cligne;
    // bras : repos, geste (main levée) ou téléphone
    const [bg, bd] = p.bras;
    const repos = 0.08;
    bg.epaule.rotation.set(0, 0, -repos); bg.coude.rotation.set(0, 0, 0);
    bd.epaule.rotation.set(0, 0, repos); bd.coude.rotation.set(0, 0, 0);
    if (geste === "telephone") {
      bd.epaule.rotation.set(-0.9, 0, 0.25); bd.coude.rotation.set(-1.2, 0, 0);
    }
    if (parle && geste !== "telephone") {
      const a = 0.5 + 0.25 * Math.sin(t * 3.2 + ph);
      bd.epaule.rotation.set(-a, 0, 0.2); bd.coude.rotation.set(-0.9 - 0.3 * Math.sin(t * 4 + ph), 0, 0);
    }
    if (geste === "pointe") { bd.epaule.rotation.set(-1.35, 0, 0.1); bd.coude.rotation.set(-0.1, 0, 0); }
    if (geste === "dort") {
      p.tete.rotation.x = 0.5 + 0.04 * Math.sin(t * 1.3); p.tete.rotation.y = 0.12;
      p.buste.rotation.x = 0.1 + 0.02 * Math.sin(t * 1.3);
      for (const y of p.yeux) y.scale.y = 0.08;
      if (!parle) p.bouche.scale.y = 1.6 + 0.6 * Math.sin(t * 1.3);
    }
    if (geste === "bras") {
      bg.epaule.rotation.set(0, 0, -1.1 - 0.15 * Math.sin(t * 5)); bd.epaule.rotation.set(0, 0, 1.1 + 0.15 * Math.sin(t * 5));
    }
  }
  function postureClaude(t, parle, saut, tape) {
    const b = parle ? Math.abs(Math.sin(t * 8)) * 0.04 : Math.abs(Math.sin(t * 2)) * 0.01;
    cl.corps.position.y = b + (saut ? Math.max(0, Math.sin(saut * Math.PI)) * 0.35 : 0);
    cl.corps.scale.set(1 + b * 0.8, 1 - b * 1.2, 1 + b * 0.8);
    cl.corps.rotation.z = parle ? Math.sin(t * 4) * 0.05 : 0;
    cl.bras[0].rotation.z = parle ? Math.sin(t * 9) * 0.5 : 0;
    cl.bras[1].rotation.z = parle ? -Math.sin(t * 9 + 1) * 0.5 : 0;
    if (tape && !parle) { cl.bras[0].position.y = 0.36 + Math.max(0, Math.sin(t * 22)) * 0.05; cl.bras[1].position.y = 0.36 + Math.max(0, Math.sin(t * 22 + 2)) * 0.05; }
    else { cl.bras[0].position.y = 0.36; cl.bras[1].position.y = 0.36; }
    const k = (t * 0.41) % 2.7; const cligne = k < 0.11 ? 0.15 : 1;
    for (const y of cl.yeux) y.scale.y = cligne;
    cl.pattes.forEach((p, i) => (p.position.y = 0.07 + (parle ? Math.abs(Math.sin(t * 8 + i)) * 0.02 : 0)));
  }

  function postureGPT(t, parle, o) {
    const flotte = Math.sin(t * 2.1) * 0.035;
    let dx = 0, dy = flotte, dz = 0;
    if (o.entree != null) { const k = lisse((t - o.entree) / 0.45); dx = (1 - k) * -2.6; dy += (1 - k) * 0.6; dz = (1 - k) * 1.2; }
    if (o.devant != null) { const k = lisse((t - o.devant) / 0.35); dx += k * -0.12; dz += k * 0.3; dy += k * -0.08; }
    if (o.tremble) { dx += Math.sin(t * 61) * 0.012; dy += Math.sin(t * 47) * 0.01; }
    gp.g.position.x += dx; gp.g.position.y += dy; gp.g.position.z += dz;
    const b = parle ? Math.abs(Math.sin(t * 9)) * 0.03 : 0;
    gp.corps.scale.set(1 + b, 1 - b, 1 + b);
    gp.corps.rotation.z = parle ? Math.sin(t * 4.5) * 0.08 : Math.sin(t * 1.1) * 0.03;
    gp.corps.rotation.y = o.regarde ?? 0;
    gp.bouche.scale.set(parle ? 0.8 : 1, parle ? 1 + 1.8 * Math.abs(Math.sin(t * 12)) : 1, 1);
    const k = (t * 0.45 + 0.3) % 2.9; const cligne = k < 0.1 ? 0.2 : 1;
    for (const y of gp.yeux) y.scale.y = cligne * (o.triste ? 0.45 : 1);
    gp.anneauPivot.rotation.y = t * (parle ? 2.6 : 1.2);
    let lum = o.triste ? 0.25 : 1.4;
    if (o.clignote) lum *= 0.45 + 0.55 * (Math.sin(t * 18) > 0 ? 1 : 0);
    gp.matAnneau.emissiveIntensity = lum; gp.lueur.intensity = lum * 1.6;
    gp.bras[0].position.y = -0.08 + (parle ? Math.sin(t * 8) * 0.05 : 0);
    gp.bras[1].position.y = -0.08 + (parle ? -Math.sin(t * 8 + 1) * 0.05 : 0);
    gp.dots.forEach((d, i) => {
      d.visible = !!o.dots;
      const a = t * 2.2 + i * 2.094;
      d.position.set(Math.cos(a) * 0.62, 0.15 + Math.sin(a * 1.3) * 0.12, Math.sin(a) * 0.62);
    });
  }

  // ---------- rendu à l'instant t selon le plan
  // plan = { lieu, de:[x,y,z], vers:[x,y,z], viseDe:[...], viseVers:[...], t0, t1, fov, parle:"LEA"|"MARC"|"CLAUDE", gestes:{LEA:..,MARC:..}, saut }
  function rendu(t, plan) {
    placer();
    const o = plan.gpt || {};
    postureGPT(t, plan.parle === "GPT", o);
    const k = lisse((t - plan.t0) / Math.max(0.01, plan.t1 - plan.t0));
    const perso = { LEA: lea.g, MARC: marc.g, CLAUDE: cl.g, GPT: gp.g }[plan.cible];
    const c0 = plan.c0, c1 = plan.c1 || plan.c0;
    const v = (i) => mix(c0[i], c1[i], k);
    const base = plan.centre ? new THREE.Vector3(...plan.centre) : perso.position.clone();
    if (plan.cible === "GPT") base.set(GPT_BASE[0], GPT_BASE[1], GPT_BASE[2]);
    const rot = perso ? perso.rotation.y : 0;
    const a = rot + v(1);
    camera.position.set(base.x + Math.sin(a) * v(0) + (plan.dx || 0), v(2), base.z + Math.cos(a) * v(0));
    camera.fov = plan.fov || 36; camera.updateProjectionMatrix();
    camera.lookAt(base.x + mix(plan.vx || 0, plan.vx1 ?? plan.vx ?? 0, k), v(3), base.z + (plan.vz || 0));
    camera.rotateZ(Math.sin(t * 0.6) * 0.006 + (plan.secousse ? Math.sin(t * 40) * 0.01 * Math.max(0, 1 - (t - plan.t0) * 3) : 0));
    const g = plan.gestes || {};
    posture(lea, false, t, plan.parle === "LEA", g.LEA, 1);
    posture(marc, false, t, plan.parle === "MARC", g.MARC, 2);
    postureClaude(t, plan.parle === "CLAUDE", plan.saut ? (t - plan.saut) / 0.5 : 0, plan.tape);
    ecranLum.material.color.setHSL(0.62, 0.9, 0.62 + 0.04 * Math.sin(t * 3));
    renderer.render(scene, camera);
  }
  return { rendu };
}
