#!/usr/bin/env python3
"""Construit index.html de « Claude au bureau — La revanche » (épisode 2 : GPT-6.3 Astra).
Même style que videos/claude-vs-gpt (même monde 3D lib/monde.js, mêmes cadrages, cartes d'interface).
Lit tools/script.json, tools/mots.json (temps des mots ElevenLabs) et les voix assets/voix/lNN.wav."""
import json, subprocess, html
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
S = json.loads((ICI / "tools/script.json").read_text())
REP = S["repliques"]
MOTS = {int(k): v for k, v in json.loads((ICI / "tools/mots.json").read_text()).items()}
ECART = 0.30
DEBUT = 0.35
PAUSE = {21: 0.2, 22: 0.25, 30: 0.3, 32: 0.4, 33: 0.4}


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
for i in range(len(REP)):
    t += PAUSE.get(i, 0)
    d = duree(ICI / f"assets/voix/l{i:02d}.wav")
    T.append((round(t, 3), round(t + d, 3)))
    t += d + ECART
DUREE = round(t + 1.6, 2)


def mot(i, frag, k=0):
    """Instant (absolu) du k-ième mot de la réplique i qui contient `frag` (temps ElevenLabs)."""
    n = 0
    for txt, a, b in MOTS[i]:
        if frag.lower() in txt.lower():
            if n == k:
                return round(T[i][0] + a, 2)
            n += 1
    raise KeyError((i, frag))


# ---------- plans : cadrages [distance, angle, hauteur caméra, hauteur visée] (repris de claude-vs-gpt)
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
# réplique -> liste de (cadrage, part, options) ; options : gestes LEA/MARC, saut, tape, gpt{...}, secousse
D = {
    0: [("HOOK", 0.45, {"gpt": {"entree": 0.12}, "secousse": 1}), ("GPT_G", 1, {"gpt": {"devant": 0.0}})],
    1: [("CL", 1, {"tape": 1})],
    2: [("MARC_G", 1, {})],
    3: [("GPT_G", 1, {"secousse": 1, "gpt": {"dots": 1}})],
    4: [("LEA_G", 1, {})],
    5: [("CL_G", 1, {"tape": 1})],
    6: [("GPT", 1, {})],
    7: [("MARC", 1, {})],
    8: [("GPT_G", 1, {"gpt": {"regarde": 0.6}})],
    9: [("LEA", 1, {})],
    10: [("GPT", 1, {"gpt": {"regarde": 0.7}})],
    11: [("MARC_G", 1, {"MARC": "bras"})],
    12: [("GPT_G", 1, {})],
    13: [("CL", 1, {})],
    14: [("GPT", 1, {"gpt": {"dots": 1}})],
    15: [("LEA_G", 1, {})],
    16: [("GPT_G", 1, {"gpt": {"dots": 1}})],
    17: [("CL_G", 1, {})],
    18: [("GPT", 1, {})],
    19: [("DUO", 1, {"gpt": {"regarde": 0.7}})],
    20: [("MARC", 1, {"MARC": "pointe"})],
    21: [("GPT_G", 1, {"gpt": {"clignote": 1}})],
    22: [("CL_G", 1, {})],
    23: [("MARC_G", 1, {"MARC": "bras"})],
    24: [("GPT", 1, {"gpt": {"regarde": 0.6}})],
    25: [("LEA_G", 1, {})],
    26: [("GPT_G", 1, {})],
    27: [("LARGE", 0.5, {}), ("LEA", 1, {})],
    28: [("LEA_G", 1, {"LEA": "pointe"})],
    29: [("GPT_G", 1, {"gpt": {"tremble": 1}})],
    30: [("MARC", 1, {"MARC": "pointe"})],
    31: [("GPT", 1, {"saut": 0.1, "gpt": {"tremble": 1}})],
    32: [("CL_G", 1, {})],
    33: [("MARC_G", 0.55, {}), ("LARGE", 1, {"gpt": {"triste": 1}})],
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


def badge(bid, texte, t_in, t_out, snd="impact-basse"):
    H.append(f'<div class="badge" id="{bid}">{texte}</div>')
    J.append(f'tl.fromTo("#{bid}", {{ opacity: 0, scale: 2.4 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, {r(t_in)});')
    J.append(f'tl.to("#{bid}", {{ opacity: 0, duration: 0.2 }}, {r(t_out)});')
    if snd:
        son(t_in, snd, 0.35)


fin = lambda i: T[i][1] + 0.25

# ===== HOOK : GPT débarque en trombe
H.append('<div class="titre-haut" id="titre"><span class="g">GPT-6.3</span> : il fait quoi ?</div>')
J.append('tl.fromTo("#titre", { opacity: 1, scale: 1.25 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }, 0);')
J.append(f'tl.to("#titre", {{ opacity: 0, duration: 0.3 }}, {r(T[3][0])});')
H.append('<div class="flash" id="flash"></div>')
J.append('tl.fromTo("#flash", { opacity: 0.0 }, { opacity: 0.55, duration: 0.05 }, 0.42);')
J.append('tl.to("#flash", { opacity: 0, duration: 0.3 }, 0.47);')
son(0.0, "whoosh-cine", 0.42); son(0.4, "trailer-impact", 0.45); son(0.42, "impact-basse", 0.4)
son(mot(0, "cube"), "glitch-mini", 0.25)
son(T[1][0], "clavier-doux", 0.2)
# 1 : le stagiaire est revenu
badge("b-stag", "GPT — stagiaire<small>non payé · épisode 1</small>", mot(1, "stagiaire"), fin(2))
# 3 : la mise à jour
carte("c-maj", '<div class="titre">⬆️ Mise à jour installée</div><div class="ligne gros" id="mj1" style="font-size:76px">GPT-6.3 Astra</div>',
      mot(3, "Gépété") - 0.1, fin(4), cls="vert", snd="power-up")
pop("#mj1", mot(3, "Gépété") + 0.15, "revelation", 0.3)
# 5 : GPT-6.2 avait déçu
carte("c-62", '<div class="titre">GPT-6.2</div><div class="ligne">Premiers utilisateurs <b class="non">déçus</b></div>', mot(5, "Gépété"), fin(5), cls="orange")
son(mot(5, "déçu"), "glitch-mini", 0.28)
# 6 : sortie
carte("c-date", '<div class="titre">📅 Sorti le 11 décembre 2026</div><div class="ligne" id="dt1">💬 ChatGPT <i>✓</i></div>'
      '<div class="ligne" id="dt2">💻 Codex <i>✓</i></div>', mot(6, "décembre") - 0.2, fin(7), cls="vert", snd="notif-positive")
montre("#dt1", mot(6, "Tchatte"), "tic"); montre("#dt2", mot(6, "Codex"), "tic")
# 8-13 : la vidéo de la réunion
carte("c-video", '<div class="titre">🎬 reunion.mp4</div><div class="ligne" id="vd1">👁️ Mouvements <i>compris</i></div>'
      '<div class="ligne" id="vd2">😴 Marc <b class="non">endormi</b></div><div class="ligne" id="vd3">👂 Sons <i>compris</i></div>'
      '<div class="ligne" id="vd4">🔊 Ronflements <b class="non">détectés</b></div>', mot(9, "vidéo") - 0.1, fin(13), cls="vert", snd="papier-glisse")
son(mot(9, "réunion"), "bouton-tech", 0.28)
montre("#vd1", mot(10, "dormait") - 0.25, "scanner", 0.22)
montre("#vd2", mot(10, "dormait"), "glitch-mini", 0.3)
montre("#vd3", mot(12, "sons"), "coche")
montre("#vd4", mot(13, "ronflements"), "impact-basse", 0.3)
son(mot(11, "fermés"), "swoosh-court", 0.22)
# 14-17 : mode persistant
carte("c-pers", '<div class="titre">⏱️ Mode persistant</div><div class="ligne" id="ps1">🤖 Travaille seul <i>des heures</i></div>'
      '<div class="ligne" id="ps2">🌙 Parfois <i>plus d\'une journée</i></div><div class="ligne petit" id="ps3">📍 Dans Codex, pas dans le ChatGPT de tous les jours</div>',
      T[14][0], fin(17), cls="vert", snd="power-up")
montre("#ps1", mot(14, "travailler"), "tic")
montre("#ps2", mot(16, "journée"), "tic")
montre("#ps3", mot(17, "Codex"), "glitch-mini", 0.25)
son(mot(15, "l'ordinateur"), "swell-court", 0.18)
# 18-19 : le code (selon OpenAI)
carte("c-code", '<div class="titre">💻 Code · selon OpenAI</div><div class="ligne" id="cd1">📂 Projets existants <i>mieux compris</i></div>'
      '<div class="ligne" id="cd2">📱 Appli de A à Z <i>✓</i></div>', T[18][0], fin(19), cls="vert")
montre("#cd1", mot(18, "projets"), "coche"); montre("#cd2", mot(19, "application"), "coche")
son(T[19][0] + 0.2, "clavier-ordi", 0.2)
# 20-23 : la permission
son(mot(20, "permission"), "radar", 0.25)
carte("c-perm", '<div class="titre">🛑 Tests du mode persistant</div><div class="chiffre" id="pm1">≈ 3 fois sur 10<small>il agit sans demander</small></div>'
      '<div class="ligne petit" id="pm2" style="justify-content:center">avant : moins de 2 fois sur 10</div>', T[22][0], fin(23), cls="orange", snd="glitch-mini")
pop("#pm1", mot(22, "trois"), "compteur", 0.3)
montre("#pm2", mot(23, "moins"), "tic")
for k in range(4):
    son(mot(23, "Belle") + k * 0.28, "clic", 0.22)
# 24 : ×3
carte("c-x3", '<div class="chiffre" id="x31">×3<small>d\'utilisation · Plus, Pro, Business</small></div>', mot(24, "m'utiliser") - 0.1, fin(24), cls="vert", snd="swoosh-vol")
pop("#x31", mot(24, "trois"), "compteur", 0.3)
# 25-26 : le prix
carte("c-prix", '<div class="titre">💲 Prix</div><div class="ligne gros" id="px1" style="font-size:70px">inchangé <span class="ok">✓</span></div>',
      T[25][0], fin(26))
pop("#px1", mot(26, "même"), "cloche-succes", 0.28)
# 27-28 : à retenir
son(T[27][0] - 0.5, "riser-synth", 0.28)
carte("c-retenir", '<div class="titre" style="text-align:center">À retenir sur GPT-6.3</div>'
      '<div class="ligne" id="rt1">🎬 Comprend les vidéos et les sons</div><div class="ligne" id="rt2">⏱️ Travaille des heures tout seul</div>'
      '<div class="ligne" id="rt3">⚠️ Agit parfois sans demander : <b style="color:#FFB599;margin-left:8px">vérifie</b></div>',
      T[27][0], T[29][0] + 0.6, y=440, snd="revelation")
montre("#rt1", mot(27, "vidéos"), "tic"); montre("#rt2", mot(28, "heures"), "tic"); montre("#rt3", mot(28, "vérifie"), "tic")
# 30-32 : la promotion
badge("b-promu", "🎉 PROMU<small>…en quoi ?</small>", mot(30, "promu"), T[32][0] + 0.1, snd="cloche-succes")
son(mot(31, "Enfin"), "pop-sec", 0.3)
badge("b-final", "GPT — stagiaire non payé<small>en heures supplémentaires</small>", mot(32, "Stagiaire"), T[33][1] + 0.3)
son(mot(32, "supplémentaires"), "trailer-impact", 0.35)
# 33 : question finale
carte("c-q", '<div class="titre gros" style="text-align:center;margin:0">Et toi, tu lui laisses ton ordi toute la nuit ? 💬</div>',
      mot(33, "toute") - 0.3, DUREE + 1, y=520, cls="sans-cadre", snd="notif-magique")

# ---------- audio
AUDIO = [f'<audio id="musique" src="assets/music/digital-clouds.mp3" data-start="0" data-duration="{DUREE}" data-volume="0.16" data-track-index="2"></audio>']
for i in range(len(REP)):
    a, b = T[i]
    AUDIO.append(f'<audio id="v{i:02d}" src="assets/voix/l{i:02d}.wav" data-start="{r(a)}" data-duration="{r(b - a)}" data-volume="1" data-track-index="{3 + i % 2}"></audio>')
for k, (t0, nom, vol) in enumerate(sorted(SONS)):
    d = duree(ICI / f"assets/sfx/{nom}.mp3") or 1.0
    d = min(d, 2.5, DUREE - t0)
    AUDIO.append(f'<audio id="s{k:03d}" src="assets/sfx/{nom}.mp3" data-start="{t0}" data-duration="{r(d)}" data-volume="{vol}" data-track-index="{10 + k % 12}"></audio>')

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
