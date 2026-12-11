#!/usr/bin/env python3
"""Pub verticale (1080×1920, ≈ 86 s) du nouveau site de l'AE-FPA : https://aefpa-site.pages.dev/
Voix off ElevenLabs « Gabriel » + musique Mixkit « Thunder » (prise à 12,6 s), textes qui claquent sur les temps, vraies captures du site
filmées en version téléphone (tools/capture.cjs), les 13 membres du bureau 2026–2027.
Grille : b(n) = temps n de la musique dans la vidéo. Hook b0–b12, 1er drop b12, cassure b44–b72, silence b72–b78, 2e drop b78, fin b128."""
import json, subprocess, html
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
M = json.loads((ICI / "assets/music/temps.json").read_text())
P, PH, OFF = M["periode"], M["phase"], M["offset"]


def b(n):
    return round(PH + P * (20 + n) - OFF, 3)


DUREE = round(b(138), 2)
MEMBRES = json.loads((ICI / "assets/membres.json").read_text())
H, J, SONS, MEDIAS, VOLETS = [], [], [], [], []
PISTE = [20]


def r(x):
    return round(x, 3)


def j(s):
    J.append(s)


def son(t, nom, vol=0.35):
    SONS.append((r(t), nom, vol))


def duree(f):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                    capture_output=True, text=True).stdout)
    except ValueError:
        return 1.0


def video(vid, clip, t0, t1, m0, cls=""):
    PISTE[0] = 20 + (PISTE[0] - 19) % 6
    return (f'<video id="{vid}" class="{cls}" src="assets/captures/{clip}.mp4" data-start="{r(t0)}" data-duration="{r(t1 - t0)}" '
            f'data-media-start="{r(m0)}" data-track-index="{PISTE[0]}" muted playsinline></video>')


# ------------------------------------------------------------------ briques de motion design
def montre(sel, t, d=0.0001):
    j(f'tl.set("{sel}", {{ opacity: 1 }}, {r(t)});')


def cache(sel, t):
    j(f'tl.set("{sel}", {{ opacity: 0 }}, {r(t)});')


def flash(t, force=0.9):
    j(f'tl.fromTo("#flash", {{ opacity: {force} }}, {{ opacity: 0, duration: 0.35, ease: "power2.out", immediateRender: false }}, {r(t)});')


def secousse(sel, t, a=22):
    j(f'tl.fromTo("{sel}", {{ x: -{a} }}, {{ x: 0, duration: 0.32, ease: "elastic.out(1.2, 0.3)", immediateRender: false }}, {r(t)});')


def slam(i, contenu, t0, t1, y, taille=200, entree="zoom", sortie=True, respire=True):
    """gros texte Anton qui claque (zoom, chute, gauche/droite, masque)"""
    H.append(f'<div class="mot" id="{i}" style="top:{y}px;font-size:{taille}px">{contenu}</div>')
    dep = {"zoom": "scale: 2.6, filter: 'blur(18px)'", "chute": "y: -260, rotation: -6, filter: 'blur(10px)'",
           "gauche": "x: -900, skewX: 20", "droite": "x: 900, skewX: -20", "bas": "y: 200, rotationX: -80"}[entree]
    j(f'tl.fromTo("#{i}", {{ opacity: 0, {dep} }}, {{ opacity: 1, scale: 1, x: 0, y: 0, rotation: 0, skewX: 0, rotationX: 0, filter: "blur(0px)", '
      f'duration: 0.26, ease: "power4.out", immediateRender: false }}, {r(t0)});')
    if respire and t1 - t0 > 0.5:
        j(f'tl.to("#{i}", {{ scale: 1.06, duration: {r(t1 - t0 - 0.42)}, ease: "none" }}, {r(t0 + 0.27)});')
    if sortie:
        j(f'tl.to("#{i}", {{ opacity: 0, scale: 1.25, filter: "blur(12px)", duration: 0.14, ease: "power2.in" }}, {r(t1 - 0.14)});')


def mots(i, liste, temps, t1, y, taille=150, cls=""):
    """une ligne dont les mots arrivent un par un (sur les temps donnés)"""
    spans = " ".join(f'<span class="w" id="{i}-{k}">{m}</span>' for k, m in enumerate(liste))
    H.append(f'<div class="mot {cls}" id="{i}" style="top:{y}px;font-size:{taille}px">{spans}</div>')
    montre(f"#{i}", temps[0])
    for k, t in enumerate(temps):
        j(f'tl.fromTo("#{i}-{k}", {{ opacity: 0, y: 90, rotationX: -70 }}, {{ opacity: 1, y: 0, rotationX: 0, duration: 0.3, ease: "back.out(2)", immediateRender: false }}, {r(t)});')
    j(f'tl.to("#{i}", {{ opacity: 0, y: -40, duration: 0.16, ease: "power2.in" }}, {r(t1 - 0.16)});')


def sous(i, texte, t0, t1, y):
    H.append(f'<div class="sous" id="{i}" style="top:{y}px">{texte}</div>')
    j(f'tl.fromTo("#{i}", {{ opacity: 0, scaleX: 1.5 }}, {{ opacity: 1, scaleX: 1, duration: 0.5, ease: "power3.out", immediateRender: false }}, {r(t0)});')
    j(f'tl.to("#{i}", {{ opacity: 0, duration: 0.15 }}, {r(t1 - 0.15)});')


def plein_img(i, src, t0, t1, zoom=(1.28, 1.05), pan=(0, 0), filtre=True):
    H.append(f'<div class="plein" id="{i}"><img src="{src}">' + ('<div class="bleu"></div><div class="teinte"></div>' if filtre else '') + '</div>')
    montre(f"#{i}", t0)
    j(f'tl.fromTo("#{i} img", {{ scale: {zoom[0]}, x: {pan[0]} }}, {{ scale: {zoom[1]}, x: {pan[1]}, duration: {r(t1 - t0)}, ease: "power2.out", immediateRender: false }}, {r(t0)});')
    cache(f"#{i}", t1)


def telephone(i, clip, t0, t1, m0, y=700, entree="bas", rot=(-14, 10), echelle=(1, 1.08)):
    """le site dans un téléphone qui bouge en 3D (jamais immobile)"""
    H.append(f'<div class="tel" id="{i}" style="top:{y}px"><div class="ecran">{video(i + "-v", clip, t0, t1, m0)}'
             f'<div class="reflet"></div></div><div class="encoche"></div></div>')
    dep = {"bas": "y: 1300, rotationX: 40, rotationY: 0", "gauche": "x: -1100, rotationY: 60", "droite": "x: 1100, rotationY: -60",
           "zoom": "scale: 0.3, rotationZ: -25", "face": "scale: 1.8"}[entree]
    j(f'tl.fromTo("#{i}", {{ opacity: 1, {dep} }}, {{ x: 0, y: 0, rotationX: 0, rotationZ: 0, scale: {echelle[0]}, duration: 0.45, ease: "power4.out", immediateRender: false }}, {r(t0)});')
    j(f'tl.fromTo("#{i}", {{ rotationY: {rot[0]} }}, {{ rotationY: {rot[1]}, duration: {r(t1 - t0)}, ease: "sine.inOut", immediateRender: false }}, {r(t0)});')
    j(f'tl.to("#{i}", {{ scale: {echelle[1]}, duration: {r(t1 - t0 - 0.46)}, ease: "sine.inOut" }}, {r(t0 + 0.46)});')
    j(f'tl.to("#{i}", {{ opacity: 0, duration: 0.01 }}, {r(t1)});')


def puces(i, liste, temps, t1, y):
    s = "".join(f'<span class="puce" id="{i}-{k}">{m}</span>' for k, m in enumerate(liste))
    H.append(f'<div class="puces" id="{i}" style="top:{y}px">{s}</div>')
    for k, t in enumerate(temps):
        j(f'tl.fromTo("#{i}-{k}", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.5)", immediateRender: false }}, {r(t)});')
        son(t, "pop-click", 0.3)
    j(f'tl.to("#{i}", {{ opacity: 0, duration: 0.15 }}, {r(t1 - 0.15)});')


def transition(t, nom="swoosh-vitesse", vol=0.38):
    son(t - 0.12, nom, vol)
    VOLETS.append(t)
    j(f'tl.fromTo("#cam", {{ filter: "blur(14px)" }}, {{ filter: "blur(0px)", duration: 0.25, ease: "power2.out", immediateRender: false }}, {r(t)});')


# ------------------------------------------------------------------ décor + caméra qui respire tout le temps
H.append('<div id="fond"></div><div id="grille"></div><div class="halo" id="h1"></div><div class="halo" id="h2"></div>')
j(f'tl.fromTo("#grille", {{ backgroundPosition: "0px 0px" }}, {{ backgroundPosition: "0px 2400px", duration: {DUREE}, ease: "none" }}, 0);')
j(f'tl.fromTo("#h1", {{ x: 0, y: 0 }}, {{ x: 500, y: 700, duration: {DUREE}, ease: "sine.inOut" }}, 0);')
j(f'tl.fromTo("#h2", {{ x: 0, y: 0 }}, {{ x: -420, y: -900, duration: {DUREE}, ease: "sine.inOut" }}, 0);')
# particules qui montent et anneaux qui tournent, tout le long
import random
random.seed(7)
for k in range(26):
    x, y0, taille = random.randint(20, 1060), random.randint(0, 1920), random.choice([8, 10, 14, 18])
    per = random.uniform(7, 13)
    H.append(f'<div class="part" id="pa{k}" style="left:{x}px;top:{y0}px;width:{taille}px;height:{taille}px;opacity:{random.uniform(.25, .7):.2f}"></div>')
    j(f'tl.fromTo("#pa{k}", {{ y: 0 }}, {{ y: -2100, duration: {r(per)}, ease: "none", repeat: {int(DUREE / per) + 1}, immediateRender: false }}, {r(-random.uniform(0, per) if False else 0)});')
for k, (d, sens) in enumerate([(1500, 1), (1050, -1)]):
    H.append(f'<div class="anneau" id="an{k}" style="width:{d}px;height:{d}px;margin:-{d // 2}px 0 0 -{d // 2}px"></div>')
    j(f'tl.fromTo("#an{k}", {{ rotation: 0 }}, {{ rotation: {sens * 200}, duration: {DUREE}, ease: "none" }}, 0);')
# respiration caméra : zoom 6–8 % et légère rotation, plan par plan
CAM = [0, 12, 16, 24, 28, 36, 40, 44, 50, 56, 66, 72, 78, 82, 86, 106, 114, 118, 122, 128, 131, 137]
for k in range(len(CAM) - 1):
    a, z = b(CAM[k]), b(CAM[k + 1])
    sgn = 1 if k % 2 else -1
    j(f'tl.fromTo("#cam", {{ scale: 1, rotation: {0.6 * sgn}, x: {-30 * sgn} }}, {{ scale: 1.07, rotation: {-0.6 * sgn}, x: {30 * sgn}, duration: {r(z - a)}, ease: "sine.inOut", immediateRender: false }}, {r(a)});')

# ================================================================== 1. HOOK (b0–b12) : une vraie image par temps + un mot
HOOK = [("TOUTE", "img/accueil-01.jpg"), ("LA FILIÈRE", "img/journal-15.jpg"), ("<span class='c'>ACTUARIAT</span>", "img/accueil-04.jpg"),
        ("LES COURS", "img/formation-09.jpg"), ("LE BUREAU", "membres/m01.jpg"), ("LE JOURNAL", "img/journal-14.jpg"),
        ("LES DOCS", "img/bibliotheque-26.jpg"), ("LA VIE ÉTUDIANTE", "img/journal-19.jpg"), ("L'ÉQUIPE", "membres/m03.jpg"),
        ("LES IDÉES", "img/accueil-07.jpg"), ("EN UN SEUL", "img/journal-17.jpg")]
for k, (m, src) in enumerate(HOOK):
    t0, t1 = b(k) if k else 0, b(k + 1)
    plein_img(f"hk{k}", f"assets/{src}", t0, t1, zoom=(1.35, 1.08), pan=(-40 if k % 2 else 40, 0))
    slam(f"hm{k}", m, t0, t1, 820, 190 if len(m) < 12 else 150, entree=["zoom", "chute", "gauche", "droite", "bas"][k % 5])
    son(t0, "impact-basse" if k % 2 == 0 else "flashs-photo", 0.42 if k % 2 == 0 else 0.3)
    son(t0, "swoosh-court", 0.22)
    if k:
        flash(t0, 0.35)
H.append('<div class="noir" id="noir0"></div>')
montre("#noir0", b(11)); cache("#noir0", b(12))
slam("hm11", "<span class='boite'>ENDROIT.</span>", b(11), b(12), 820, 210, "zoom")
son(b(10), "riser-trailer", 0.45)

# ================================================================== 2. 1er DROP (b12–b44)
H.append('<div class="rayons" id="rayons"></div>')
j(f'tl.fromTo("#rayons", {{ opacity: 0, rotation: 0 }}, {{ opacity: 1, rotation: 40, duration: {r(b(16) - b(12))}, ease: "none", immediateRender: false }}, {b(12)});')
cache("#rayons", b(16))
H.append('<img class="logo" id="logo1" src="assets/img/logo.png" style="top:640px">')
j(f'tl.fromTo("#logo1", {{ opacity: 0, scale: 3, rotation: -30 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.4, ease: "back.out(1.6)", immediateRender: false }}, {b(12)});')
j(f'tl.to("#logo1", {{ scale: 1.08, duration: {r(b(16) - b(12) - 0.6)}, ease: "none" }}, {r(b(12) + 0.41)});')
j(f'tl.to("#logo1", {{ opacity: 0, scale: 0.2, duration: 0.18, ease: "power3.in" }}, {r(b(16) - 0.18)});')
flash(b(12), 1)
secousse("#sec", b(12), 30)
son(b(12), "impact-futur", 0.5); son(b(12), "zoom-impact", 0.35)
slam("d1a", "LE NOUVEAU SITE", b(12), b(16), 300, 140, "chute")
slam("d1b", "DE L'<span class='c'>AE–FPA</span>", b(13), b(16), 1240, 150, "bas")
sous("d1c", "est en ligne", b(14), b(16), 1440)
son(b(13), "swoosh-accent", 0.3); son(b(14), "scintille", 0.3)

# accueil dans le téléphone
transition(b(16))
telephone("t1", "c01-accueil", b(16), b(24), 0.3, y=700, entree="bas")
mots("a1", ["L'ACTUARIAT", "<span class='c'>À L'UFHB.</span>"], [b(16) + 0.1, b(17)], b(20), 230, 130)
mots("a2", ["L'ACCUEIL", "<span class='vide'>EN</span>", "UN", "COUP", "D'ŒIL"], [b(20), b(20.5), b(21), b(21.5), b(22)], b(24), 230, 110)
son(b(16), "swoosh-monte", 0.35); son(b(20), "swoosh-court", 0.25)

# menu : 9 pages
transition(b(24), "zoom-swipe")
telephone("t2", "c02-menu", b(24), b(28), 0.45, y=700, entree="zoom", rot=(12, -8))
mots("a3", ["<span class='boite'>9</span>", "PAGES."], [b(25), b(25.5)], b(28), 260, 200)
son(b(24) + 0.75, "pop-click", 0.4); son(b(25), "impact-tambour", 0.4)

# rafale des pages : un temps = une page
PAGES = [("UNIVERSITÉ", "universite"), ("FORMATION", "formation"), ("PARCOURS", "parcours"), ("ÉQUIPE", "equipe"),
         ("VIE ÉTUDIANTE", "vie-etudiante"), ("JOURNAL", "journal"), ("BIBLIOTHÈQUE", "bibliotheque"), ("PARLE-NOUS", "parle-nous")]
for k, (m, f) in enumerate(PAGES):
    t0, t1 = b(28 + k), b(29 + k)
    plein_img(f"pg{k}", f"assets/img/haut-{f}.jpg", t0, t1, zoom=(1.0, 1.12), pan=(0, 0), filtre=False)
    j(f'tl.fromTo("#pg{k} img", {{ y: 0 }}, {{ y: -160, duration: {r(t1 - t0)}, ease: "none", immediateRender: false }}, {r(t0)});')
    slam(f"pm{k}", f"<span class='boite'>{m}</span>", t0, t1, 1300, 120 if len(m) < 11 else 96, ["gauche", "droite"][k % 2])
    H.append(f'<div class="sous" id="pn{k}" style="top:1470px;color:#0A2547">0{k + 1} / 08</div>')
    montre(f"#pn{k}", t0); cache(f"#pn{k}", t1)
    son(t0, "swoosh-vitesse" if k % 2 else "balaie-rapide", 0.32); son(t0, "tic", 0.25)

# recherche
transition(b(36), "zoom-in")
telephone("t3", "c03-recherche", b(36), b(40), 0.6, y=700, entree="droite", rot=(-10, 8))
mots("a4", ["CHERCHE.", "<span class='c'>TROUVE.</span>"], [b(36) + 0.1, b(37)], b(40), 260, 170)
son(b(37) - 0.2, "clavier-tel", 0.35)

# « on fait le tour ? »
plein_img("tour", "assets/img/parcours-11.jpg", b(40), b(44), zoom=(1.0, 1.25))
mots("a5", ["ON", "FAIT", "LE", "<span class='c'>TOUR ?</span>"], [b(40), b(40.5), b(41), b(42)], b(44), 800, 170)
son(b(42), "impact-basse", 0.4); son(b(43), "swoosh-tourbillon", 0.3)

# ================================================================== 3. CASSURE (b44–b72) : plus posé, on explique
transition(b(44), "souffle-cine")
telephone("t4", "c04-universite", b(44), b(50), 0.5, y=720, entree="gauche", rot=(16, -6))
mots("a6", ["L'UFHB,", "<span class='c'>DE PRÈS.</span>"], [b(44) + 0.1, b(45)], b(50), 200, 140)
puces("p1", ["Histoire", "UFR MI", "Licence", "Master"], [b(46), b(47), b(48), b(49)], b(50), 410)

transition(b(50), "swoosh-vol")
telephone("t5", "c05-formation", b(50), b(56), 0.6, y=720, entree="droite", rot=(-16, 6))
slam("f1", "LICENCE.", b(50), b(52), 230, 170, "gauche")
slam("f2", "<span class='c'>MASTER.</span>", b(52), b(54), 230, 170, "droite")
slam("f3", "<span class='boite'>PRÉREQUIS</span>", b(54), b(56), 240, 140, "zoom")
for t in (b(50), b(52), b(54)):
    son(t, "impact-tambour", 0.32)

transition(b(56), "zoom-in-out")
telephone("t6", "c06-parcours", b(56), b(66), 2.3, y=720, entree="bas", rot=(12, -10), echelle=(1, 1.12))
mots("a7", ["DES", "COURS", "<span class='c'>À LA</span>", "<span class='c'>PRATIQUE.</span>"], [b(56) + 0.1, b(56.5), b(57), b(58)], b(61), 200, 130)
mots("a8", ["UN", "<span class='boite'>SIMULATEUR</span>", "DE RISQUE."], [b(61), b(62), b(63)], b(66), 200, 110)
son(b(62), "power-up", 0.35)

transition(b(66), "balaie-air")
plein_img("vie1", "assets/img/journal-16.jpg", b(66), b(69), zoom=(1.3, 1.08))
plein_img("vie2", "assets/img/journal-21.jpg", b(69), b(72), zoom=(1.3, 1.08))
slam("v1", "VIE<br><span class='c'>ÉTUDIANTE.</span>", b(66), b(69), 260, 170, "chute")
H.append('<img class="logo" id="je" src="assets/img/vie-etudiante-13.jpg" style="top:1150px;width:560px;height:560px;margin-left:-280px;border-radius:40px;filter:none">')
j(f'tl.fromTo("#je", {{ opacity: 0, scale: 0.4, rotation: 10 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2)", immediateRender: false }}, {b(69)});')
cache("#je", b(72))
slam("v2", "JUNIOR<br>ENTREPRISE", b(69), b(72), 300, 150, "zoom")
son(b(66), "impact-basse", 0.35); son(b(69), "pop-long", 0.35)

# ================================================================== 4. SILENCE (b72–b78) : suspense
H.append('<div class="noir" id="noir1"></div>')
montre("#noir1", b(72)); cache("#noir1", b(78))
PHRASE = "Et derrière ce site…"
lettres = "".join(f'<b id="ml{k}">{html.escape(c) if c != " " else "&nbsp;"}</b>' for k, c in enumerate(PHRASE))
H.append(f'<div class="machine" id="mach" style="top:880px">{lettres}<span class="curseur" id="cur"></span></div>')
for k in range(len(PHRASE)):
    t = b(72) + 0.1 + k * 0.085
    j(f'tl.set("#ml{k}", {{ opacity: 1 }}, {r(t)});')
    if PHRASE[k] != " " and k % 2 == 0:
        son(t, "touche", 0.22)
j(f'tl.fromTo("#cur", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.3, repeat: 7, yoyo: true, ease: "steps(1)", immediateRender: false }}, {b(72)});')
j(f'tl.to("#mach", {{ opacity: 0, duration: 0.2 }}, {r(b(75.5))});')
slam("eq0", "UNE <span class='c'>ÉQUIPE.</span>", b(75.5), b(78), 860, 170, "zoom", respire=False)
for k in range(1, 4):
    j(f'tl.fromTo("#eq0", {{ scale: 1.12 }}, {{ scale: 1, duration: 0.17, ease: "power2.out", immediateRender: false }}, {r(b(76 + k * 0.5))});')
son(b(75.5), "battements", 0.5)
son(b(76.5), "riser-synth", 0.4)

# ================================================================== 5. 2e DROP (b78–b128) : L'ÉQUIPE, les 13 membres, puis le reste du site
flash(b(78), 1); secousse("#sec", b(78), 34)
son(b(78), "impact-futur", 0.55); son(b(78), "tonnerre-transition", 0.4)
# pas de photo de groupe du bureau : la bande de portraits collés de l'accueil du site, en grand, qui s'ouvre portrait par portrait
BANDE = [(1, "Vice-président"), (2, "Secrétariat"), (0, "Président"), (4, "Informatique"), (3, "Trésorerie"), (6, "Communication")]
BX, BY, BW, BH, GAP, OUVERT = 30, 600, 1020, 1240, 8, 540
FERME = (BW - OUVERT - GAP * 5) / 5


def bande_etat(actif):
    """positions (gauche, largeur) des 6 panneaux ; actif = None : tous égaux"""
    out, x = [], 0
    for k in range(6):
        w = (BW - GAP * 5) / 6 if actif is None else (OUVERT if k == actif else FERME)
        out.append((x, w)); x += w + GAP
    return out


H.append(f'<div id="bande" style="position:absolute;left:{BX}px;top:{BY}px;width:{BW}px;height:{BH}px;opacity:0">' + "".join(
    f'<div class="bp" id="bp{k}" style="position:absolute;inset:0;clip-path:inset(0px {BW}px 0px 0px round 26px)">'
    f'<img id="bpi{k}" src="assets/membres/m{m:02d}.jpg" style="position:absolute;top:0;left:0;width:{OUVERT}px;height:{BH}px;object-fit:cover;object-position:50% 25%">'
    f'<div id="bpc{k}" style="position:absolute;left:0;width:{OUVERT}px;bottom:34px;text-align:center;opacity:0">'
    f'<span style="display:inline-block;padding:12px 30px;border-radius:40px;background:#1E6FD9;font-weight:800;font-size:40px;letter-spacing:.06em;text-transform:uppercase">{role}</span></div>'
    f'<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,22,41,0) 60%,rgba(6,22,41,.7) 100%)"></div></div>'
    for k, (m, role) in enumerate(BANDE)) + '</div>')
montre("#bande", b(78))


def bande_vers(actif, t, d):
    for k, (x, w) in enumerate(bande_etat(actif)):
        j(f'tl.to("#bp{k}", {{ clipPath: "inset(0px {r(BW - x - w)}px 0px {r(x)}px round 26px)", duration: {d}, ease: "power3.inOut" }}, {r(t)});')
        j(f'tl.to("#bpi{k}", {{ x: {r(x + w / 2 - OUVERT / 2)}, duration: {d}, ease: "power3.inOut" }}, {r(t)});')
        j(f'tl.to("#bpc{k}", {{ x: {r(x + w / 2 - OUVERT / 2)}, opacity: {1 if k == actif else 0}, duration: {d}, ease: "power3.inOut" }}, {r(t)});')


# entrée : les panneaux tombent un par un, tous égaux
for k, (x, w) in enumerate(bande_etat(None)):
    j(f'tl.set("#bp{k}", {{ clipPath: "inset(0px {r(BW - x - w)}px 0px {r(x)}px round 26px)" }}, {r(b(78) - 0.01)});')
    j(f'tl.set("#bpi{k}", {{ x: {r(x + w / 2 - OUVERT / 2)} }}, {r(b(78) - 0.01)});')
    j(f'tl.set("#bpc{k}", {{ x: {r(x + w / 2 - OUVERT / 2)} }}, {r(b(78) - 0.01)});')
    j(f'tl.fromTo("#bp{k}", {{ y: -1400 }}, {{ y: 0, duration: 0.32, ease: "power4.out", immediateRender: false }}, {r(b(78) + k * 0.06)});')
# puis le président s'ouvre, et les autres à tour de rôle (un demi-temps chacun)
ORDRE = [2, 3, 4, 5, 1, 0]
for n, k in enumerate(ORDRE):
    t = b(79 + n * 0.5)
    bande_vers(k, t, 0.3)
    son(t, "swoosh-court" if n else "zoom-impact", 0.3 if n else 0.4)
j(f'tl.to("#bande", {{ opacity: 0, scale: 1.15, duration: 0.14 }}, {r(b(82) - 0.14)});')
slam("eq1", "L'ÉQUIPE.", b(78), b(82), 220, 230, "zoom")
sous("eq2", "Bureau 2026–2027", b(79), b(82), 480)

transition(b(82), "zoom-swipe")
telephone("t7", "c07-equipe", b(82), b(86), 3.4, y=720, entree="zoom", rot=(-12, 12))
H.append('<div class="compteur" id="cpt" style="top:200px">' + "".join(f'<b id="cp{n}"><span>{n}</span></b>' for n in range(1, 14)) + '</div>')
for n in range(1, 14):
    tn = b(82) + 0.1 + (n - 1) * 0.05
    j(f'tl.set("#cp{n}", {{ opacity: 1 }}, {r(tn)});')
    if n < 13:
        j(f'tl.set("#cp{n}", {{ opacity: 0 }}, {r(tn + 0.05)});')
    else:
        j(f'tl.fromTo("#cp13", {{ scale: 1.5 }}, {{ scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false }}, {r(tn)});')
        j(f'tl.to("#cp13", {{ opacity: 0, duration: 0.15 }}, {r(b(86) - 0.15)});')
son(b(82) + 0.1, "tic", 0.3)
slam("a9", "MEMBRES.", b(83), b(86), 440, 150, "bas")
son(b(83), "impact-tambour", 0.4)

# les 13 membres : 2 temps chacun ; le président s'ouvre aussi sur sa fiche du site
for k, mb in enumerate(MEMBRES):
    t0, t1 = b(86 + 1.5 * k), (b(86 + 1.5 * (k + 1)) if k < 12 else b(106))
    nom = html.escape(mb["nom"]).upper()
    H.append(f'<div class="membre" id="mb{k}"><div class="flou" style="background-image:url({mb["photo"]})"></div><div class="grosnum" id="mbg{k}">{k + 1:02d}</div>'
             f'<div class="cadre" id="mbc{k}"><img src="{mb["photo"]}"><div class="brille" id="mbb{k}"></div></div><div class="num">{k + 1:02d}/13</div>'
             f'<div class="nom" id="mbn{k}" style="font-size:{96 if len(nom) < 22 else 80}px">{nom}</div>'
             f'<div class="role" id="mbr{k}" style="top:{1560 if len(nom) < 22 else 1580}px"><span>{html.escape(mb["role"])}</span></div></div>')
    montre(f"#mb{k}", t0)
    sens = 1 if k % 2 == 0 else -1
    j(f'tl.fromTo("#mbc{k}", {{ x: {900 * sens}, rotation: {12 * sens}, scale: 0.8 }}, {{ x: 0, rotation: 0, scale: 1, duration: 0.32, ease: "power4.out", immediateRender: false }}, {r(t0)});')
    j(f'tl.to("#mbc{k}", {{ scale: 1.05, rotation: {-1.5 * sens}, duration: {r(t1 - t0 - 0.32)}, ease: "none" }}, {r(t0 + 0.32)});')
    j(f'tl.fromTo("#mbn{k}", {{ opacity: 0, y: 80 }}, {{ opacity: 1, y: 0, duration: 0.28, ease: "back.out(1.8)", immediateRender: false }}, {r(t0 + 0.12)});')
    j(f'tl.fromTo("#mbr{k}", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.28, ease: "back.out(2.4)", immediateRender: false }}, {r(t0 + 0.3)});')
    j(f'tl.fromTo("#mbg{k}", {{ x: {-300 * sens}, opacity: 0 }}, {{ x: {120 * sens}, opacity: 1, duration: {r(t1 - t0)}, ease: "power2.out", immediateRender: false }}, {r(t0)});')
    j(f'tl.fromTo("#mbb{k}", {{ x: -400 }}, {{ x: 1100, duration: 0.5, ease: "power2.inOut", immediateRender: false }}, {r(t0 + 0.3)});')
    cache(f"#mb{k}", t1)
    son(t0, "obturateur", 0.3); son(t0, "swoosh-court", 0.28); son(t0 + 0.3, "pop-sec", 0.22)

# bande des 13 qui défile de droite à gauche (3 rangées, vitesses différentes), puis « UNE SEULE ÉQUIPE »
T0, T1 = b(106), b(114)
def carte(mb):
    mots_nom = mb["nom"].split()
    court = " ".join(mots_nom[:2]) if len(" ".join(mots_nom[:2])) <= 14 else mots_nom[0]
    return (f'<div class="carte"><img src="{mb["photo"]}"><div class="bas"><span class="n">{html.escape(court)}</span>'
            f'<span class="r">{html.escape(mb["role"])}</span></div></div>')
RANGS = []
for q, (decal, vitesse, top) in enumerate([(0, 1500, 120), (5, 2100, 640), (9, 1750, 1160)]):
    ordre = MEMBRES[decal:] + MEMBRES[:decal]
    RANGS.append(f'<div class="rang" id="rg{q}" style="top:{top}px">' + "".join(carte(m) for m in ordre * 2) + '</div>')
    j(f'tl.fromTo("#rg{q}", {{ x: 1900 }}, {{ x: 0, duration: 0.55, ease: "power3.out", immediateRender: false }}, {r(T0 + q * 0.08)});')
    j(f'tl.fromTo("#rg{q}", {{ x: 0 }}, {{ x: -{vitesse}, duration: {r(T1 - T0 - 0.55 - q * 0.08)}, ease: "none", immediateRender: false }}, {r(T0 + 0.55 + q * 0.08)});')
    son(T0 + q * 0.08, "swoosh-vitesse" if q % 2 else "balaie-rapide", 0.3)
H.append('<div class="defile" id="dfl"><div class="incl">' + "".join(RANGS) + '</div><div class="voile" id="dfv"></div></div>')
montre("#dfl", T0)
j(f'tl.fromTo("#dfv", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, immediateRender: false }}, {r(b(107))});')
j(f'tl.to("#dfl", {{ opacity: 0, scale: 1.25, duration: 0.15 }}, {r(T1 - 0.15)});')
slam("df1", "<span class='boite'>TOUT LE BUREAU.</span>", b(107), b(111.5), 880, 120, "zoom")
slam("mo-t", "UNE SEULE <span class='c'>ÉQUIPE.</span>", b(112), T1, 880, 118, "bas")
son(b(107), "impact-tambour", 0.38); son(b(112), "paillettes", 0.35); son(b(112), "impact-basse", 0.42)

# journal
transition(b(114), "swoosh-vitesse")
telephone("t8", "c08-journal", b(114), b(118), 0.8, y=720, entree="gauche", rot=(14, -8))
slam("j1", "LE <span class='c'>JOURNAL.</span>", b(114), b(116), 240, 160, "chute")
H.append('<img class="logo" id="aff" src="assets/img/journal-14.jpg" style="top:820px;left:auto;right:40px;width:420px;height:525px;margin:0;border-radius:24px;filter:drop-shadow(0 30px 60px rgba(0,0,0,.6))">')
j(f'tl.fromTo("#aff", {{ opacity: 0, x: 600, rotation: 14 }}, {{ opacity: 1, x: 0, rotation: 5, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }}, {b(116)});')
cache("#aff", b(118))
slam("j2", "CONFÉRENCE<br><span class='c'>19 DÉCEMBRE</span>", b(116), b(118), 220, 120, "droite")
son(b(116), "pop-long", 0.35)

# bibliothèque
transition(b(118), "papier-glisse")
telephone("t9", "c10-bibliotheque", b(118), b(122), 0.9, y=720, entree="droite", rot=(-14, 8))
mots("bi", ["TOUS LES", "<span class='c'>DOCUMENTS.</span>"], [b(118) + 0.1, b(119)], b(122), 220, 140)
son(b(119), "feuillette", 0.35)

# GaussIA
transition(b(122), "scintille-whoosh")
telephone("t10", "c11-gaussia", b(122), b(128), 3.6, y=720, entree="zoom", rot=(10, -10), echelle=(1, 1.12))
mots("ga", ["<span class='boite'>GAUSSIA</span>", "RÉPOND."], [b(122) + 0.1, b(123)], b(128), 230, 150)
sous("ga2", "l'assistant du site", b(124), b(128), 420)
son(b(122), "magie", 0.35)

# ================================================================== 6. FIN (b128–b137)
flash(b(128), 0.8)
son(b(128), "impact-futur", 0.45)
telephone("t11", "c12-parle-nous", b(128), b(131), 1.6, y=720, entree="bas", rot=(-10, 6))
mots("pn", ["UNE IDÉE ?", "<span class='c'>PARLE-NOUS.</span>"], [b(128) + 0.1, b(129)], b(131), 230, 130)
son(b(129), "clavier-tel-2", 0.3)

transition(b(131), "zoom-expand")
H.append('<div class="rayons" id="rayons2"></div>')
j(f'tl.fromTo("#rayons2", {{ opacity: 0, rotation: 0 }}, {{ opacity: 1, rotation: 30, duration: {r(DUREE - b(131))}, ease: "none", immediateRender: false }}, {b(131)});')
H.append('<img class="logo" id="logo2" src="assets/img/logo.png" style="top:430px">')
j(f'tl.fromTo("#logo2", {{ opacity: 0, scale: 0.2, rotation: 25 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }}, {b(131)});')
j(f'tl.to("#logo2", {{ scale: 1.06, duration: {r(DUREE - b(131) - 0.5)}, ease: "sine.inOut" }}, {r(b(131) + 0.5)});')
slam("fin1", "LE NOUVEAU SITE<br><span class='c'>EST EN LIGNE.</span>", b(132), DUREE + 1, 1010, 120, "bas", sortie=False)
H.append('<div class="url" id="url" style="top:1330px"><span>aefpa-site.pages.dev</span></div>')
j(f'tl.fromTo("#url", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(2)", immediateRender: false }}, {b(133)});')
sous("fin2", "AE-FPA · UFHB · Cocody, Abidjan", b(134), DUREE + 1, 1500)
son(b(131), "swoosh-monte", 0.35); son(b(132), "impact-basse", 0.4); son(b(133), "cloche-succes", 0.4)
H.append('<div class="barre" id="barre" style="top:1640px;width:1080px"></div>')
j(f'tl.fromTo("#barre", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {r(DUREE - b(133))}, ease: "none", immediateRender: false }}, {b(133)});')

# ------------------------------------------------------------------ voix off (ElevenLabs, « Gabriel ») : une phrase par partie, sous-titres discrets
def decoupe_st(txt, maxi=32):
    """Coupe une phrase en morceaux d'une ligne (≤ maxi caractères), de préférence après la ponctuation."""
    out, cur = [], ""
    for w in txt.split():
        if cur and (len(cur) + 1 + len(w) > maxi or (cur[-1] in ".?!…:" and len(cur) > 12)):
            out.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        out.append(cur)
    return out

PHRASES = json.loads((ICI / "tools/voix.json").read_text())["phrases"]
CIBLES = [0.15, b(12) + 0.05, b(16) + 0.1, b(24) + 0.1, b(28) - 0.2, b(36), b(40) + 0.2, b(44), b(50), b(56), b(66), b(72) + 0.2,
          b(78) + 0.15, b(82) + 0.1, b(86), b(112) + 0.1, b(114) + 0.05, b(118), b(122), b(128) + 0.05, b(131) + 0.3]
VOIX = []
fin_prec = 0
for k, (cible, txt) in enumerate(zip(CIBLES, PHRASES)):
    src = ICI / f"assets/voix/l{k:02d}.wav"
    d = duree(src)
    t = max(cible - 0.15, fin_prec + 0.12) if k else cible
    place = (CIBLES[k + 1] - 0.08 - t) if k + 1 < len(CIBLES) else 99
    nom = f"l{k:02d}"
    if d > place:  # la phrase déborde sur l'image suivante : on la resserre un peu (au plus ×1,15)
        tempo = min(1.15, d / place)
        nom = f"l{k:02d}-r"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f"atempo={tempo:.3f}", str(ICI / f"assets/voix/{nom}.wav")], check=True)
        d = duree(ICI / f"assets/voix/{nom}.wav")
    VOIX.append((r(t), r(d), nom))
    fin_prec = t + d
    morceaux = decoupe_st(txt)
    total = sum(len(m) for m in morceaux)
    tc = t
    for q, m in enumerate(morceaux):
        dq = d * len(m) / total
        H.append(f'<div class="st" id="st{k}_{q}"><span>{html.escape(m)}</span></div>')
        j(f'tl.fromTo("#st{k}_{q}", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.12, ease: "power2.out", immediateRender: false }}, {r(tc)});')
        j(f'tl.to("#st{k}_{q}", {{ opacity: 0, duration: 0.06 }}, {r(tc + dq - (0.07 if q + 1 < len(morceaux) else -0.05))});')
        tc += dq
assert fin_prec < DUREE, (fin_prec, DUREE)
print("voix : fin", r(fin_prec), "/", DUREE, "· retards", {k: r(v[0] - c) for k, (v, c) in enumerate(zip(VOIX, CIBLES)) if v[0] - c > 0.05}, "· resserrées", [v[2] for v in VOIX if v[2].endswith("-r")])

H.append('<div class="volet" id="volB"></div><div class="volet" id="volA"></div>')
for t in VOLETS:
    for q, v in enumerate(["#volB", "#volA"]):
        j(f'tl.fromTo("{v}", {{ x: 1600, skewX: -18 }}, {{ x: -1700, skewX: -18, duration: 0.42, ease: "power2.inOut", immediateRender: false }}, {r(t - 0.24 + q * 0.05)});')
H.append('<div class="flash" id="flash"></div>')

# ------------------------------------------------------------------ audio
AUDIO = [f'<audio id="musique" src="assets/music/thunder.mp3" data-start="0" data-duration="{DUREE}" data-media-start="{OFF}" data-volume="0.44" data-track-index="2"></audio>']
for k, (t, d, nom) in enumerate(VOIX):
    AUDIO.append(f'<audio id="v{k:02d}" src="assets/voix/{nom}.wav" data-start="{t}" data-duration="{d}" data-volume="1" data-track-index="{3 + k % 2}"></audio>')
DUR = {}
for k, (t, nom, vol) in enumerate(sorted(SONS)):
    f = ICI / f"assets/sfx/{nom}.mp3"
    assert f.exists(), nom
    d = DUR.setdefault(nom, duree(f))
    AUDIO.append(f'<audio id="s{k:03d}" src="assets/sfx/{nom}.mp3" data-start="{max(0, t)}" data-duration="{r(min(d, 3.0, DUREE - max(0, t)))}" data-volume="{r(vol * 0.8)}" data-track-index="{40 + k % 14}"></audio>')

CSS = (ICI / "tools/styles.css").read_text()
page = f'''<!doctype html>
<html lang="fr" data-resolution="portrait">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUREE}" data-width="1080" data-height="1920">
<div id="cam"><div id="sec">
{chr(10).join(H)}
</div></div>
{chr(10).join(AUDIO)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(J)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
</body></html>
'''
(ICI / "index.html").write_text(page)
print(DUREE, "s ·", len(SONS), "bruitages ·", sum(1 for x in H if "<video" in x), "vidéos")
