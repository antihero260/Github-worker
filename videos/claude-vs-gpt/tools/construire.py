#!/usr/bin/env python3
"""Construit index.html de « Claude au bureau — La trahison » (Claude vs GPT, sketch 3D vertical).
Lit tools/script.json et les répliques assets/voix/lNN.wav (durées réelles ; sinon estimation).
Le monde 3D est dans lib/monde.js (Three.js, rendu en fonction du temps) ; ici : plans caméra, sous-titres,
cartes d'interface, bruitages, musique."""
import json, subprocess, html
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
S = json.loads((ICI / "tools/script.json").read_text())
REP = S["repliques"]
ECART = 0.40  # silence entre deux répliques
DEBUT = 0.35


def duree(f):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                    capture_output=True, text=True).stdout)
    except ValueError:
        return None


# ---------- timeline des répliques
T = []
t = DEBUT
for i, (qui, txt) in enumerate(REP):
    f = ICI / f"assets/voix/l{i:02d}.wav"
    d = duree(f) if f.exists() else None
    if d is None:
        d = 0.42 + 0.075 * len(txt)
    T.append((t, t + d))
    t += d + ECART
DUREE = round(t + 1.9, 2)


def mot(i, fragment, avance=0.0):
    """Instant approximatif où le fragment est dit dans la réplique i (proportionnel aux caractères)."""
    txt = REP[i][1]
    k = txt.find(fragment)
    a, b = T[i]
    return round(a + (b - a) * max(0, k) / len(txt) + avance, 2)


# ---------- plans : cadrages [distance, angle, hauteur caméra, hauteur visée]
DUO = [0.62, 1.3, -1.2]
C = {
    "LARGE": dict(cible="CLAUDE", centre=[0.7, 1.0, -0.8], c0=[7.4, 0.0, 2.15, 1.45], c1=[6.6, 0.06, 2.05, 1.45]),
    "HOOK": dict(cible="LEA", centre=[-0.35, 1.3, -0.7], c0=[4.6, -0.25, 1.9, 1.55], c1=[3.4, -0.2, 1.8, 1.55], fov=40),
    "LEA": dict(cible="LEA", c0=[3.3, -0.3, 1.75, 1.85], c1=[2.95, -0.26, 1.75, 1.85]),
    "LEA_G": dict(cible="LEA", c0=[2.4, -0.4, 1.85, 1.98], c1=[2.15, -0.35, 1.85, 1.98]),
    "MARC": dict(cible="MARC", c0=[3.4, 0.35, 1.8, 1.95], c1=[3.05, 0.3, 1.8, 1.95]),
    "MARC_G": dict(cible="MARC", c0=[2.5, -0.2, 1.95, 2.08], c1=[2.25, -0.16, 1.95, 2.08]),
    "CL": dict(cible="CLAUDE", c0=[2.9, 0.0, 1.6, 1.55], c1=[2.55, 0.08, 1.58, 1.55]),
    "CL_G": dict(cible="CLAUDE", c0=[2.0, -0.35, 1.5, 1.45], c1=[1.8, -0.28, 1.48, 1.45]),
    "GPT": dict(cible="GPT", c0=[3.4, 0.05, 1.72, 1.66], c1=[3.05, 0.12, 1.7, 1.66]),
    "GPT_G": dict(cible="GPT", c0=[2.6, -0.2, 1.66, 1.62], c1=[2.35, -0.12, 1.64, 1.62]),
    "DUO": dict(cible="CLAUDE", centre=DUO, c0=[3.9, 0.12, 1.85, 1.55], c1=[3.4, 0.04, 1.8, 1.55]),
}
# réplique -> liste de (cadrage, part, options) ; options : gestes LEA/MARC, saut, gpt{...}, secousse
D = {
    0: [("HOOK", 0.45, {"gpt": {"entree": 0.12}, "secousse": 1}), ("GPT_G", 1, {"gpt": {"devant": 0.0}})],
    1: [("CL", 1, {"tape": 1})],
    2: [("LEA_G", 1, {})],
    3: [("GPT", 1, {})],
    4: [("CL", 1, {"tape": 1})],
    5: [("MARC", 1, {"MARC": "bras"})],
    6: [("DUO", 1, {"gpt": {"regarde": 0.7}})],
    7: [("CL_G", 1, {})],
    8: [("GPT", 0.4, {}), ("GPT_G", 1, {})],
    9: [("CL", 1, {})],
    10: [("GPT", 1, {"gpt": {"clignote": 1}})],
    11: [("CL_G", 1, {"saut": 0.2})],
    12: [("GPT_G", 1, {"gpt": {"regarde": 0.6}})],
    13: [("LEA", 1, {})],
    14: [("CL", 1, {})],
    15: [("GPT", 1, {"gpt": {"regarde": 0.6}})],
    16: [("MARC_G", 1, {})],
    17: [("GPT", 1, {"gpt": {"dots": 1}})],
    18: [("CL_G", 1, {"saut": 0.3})],
    19: [("GPT_G", 1, {"gpt": {"dots": 1}})],
    20: [("LEA", 1, {"LEA": "pointe"})],
    21: [("CL", 1, {})],
    22: [("GPT_G", 1, {"gpt": {"regarde": 0.7}})],
    23: [("CL_G", 1, {})],
    24: [("MARC", 1, {})],
    25: [("DUO", 1, {})],
    26: [("GPT_G", 1, {"gpt": {"triste": 1}})],
    27: [("LEA_G", 1, {})],
    28: [("LARGE", 0.5, {"LEA": "bras"}), ("LEA", 1, {})],
    29: [("LEA", 1, {})],
    30: [("GPT_G", 1, {"gpt": {"tremble": 1}, "secousse": 1})],
    31: [("LEA_G", 1, {})],
    32: [("GPT", 1, {"gpt": {"tremble": 1}})],
    33: [("MARC", 1, {"MARC": "pointe"})],
    34: [("CL_G", 0.5, {}), ("LARGE", 1, {"gpt": {"triste": 1}})],
}
PLANS = []
for i, (qui, _) in enumerate(REP):
    a, b = T[i]
    fin_rep = T[i + 1][0] if i + 1 < len(T) else DUREE
    x = a if i else 0.0
    for nom, part, opt in D[i]:
        y = round(a + (b - a) * part, 2) if part < 1 else round(fin_rep, 2)
        p = dict(C[nom]); p.update(t0=round(x, 2), t1=y, parle=qui)
        g = {k: v for k, v in opt.items() if k in ("LEA", "MARC")}
        if g:
            p["gestes"] = g
        if "saut" in opt:
            p["saut"] = round(a + opt["saut"] * (b - a), 2)
        if "gpt" in opt:
            o = dict(opt["gpt"])
            for k in ("entree", "devant"):
                if k in o:
                    o[k] = round(x + o[k], 2)
            p["gpt"] = o
        if opt.get("secousse"):
            p["secousse"] = 1
        if opt.get("tape"):
            p["tape"] = 1
        PLANS.append(p)
        x = y

# ---------- sous-titres, cartes, bruitages
H, J, SONS = [], [], []


def son(t, nom, vol=0.3):
    SONS.append((round(t, 2), nom, vol))


def r(x):
    return round(x, 2)


for i, (qui, txt) in enumerate(REP):
    a, b = T[i]
    H.append(f'<div class="st" id="st{i}"><span>{html.escape(txt)}</span></div>')
    J.append(f'tl.fromTo("#st{i}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.18, ease: "power2.out" }}, {r(a)});')
    J.append(f'tl.to("#st{i}", {{ opacity: 0, duration: 0.12 }}, {r(b + 0.12)});')

for p in PLANS[1:]:
    son(p["t0"] - 0.05, "souffle-air", 0.14)


def carte(cid, contenu, t_in, t_out, y=470, cls="", snd="pop-bulle", depart=None):
    H.append(f'<div class="carte {cls}" id="{cid}" style="top: {y}px">{contenu}</div>')
    if depart:
        J.append(f'tl.fromTo("#{cid}", {{ opacity: 1, scale: 1.12 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }}, {r(t_in)});')
    else:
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

# ===== HOOK : le paiement surpris + GPT qui surgit
H.append('<div class="titre-haut" id="titre"><span class="g">ChatGPT</span> ou <span class="c">Claude</span> ?</div>')
J.append('tl.fromTo("#titre", { opacity: 1, scale: 1.25 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }, 0);')
J.append(f'tl.to("#titre", {{ opacity: 0, duration: 0.3 }}, {r(T[2][1])});')
carte("c-pay", '<div class="titre">💳 Abonnement</div><div class="ligne">Claude Pro <i style="color:#fff">20 $/mois</i></div>'
      '<div class="ligne" id="pay1">Paiement accepté <i>✓</i></div>', 0.0, T[1][0] - 0.05, y=1180, cls="orange", snd=None, depart=True)
montre("#pay1", 0.12, "cloche-succes", 0.3)
H.append('<div class="flash" id="flash"></div>')
J.append('tl.fromTo("#flash", { opacity: 0.0 }, { opacity: 0.55, duration: 0.05 }, 0.3);')
J.append('tl.to("#flash", { opacity: 0, duration: 0.3 }, 0.35);')
J.append(f'tl.fromTo("#c-pay", {{ x: 0 }}, {{ x: 14, duration: 0.05, repeat: 5, yoyo: true }}, 0.32);')
son(0.0, "whoosh-cine", 0.4)
son(0.28, "trailer-impact", 0.45)
son(0.3, "impact-basse", 0.4)
son(mot(0, "Pourquoi"), "glitch-mini", 0.25)
# 1 : Claude continue de taper
son(T[1][0], "clavier-doux", 0.22)
son(T[4][0], "clavier-ordi", 0.18)
# 3 : 1 milliard
carte("c-users", '<div class="chiffre" id="us1">1 milliard+<small>d\'utilisateurs chaque semaine</small></div>', mot(3, "Plus"), fin(3), cls="vert")
son(mot(3, "milliard"), "compteur", 0.25)
J.append(f'tl.fromTo("#us1", {{ scale: 0.6 }}, {{ scale: 1, duration: 0.5, ease: "back.out(2)" }}, {mot(3, "milliard")});')
# 4 : classement code
carte("c-code", '<div class="titre">🏆 Classement code</div><div class="ligne gros" id="co1" style="font-size:64px">1. Claude</div>', mot(4, "classements"), fin(5), cls="orange")
pop("#co1", mot(4, "classements") + 0.35, "revelation", 0.3)

# ---------- tableau des scores
def colonne(pref, n):
    return "".join(f'<b id="{pref}{k}" style="position:absolute;left:0;right:0;opacity:{1 if k == 0 else 0}">{k}</b>' for k in range(n + 1))


H.append('<div class="score" id="score"><span class="nc">CLAUDE</span><span class="v" style="position:relative;height:62px">'
         + colonne("sc", 3) + '</span><span class="sep">:</span><span class="v" style="position:relative;height:62px">'
         + colonne("sg", 3) + '</span><span class="ng">GPT</span></div>')
J.append(f'tl.fromTo("#score", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.8)" }}, {r(T[5][0])});')
son(T[5][0], "bouton-tech", 0.3)
SCORE = {"c": 0, "g": 0}


def point(qui, t):
    pref = "sc" if qui == "c" else "sg"
    v = SCORE[qui]
    J.append(f'tl.set("#{pref}{v}", {{ opacity: 0 }}, {r(t)});')
    J.append(f'tl.fromTo("#{pref}{v + 1}", {{ opacity: 0, scale: 2.2 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }}, {r(t)});')
    J.append(f'tl.fromTo("#score", {{ scale: 1 }}, {{ scale: 1.08, duration: 0.12, yoyo: true, repeat: 1 }}, {r(t)});')
    SCORE[qui] = v + 1
    son(t, "bonne-reponse", 0.28)


point("c", mot(5, "commence") )
# 6-8 : images
carte("c-claude-fait", '<div class="titre">Claude sait faire</div><div class="ligne" id="cf1">📊 Schémas</div>'
      '<div class="ligne" id="cf2">🖥️ Slides</div><div class="ligne" id="cf3">📱 Petites applis</div>', T[7][0], fin(7), cls="orange")
montre("#cf1", mot(7, "schémas"), "tic")
montre("#cf2", mot(7, "slides"), "tic")
montre("#cf3", mot(7, "petites"), "tic")
carte("c-img", '<div class="titre">Images ChatGPT</div><div class="tuiles"><div class="t1" id="ti1"><span>📷</span>Photo</div>'
      '<div class="t2" id="ti2"><span>🧑</span>Portrait</div><div class="t3" id="ti3"><span>🎨</span>Dessin</div></div>', mot(8, "Regarde"), fin(8), cls="vert")
pop("#ti1", mot(8, "photo"), "pop-click")
pop("#ti2", mot(8, "portrait"), "pop-click")
pop("#ti3", mot(8, "dessin"), "pop-click")
point("g", mot(8, "dessin") + 0.4)
# 10-12 : pubs / gratuit
carte("c-gratuit", '<div class="titre">ChatGPT gratuit</div><div class="ligne">💬 Messages <i>illimités</i></div>'
      '<div class="ligne" id="pb1" style="justify-content:center"><span class="pub">PUB</span></div>', T[10][0], fin(10), cls="vert")
pop("#pb1", mot(10, "pubs") - 0.1, "glitch-mini", 0.3)
carte("c-zero", '<div class="titre">Claude</div><div class="ligne gros" id="zp1" style="font-size:80px">0 pub</div>'
      '<div class="ligne petit" style="justify-content:center">sur toutes les offres</div>', T[11][0], fin(11), cls="orange")
pop("#zp1", mot(11, "aucune") , "revelation", 0.28)
point("c", mot(11, "aucune offre") + 0.3)
carte("c-lim", '<div class="titre">Claude gratuit</div><div class="ligne">⏳ Limité <b class="non">!</b></div><div class="jauge"><i id="jl1"></i></div>',
      T[12][0], fin(12), cls="orange")
J.append(f'tl.fromTo("#jl1", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.8, ease: "power2.in" }}, {mot(12, "limité")});')
son(mot(12, "limité"), "compteur", 0.22)
point("g", fin(12) - 0.15)
# 13-15 : textes longs
carte("c-rap", '<div class="titre">📄 Rapport · 20 pages</div><div class="ligne" id="rp1">✍️ Textes longs <i>Claude</i></div>', T[13][0], fin(14))
son(T[13][0] + 0.05, "papier-glisse", 0.3)
montre("#rp1", mot(14, "meilleure"), "coche")
point("c", mot(14, "réputation") + 0.3)
# 17-19 : dots / Claude Duet
carte("c-dots", '<div class="titre">ChatGPT · dots</div><div class="ligne">☁️ Ordinateur cloud <span class="etat on" id="dt1">en ligne</span></div>', mot(17, "bossent"), fin(17), cls="vert")
son(mot(17, "ordinateur"), "power-up", 0.25)
carte("c-duet", '<div class="titre">Claude Duet</div><div class="ligne">☁️ Ordinateur cloud <span class="etat on">en ligne</span></div>', T[18][0], fin(18), cls="orange")
son(mot(18, "aussi"), "power-up", 0.25)
carte("c-eu", '<div class="titre">dots en Europe</div><div class="ligne gros" id="eu1" style="font-size:72px">🇪🇺 <span class="ok">✓</span></div>'
      '<div class="ligne petit" style="justify-content:center">depuis début décembre 2026</div>', mot(19, "Europe") - 0.15, fin(19), cls="vert")
pop("#eu1", mot(19, "Europe"), "coche")
carte("c-pas", '<div class="titre">Claude Duet</div><div class="ligne" id="pa1">🇪🇺 Europe <b class="non">✗</b></div>'
      '<div class="ligne" id="pa2">🇬🇧 Royaume-Uni <b class="non">✗</b></div><div class="ligne" id="pa3">🇨🇭 Suisse <b class="non">✗</b></div>', T[21][0], fin(21), cls="orange")
montre("#pa1", mot(21, "l'Europe"), "glitch-mini", 0.25)
montre("#pa2", mot(21, "Royaume"), "glitch-mini", 0.25)
montre("#pa3", mot(21, "Suisse"), "glitch-mini", 0.25)
point("g", fin(21) - 0.1)
son(T[22][0], "swoosh-vol", 0.25)
# 24-26 : vidéo
carte("c-vid", '<div class="titre">🎬 Générer des vidéos</div><div class="ligne" id="vd1">Claude <b class="non">✗</b></div>'
      '<div class="ligne" id="vd2">ChatGPT <b class="non">✗</b></div><div class="ligne petit" id="vd3">Sora : fermé en avril 2026</div>', T[24][0], fin(26))
montre("#vd1", T[25][0], "glitch-mini", 0.25)
montre("#vd2", T[25][0] + 0.25, "glitch-mini", 0.25)
montre("#vd3", mot(26, "fermé"), "interrupteur", 0.35)
# 27 : prix
carte("c-prix", '<div class="chiffre">20 $<small>par mois · chacun</small></div>', mot(27, "Vingt"), fin(27))
son(mot(27, "Vingt"), "compteur", 0.25)
# 28-29 : le verdict de Léa
son(T[28][0] - 0.6, "riser-synth", 0.3)
carte("c-verdict", '<div class="titre" style="text-align:center">Le verdict de Léa</div><div class="deux">'
      '<div class="g"><h3>GPT</h3><p id="vg1">🎨 Images</p><p id="vg2">💬 Gratuit illimité</p><p id="vg3">🇪🇺 Assistant en Europe</p></div>'
      '<div class="c"><h3>Claude</h3><p id="vc1">💻 Code</p><p id="vc2">📄 Textes longs</p><p id="vc3">🚫 Zéro pub</p></div></div>',
      T[28][0], T[30][0] - 0.1, y=440, snd="revelation")
montre("#vg1", mot(28, "Images"), "tic")
montre("#vg2", mot(28, "gratuit"), "tic")
montre("#vg3", mot(28, "assistant"), "tic")
montre("#vc1", mot(29, "Code"), "tic")
montre("#vc2", mot(29, "textes"), "tic")
montre("#vc3", mot(29, "zéro"), "tic")
# 30 : le cri
J.append(f'tl.fromTo("#flash", {{ opacity: 0 }}, {{ opacity: 0.4, duration: 0.05 }}, {r(T[30][0])});')
J.append(f'tl.to("#flash", {{ opacity: 0, duration: 0.3 }}, {r(T[30][0] + 0.06)});')
son(T[30][0], "trailer-impact", 0.4)
# 31 : la raison
carte("c-raison", '<div class="ligne">📄 Rapports <i style="color:#FFB599">Claude Pro</i></div><div class="ligne">🆓 Le reste <i style="color:#6FF2CB">GPT gratuit</i></div>',
      T[31][0], fin(32), cls="sans-cadre")
son(mot(32, "gratuitement"), "glitch-mini", 0.3)
# 33 : stagiaire
H.append('<div class="badge" id="badge">GPT — stagiaire<small>non payé</small></div>')
J.append(f'tl.fromTo("#badge", {{ opacity: 0, scale: 2.4 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, {mot(33, "stage")});')
J.append(f'tl.to("#badge", {{ opacity: 0, duration: 0.2 }}, {r(T[34][0] + 0.4)});')
son(mot(33, "stage"), "impact-basse", 0.35)
# 34 : question finale
carte("c-q", '<div class="titre gros" style="text-align:center;margin:0">Et toi, tu prends lequel ? 💬</div>', T[34][0] + 0.3, DUREE + 1, y=520, cls="sans-cadre", snd="notif-magique")

# musique d'ambiance : Digital Clouds (Mixkit), basse et continue
AUDIO = [f'<audio id="musique" src="assets/music/digital-clouds.mp3" data-start="0" data-duration="{DUREE}" data-volume="0.16" data-track-index="2"></audio>']
for i in range(len(REP)):
    f = ICI / f"assets/voix/l{i:02d}.wav"
    if f.exists():
        a, b = T[i]
        AUDIO.append(f'<audio id="v{i:02d}" src="assets/voix/l{i:02d}.wav" data-start="{r(a)}" data-duration="{r(b - a)}" data-volume="1" data-track-index="{3 + i % 2}"></audio>')
for k, (t, nom, vol) in enumerate(sorted(SONS)):
    d = duree(ICI / f"assets/sfx/{nom}.mp3") or 1.0
    AUDIO.append(f'<audio id="s{k:03d}" src="assets/sfx/{nom}.mp3" data-start="{max(0, t)}" data-duration="{r(min(d, 2.5))}" data-volume="{vol}" data-track-index="{10 + k % 12}"></audio>')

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
