#!/usr/bin/env python3
"""Construit index.html de « Claude Duet » (sketch 3D vertical façon « Claude au bureau »).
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


# ---------- plans (un ou deux par réplique) : cadrages [distance, angle, hauteur caméra, hauteur visée]
C = {
    "LEA_CH": dict(lieu="chambre", cible="LEA", c0=[3.5, 0.15, 1.45, 1.6], c1=[3.1, 0.1, 1.45, 1.6]),
    "LEA_CH_G": dict(lieu="chambre", cible="LEA", c0=[2.5, 0.35, 1.55, 1.68], c1=[2.2, 0.3, 1.55, 1.68]),
    "CL_CH": dict(lieu="chambre", cible="CLAUDE", c0=[2.7, 0.1, 1.15, 1.2], c1=[2.35, 0.05, 1.12, 1.2]),
    "LARGE_CH": dict(lieu="chambre", cible="LEA", c0=[5.4, -0.05, 2.0, 1.25], c1=[4.8, 0.02, 1.9, 1.25], vz=-0.4),
    "LARGE_B": dict(lieu="bureau", cible="CLAUDE", c0=[7.8, 0.0, 2.0, 1.5], c1=[7.0, 0.06, 1.95, 1.5]),
    "MARC": dict(lieu="bureau", cible="MARC", c0=[3.6, 0.35, 1.8, 1.95], c1=[3.2, 0.3, 1.8, 1.95]),
    "MARC_G": dict(lieu="bureau", cible="MARC", c0=[2.7, -0.25, 1.95, 2.08], c1=[2.4, -0.2, 1.95, 2.08]),
    "LEA_B": dict(lieu="bureau", cible="LEA", c0=[3.5, -0.35, 1.75, 1.85], c1=[3.1, -0.3, 1.75, 1.85]),
    "LEA_B_G": dict(lieu="bureau", cible="LEA", c0=[2.6, -0.4, 1.85, 1.98], c1=[2.3, -0.35, 1.85, 1.98]),
    "CL_B": dict(lieu="bureau", cible="CLAUDE", c0=[3.1, 0.0, 1.6, 1.62], c1=[2.7, 0.08, 1.58, 1.62]),
    "CL_B2": dict(lieu="bureau", cible="CLAUDE", c0=[3.3, -0.45, 1.65, 1.62], c1=[2.9, -0.38, 1.62, 1.62]),
    "DUO_B": dict(lieu="bureau", cible="CLAUDE", c0=[5.4, 0.35, 1.95, 1.62], c1=[4.8, 0.28, 1.9, 1.62]),
}
# réplique -> liste de (cadrage, part de la réplique, geste/saut)
DECOUPE = {
    0: [("LARGE_CH", 0.35, {}), ("LEA_CH_G", 1, {})],
    1: [("CL_CH", 1, {})],
    2: [("LEA_CH", 1, {})],
    3: [("CL_CH", 1, {"saut": 0.15})],
    4: [("LEA_CH_G", 1, {})],
    5: [("CL_CH", 0.5, {}), ("LARGE_CH", 1, {})],
    6: [("LARGE_B", 0.4, {}), ("MARC", 1, {})],
    7: [("LEA_B", 1, {})],
    8: [("CL_B", 1, {"saut": 0.05})],
    9: [("MARC_G", 1, {})],
    10: [("CL_B2", 0.55, {}), ("DUO_B", 1, {})],
    11: [("MARC", 1, {"MARC": "pointe"})],
    12: [("CL_B", 1, {})],
    13: [("MARC_G", 1, {})],
    14: [("CL_B2", 1, {})],
    15: [("LEA_B_G", 1, {})],
    16: [("CL_B", 0.5, {}), ("DUO_B", 1, {})],
    17: [("MARC", 1, {"MARC": "bras"})],
    18: [("CL_B2", 1, {})],
    19: [("LEA_B", 1, {})],
    20: [("CL_B", 0.55, {"saut": 0.6}), ("LARGE_B", 1, {})],
}
PLANS = []
for i, (qui, _) in enumerate(REP):
    a, b = T[i]
    fin_rep = T[i + 1][0] if i + 1 < len(T) else DUREE
    x = a if i else 0.0
    for nom, part, opt in DECOUPE[i]:
        y = round(a + (b - a) * part, 2) if part < 1 else round(fin_rep, 2)
        p = dict(C[nom]); p.update(t0=round(x, 2), t1=y, parle=qui)
        g = {k: v for k, v in opt.items() if k in ("LEA", "MARC")}
        if g:
            p["gestes"] = g
        if "saut" in opt:
            p["saut"] = round(a + opt["saut"] * (b - a), 2)
        PLANS.append(p)
        x = y

# ---------- sous-titres, cartes, bruitages
H = []   # html des calques
J = []   # tweens gsap
SONS = []


def son(t, nom, vol=0.3):
    SONS.append((round(t, 2), nom, vol))


def r(x):
    return round(x, 2)


for i, (qui, txt) in enumerate(REP):
    a, b = T[i]
    H.append(f'<div class="st" id="st{i}"><span>{html.escape(txt)}</span></div>')
    J.append(f'tl.fromTo("#st{i}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.18, ease: "power2.out" }}, {r(a)});')
    J.append(f'tl.to("#st{i}", {{ opacity: 0, duration: 0.12 }}, {r(b + 0.12)});')

# changement de plan : petit souffle
for p in PLANS[1:]:
    son(p["t0"] - 0.05, "souffle-air", 0.12)
lieu_b = next(p["t0"] for p in PLANS if p["lieu"] == "bureau")
son(lieu_b - 0.25, "whoosh-cine", 0.32)


def carte(cid, contenu, t_in, t_out, y=470, cls=""):
    H.append(f'<div class="carte {cls}" id="{cid}" style="top: {y}px">{contenu}</div>')
    J.append(f'tl.fromTo("#{cid}", {{ opacity: 0, y: 40, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(1.6)" }}, {r(t_in)});')
    J.append(f'tl.to("#{cid}", {{ opacity: 0, y: -20, scale: 0.97, duration: 0.25, ease: "power2.in" }}, {r(t_out)});')
    son(t_in, "pop-bulle", 0.28)


def montre(sel, t, nom="coche", vol=0.3, dy=16):
    J.append(f'tl.fromTo("{sel}", {{ opacity: 0, y: {dy} }}, {{ opacity: 1, y: 0, duration: 0.25, ease: "power3.out" }}, {r(t)});')
    if nom:
        son(t, nom, vol)


fin = lambda i: T[i][1] + 0.25

# 0 : notification
carte("c-notif", '<div class="notif"><div class="ico">✳</div><div><div class="n1">Claude Duet <span>· 06:00</span></div>'
      '<div class="n2">Ton point du matin est prêt ☀️</div></div></div>', 0.05, T[1][0] - 0.1, y=430, cls="sans-cadre")
son(0.05, "notif-positive", 0.4)
# 1 : point du matin
carte("c-point", '<div class="titre">Point du matin · 06:00</div><div class="ligne" id="pt1"><b class="pastille rouge">3</b> urgences</div>'
      '<div class="ligne" id="pt2"><b class="pastille">1</b> conflit d\'agenda</div>', T[1][0], fin(2))
montre("#pt1", mot(1, "Trois"), "tic")
montre("#pt2", mot(1, "un conflit"), "tic")
# 5 : Claude Duet surveille
carte("c-duet", '<div class="titre gros">Claude Duet</div><div class="ligne" id="du1">✉️ Mails <i>✓</i></div>'
      '<div class="ligne" id="du2">📅 Agenda <i>✓</i></div><div class="ligne" id="du3">💬 Discussions <i>✓</i></div>', mot(5, "Claude Duet") - 0.1, fin(5))
montre("#du1", mot(5, "mails"))
montre("#du2", mot(5, "agenda"))
montre("#du3", mot(5, "discussions"))
# 8 : message non tagué + brouillon
carte("c-chat", '<div class="titre"># projet-client</div><div class="msg">« On attend votre réponse avant midi. »<em>Léa non taguée</em></div>'
      '<div class="ligne" id="ch1">✍️ Réponse prête <b class="bouton" id="ch2">Valider</b></div>', T[8][0], fin(8))
montre("#ch1", mot(8, "Ta réponse"), "scintille", 0.25)
J.append(f'tl.fromTo("#ch2", {{ scale: 1 }}, {{ scale: 1.12, duration: 0.18, yoyo: true, repeat: 1 }}, {mot(8, "valider")});')
son(mot(8, "valider"), "clic", 0.3)
# 10 : ordinateur cloud
carte("c-cloud", '<div class="ligne gris" id="cd1">💻 Ton ordi <span class="etat off">éteint</span></div>'
      '<div class="ligne" id="cd2">☁️ Ordinateur de Claude <span class="etat on">en ligne</span></div>', mot(10, "J'ai") , fin(10))
montre("#cd2", mot(10, "dans le cloud"), "power-up", 0.25)
J.append(f'tl.fromTo(".etat.on", {{ boxShadow: "0 0 0px #2FD07A" }}, {{ boxShadow: "0 0 26px #2FD07A", duration: 0.6, yoyo: true, repeat: 3 }}, {mot(10, "Je bosse")});')
# 12 : paiement
carte("c-pay", '<div class="titre">Payer le fournisseur ?</div><div class="ligne">⏳ En attente de ton accord</div>'
      '<div class="boutons"><b class="bouton gris">Refuser</b><b class="bouton" id="py1">Valider</b></div>', mot(12, "Pour payer") - 0.15, fin(12))
son(mot(12, "Non"), "glitch-mini", 0.25)
# 14 : mots de passe
carte("c-mdp", '<div class="titre">🔒 Mots de passe</div><div class="ligne mono">••••••••••</div>'
      '<div class="ligne" id="md1">Jamais vus par Claude</div>', T[14][0], fin(14))
montre("#md1", mot(14, "jamais"), "deverrouille", 0.25)
# 16 : abonnement
carte("c-plan", '<div class="puces"><b>Pro</b><b>Max</b><b>Ultra</b><b>Team</b></div>'
      '<div class="ligne petit" id="pl1">Limites partagées avec Claude</div><div class="jauge"><i id="pl2"></i></div>', T[16][0], fin(16))
montre("#pl1", mot(16, "Mais"), "tic")
J.append(f'tl.fromTo("#pl2", {{ scaleX: 0 }}, {{ scaleX: 0.62, duration: 0.9, ease: "power2.out" }}, {mot(16, "ça prend")});')
son(mot(16, "ça prend"), "compteur", 0.22)
# 18 : disponibilité
carte("c-pays", '<div class="ligne" id="py-a">🌍 150+ pays <i>✓</i></div><div class="ligne gris" id="py-b">🇪🇺 Europe · Royaume-Uni · Suisse<br><span class="etat att">bientôt</span></div>',
      T[18][0], fin(18))
montre("#py-a", T[18][0] + 0.1, "coche")
montre("#py-b", mot(18, "L'Europe"), "tic")
# 20 : chute
carte("c-vol", '<div class="titre">✈️ Vol avancé</div><div class="ligne mono gros" id="vo1">⏰ 05:30</div>', mot(20, "Ton vol"), DUREE + 1, y=470)
montre("#vo1", mot(20, "Ton vol") + 0.25, "notif-magique", 0.3)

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
