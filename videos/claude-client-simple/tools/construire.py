#!/usr/bin/env python3
"""Construit index.html du sketch « Claude au bureau — Mais faire un site, c'est simple ! ».
Même style que videos/claude-vs-gpt (bureau low-poly de nuit, cadrages simples, cartes d'interface).
Lit tools/script.json, tools/mots.json (temps des mots ElevenLabs) et les voix assets/voix/lNN.wav.
(L'ancienne version « appartement » est gardée dans tools/construire-appart.py + lib/monde-appart.js.)"""
import json, subprocess, html
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
S = json.loads((ICI / "tools/script.json").read_text())
REP = S["repliques"]
MOTS = {int(k): v for k, v in json.loads((ICI / "tools/mots.json").read_text()).items()}
ECART = 0.26
DEBUT = 0.3


def duree(f):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                    capture_output=True, text=True).stdout)
    except ValueError:
        return None


def r(x):
    return round(float(x), 2)


# ---------- timeline des répliques
T = []
t = DEBUT
PAUSE = {1: -0.05, 6: 0.15, 14: 0.05, 18: 0.2, 21: 0.35, 22: 0.1, 27: 0.35, 32: 0.25, 33: 0.5}
for i in range(len(REP)):
    t += PAUSE.get(i, 0)
    d = duree(ICI / f"assets/voix/l{i:02d}.wav")
    T.append((round(t, 3), round(t + d, 3)))
    t += d + ECART
FIN_DIALOGUE = T[-1][1]
DUREE = round(FIN_DIALOGUE + 1.6, 2)


def mot(i, frag, k=0):
    """Instant (absolu) du k-ième mot de la réplique i qui contient `frag` (temps ElevenLabs)."""
    n = 0
    for txt, a, b in MOTS[i]:
        if frag.lower() in txt.lower():
            if n == k:
                return round(T[i][0] + a, 2)
            n += 1
    raise KeyError((i, frag))


# ---------- plans : cadrages [distance, angle, hauteur caméra, hauteur visée]
C = {
    "LARGE": dict(cible="CLAUDE", centre=[0.7, 1.0, -0.8], c0=[7.4, 0.0, 2.15, 1.45], c1=[6.6, 0.06, 2.05, 1.45]),
    "HOOK": dict(cible="VICTOR", centre=[1.9, 1.3, -0.3], c0=[4.8, 0.3, 2.1, 1.95], c1=[3.3, 0.4, 2.0, 1.98], fov=40),
    "DUO": dict(cible="VICTOR", centre=[0.72, 1.3, -0.2], c0=[6.2, 0.95, 2.0, 1.6], c1=[5.6, 0.9, 1.95, 1.6], fov=40),
    "LEA": dict(cible="LEA", c0=[3.3, -0.3, 1.75, 1.85], c1=[2.95, -0.26, 1.75, 1.85]),
    "LEA_G": dict(cible="LEA", c0=[2.4, -0.4, 1.85, 1.98], c1=[2.15, -0.35, 1.85, 1.98]),
    "VIC": dict(cible="VICTOR", c0=[3.4, 0.35, 1.8, 1.98], c1=[3.05, 0.3, 1.8, 1.98]),
    "VIC_G": dict(cible="VICTOR", c0=[2.5, -0.2, 1.98, 2.12], c1=[2.25, -0.16, 1.98, 2.12]),
    "MARC": dict(cible="MARC", c0=[3.4, 0.3, 1.8, 1.98], c1=[3.05, 0.25, 1.8, 1.98]),
    "MARC_G": dict(cible="MARC", c0=[2.5, -0.15, 1.98, 2.12], c1=[2.25, -0.1, 1.98, 2.12]),
    "CL": dict(cible="CLAUDE", c0=[2.9, 0.0, 1.6, 1.55], c1=[2.55, 0.08, 1.58, 1.55]),
    "CL_G": dict(cible="CLAUDE", c0=[2.0, -0.35, 1.5, 1.45], c1=[1.8, -0.28, 1.48, 1.45]),
}
# réplique -> liste de (cadrage, part, options) ; options : gestes LEA/MARC/VICTOR, saut, tape, secousse
D = {
    0: [("HOOK", 0.45, {"secousse": 1}), ("VIC_G", 1, {"VICTOR": "pointe"})],
    1: [("MARC_G", 1, {})],
    2: [("LEA", 1, {})],
    3: [("VIC", 1, {})],
    4: [("LEA_G", 1, {})],
    5: [("VIC_G", 1, {})],
    6: [("CL_G", 1, {"tape": 1})],
    7: [("VIC", 1, {"VICTOR": "bras"})],
    8: [("LEA_G", 1, {})],
    9: [("VIC_G", 1, {})],
    10: [("MARC", 1, {"MARC": "bras"})],
    11: [("LEA", 0.5, {}), ("CL", 1, {})],
    12: [("CL_G", 1, {"tape": 1})],
    13: [("VIC", 1, {})],
    14: [("MARC_G", 1, {})],
    15: [("VIC_G", 1, {})],
    16: [("LEA_G", 1, {})],
    17: [("VIC", 1, {"VICTOR": "pointe"})],
    18: [("LEA", 1, {"LEA": "pointe"})],
    19: [("DUO", 0.5, {}), ("CL", 1, {"tape": 1})],
    20: [("MARC_G", 1, {})],
    21: [("VIC_G", 1, {"secousse": 1})],
    22: [("CL", 1, {"saut": 0.15})],
    23: [("VIC", 1, {"VICTOR": "bras", "secousse": 1})],
    24: [("LEA_G", 1, {})],
    25: [("VIC_G", 1, {"VICTOR": "bras"})],
    26: [("MARC", 1, {})],
    27: [("VIC_G", 1, {})],
    28: [("LEA", 1, {})],
    29: [("VIC", 1, {})],
    30: [("LEA_G", 1, {})],
    31: [("LARGE", 0.4, {}), ("LEA", 1, {})],
    32: [("CL_G", 1, {"saut": 0.2})],
    33: [("MARC_G", 1, {"MARC": "pointe"})],
}
PLANS = []
for i, (qui, _) in enumerate(REP):
    a, b = T[i]
    fin_rep = T[i + 1][0] if i + 1 < len(T) else FIN_DIALOGUE + 0.25
    x = a if i else 0.0
    for nom, part, opt in D[i]:
        y = round(a + (b - a) * part, 2) if part < 1 else round(fin_rep, 2)
        p = dict(C[nom]); p.update(t0=round(x, 2), t1=y, parle=qui)
        g = {k: v for k, v in opt.items() if k in ("LEA", "MARC", "VICTOR")}
        if g:
            p["gestes"] = g
        if "saut" in opt:
            p["saut"] = round(a + opt["saut"] * (b - a), 2)
        if opt.get("secousse"):
            p["secousse"] = 1
        if opt.get("tape"):
            p["tape"] = 1
        PLANS.append(p)
        x = y
# chute : coupe sèche sur Victor gêné
p = dict(C["VIC_G"]); p.update(t0=r(FIN_DIALOGUE + 0.25), t1=r(DUREE + 0.5), parle=None)
PLANS.append(p)

# ---------- sous-titres, cartes, bruitages
H, J, SONS = [], [], []


def son(t, nom, vol=0.3):
    SONS.append((round(max(0, t), 2), nom, vol))


for i, (qui, txt) in enumerate(REP):
    a, b = T[i]
    nxt = T[i + 1][0] if i + 1 < len(T) else DUREE
    H.append(f'<div class="st" id="st{i}"><span>{html.escape(txt)}</span></div>')
    J.append(f'tl.fromTo("#st{i}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.18, ease: "power2.out" }}, {r(a)});')
    J.append(f'tl.to("#st{i}", {{ opacity: 0, duration: 0.12 }}, {r(min(b + 0.15, nxt - 0.02))});')

for p in PLANS[1:]:
    son(p["t0"] - 0.05, "souffle-air", 0.14)


def carte(cid, contenu, t_in, t_out, y=470, cls="", snd="pop-bulle"):
    H.append(f'<div class="carte {cls}" id="{cid}" style="top: {y}px">{contenu}</div>')
    J.append(f'tl.fromTo("#{cid}", {{ opacity: 0, y: 40, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(1.6)" }}, {r(t_in)});')
    J.append(f'tl.to("#{cid}", {{ opacity: 0, y: -20, scale: 0.97, duration: 0.25, ease: "power2.in" }}, {r(t_out)});')
    if snd:
        son(t_in, snd, 0.28)


def montre(sel, t, nom="coche", vol=0.3, dy=16):
    J.append(f'tl.fromTo("{sel}", {{ opacity: 0, y: {dy} }}, {{ opacity: 1, y: 0, duration: 0.25, ease: "power3.out" }}, {r(t)});')
    if nom:
        son(t, nom, vol)


def pop(sel, t, nom="pop-sec", vol=0.3):
    J.append(f'tl.fromTo("{sel}", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.2)" }}, {r(t)});')
    if nom:
        son(t, nom, vol)


fin = lambda i: T[i][1] + 0.25

# ===== HOOK
H.append('<div class="titre-haut" id="titre">« Faire un site, <span>c\'est simple</span> ! »</div>')
J.append('tl.fromTo("#titre", { opacity: 1, scale: 1.25 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }, 0);')
J.append(f'tl.to("#titre", {{ opacity: 0, duration: 0.3 }}, {r(T[2][0])});')
H.append('<div class="flash" id="flash"></div>')
J.append('tl.fromTo("#flash", { opacity: 0.0 }, { opacity: 0.5, duration: 0.05 }, 0.3);')
J.append('tl.to("#flash", { opacity: 0, duration: 0.3 }, 0.35);')
son(0.0, "whoosh-cine", 0.4); son(0.28, "trailer-impact", 0.42); son(0.3, "impact-basse", 0.38)
son(mot(0, "payer"), "glitch-mini", 0.22)
son(mot(0, "Claude"), "pop-sec", 0.28)
# 3-4 : le site bleu, validé hier
carte("c-site", '<div class="titre">🖥️ Site de Victor Meubles</div>'
      '<div class="ligne">🎨 Couleur <span style="margin-left:auto;width:90px;height:44px;border-radius:12px;background:#2D5BFF;display:inline-block"></span></div>'
      '<div class="ligne" id="sv1">✍️ Validé hier · 18:42 <i>✓</i></div>', mot(3, "bleu") - 0.15, fin(5), snd="bouton-tech")
montre("#sv1", mot(4, "validé"), "notif-positive", 0.28)
son(mot(3, "j'aime"), "glitch-mini", 0.2)
# 6 : archives
carte("c-arch", '<div class="titre">🗂️ Archives de Claude</div><div class="ligne">« Hier, j\'aimais bien. »</div>'
      '<div class="ligne petit">Victor · validé hier 18:42</div>', mot(6, "conserve"), fin(6) + 0.3, cls="orange", snd="papier-glisse")
# 7-9 : demandes de Victor
carte("c-dem", '<div class="titre">📝 Demandes de Victor</div><div class="ligne" id="dm1">🔴 Tout en rouge</div>'
      '<div class="ligne" id="dm2">📸 Ma photo partout</div><div class="ligne petit" id="dm3">… même sur la page Contact</div>',
      T[7][0], fin(9))
montre("#dm1", mot(7, "rouge"), "interrupteur", 0.3)
montre("#dm2", mot(7, "photo"), "scintille", 0.3)
montre("#dm3", mot(9, "oui"), "tic", 0.3)
son(mot(9, "humaniser"), "swell-court", 0.18)
# 11-12 : le formulaire
carte("c-form", '<div class="titre">📨 Formulaire de contact</div>'
      '<div class="ligne">Messages reçus <b class="non">0</b></div><div class="ligne" id="fo1">🔌 Connecté <i>✓</i></div>',
      mot(11, "formulaire") - 0.1, fin(12), cls="orange")
son(T[11][0] + 0.3, "glitch-mini", 0.2)
son(T[12][0] + 0.2, "clavier-doux", 0.2)
montre("#fo1", mot(12, "connecter"), "coche", 0.3)
# compteur « c'est simple »
H.append('<div class="compteur" id="cpt">« c\'est simple »<b id="cpt1">×1</b><b id="cpt2">×2</b></div>')
J.append(f'tl.fromTo("#cpt", {{ opacity: 0, x: 60 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "back.out(1.8)" }}, {mot(14, "un")});')
J.append(f'tl.fromTo("#cpt1", {{ opacity: 0, scale: 2.2 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, {mot(14, "un")});')
J.append(f'tl.set("#cpt1", {{ opacity: 0 }}, {mot(20, "deux")});')
J.append(f'tl.fromTo("#cpt2", {{ opacity: 0, scale: 2.4 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, {mot(20, "deux")});')
J.append(f'tl.to("#cpt", {{ opacity: 0, x: 60, duration: 0.3 }}, {r(T[23][0])});')
son(mot(14, "un"), "compteur", 0.3); son(mot(20, "deux"), "compteur", 0.3)
son(mot(13, "simple"), "tic", 0.25)
# 15-17 : la facture
carte("c-fact", '<div class="titre">🧾 Facture</div><div class="ligne">Création du site <i style="color:#fff">à payer</i></div>',
      mot(15, "facturer") - 0.1, fin(16), snd="papier-glisse")
son(mot(17, "utilisé"), "glitch-mini", 0.22)
son(T[18][0] - 0.4, "swoosh-vol", 0.26)
# 19 : Victor demande à Claude
carte("c-prompt", '<div class="titre">💬 Claude</div><div class="ligne gris">Que voulez-vous créer ?</div>'
      '<div class="ligne" id="pr1">« Fais-moi un site » <span class="bouton">Envoyer</span></div>', mot(19, "Fais") - 0.25, T[20][0], cls="orange")
montre("#pr1", mot(19, "Fais"), "clavier-ordi", 0.22)
son(T[20][1] + 0.05, "trailer-impact", 0.38); son(T[20][1] + 0.08, "glitch-mini", 0.32)
# 21 : VICTORE
carte("c-victore", '<div class="ligne gros" style="font-size:120px;font-weight:900;color:#FF5FA2;letter-spacing:0.04em">VICTORE</div>',
      mot(21, "Victore") - 0.15, fin(21), cls="sans-cadre", snd="glitch-mini")
# 22-23 : le salon de toilettage
carte("c-chiens", '<div class="titre">✂️ Salon de toilettage VICTORE</div><div class="tuiles">'
      '<div class="t1" id="tc1"><span>🐶</span>Bain</div><div class="t2" id="tc2"><span>🐩</span>Coupe</div><div class="t3" id="tc3"><span>🦴</span>Friandises</div></div>',
      T[22][0] - 0.05, fin(23), cls="orange", snd="notif-magique")
pop("#tc1", mot(22, "salon"), "pop-click"); pop("#tc2", mot(22, "toilettage"), "pop-click"); pop("#tc3", mot(22, "canin"), "pop-click")
son(mot(23, "meubles"), "impact-basse", 0.32)
# 24-26 : contact → la photo
for k in range(6):
    son(T[24][0] + k * 0.13, "clic-souris", 0.2)
carte("c-contact", '<div class="titre">🔗 Bouton « Contact »</div><div class="ligne" id="ct1">↪️ Redirection <span class="etat on">📸 photo de Victor</span></div>',
      T[24][1] - 0.1, fin(26))
montre("#ct1", T[24][1] + 0.1, "impact-basse", 0.3)
son(T[27][0] + 0.45, "swoosh-court", 0.22)
# 28 : le devis
carte("c-devis", '<div class="titre">📄 Devis</div><div class="ligne" id="dv1">✍️ Devis signé <i>✓</i></div>'
      '<div class="ligne" id="dv2">💶 Acompte versé <i>✓</i></div><div class="ligne" id="dv3">🔒 Validation définitive <i>✓</i></div>',
      T[28][0] - 0.1, fin(28) + 0.2, snd="papier-glisse")
montre("#dv1", mot(28, "signé")); montre("#dv2", mot(28, "versé")); montre("#dv3", mot(28, "définitive"))
son(mot(30, "propos"), "tic", 0.25)
# 31 : la morale
son(T[31][0] - 0.5, "riser-synth", 0.28)
carte("c-morale", '<div class="morale"><span>L\'outil aide.</span><br>Savoir l\'utiliser et vérifier,<br><b>c\'est le métier.</b></div>',
      mot(31, "Savoir") - 0.1, T[32][0] + 0.2, y=1130, cls="sans-cadre", snd="revelation")
son(mot(32, "devis"), "glitch-mini", 0.2)
# 33 : question finale
carte("c-q", '<div class="titre gros" style="text-align:center;margin:0">Et toi, ton pire « c\'est simple » ? 💬</div>',
      mot(33, "pire") - 0.2, DUREE + 1, y=520, cls="sans-cadre", snd="notif-magique")
son(FIN_DIALOGUE + 0.25, "impact-basse", 0.3)

# ---------- audio
AUDIO = [f'<audio id="musique" src="assets/music/digital-clouds.mp3" data-start="0" data-duration="{DUREE}" data-volume="0.16" data-track-index="2"></audio>']
for i in range(len(REP)):
    a, b = T[i]
    AUDIO.append(f'<audio id="v{i:02d}" src="assets/voix/l{i:02d}.wav" data-start="{r(a)}" data-duration="{r(b - a)}" data-volume="1" data-track-index="{3 + i % 2}"></audio>')
for k, (t0, nom, vol) in enumerate(sorted(SONS)):
    d = duree(ICI / f"assets/sfx/{nom}.mp3") or 1.0
    AUDIO.append(f'<audio id="s{k:03d}" src="assets/sfx/{nom}.mp3" data-start="{t0}" data-duration="{r(min(d, 2.5))}" data-volume="{vol}" data-track-index="{10 + k % 12}"></audio>')

CSS = (ICI / "tools/styles.css").read_text()
page = f'''<!doctype html>
<html lang="fr" data-resolution="portrait">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUREE}" data-width="1080" data-height="1920">
<canvas id="c3d" width="1080" height="1920"></canvas>
<div id="calques">{"".join(H)}</div>
{"".join(AUDIO)}
</div>
<script type="module">
import {{ creerMonde }} from "./lib/monde.js";
const m = creerMonde(document.getElementById("c3d"));
const PLANS = {json.dumps(PLANS)};
function renderAt(t) {{ const p = PLANS.find((q) => t >= q.t0 && t < q.t1) || PLANS[PLANS.length - 1]; m.rendu(t, p); }}
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
window.__renderAt = renderAt;
renderAt(0);
</script>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(J)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
</body></html>
'''
(ICI / "index.html").write_text(page)
(ICI / "tools/timeline.json").write_text(json.dumps({"T": T, "duree": DUREE}, indent=0))
print(DUREE, "s,", len(PLANS), "plans,", len(SONS), "bruitages")
