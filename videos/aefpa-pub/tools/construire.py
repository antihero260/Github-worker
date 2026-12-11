#!/usr/bin/env python3
"""Pub verticale (1080×1920, ≈ 81 s) du nouveau site de l'AE-FPA : https://aefpa-site.pages.dev/
Voix off ElevenLabs « Nicolas – Audiobook Narrator » (texte fourni par l'utilisateur, tools/voix.json), en 3 parties :
le montage suit la voix (images calées sur les mots), et la musique Mixkit « Thunder » (prise à 12,6 s) donne les deux drops :
b12 (« Combien de sinistres ? ») et b78 (l'équipe, après le silence b72–b78). Entre les parties de voix : la rafale des pages
et l'équipe (bande des portraits, compteur, bande des 13 qui défile)."""
import json, subprocess, html
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
M = json.loads((ICI / "assets/music/temps.json").read_text())
P, PH, OFF = M["periode"], M["phase"], M["offset"]


def b(n):
    return round(PH + P * (20 + n) - OFF, 3)


DUREE = round(b(128) + 0.2, 2)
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
    if entree == "masque":
        # révélation par masque : chaque ligne monte de derrière une ligne invisible, l'une après l'autre
        lignes = contenu.split("<br>")
        H.append(f'<div class="mot" id="{i}" style="top:{y}px;font-size:{taille}px">' + "<br>".join(
            f'<span class="ml"><span class="mli" id="{i}-l{n}">{l}</span></span>' for n, l in enumerate(lignes)) + '</div>')
        montre(f"#{i}", t0)
        for n in range(len(lignes)):
            j(f'tl.fromTo("#{i}-l{n}", {{ yPercent: 115 }}, {{ yPercent: 0, duration: 0.55, ease: "power4.out", immediateRender: false }}, {r(t0 + n * 0.09)});')
            if sortie:
                j(f'tl.to("#{i}-l{n}", {{ yPercent: -115, duration: 0.2, ease: "power3.in" }}, {r(t1 - 0.2)});')
        if respire and t1 - t0 > 0.8:
            j(f'tl.fromTo("#{i}", {{ scale: 1 }}, {{ scale: 1.05, duration: {r(t1 - t0)}, ease: "none", immediateRender: false }}, {r(t0)});')
        if sortie:
            cache(f"#{i}", t1)
        return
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


def plein_img(i, src, t0, t1, zoom=(1.28, 1.05), pan=(0, 0), filtre=True, pos="50% 50%", iris=False):
    H.append(f'<div class="plein" id="{i}"><img src="{src}" style="object-position:{pos}">' + ('<div class="bleu"></div><div class="teinte"></div>' if filtre else '') + '</div>')
    montre(f"#{i}", t0)
    if iris:  # la photo s'ouvre en cercle, comme un diaphragme
        j(f'tl.fromTo("#{i}", {{ clipPath: "circle(0% at 50% 50%)" }}, {{ clipPath: "circle(80% at 50% 50%)", duration: 0.6, ease: "power3.inOut", immediateRender: false }}, {r(t0)});')
    j(f'tl.fromTo("#{i} img", {{ scale: {zoom[0]}, x: {pan[0]} }}, {{ scale: {zoom[1]}, x: {pan[1]}, duration: {r(t1 - t0)}, ease: "power2.out", immediateRender: false }}, {r(t0)});')
    cache(f"#{i}", t1)


def telephone(i, clip, t0, t1, m0, y=700, entree="bas", rot=(-14, 10), echelle=(1, 1.2), monte=-70):
    """le site dans un téléphone qui bouge en 3D (jamais immobile)"""
    H.append(f'<div class="tel" id="{i}" style="top:{y}px"><div class="ecran">{video(i + "-v", clip, t0, t1, m0)}'
             f'<div class="reflet"></div></div><div class="encoche"></div></div>')
    dep = {"bas": "y: 1300, rotationX: 40, rotationY: 0", "gauche": "x: -1100, rotationY: 60", "droite": "x: 1100, rotationY: -60",
           "zoom": "scale: 0.3, rotationZ: -25", "face": "scale: 1.8"}[entree]
    j(f'tl.fromTo("#{i}", {{ opacity: 1, {dep} }}, {{ x: 0, y: 0, rotationX: 0, rotationZ: 0, scale: {echelle[0]}, duration: 0.45, ease: "power4.out", immediateRender: false }}, {r(t0)});')
    j(f'tl.fromTo("#{i}", {{ rotationY: {rot[0]} }}, {{ rotationY: {rot[1]}, duration: {r(t1 - t0)}, ease: "sine.inOut", immediateRender: false }}, {r(t0)});')
    j(f'tl.to("#{i}", {{ scale: {echelle[1]}, y: {monte}, duration: {r(t1 - t0 - 0.46)}, ease: "power2.inOut" }}, {r(t0 + 0.46)});')
    j(f'tl.to("#{i}", {{ opacity: 0, duration: 0.01 }}, {r(t1)});')


def puces(i, liste, temps, t1, y):
    s = "".join(f'<span class="puce" id="{i}-{k}">{m}</span>' for k, m in enumerate(liste))
    H.append(f'<div class="puces" id="{i}" style="top:{y}px">{s}</div>')
    for k, t in enumerate(temps):
        j(f'tl.fromTo("#{i}-{k}", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.5)", immediateRender: false }}, {r(t)});')
        son(t, "pop-click", 0.3)
    j(f'tl.to("#{i}", {{ opacity: 0, duration: 0.15 }}, {r(t1 - 0.15)});')


def transition(t, nom="swoosh-vitesse", vol=0.38):
    """panoramique filé : la caméra part vite d'un côté avec flou de bougé, l'image suivante arrive de l'autre côté"""
    son(t - 0.12, nom, vol)
    VOLETS.append(t)
    sens = 1 if len(VOLETS) % 2 else -1
    j(f'tl.fromTo("#fouet", {{ x: 0 }}, {{ x: {-380 * sens}, duration: 0.13, ease: "power2.in", immediateRender: false }}, {r(t - 0.13)});')
    j(f'tl.fromTo("#fouet", {{ x: {380 * sens} }}, {{ x: 0, duration: 0.34, ease: "power3.out", immediateRender: false }}, {r(t)});')
    j(f'tl.fromTo("#cam", {{ filter: "blur(0px)" }}, {{ filter: "blur(16px)", duration: 0.13, ease: "power2.in", immediateRender: false }}, {r(t - 0.13)});')
    j(f'tl.fromTo("#cam", {{ filter: "blur(16px)" }}, {{ filter: "blur(0px)", duration: 0.3, ease: "power2.out", immediateRender: false }}, {r(t)});')


PUNCHS = []


def punch(t, force=1.1):
    """coup de zoom sur un mot fort"""
    PUNCHS.append((r(t), force))


SUIVI = []


def suivi(t0, t1, de, a, ease="sine.inOut"):
    """mouvement de caméra qui suit l'action : (échelle, x, y, rotation) de -> a"""
    SUIVI.append((r(t0), r(t1), de, a, ease))


# ------------------------------------------------------------------ décor + caméra qui respire tout le temps
H.append('<div id="fond"></div><div id="grille"></div><div class="halo" id="h1"></div><div class="halo" id="h2"></div>')
j(f'tl.fromTo("#grille", {{ backgroundPosition: "0px 0px" }}, {{ backgroundPosition: "0px 2400px", duration: {DUREE}, ease: "none" }}, 0);')
j(f'tl.fromTo("#h1", {{ x: 0, y: 0 }}, {{ x: 500, y: 700, duration: {DUREE}, ease: "sine.inOut" }}, 0);')
j(f'tl.fromTo("#h2", {{ x: 0, y: 0 }}, {{ x: -420, y: -900, duration: {DUREE}, ease: "sine.inOut" }}, 0);')
# respiration caméra : zoom 6–8 % et légère rotation, plan par plan (coupes calées sur la voix)
CAM = [0, 7.77, 13.4, 14.94, 18.9, 21.36, 23.92, 27.94, 35.14, 38.84, 42.62, b(72), b(78), b(82), b(84), b(92), 61.72, 65.94, 71.1, 74.54, DUREE]
for k in range(len(CAM) - 1):
    a, z = CAM[k], CAM[k + 1]
    sgn = 1 if k % 2 else -1
    j(f'tl.fromTo("#cam", {{ scale: 1, rotation: {0.6 * sgn}, x: {-30 * sgn} }}, {{ scale: 1.07, rotation: {-0.6 * sgn}, x: {30 * sgn}, duration: {r(z - a)}, ease: "sine.inOut", immediateRender: false }}, {r(a)});')

# ================================================================== A. HOOK (0–7,77) : « À Cocody … dont personne ne connaît encore la réponse. »
PHOTOS = [(0, "img/formation-10.jpg"), (1.28, "img/campus.jpg"), (3.6, "img/journal-19.jpg"),
          (4.4, "img/formation-09.jpg"), (5.42, "img/accueil-07.jpg"), (6.06, "img/accueil-06.jpg")]
for k, (t0, src) in enumerate(PHOTOS):
    t1 = PHOTOS[k + 1][0] if k + 1 < len(PHOTOS) else b(12)
    plein_img(f"hk{k}", f"assets/{src}", t0, t1, zoom=(1.35, 1.08) if k != 1 else (1.0, 1.32), pan=(-40 if k % 2 else 40, 0) if k != 1 else (0, -150),
              pos="62% 50%" if k == 1 else "50% 50%")
    punch(t0, 1.12)
    son(t0, "impact-basse" if k % 2 == 0 else "flashs-photo", 0.4 if k % 2 == 0 else 0.3); son(t0, "swoosh-court", 0.22)
    if k:
        flash(t0, 0.35)
HOOKM = [("COCODY.", 0.0, 1.28, 190), ("UNIVERSITÉ<br><span class='c'>FÉLIX HOUPHOUËT-BOIGNY</span>", 1.28, 3.6, 92),
         ("UNE <span class='c'>FILIÈRE</span>", 3.6, 4.4, 170), ("OÙ L'ON APPREND", 4.4, 5.42, 130),
         ("À DES <span class='c'>QUESTIONS</span>", 5.42, 6.06, 130), ("SANS <span class='boite'>RÉPONSE.</span>", 6.06, b(12), 150)]
for k, (m, t0, t1, taille) in enumerate(HOOKM):
    slam(f"hm{k}", m, t0, t1, 820, taille, ["zoom", "masque", "chute", "masque", "droite", "zoom"][k])
son(b(10), "riser-trailer", 0.45)

# ================================================================== B. 1er DROP (7,77–13,4) : sinistres, retraite
flash(b(12), 1); secousse("#sec", b(12), 30)
son(b(12), "impact-futur", 0.5); son(b(12), "zoom-impact", 0.35)
H.append('<div class="rayons" id="rayons"></div>')
j(f'tl.fromTo("#rayons", {{ opacity: 0, rotation: 0 }}, {{ opacity: 1, rotation: 40, duration: {r(13.4 - b(12))}, ease: "none", immediateRender: false }}, {b(12)});')
cache("#rayons", 13.4)
H.append('<svg class="courbe" id="courbe" viewBox="0 0 1080 700"><path class="zone" d="M0,620 C180,600 260,380 420,420 C560,455 600,160 760,190 C880,212 940,80 1080,40 L1080,700 L0,700 Z"/>'
         '<path id="trait" d="M0,620 C180,600 260,380 420,420 C560,455 600,160 760,190 C880,212 940,80 1080,40" stroke-dasharray="1500" stroke-dashoffset="1500"/></svg>')
montre("#courbe", b(12)); cache("#courbe", 13.4)
j(f'tl.fromTo("#trait", {{ strokeDashoffset: 1500 }}, {{ strokeDashoffset: 0, duration: {r(13.3 - b(12))}, ease: "power1.inOut", immediateRender: false }}, {b(12)});')
slam("b1", "COMBIEN DE", 8.36, 10.96, 260, 120, "masque")
slam("b2", "<span class='boite'>SINISTRES ?</span>", 8.74, 10.96, 410, 190, "zoom")
secousse("#sec", 8.74, 20); son(8.74, "impact-tambour", 0.42)
slam("b3", "COMMENT PRÉVOIR", 11.06, 13.4, 240, 110, "masque")
slam("b4", "<span class='c'>UNE RETRAITE</span>", 12.1, 13.4, 380, 150, "droite")
slam("b5", "<span class='boite'>DANS 30 ANS ?</span>", 12.64, 13.4, 560, 120, "zoom")
son(11.06, "swoosh-accent", 0.3); son(12.1, "impact-basse", 0.38); son(12.64, "tic", 0.3)

# ================================================================== C. « C'est ça, l'actuariat » (13,4–18,9)
H.append('<div class="noir" id="noir0"></div>')
montre("#noir0", 13.4); cache("#noir0", 14.94)
slam("c0", "C'EST ÇA,", 13.4, 14.94, 640, 110, "masque")
slam("c1", "<span class='boite'>L'ACTUARIAT.</span>", 14.18, 14.94, 800, 170, "zoom")
flash(14.18, 0.8); secousse("#sec", 14.18, 26); son(14.18, "impact-futur", 0.45); son(13.9, "riser-synth", 0.3)
transition(14.94, "zoom-swipe")
telephone("t1", "c06-parcours", 14.94, 18.9, 4.0, y=720, entree="bas", rot=(12, -10), echelle=(1, 1.1))
mots("c2", ["DES CHIFFRES", "<span class='c'>→ DES DÉCISIONS</span>"], [15.58, 16.74], 17.62, 200, 96)
slam("c3", "QUAND L'AVENIR<br><span class='c'>EST INCERTAIN.</span>", 17.62, 18.9, 180, 100, "masque")
son(15.58, "pop-click", 0.3); son(16.74, "power-up", 0.3)

# ================================================================== D. l'UFR, hors des cours (18,9–23,92)
transition(18.9, "souffle-cine")
telephone("t2", "c04-universite", 18.9, 21.36, 0.5, y=720, entree="gauche", rot=(16, -6))
mots("d1", ["L'UFR", "<span class='c'>MATHS & INFO</span>"], [19.14, 19.46], 21.36, 220, 120)
transition(21.36, "swoosh-vol")
plein_img("d2i", "assets/img/journal-16.jpg", 21.36, 23.92, zoom=(1.3, 1.06), pan=(40, -20), iris=True)
slam("d2", "CETTE FILIÈRE,", 21.36, 22.0, 800, 120, "gauche")
mots("d3", ["ON LA VIT", "<span class='c'>HORS DES COURS.</span>"], [22.04, 22.92], 23.92, 800, 120)

# ================================================================== E. rencontres, supports, transmission (23,92–27,94)
transition(23.92, "balaie-air")
for k, (t0, t1, src, m) in enumerate([(23.92, 25.3, "journal-14", "DES <span class='c'>RENCONTRES</span>"),
                                       (25.3, 26.56, "bibliotheque-26", "DES <span class='c'>SUPPORTS</span>"),
                                       (26.56, 27.94, "journal-21", "ON SE <span class='c'>TRANSMET</span>")]):
    plein_img(f"e{k}i", f"assets/img/{src}.jpg", t0, t1, zoom=(1.3, 1.08), pan=(-30 if k % 2 else 30, 0), iris=(k == 0))
    slam(f"e{k}", m, max(t0, (24.5, 25.5, 26.6)[k]), t1, 760, 130, ["zoom", "gauche", "droite"][k])
    if k:
        flash(t0, 0.3); son(t0, "swoosh-court", 0.25)
puces("e3", ["Rencontres", "Supports", "Transmission"], [24.5, 25.5, 26.6], 27.94, 1420)

# ================================================================== F. « dans quel groupe ? » (27,94–35,14)
transition(27.94, "zoom-in-out")
slam("f0", "UNE <span class='c'>NOUVELLE PROMO</span>", 28.7, 30.6, 280, 110, "masque")
son(28.7, "swoosh-monte", 0.3)
MSGS = [(30.5, "g", "Nouveau · L3", "Bonjour, quelqu'un a le cours de proba ?"), (31.1, "g", "Étudiant · M1", "C'était dans l'autre groupe je crois"),
        (31.7, "d", "Toi", "Lequel ??"), (32.3, "g", "Étudiant · L3", "Le lien a expiré…"),
        (32.9, "g", "Nouveau · L3", "Qui peut renvoyer le PDF ?"), (33.5, "d", "Toi", "Dans quel groupe ???")]
H.append('<div class="chat" id="chat"><div class="tete">Actuariat — promo 2026<small>238 membres · 4 groupes</small></div><div class="fil">'
         + "".join(f'<div class="msg {c}" id="ms{k}"><b>{html.escape(n)}</b>{html.escape(t)}</div>' for k, (_, c, n, t) in enumerate(MSGS)) + '</div></div>')
H.append('<div class="bulle-compte" id="cpt99">+99</div>')
j(f'tl.fromTo("#chat", {{ opacity: 0, y: 900, rotation: 6 }}, {{ opacity: 1, y: 0, rotation: 0, duration: 0.45, ease: "power4.out", immediateRender: false }}, 29.8);')
son(29.8, "swoosh-vitesse", 0.3)
for k, (t, c, n, tx) in enumerate(MSGS):
    j(f'tl.fromTo("#ms{k}", {{ opacity: 0, scale: 0.6, x: {-80 if c == "g" else 80} }}, {{ opacity: 1, scale: 1, x: 0, duration: 0.25, ease: "back.out(2.2)", immediateRender: false }}, {t});')
    son(t, "pop-bulle" if c == "g" else "notif-positive", 0.32)
j('tl.fromTo("#cpt99", { opacity: 0, scale: 0.2 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false }, 32.0);')
j('tl.fromTo("#cpt99", { scale: 1.25 }, { scale: 1, duration: 0.2, repeat: 4, ease: "power2.out", immediateRender: false }, 32.4);')
slam("f1", "RETROUVER<br><span class='c'>TOUT ÇA ?</span>", 30.84, 33.06, 220, 100, "masque")
slam("f2", "DANS QUEL<br><span class='boite'>GROUPE ?</span>", 33.06, 35.14, 200, 120, "zoom")
secousse("#chat", 33.5, 30); secousse("#chat", 34.3, 40)
son(33.06, "buzz-faux", 0.3); son(34.3, "glitch-court", 0.4)
j('tl.to("#chat", { opacity: 0, scale: 1.2, filter: "blur(16px)", duration: 0.22, ease: "power2.in" }, 34.92);')
cache("#cpt99", 35.14)

# ================================================================== G. « C'est pour ça que nous avons créé le site » (35,14–42,62)
transition(35.14, "souffle-cine")
slam("g0", "C'EST POUR ÇA…", 35.2, 36.76, 820, 110, "masque")
H.append('<div class="rayons" id="rayons1"></div>')
j(f'tl.fromTo("#rayons1", {{ opacity: 0, rotation: 0 }}, {{ opacity: 1, rotation: 30, duration: {r(38.84 - 36.76)}, ease: "none", immediateRender: false }}, 36.76);')
cache("#rayons1", 38.84)
H.append('<img class="logo" id="logo1" src="assets/img/logo.png" style="top:520px">')
H.append('<div class="brillance" id="logo1b" style="top:520px"><div id="logo1r"></div></div>')
j('tl.set("#logo1b", { opacity: 1 }, 36.76);'); j('tl.fromTo("#logo1r", { x: -700 }, { x: 700, duration: 0.9, ease: "power2.inOut", immediateRender: false }, 37.31);')
j('tl.fromTo("#logo1", { opacity: 0, scale: 3, rotation: -30 }, { opacity: 1, scale: 1, rotation: 0, duration: 0.4, ease: "back.out(1.6)", immediateRender: false }, 36.76);')
j(f'tl.to("#logo1", {{ scale: 1.08, duration: {r(38.84 - 36.76 - 0.6)}, ease: "none" }}, 37.17);')
j('tl.to("#logo1", { opacity: 0, scale: 0.2, duration: 0.18, ease: "power3.in" }, 38.66);')
flash(36.76, 1); secousse("#sec", 36.76, 30); son(36.76, "impact-futur", 0.5); son(36.76, "zoom-impact", 0.35); son(36.3, "riser-synth", 0.3)
slam("g1", "LE NOUVEAU SITE<br>DE L'<span class='c'>AE–FPA</span>", 37.3, 38.84, 1150, 120, "masque")
transition(38.84, "zoom-in")
telephone("t3", "c01-accueil", 38.84, 42.62, 0.3, y=720, entree="bas")
slam("g2", "ASSOCIATION<br><span class='c'>DES ÉTUDIANTS</span>", 38.96, 40.4, 250, 100, "masque")
slam("g3", "FILIÈRE PROFESSIONNALISÉE<br><span class='c'>ACTUARIAT</span>", 40.4, 42.62, 260, 76, "masque")

# ================================================================== pages du site : 1 demi-temps = 1 page (42,62–b72)
PAGES = [("UNIVERSITÉ", "universite"), ("FORMATION", "formation"), ("PARCOURS", "parcours"), ("ÉQUIPE", "equipe"),
         ("VIE ÉTUDIANTE", "vie-etudiante"), ("JOURNAL", "journal"), ("BIBLIOTHÈQUE", "bibliotheque"), ("PARLE-NOUS", "parle-nous")]
PD = (b(72) - 42.62) / 8
for k, (m, f) in enumerate(PAGES):
    t0, t1 = 42.62 + k * PD, 42.62 + (k + 1) * PD
    plein_img(f"pg{k}", f"assets/img/haut-{f}.jpg", t0, t1, zoom=(1.0, 1.1), pan=(0, 0), filtre=False)
    slam(f"pm{k}", f"<span class='boite'>{m}</span>", t0, t1, 1300, 120 if len(m) < 11 else 96, ["gauche", "droite"][k % 2], respire=False)
    H.append(f'<div class="sous" id="pn{k}" style="top:1470px;color:#0A2547">0{k + 1} / 08</div>')
    montre(f"#pn{k}", t0); cache(f"#pn{k}", t1)
    son(t0, "swoosh-vitesse" if k % 2 else "balaie-rapide", 0.3); son(t0, "tic", 0.22)
slam("pg-t", "<span class='boite'>9 PAGES.</span>", 42.62, b(72), 240, 140, "zoom")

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
slam("eq1", "L'ÉQUIPE.", b(78), b(82), 220, 230, "masque")
sous("eq2", "Bureau 2026–2027", b(79), b(82), 480)

transition(b(82), "zoom-swipe")
telephone("t7", "c07-equipe", b(82), b(84), 3.4, y=720, entree="zoom", rot=(-12, 12))
H.append('<div class="compteur" id="cpt" style="top:200px">' + "".join(f'<b id="cp{n}"><span>{n}</span></b>' for n in range(1, 14)) + '</div>')
for n in range(1, 14):
    tn = b(82) + 0.1 + (n - 1) * 0.05
    j(f'tl.set("#cp{n}", {{ opacity: 1 }}, {r(tn)});')
    if n < 13:
        j(f'tl.set("#cp{n}", {{ opacity: 0 }}, {r(tn + 0.05)});')
    else:
        j(f'tl.fromTo("#cp13", {{ scale: 1.5 }}, {{ scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false }}, {r(tn)});')
        j(f'tl.to("#cp13", {{ opacity: 0, duration: 0.15 }}, {r(b(84) - 0.15)});')
son(b(82) + 0.1, "compteur", 0.3)
slam("a9", "MEMBRES.", b(83), b(84), 440, 150, "bas", respire=False)
son(b(83), "impact-tambour", 0.4)

# bande des 13 qui défile de droite à gauche (3 rangées, vitesses différentes), puis « UNE SEULE ÉQUIPE »
T0, T1 = b(84), b(92)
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
j(f'tl.fromTo("#dfv", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, immediateRender: false }}, {r(b(85))});')
j(f'tl.to("#dfl", {{ opacity: 0, scale: 1.25, duration: 0.15 }}, {r(T1 - 0.15)});')
slam("df1", "<span class='boite'>TOUT LE BUREAU.</span>", b(85), b(88.5), 880, 120, "zoom")
slam("mo-t", "UNE SEULE <span class='c'>ÉQUIPE.</span>", b(89), T1, 880, 118, "masque")
son(b(85), "impact-tambour", 0.38); son(b(89), "paillettes", 0.35); son(b(89), "impact-basse", 0.42)

# ================================================================== H. Journal : les Lundis au bureau (58,5–61,72) — voix partie 2
transition(58.5, "swoosh-vitesse")
telephone("t8", "c08-journal", 58.5, 61.72, 0.8, y=760, entree="gauche", rot=(14, -8))
slam("jr1", "UN RETOUR<br><span class='c'>EN IMAGES</span>", 58.6, 59.72, 200, 110, "masque")
slam("jr2", "<span class='boite'>LUNDI AU BUREAU</span>", 59.72, 61.06, 220, 110, "zoom")
H.append('<img class="logo" id="aff" src="assets/img/journal-15.jpg" style="top:880px;left:auto;right:30px;width:520px;height:390px;margin:0;border-radius:24px;object-fit:cover;filter:drop-shadow(0 30px 60px rgba(0,0,0,.6));border:10px solid #fff">')
j('tl.fromTo("#aff", { opacity: 0, x: 600, rotation: 14 }, { opacity: 1, x: 0, rotation: 5, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }, 59.72);')
cache("#aff", 61.72)
slam("jr3", "LE <span class='c'>JOURNAL.</span>", 61.06, 61.72, 220, 150, "bas", respire=False)
son(59.72, "obturateur", 0.35); son(61.06, "impact-tambour", 0.35)

# ================================================================== I. Bibliothèque (61,72–65,94)
transition(61.72, "papier-glisse")
telephone("t9", "c10-bibliotheque", 61.72, 65.94, 0.9, y=760, entree="droite", rot=(-14, 8))
mots("i1", ["UN GUIDE", "<span class='c'>DE L'ASSURANCE</span>"], [61.9, 63.0], 64.9, 200, 104)
slam("i2", "LA <span class='boite'>BIBLIOTHÈQUE.</span>", 64.9, 65.94, 210, 110, "zoom", respire=False)
son(63.0, "feuillette", 0.35); son(64.9, "pop-long", 0.3)

# ================================================================== J. GaussIA (65,94–71,1)
transition(65.94, "scintille-whoosh")
telephone("t10", "c11-gaussia", 65.94, 71.1, 3.0, y=760, entree="zoom", rot=(10, -10), echelle=(1, 1.1))
slam("j1", "PAR OÙ<br><span class='c'>COMMENCER ?</span>", 66.0, 68.7, 190, 110, "masque")
mots("ga", ["<span class='boite'>GAUSSIA</span>", "RÉPOND."], [68.8, 69.5], 71.1, 220, 140)
sous("ga2", "l'assistant du site", 69.9, 71.1, 400)
son(68.8, "magie", 0.35); son(67.0, "clavier-tel-2", 0.25)

# ================================================================== K. « Que tu découvres l'actuariat… » (71,1–74,54) — voix partie 3
transition(71.1, "balaie-air")
plein_img("k1i", "assets/img/journal-17.jpg", 71.1, 72.62, zoom=(1.3, 1.08), pan=(30, 0), iris=True)
plein_img("k2i", "assets/img/journal-20.jpg", 72.62, 74.54, zoom=(1.3, 1.08), pan=(-30, 0))
slam("k1", "TU DÉCOUVRES<br><span class='c'>L'ACTUARIAT ?</span>", 71.3, 72.62, 780, 120, "masque")
slam("k2", "TU ES DÉJÀ<br><span class='c'>DANS LA FILIÈRE ?</span>", 72.62, 74.54, 780, 110, "masque")
flash(72.62, 0.35); son(72.62, "swoosh-court", 0.28)

# ================================================================== FIN (74,54 → fin) : « le site est ouvert. Viens voir ce qu'on y construit. »
transition(74.54, "zoom-expand")
flash(74.54, 0.8)
H.append('<div class="rayons" id="rayons2"></div>')
j(f'tl.fromTo("#rayons2", {{ opacity: 0, rotation: 0 }}, {{ opacity: 1, rotation: 30, duration: {r(DUREE - 74.54)}, ease: "none", immediateRender: false }}, 74.54);')
H.append('<img class="logo" id="logo2" src="assets/img/logo.png" style="top:300px">')
H.append('<div class="brillance" id="logo2b" style="top:300px"><div id="logo2r"></div></div>')
j('tl.set("#logo2b", { opacity: 1 }, 74.54);'); j('tl.fromTo("#logo2r", { x: -700 }, { x: 700, duration: 0.9, ease: "power2.inOut", immediateRender: false }, 75.09);')
j('tl.fromTo("#logo2", { opacity: 0, scale: 0.2, rotation: 25 }, { opacity: 1, scale: 1, rotation: 0, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, 74.54);')
j(f'tl.to("#logo2", {{ scale: 1.06, duration: {r(DUREE - 74.54 - 0.5)}, ease: "sine.inOut" }}, 75.04);')
slam("fin1", "LE SITE<br><span class='c'>EST OUVERT.</span>", 74.6, DUREE + 1, 880, 140, "masque", sortie=False)
H.append('<div class="url" id="url" style="top:1200px"><span>aefpa-site.pages.dev</span></div>')
j('tl.fromTo("#url", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.4, ease: "back.out(2)", immediateRender: false }, 75.2);')
slam("fin3", "VIENS VOIR CE QU'ON<br><span class='c'>Y CONSTRUIT.</span>", 75.62, DUREE + 1, 1380, 76, "masque", sortie=False)
sous("fin2", "AE-FPA · UFHB · Cocody, Abidjan", 77.2, DUREE + 1, 1600)
son(74.54, "impact-futur", 0.45); son(75.2, "cloche-succes", 0.4); son(75.62, "impact-basse", 0.35)
H.append('<div class="barre" id="barre" style="top:1700px;width:1080px"></div>')
j(f'tl.fromTo("#barre", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {r(DUREE - 75.2)}, ease: "none", immediateRender: false }}, 75.2);')

# ------------------------------------------------------------------ plan de caméra : elle suit l'action (échelle, x, y, rotation)
N = (1, 0, 0, 0)
for seg in [(0, 1.28, N, (1.08, 0, 0, 0)), (1.28, 3.6, N, (1.1, -40, 0, 0)), (3.6, 7.77, (1, -30, 0, 0), (1.08, 40, 0, 0)),
            (7.77, 13.4, (1.02, 30, 0, 0), (1.1, -60, 40, -1)),          # suit la courbe qui monte vers la droite
            (13.4, 14.94, N, (1.1, 0, 0, 0)), (14.94, 18.9, (1, 0, 40, 0), (1.08, 0, -20, 0)),
            (18.9, 21.36, (1.03, 60, 20, 0), (1.09, -40, 0, 0)), (21.36, 23.92, (1.14, 0, -40, 0), N),
            (23.92, 27.94, (1.06, -90, 0, 0), (1.06, 90, 0, 0)),                # travelling sur les trois photos
            (27.94, 29.8, N, (1.06, 0, 20, 0)), (29.8, 33.0, (1, 0, 40, 0), (1.09, 0, -40, 0)),   # suit les messages qui arrivent
            (33.0, 35.14, (1.09, 0, -40, 0), (1.13, 0, -10, 1.5)), (35.14, 36.76, N, (1.1, 0, 0, 0)),
            (36.76, 38.84, (1.3, 0, 0, 0), N, "power3.out"),                    # recul sur le logo
            (38.84, 42.62, (1.06, 0, -10, 0), (1.08, 0, 50, 0)), (42.62, b(72), N, N),
            (b(72), b(78), N, (1.18, 0, 0, 0), "power1.in"), (b(78), b(82), (1.2, 0, 0, 0), N, "expo.out"),
            (b(82), b(84), N, (1.08, 0, -10, 0)), (b(84), b(92), (1.06, 60, 0, -1.5), (1.12, -60, 0, 1.5)),   # suit la bande
            (b(92), 61.72, N, (1.09, -70, 20, 0)),                               # va vers la photo du Lundi au bureau
            (61.72, 65.94, (1.06, 0, 50, 0), (1.08, 0, -10, 0)), (65.94, 71.1, (1, 0, 20, 0), (1.09, 0, -20, 0)),
            (71.1, 74.54, (1.05, 60, 0, 0), (1.15, -60, 0, 0)), (74.54, DUREE, (1.25, 0, 0, 0), N, "power3.out")]:
    suivi(*seg)
for t in [8.74, 12.1, 12.64, 14.18, 16.74, 22.92, 24.5, 25.5, 26.6, 28.7, 33.06, 36.76, 37.3, b(78), b(82) + 0.75,
          b(85), b(89), 59.72, 61.06, 63.0, 64.9, 68.8, 72.62, 75.2] + [42.62 + k * PD for k in range(8)]:
    punch(t, 1.12)

# ------------------------------------------------------------------ voix off (ElevenLabs, « Nicolas – Audiobook Narrator »), en 3 parties, sous-titres discrets
def decoupe_st(txt, maxi=32):
    """Coupe une phrase en morceaux d'une ligne (≤ maxi caractères), de préférence après la ponctuation."""
    out, cur = [], ""
    for w in txt.split():
        if cur and (len(cur) + 1 + len(w) > maxi or (cur[-1] in ".?!…:," and len(cur) > 14)):
            out.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        out.append(cur)
    return out

VX = json.loads((ICI / "tools/voix.json").read_text())
VOIX = [(p["debut"], duree(ICI / p["fichier"]), p["fichier"]) for p in VX["parties"]]
for k, (t, d, f) in enumerate(VOIX):
    assert t + d < DUREE and (k + 1 == len(VOIX) or t + d <= VOIX[k + 1][0]), (k, t, d)
for k, (t0, t1, txt) in enumerate(VX["phrases"]):
    morceaux = decoupe_st(txt)
    total = sum(len(m) for m in morceaux)
    tc = t0
    for q, m in enumerate(morceaux):
        dq = (t1 - t0) * len(m) / total
        H.append(f'<div class="st" id="st{k}_{q}"><span>{html.escape(m)}</span></div>')
        j(f'tl.fromTo("#st{k}_{q}", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.12, ease: "power2.out", immediateRender: false }}, {r(tc)});')
        j(f'tl.to("#st{k}_{q}", {{ opacity: 0, duration: 0.06 }}, {r(tc + dq - (0.07 if q + 1 < len(morceaux) else -0.05))});')
        tc += dq
print("voix :", [(r(t), r(t + d)) for t, d, _ in VOIX], "/", DUREE)

# caméra : suivi (cadrages qui accompagnent l'action) et coups de zoom
SUIVI.sort()
for k, (t0, t1, de, a, ease) in enumerate(SUIVI):
    assert k == 0 or t0 >= SUIVI[k - 1][1] - 1e-6, ("suivi qui se chevauche", SUIVI[k - 1], SUIVI[k])
    j(f'tl.fromTo("#suivi", {{ scale: {de[0]}, x: {de[1]}, y: {de[2]}, rotation: {de[3]} }}, {{ scale: {a[0]}, x: {a[1]}, y: {a[2]}, rotation: {a[3]}, duration: {r(t1 - t0)}, ease: "{ease}", immediateRender: false }}, {t0});')
PUNCHS.sort()
dernier = -9
for t, force in PUNCHS:
    if t - dernier < 0.36:
        continue
    j(f'tl.fromTo("#punch", {{ scale: {force} }}, {{ scale: 1, duration: 0.34, ease: "power3.out", immediateRender: false }}, {t});')
    dernier = t
H.append('<div class="flash" id="flash"></div>')

# ------------------------------------------------------------------ audio
AUDIO = [f'<audio id="musique" src="assets/music/thunder.mp3" data-start="0" data-duration="{DUREE}" data-media-start="{OFF}" data-volume="0.44" data-track-index="2"></audio>']
for k, (t, d, f) in enumerate(VOIX):
    AUDIO.append(f'<audio id="v{k:02d}" src="{f}" data-start="{r(t)}" data-duration="{r(d)}" data-volume="1" data-track-index="{3 + k % 2}"></audio>')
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
<div id="cam"><div id="fouet"><div id="suivi"><div id="punch"><div id="sec">
{chr(10).join(H)}
</div></div></div></div></div>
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

