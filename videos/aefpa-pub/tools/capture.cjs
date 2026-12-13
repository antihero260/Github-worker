// Filme le site aefpa-site.pages.dev (version téléphone) image par image, à 30 i/s, avec une horloge contrôlée (Playwright clock) :
// les animations GSAP/ScrollTrigger et le défilement sont exacts et fluides, quelle que soit la vitesse de la machine.
// Un doigt dessiné (rond blanc) est ajouté dans la page : il se déplace et touche.
//
// Usage : node tools/capture.cjs tools/plan-capture.json [nom-de-clip ...]
// Sortie : assets/captures/<nom>.mp4 (1080×1920, mise en page téléphone 432×768 en densité 2,5).
// Le formulaire de contact n'est jamais envoyé : on tape seulement un exemple dans deux champs.
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path'), {execFileSync} = require('child_process');

const ICI = path.resolve(__dirname, '..');
const BASE = 'https://aefpa-site.pages.dev';
const FPS = 30, DT = 1000 / FPS, W = 432, H = 768;
const plan = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const choix = process.argv.slice(3);

const CURSEUR = `(() => {
  const poser = () => {
    if (document.getElementById('cap-curseur')) return;
    const c = document.createElement('div');
    c.id = 'cap-curseur';
    c.innerHTML = '<b></b><i></i>';
    c.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;transform:translate(-200px,-200px);filter:drop-shadow(0 4px 8px rgba(0,0,0,.35))';
    const st = document.createElement('style');
    st.textContent = '#cap-curseur b{position:absolute;left:-17px;top:-17px;width:34px;height:34px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(15,42,68,.55);box-shadow:0 4px 14px rgba(0,0,0,.25)}#cap-curseur i{position:absolute;left:-24px;top:-24px;width:48px;height:48px;border-radius:50%;border:3px solid #3B9BE0;opacity:0;transform:scale(.3)}';
    document.documentElement.append(st, c);
  };
  window.__curseur = (x, y, anneau) => {
    poser();
    const c = document.getElementById('cap-curseur');
    c.style.transform = 'translate(' + x + 'px,' + y + 'px)';
    const i = c.querySelector('i');
    i.style.opacity = anneau > 0 ? String(1 - anneau) : '0';
    i.style.transform = 'scale(' + (0.3 + anneau * 1.2) + ')';
  };
  if (document.readyState !== 'loading') poser(); else addEventListener('DOMContentLoaded', poser);
})();`;

const ease = {
  lin: t => t,
  in: t => t * t * t,
  out: t => 1 - Math.pow(1 - t, 3),
  inout: t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
};

async function cible(p, a) {
  // position de défilement visée : nombre, sélecteur CSS ou texte d'un titre (+ décalage)
  if (typeof a.to === 'number') return a.to;
  const y = await p.evaluate(({sel, texte}) => {
    let el = null;
    if (sel) el = document.querySelector(sel);
    if (!el && texte) el = [...document.querySelectorAll('h1,h2,h3,p,span,strong,a,button')].find(e => e.textContent.replace(/\s+/g, ' ').toLowerCase().includes(texte.toLowerCase()));
    return el ? el.getBoundingClientRect().top + scrollY : null;
  }, {sel: a.sel, texte: a.texte});
  if (y === null) throw new Error('cible introuvable : ' + JSON.stringify(a));
  return Math.max(0, Math.round(y + (a.offset || 0)));
}

async function clip(b, c) {
  const dossier = path.join(ICI, 'assets/captures', c.nom + '-img');
  fs.rmSync(dossier, {recursive: true, force: true});
  fs.mkdirSync(dossier, {recursive: true});
  const ctx = await b.newContext({viewport: {width: W, height: H}, deviceScaleFactor: 2.5, isMobile: true, hasTouch: true});
  await ctx.addInitScript(CURSEUR);
  const p = await ctx.newPage();
  await p.clock.install({time: new Date('2026-12-11T10:00:00')});
  await p.goto(BASE + c.url, {waitUntil: 'networkidle', timeout: 90000});
  await p.evaluate(() => document.fonts.ready);
  // état initial : défilement de départ, pointeur
  let y = c.depart ? await cible(p, c.depart) : 0;
  if (y) await p.evaluate(y => scrollTo(0, y), y);
  let cx = c.curseur ? c.curseur[0] : -200, cy = c.curseur ? c.curseur[1] : -200, anneau = 0;
  await p.evaluate(([x, y]) => window.__curseur(x, y, 0), [cx, cy]);
  for (let i = 0; i < (c.prechauffe ?? 0) * FPS; i++) await p.clock.runFor(DT);  // laisser jouer l'entrée de page avant de filmer
  let n = 0;
  const image = async () => {
    await p.screenshot({path: path.join(dossier, String(n++).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 90});
  };
  for (const a of c.actions) {
    const k = Math.max(1, Math.round((a.d || 0) * FPS));
    if (a.t === 'attente') {
      for (let i = 0; i < k; i++) { await p.clock.runFor(DT); await image(); }
    } else if (a.t === 'defile') {
      const y0 = y, y1 = await cible(p, a), e = ease[a.ease || 'inout'];
      for (let i = 1; i <= k; i++) {
        y = Math.round(y0 + (y1 - y0) * e(i / k));
        await p.evaluate(y => scrollTo(0, y), y);
        await p.clock.runFor(DT); await image();
      }
    } else if (a.t === 'souris') {
      const x0 = cx, y0 = cy, e = ease[a.ease || 'inout'];
      for (let i = 1; i <= k; i++) {
        const u = e(i / k);
        cx = x0 + (a.x - x0) * u; cy = y0 + (a.y - y0) * u;
        // légère courbe pour un geste naturel
        const arc = Math.sin(u * Math.PI) * (a.arc ?? 30);
        await p.evaluate(([x, y]) => window.__curseur(x, y, 0), [cx, cy - arc]);
        await p.mouse.move(cx, cy - arc);
        await p.clock.runFor(DT); await image();
      }
    } else if (a.t === 'clic') {
      for (let i = 0; i < k; i++) {
        anneau = i / k;
        await p.evaluate(([x, y, r]) => window.__curseur(x, y, r), [cx, cy, anneau]);
        if (i === 2 && a.vraiClic) await p.mouse.click(cx, cy);
        if (i === 2 && a.sel) await p.evaluate(sel => document.querySelector(sel)?.click(), a.sel);
        if (i === 2 && a.bouton) await p.evaluate(t => [...document.querySelectorAll('button,a')].find(b => (b.getAttribute('aria-label') || '').startsWith(t) || b.innerText.trim().startsWith(t))?.click(), a.bouton);
        await p.clock.runFor(DT); await image();
      }
      await p.evaluate(([x, y]) => window.__curseur(x, y, 0), [cx, cy]);
    } else if (a.t === 'tape') {
      // tape un exemple dans un champ (jamais d'envoi du formulaire)
      await p.focus(a.sel);
      const lettres = [...a.texte];
      for (let i = 0; i < k; i++) {
        const avant = Math.floor(lettres.length * i / k), apres = Math.floor(lettres.length * (i + 1) / k);
        if (apres > avant) await p.keyboard.insertText(lettres.slice(avant, apres).join(''));
        await p.clock.runFor(DT); await image();
      }
    } else if (a.t === 'attenteReseau') {
      // attend une réponse du serveur (temps réel) en continuant de filmer au rythme normal
      const fin = Date.now() + (a.max || 15000);
      let vu = false;
      for (let i = 0; i < k || (!vu && Date.now() < fin); i++) {
        await p.clock.runFor(DT); await image();
        if (!vu) vu = await p.evaluate(sel => !!document.querySelector(sel), a.sel);
        if (vu && i >= k) break;
      }
    } else if (a.t === 'touche') {
      await p.keyboard.press(a.touche);
    } else if (a.t === 'clicDom') {
      await p.evaluate(sel => document.querySelector(sel)?.click(), a.sel);
    } else throw new Error('action inconnue ' + a.t);
  }
  await ctx.close();
  const sortie = path.join(ICI, 'assets/captures', c.nom + '.mp4');
  execFileSync('ffmpeg', ['-nostdin', '-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(dossier, '%05d.jpg'),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sortie]);
  fs.rmSync(dossier, {recursive: true, force: true});
  console.log(c.nom, n, 'images', (n / FPS).toFixed(2) + ' s');
}

(async () => {
  const b = await chromium.launch();
  for (const c of plan) if (!choix.length || choix.includes(c.nom)) await clip(b, c);
  await b.close();
})();
