#!/usr/bin/env python3
"""Pub verticale AE-FPA, version sobre « à la JE-FPA » (demande de l'utilisateur : « c'est exactement ce genre de rendu que je veux »).

Même voix (Nicolas, tools/voix.json), musique de motivation Mixkit « Driving Ambition » (demande : pas de musique « beat »), mêmes temps que tools/construire.py, mais le style
de la vidéo de la JE-FPA : aplats unis (blanc, nuit, bleu du site), texte aligné à gauche qui se construit ligne par ligne au
rythme de la voix, étiquettes empilées sur des photos de l'UFHB, vraies captures du site en plein écran, portraits en couleur,
coupes franches, sous-titres en boîtes bleues seulement sur les images. Aucun flash, aucune secousse, aucun rayon.

Utilisation : python3 tools/construire-sobre.py [dossier de sortie]   (par défaut : le dossier du projet → index.html)"""
import json, subprocess, html, sys, re, unicodedata, difflib
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
SORTIE = Path(sys.argv[1]) if len(sys.argv) > 1 else ICI
M = json.loads((ICI / "assets/music/temps.json").read_text())
P, PH, OFF = M["periode"], M["phase"], M["offset"]


def b(n):
    return round(PH + P * (20 + n) - OFF, 3)


DUREE = round(b(128) + 0.2, 2)
MEMBRES = json.loads((ICI / "assets/membres.json").read_text())
VX = json.loads((ICI / "tools/voix.json").read_text())
MOTS = json.loads((ICI / "tools/mots-voix.json").read_text())   # [mot, début, fin] sur la ligne de temps de la vidéo
H, J, SONS = [], [], []
PISTE = [20]


def r(x):
    return round(x, 3)


def j(s):
    J.append(s)


def son(t, nom, vol=0.3):
    SONS.append((r(t), nom, vol))


def duree(f):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                    capture_output=True, text=True).stdout)
    except ValueError:
        return 1.0


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def t(debut, apres=0.0):
    """temps (début) du premier mot de la voix qui commence par `debut`, après `apres`"""
    n = norm(debut)
    for w, a, _ in MOTS:
        if a >= apres - 0.05 and (norm(w).startswith(n) or norm(re.sub(r"^\w+['’]", "", w)).startswith(n)):
            return a
    raise KeyError(debut)


def montre(sel, tt):
    j(f'tl.set("{sel}", {{ opacity: 1 }}, {r(tt)});')


def cache(sel, tt):
    j(f'tl.set("{sel}", {{ opacity: 0 }}, {r(tt)});')


# ------------------------------------------------------------------ briques
def fond(i, couleur, t0, t1):
    H.append(f'<div class="fond {couleur}" id="{i}"></div>')
    montre(f"#{i}", t0); cache(f"#{i}", t1)


def insecable(txt):
    """« AE-FPA » ne se coupe jamais en fin de ligne"""
    return re.sub(r"AE[-–]FPA", '<span style="white-space:nowrap">AE–FPA</span>', txt)


def bloc(i, lignes, t0, t1, y, fond_="nuit", taille=88, x=80, sortie=True):
    """texte aligné à gauche ; lignes = [(texte html, temps)] ; chaque ligne monte de derrière un masque à son temps"""
    lignes = [(insecable(l), tl) for l, tl in lignes]
    H.append(f'<div class="bloc sur-{fond_}" id="{i}" style="top:{y}px;left:{x}px;font-size:{taille}px">'
             + "".join(f'<span class="l"><span id="{i}-{k}">{l}</span></span>' for k, (l, _) in enumerate(lignes)) + '</div>')
    montre(f"#{i}", t0)
    for k, (_, tk) in enumerate(lignes):
        j(f'tl.set("#{i}-{k}", {{ yPercent: 110 }}, {r(t0)});')   # cachée derrière son masque jusqu'à son mot
        j(f'tl.fromTo("#{i}-{k}", {{ yPercent: 110 }}, {{ yPercent: 0, duration: 0.5, ease: "power3.out", immediateRender: false }}, {r(tk)});')
        son(tk, "balaie-petit" if k % 2 else "balaie-court", 0.12)
    # le bloc dérive doucement vers le haut (jamais statique)
    j(f'tl.fromTo("#{i}", {{ y: 18 }}, {{ y: -18, duration: {r(t1 - t0)}, ease: "none", immediateRender: false }}, {r(t0)});')
    if sortie:
        cache(f"#{i}", t1)


def plein(i, src, t0, t1, zoom=(1.0, 1.08), pan=(0, 0), ouverture=False, m0=None, pos="50% 50%"):
    """photo (ou capture vidéo si m0 est donné) en plein écran, lent zoom ; ouverture = s'ouvre depuis une ligne horizontale"""
    glisse = isinstance(pos, tuple)   # pos = (départ, arrivée) : la caméra glisse sur une photo plus large que l'écran
    if m0 is None:
        media = f'<img src="{src}" style="object-position:{pos[0] if glisse else pos}">'
    else:
        PISTE[0] = 20 + (PISTE[0] - 19) % 6
        media = (f'<video id="{i}-v" src="{src}" data-start="{r(t0)}" data-duration="{r(t1 - t0)}" data-media-start="{r(m0)}" '
                 f'data-track-index="{PISTE[0]}" muted playsinline></video>')
    H.append(f'<div class="plein" id="{i}">{media}</div>')
    montre(f"#{i}", t0)
    if ouverture:
        j(f'tl.fromTo("#{i}", {{ clipPath: "inset(49.8% 0% 49.8% 0%)" }}, {{ clipPath: "inset(0% 0% 0% 0%)", duration: 0.55, ease: "power3.inOut", immediateRender: false }}, {r(t0)});')
    j(f'tl.fromTo("#{i}", {{ scale: {zoom[0]}, x: {pan[0]} }}, {{ scale: {zoom[1]}, x: {pan[1]}, duration: {r(t1 - t0)}, ease: "none", immediateRender: false }}, {r(t0)});')
    if glisse:
        j(f'tl.fromTo("#{i} img", {{ objectPosition: "{pos[0]}" }}, {{ objectPosition: "{pos[1]}", duration: {r(t1 - t0)}, ease: "sine.inOut", immediateRender: false }}, {r(t0)});')
    cache(f"#{i}", t1)


ETIQ = {}


def etiquette(groupe, i, texte, tt, t1, y, x=60):
    """étiquettes empilées : la nouvelle arrive en bleu, la précédente passe en encre"""
    H.append(f'<div class="tag" id="{i}" style="top:{y}px;left:{x}px">{insecable(texte)}</div>')
    j(f'tl.fromTo("#{i}", {{ opacity: 1, clipPath: "inset(0% 100% 0% 0%)" }}, {{ clipPath: "inset(0% 0% 0% 0%)", duration: 0.35, ease: "power3.out", immediateRender: false }}, {r(tt)});')
    if groupe in ETIQ:
        j(f'tl.to("#{ETIQ[groupe]}", {{ backgroundColor: "#0F2D49", duration: 0.25 }}, {r(tt)});')
    ETIQ[groupe] = i
    cache(f"#{i}", t1)
    son(tt, "pop-click", 0.22)


def coupe(tt, nom="balaie-air", vol=0.22):
    son(tt - 0.08, nom, vol)


# ------------------------------------------------------------------ caméra : respiration douce, plan par plan (zoom 3 %)
CAM = [0, 5.24, b(12), 11.06, 13.4, 14.76, 18.9, 21.16, 23.92, 27.94, 31.52, 35.14, 38.64, 42.62, b(72), b(78), b(82), b(84),
       58.5, 61.72, 65.94, 71.1, 74.53, DUREE]
for k in range(len(CAM) - 1):
    a, z = CAM[k], CAM[k + 1]
    j(f'tl.fromTo("#cam", {{ scale: 1 }}, {{ scale: 1.03, duration: {r(z - a)}, ease: "sine.inOut", immediateRender: false }}, {r(a)});')

# ================================================================== 1. campus + étiquettes (0 – 5,24)
# photos libres de l'UFHB (Wikimedia Commons, CC0 ; voir assets/img/SOURCES-commons.md) : l'entrée « Abidjan-Cocody »,
# le grand panneau « UFHB » (la caméra glisse sur les lettres), puis le bâtiment de l'UFR (photo du site)
plein("s1", "assets/img/ufhb-entree.jpg", 0, t("universite"), zoom=(1.08, 1.14), pos=("55% 50%", "72% 50%"))
coupe(t("universite"), "balaie-court", 0.2)
plein("s1b", "assets/img/ufhb-panneau.jpg", t("universite"), t("filiere"), zoom=(1.04, 1.1), pos=("40% 50%", "100% 50%"))
coupe(t("filiere"), "balaie-court", 0.2)
plein("s1c", "assets/img/formation-10.jpg", t("filiere"), t("questions") - 0.2, zoom=(1.1, 1.2), pos=("30% 50%", "60% 50%"))
etiquette("campus", "e1", "Cocody, Abidjan", t("cocody"), 5.04, 650)
etiquette("campus", "e2", "Université Félix<br>Houphouët-Boigny", t("universite"), 5.04, 750)
etiquette("campus", "e3", "Filière Professionnalisée<br>Actuariat", t("filiere"), 5.04, 906)
son(0, "riser-tech", 0.2)

# ================================================================== 2. « à des questions dont personne ne connaît encore la réponse » (nuit)
T2 = t("questions") - 0.2
coupe(T2)
fond("f2", "nuit", T2, b(12))
bloc("b2", [("à des questions", T2), ("dont personne", t("personne")), ("ne connaît encore", t("connait")),
            ("<span class='a'>la réponse.</span>", t("la", t("encore")))], T2, b(12), 700)

# ================================================================== 3. les deux questions (drop 1 à b12)
son(b(12), "impact-basse", 0.32)
fond("f3", "nuit", b(12), t("comment"))
bloc("b3", [("Combien", t("combien")), ("de sinistres", t("sinistres")), ("faudra-t-il couvrir", t("faudra")),
            ("<span class='a'>l'an prochain ?</span>", t("prochain"))], b(12), t("comment"), 640, taille=96)
T3 = t("comment")
coupe(T3, "balaie-court", 0.2)
fond("f3b", "blanc", T3, 13.4)
bloc("b3b", [("Comment prévoir", T3), ("le coût d'une retraite", t("cout")), ("<span class='p'>dans</span>", t("dans", 12)),
             ("<span class='g a'>30 ans ?</span>", t("30"))], T3, 13.4, 520, "blanc")

# ================================================================== 4. « C'est ça, l'actuariat : se servir des chiffres… » (bleu, puis blanc / bleu)
coupe(13.4, "balaie-rapide", 0.25)
fond("f4", "bleu", 13.4, 14.76)
bloc("b4", [("C'est ça,", 13.4), ("<span class='g' style='font-size:150px'>l'actuariat.</span>", t("lactuariat"))], 13.4, 14.76, 720, "bleu", 100)
T4 = 14.76
coupe(T4)
fond("f4b", "blanc", T4, 18.9)
bloc("b4b", [("Se servir", t("servir") - 0.1), ("<span class='a'>des chiffres</span>", t("chiffres"))], T4, 18.9, 300, "blanc", 110)
H.append('<div class="moitie" id="m4"></div>')
j(f'tl.fromTo("#m4", {{ opacity: 1, yPercent: 100 }}, {{ yPercent: 0, duration: 0.55, ease: "power3.inOut", immediateRender: false }}, {r(t("pour", 15) - 0.1)});')
cache("#m4", 18.9)
son(t("pour", 15) - 0.1, "balaie-air", 0.22)
bloc("b4c", [("pour prendre", t("prendre")), ("des décisions", t("decisions")), ("<span class='p'>quand l'avenir est incertain.</span>", t("quand", 16.8))],
     t("prendre"), 18.9, 1040, "bleu", 96)

# ================================================================== 5. l'UFR (capture du site), puis « on la vit aussi en dehors des cours » (photo)
coupe(18.9)
plein("s5", "assets/captures/c04-universite.mp4", 18.9, t("cette", 20.5), zoom=(1.0, 1.05), m0=0.4)
etiquette("ufr", "e5", "UFR Mathématiques<br>et Informatique", t("lufr"), t("cette", 20.5), 1300)
T5 = t("cette", 20.5)
coupe(T5, "balaie-court", 0.2)
plein("s5b", "assets/img/journal-16.jpg", T5, 23.92, zoom=(1.06, 1.16), pan=(-30, 30), ouverture=True)

# ================================================================== 6. frise : rencontres, supports, transmission (nuit)
coupe(23.92)
fond("f6", "nuit", 23.92, 27.94)
H.append('<div class="frise" id="fr"><div class="trait" id="fr-t"></div>'
         '<div class="et" id="fr0" style="top:0"><i></i><b>Des rencontres</b><small>on les organise</small></div>'
         '<div class="et" id="fr1" style="top:270px"><i></i><b>Des supports</b><small>on les prépare</small></div>'
         '<div class="et" id="fr2" style="top:540px"><i></i><b>Ce qu’on a appris</b><small>on se le transmet</small></div></div>')
j(f'tl.fromTo("#fr-t", {{ scaleY: 0 }}, {{ scaleY: 1, duration: {r(27.4 - 24.0)}, ease: "none", immediateRender: false }}, 24.0);')
for k, mot in enumerate(["rencontres", "supports", "transmet"]):
    tk = t(mot) - 0.1
    j(f'tl.fromTo("#fr{k}", {{ opacity: 0, x: -40 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "power3.out", immediateRender: false }}, {r(tk)});')
    son(tk, "clic", 0.22)
j('tl.fromTo("#fr", { y: 30 }, { y: -30, duration: 4.02, ease: "none", immediateRender: false }, 23.92);')
cache("#fr", 27.94)

# ================================================================== 7. la nouvelle promo (blanc), « dans quel groupe ? » (nuit)
coupe(27.94, "balaie-rapide", 0.22)
fond("f7", "blanc", 27.94, 31.52)
bloc("b7", [("Et quand une", t("et", 27.7)), ("nouvelle promotion", t("nouvelle")), ("arrive,", t("arrive")),
            ("elle devrait pouvoir", t("elle", 29.9)), ("<span class='a'>tout retrouver.</span>", t("retrouver"))], 27.94, 31.52, 470, "blanc")
T7 = t("sans", 31)
coupe(T7)
fond("f7b", "nuit", T7, 35.14)
bloc("b7b", [("Sans avoir à demander", T7), ("<span class='boite'>dans quel groupe</span>", t("dans", 32.5)),
             ("le document", t("document") - 0.2), ("<span class='a'>a été envoyé.</span>", t("ete", 33.8))], T7, 35.14, 620, taille=84)

# ================================================================== 8. le site de l'AE-FPA (blanc + logo), puis la capture de l'accueil
coupe(35.14)
fond("f8", "blanc", 35.14, 38.64)
bloc("b8", [("C'est pour ça que", 35.14), ("nous avons créé", t("nous", 35.5)), ("le site de", t("site", 36.4))], 35.14, 38.64, 560, "blanc")
H.append('<img class="logo" id="lg8" src="assets/img/logo.png" style="left:80px;top:950px;width:240px;height:240px">')
j(f'tl.fromTo("#lg8", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.6)", immediateRender: false }}, {r(t("laefpa") - 0.05)});')
cache("#lg8", 38.64)
bloc("b8b", [("<span class='g a' style='font-size:118px;white-space:nowrap'>AE–FPA.</span>", t("laefpa"))], t("laefpa"), 38.64, 980, "blanc", 70, x=350)
son(t("laefpa"), "revelation", 0.25)
coupe(38.64)
plein("s8", "assets/captures/c01-accueil.mp4", 38.64, 42.62, zoom=(1.0, 1.05), m0=0.2)
etiquette("site", "e8a", "Association des étudiants", t("lassociation"), 42.62, 1200)
etiquette("site", "e8b", "Filière Professionnalisée<br>Actuariat", t("filiere", 40), 42.62, 1300)

# ================================================================== 9. les pages du site, une par demi-temps (musique seule)
PAGES = [("Université", "universite"), ("Formation", "formation"), ("Parcours", "parcours"), ("Équipe", "equipe"),
         ("Vie étudiante", "vie-etudiante"), ("Journal", "journal"), ("Bibliothèque", "bibliotheque"), ("Parle-nous", "parle-nous")]
PD = (b(72) - 42.62) / 8
for k, (nom, f) in enumerate(PAGES):
    t0, t1 = 42.62 + k * PD, 42.62 + (k + 1) * PD
    plein(f"pg{k}", f"assets/img/haut-{f}.jpg", t0, t1, zoom=(1.0, 1.03))
    H.append(f'<div class="tag" id="pt{k}" style="top:1500px;left:60px">0{k + 1} · {nom}</div>')
    montre(f"#pt{k}", t0); cache(f"#pt{k}", t1)
    son(t0, "clic-souris", 0.25)

# ================================================================== 10. silence : « Et derrière ce site, une équipe. »
fond("f10", "nuit", b(72), b(78))
bloc("b10", [("Et derrière", b(72) + 0.3), ("ce site,", b(73.5)), ("<span class='g a'>une équipe.</span>", b(75.5))], b(72), b(78), 640, taille=96)
son(b(76.5), "riser-synth", 0.3)

# ================================================================== 11. drop 2 : grille du bureau en noir et blanc (blanc)
son(b(78), "impact-basse", 0.35)
fond("f11", "blanc", b(78), b(82))
GR = [0, 1, 2, 3, 4, 6]
H.append('<div class="grille" id="gr">' + "".join(
    f'<div class="case" id="gc{k}" style="left:{(k % 3) * 312}px;top:{(k // 3) * 376}px"><img src="assets/membres/m{m:02d}.jpg"></div>'
    for k, m in enumerate(GR)) + '</div>')
for k in range(len(GR)):
    tk = b(78) + k * 0.12
    j(f'tl.fromTo("#gc{k}", {{ opacity: 1, clipPath: "inset(49% 0% 49% 0%)" }}, {{ clipPath: "inset(0% 0% 0% 0%)", duration: 0.4, ease: "power3.out", immediateRender: false }}, {r(tk)});')
    son(tk, "obturateur" if k % 2 else "photo", 0.18)
cache("#gr", b(82))
bloc("b11", [("Le bureau", b(79)), ("2026–2027,", b(79.5)), ("<span class='a'>13 étudiants.</span>", b(80.5))], b(79), b(82), 1060, "blanc", 92)

# ================================================================== 12. portraits : le président, puis le vice-président (glissement horizontal)
for k, m in enumerate(MEMBRES[:2]):
    H.append(f'<div class="portrait" id="po{k}"><div class="ph"><img src="{m["photo"]}"></div>'
             f'<div class="nom">{html.escape(m["nom"])}</div><div class="role">{html.escape(m["role"])} · Bureau 2026–2027</div></div>')
montre("#po0", b(82))
j(f'tl.fromTo("#po0 .ph img", {{ scale: 1.12 }}, {{ scale: 1.0, duration: {r(b(84) - b(82))}, ease: "none", immediateRender: false }}, {b(82)});')
son(b(82), "balaie-rapide", 0.25)
j(f'tl.set("#po1", {{ opacity: 1, x: 1080 }}, {r(b(83) - 0.01)});')
j(f'tl.to("#po1", {{ x: 0, duration: 0.45, ease: "power3.inOut" }}, {b(83)});')
j(f'tl.to("#po0", {{ x: -1080, duration: 0.45, ease: "power3.inOut" }}, {b(83)});')
son(b(83), "balaie-air", 0.25)
cache("#po0", b(84)); cache("#po1", b(84))

# ================================================================== 13. les 13 membres qui défilent de droite à gauche
T0, T1 = b(84), b(92)


def carte(mb):
    mots_nom = mb["nom"].split()
    court = " ".join(mots_nom[:2]) if len(" ".join(mots_nom[:2])) <= 16 else mots_nom[0]
    return (f'<div class="carte"><img src="{mb["photo"]}"><div class="bas"><span class="n">{html.escape(court)}</span>'
            f'<span class="r">{html.escape(mb["role"])}</span></div></div>')


RANGS = []
for q, (decal, vitesse, top) in enumerate([(0, 1500, 150), (5, 2100, 690), (9, 1750, 1230)]):
    ordre = MEMBRES[decal:] + MEMBRES[:decal]
    RANGS.append(f'<div class="rang" id="rg{q}" style="top:{top}px">' + "".join(carte(m) for m in ordre * 2) + '</div>')
    j(f'tl.fromTo("#rg{q}", {{ x: 1200 }}, {{ x: 0, duration: 0.6, ease: "power3.out", immediateRender: false }}, {r(T0 + q * 0.08)});')
    j(f'tl.fromTo("#rg{q}", {{ x: 0 }}, {{ x: -{vitesse}, duration: {r(T1 - T0 - 0.6 - q * 0.08)}, ease: "none", immediateRender: false }}, {r(T0 + 0.6 + q * 0.08)});')
    son(T0 + q * 0.08, "balaie-rapide" if q % 2 else "balaie-air", 0.22)
H.append('<div class="defile" id="dfl">' + "".join(RANGS) + '<div class="voile" id="dfv"></div></div>')
montre("#dfl", T0)
j(f'tl.to("#dfv", {{ opacity: 1, duration: 0.4 }}, {r(b(86))});')
cache("#dfl", T1)
bloc("b13", [("Tout le bureau.", b(86.2)), ("<span class='a'>Une seule équipe.</span>", b(88.5))], b(86), T1, 720, taille=96)

# ================================================================== 14. Journal, Bibliothèque, GaussIA : les captures du site
coupe(58.5)
plein("s14", "assets/captures/c08-journal.mp4", 58.5, 61.72, zoom=(1.0, 1.05), m0=0.8)
etiquette("journal", "e14", "Le Journal", t("journal", 60), 61.72, 1360)
coupe(61.72)
plein("s15", "assets/captures/c10-bibliotheque.mp4", 61.72, 65.94, zoom=(1.0, 1.05), m0=0.9)
etiquette("biblio", "e15", "La Bibliothèque", t("bibliotheque"), 65.94, 1360)
coupe(65.94)
plein("s16", "assets/captures/c11-gaussia.mp4", 65.94, 71.1, zoom=(1.0, 1.05), m0=3.0)
etiquette("gaussia", "e16a", "GaussIA", t("gossia"), 71.1, 1260)
etiquette("gaussia", "e16b", "l'assistant du site", t("lassistant"), 71.1, 1360)

# ================================================================== 15. « Que tu découvres l'actuariat… » (bleu)
coupe(71.1, "balaie-rapide", 0.25)
fond("f17", "bleu", 71.1, 74.53)
bloc("b17", [("Que tu découvres", 71.1), ("<span class='a'>l'actuariat</span>", t("lactuaria", 71.5)), ("ou que tu fasses déjà", t("ou", 72.2)),
             ("partie de", t("partie", 73)), ("<span class='a'>la filière,</span>", t("filiere", 73.5))], 71.1, 74.53, 560, "bleu")

# ================================================================== 16. fin (blanc) : vraie barre du site, « le site est ouvert », « viens voir », adresse
coupe(74.53)
fond("f18", "blanc", 74.53, DUREE + 1)
H.append('<div class="capture" id="fe" style="left:80px;top:420px;width:920px"><img src="assets/img/r-entete.jpg"></div>')
j('tl.fromTo("#fe", { opacity: 0, y: -40 }, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out", immediateRender: false }, 74.53);')
bloc("b18", [("Le site", 74.53), ("<span class='g a' style='font-size:150px'>est ouvert.</span>", t("ouvert"))], 74.53, DUREE + 1, 740, "blanc", 92, sortie=False)
bloc("b18b", [("Viens voir ce qu'on", t("viens")), ("<span class='a'>y construit.</span>", t("construit"))], t("viens"), DUREE + 1, 1170, "blanc", 80, sortie=False)
H.append('<div class="url" id="url" style="top:1420px">aefpa-site.pages.dev</div>')
j(f'tl.fromTo("#url", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power3.out", immediateRender: false }}, {r(t("construit") + 0.6)});')
son(t("ouvert"), "cloche-succes", 0.3); son(t("construit") + 0.6, "pop-click", 0.22)

# ------------------------------------------------------------------ sous-titres (boîtes bleues), seulement quand l'image ne dit pas déjà la phrase
AVEC_ST = [(0, 5.24), (18.9, 23.92), (38.64, 42.62), (58.5, 71.1)]


def morceaux(txt, maxi=30):
    out, cur = [], ""
    for w in txt.split():
        if cur and (len(cur) + 1 + len(w) > maxi or (cur[-1] in ".?!…:," and len(cur) > 12)):
            out.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        out.append(cur)
    return out


nst = 0
for t0, t1, txt in VX["phrases"]:
    zone = [(a, z) for a, z in AVEC_ST if a - 0.3 <= t0 < z]
    if not zone:
        continue
    za, zz = zone[0]
    voix = [m for m in MOTS if t0 - 0.4 <= m[1] <= t1 + 0.4]
    mots_txt = txt.split()
    sm = difflib.SequenceMatcher(None, [norm(w) for w in mots_txt], [norm(m[0]) for m in voix], autojunk=False)
    temps = [None] * len(mots_txt)
    for blk in sm.get_matching_blocks():
        for d in range(blk.size):
            temps[blk.a + d] = voix[blk.b + d][1]
    for k in range(len(temps)):            # mots non reconnus : on prend le temps du mot reconnu précédent
        if temps[k] is None:
            temps[k] = temps[k - 1] if k else t0
    k = 0
    chunks = morceaux(txt)
    for q, c in enumerate(chunks):
        ta = max(temps[k], za)
        k += len(c.split())
        tb = temps[k] if k < len(temps) else t1 + 0.2
        tb = min(tb, zz)
        if tb - ta < 0.25:
            continue
        H.append(f'<div class="cap" id="cp{nst}"><span>{insecable(html.escape(c))}</span></div>')
        j(f'tl.fromTo("#cp{nst}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.12, ease: "power2.out", immediateRender: false }}, {r(ta)});')
        cache(f"#cp{nst}", tb - 0.02)
        nst += 1

# ------------------------------------------------------------------ audio
VOIX = [(p["debut"], duree(ICI / p["fichier"]), p["fichier"]) for p in VX["parties"]]
# musique de motivation (sans beat) : Mixkit « Driving Ambition » (licence gratuite Mixkit), prise à 12 s, fondus et niveau
# déjà appliqués dans le fichier (≈ −21 LUFS, soit environ 5 dB sous la voix)
AUDIO = [f'<audio id="musique" src="assets/music/driving-ambition-pub.mp3" data-start="0" data-duration="{DUREE}" data-media-start="0" data-volume="1" data-track-index="2"></audio>']
for k, (tv, d, f) in enumerate(VOIX):
    AUDIO.append(f'<audio id="v{k:02d}" src="{f}" data-start="{r(tv)}" data-duration="{r(d)}" data-volume="1" data-track-index="{3 + k % 2}"></audio>')
DUR = {}
for k, (ts, nom, vol) in enumerate(sorted(SONS)):
    f = ICI / f"assets/sfx/{nom}.mp3"
    assert f.exists(), nom
    d = DUR.setdefault(nom, duree(f))
    AUDIO.append(f'<audio id="s{k:03d}" src="assets/sfx/{nom}.mp3" data-start="{max(0, ts)}" data-duration="{r(min(d, 3.0, DUREE - max(0, ts)))}" data-volume="{r(vol * 0.8)}" data-track-index="{40 + k % 14}"></audio>')

CSS = (ICI / "tools/styles-sobre.css").read_text()
page = f'''<!doctype html>
<html lang="fr" data-resolution="portrait">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUREE}" data-width="1080" data-height="1920">
<div id="cam">
{chr(10).join(H)}
</div>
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
(SORTIE / "index.html").write_text(page)
print(DUREE, "s ·", len(SONS), "bruitages ·", sum(1 for x in H if "<video" in x), "vidéos ·", nst, "sous-titres")
