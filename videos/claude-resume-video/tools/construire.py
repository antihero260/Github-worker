#!/usr/bin/env python3
"""Construit index.html de « Claude au bureau — 2 h de cours en 30 s » (astuce tech n° 1 : Gemini Notebook).
Même monde 3D que videos/claude-gpt63 (Léa, Marc, Claude ; GPT caché), mêmes cadrages et cartes,
plus de vraies vidéos (Mixkit) dans des écrans : rafale plein cadre au hook, puis fenêtres dans la scène.
Lit tools/script.json, tools/mots.json (temps des mots ElevenLabs) et les voix assets/voix/lNN.wav."""
import json, subprocess, html
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
S = json.loads((ICI / "tools/script.json").read_text())
REP = S["repliques"]
MOTS = {int(k): v for k, v in json.loads((ICI / "tools/mots.json").read_text()).items()}
ECART = 0.24
DEBUT = 0.3
PAUSE = {15: 0.35, 23: 0.45, 24: 0.3, 25: 0.3}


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
DUREE = round(t + 2.4, 2)


def mot(i, frag, k=0):
    """Instant (absolu) du k-ième mot de la réplique i qui contient `frag`."""
    n = 0
    for txt, a, b in MOTS[i]:
        if frag.lower() in txt.lower():
            if n == k:
                return round(T[i][0] + a, 2)
            n += 1
    raise KeyError((i, frag))


fin = lambda i: T[i][1] + 0.25

# ---------- plans : cadrages [distance, angle, hauteur caméra, hauteur visée]
C = {
    "LARGE": dict(cible="CLAUDE", centre=[0.7, 1.0, -0.8], c0=[7.0, 0.0, 2.1, 1.45], c1=[6.2, 0.07, 2.0, 1.45]),
    "HOOK": dict(cible="LEA", centre=[-0.35, 1.3, -0.7], c0=[4.6, -0.25, 1.9, 1.55], c1=[3.4, -0.2, 1.8, 1.55], fov=40),
    "LEA": dict(cible="LEA", c0=[3.3, -0.3, 1.75, 1.85], c1=[2.95, -0.24, 1.75, 1.85]),
    "LEA_G": dict(cible="LEA", c0=[2.4, -0.4, 1.85, 1.98], c1=[2.15, -0.33, 1.85, 1.98]),
    "MARC": dict(cible="MARC", c0=[3.4, 0.35, 1.8, 1.95], c1=[3.05, 0.28, 1.8, 1.95]),
    "MARC_G": dict(cible="MARC", c0=[2.5, -0.2, 1.95, 2.08], c1=[2.25, -0.14, 1.95, 2.08]),
    "CL": dict(cible="CLAUDE", c0=[2.9, 0.0, 1.6, 1.55], c1=[2.55, 0.09, 1.58, 1.55]),
    "CL_G": dict(cible="CLAUDE", c0=[2.0, -0.35, 1.5, 1.45], c1=[1.8, -0.27, 1.48, 1.45]),
    "DUO": dict(cible="CLAUDE", centre=[1.75, 1.3, -0.8], c0=[3.9, 0.2, 1.85, 1.6], c1=[3.4, 0.12, 1.8, 1.6]),
}
D = {
    0: [("HOOK", 0.55, {"MARC": "dort"}), ("MARC_G", 1, {"MARC": "dort"})],
    1: [("MARC_G", 1, {"MARC": "bras", "secousse": 1})],
    2: [("CL", 1, {"tape": 1})],
    3: [("MARC", 1, {"MARC": "bras"})],
    4: [("LEA_G", 1, {})],
    5: [("MARC_G", 1, {})],
    6: [("CL_G", 1, {"saut": 0.05})],
    7: [("DUO", 1, {"MARC": "pointe"})],
    8: [("CL_G", 1, {})],
    9: [("LEA", 1, {})],
    10: [("LEA_G", 1, {"LEA": "pointe"})],
    11: [("CL", 1, {"tape": 1})],
    12: [("MARC_G", 1, {"MARC": "bras"})],
    13: [("LEA", 1, {})],
    14: [("MARC", 1, {"MARC": "bras"})],
    15: [("CL_G", 1, {"secousse": 1})],
    16: [("CL", 1, {})],
    17: [("MARC_G", 1, {})],
    18: [("LEA_G", 1, {})],
    19: [("CL_G", 1, {})],
    20: [("CL", 1, {})],
    21: [("MARC_G", 1, {"MARC": "bras", "secousse": 1})],
    22: [("LEA", 1, {"LEA": "pointe"})],
    23: [("LARGE", 0.3, {}), ("CL_G", 1, {})],
    24: [("MARC", 0.6, {"MARC": "dort"}), ("LARGE", 1, {"MARC": "dort"})],
    25: [("LEA_G", 1, {"MARC": "dort"})],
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
        if opt.get("secousse"):
            p["secousse"] = 1
        if opt.get("tape"):
            p["tape"] = 1
        PLANS.append(p)
        x = y

# ---------- sous-titres, cartes, bruitages, vidéos
H, J, SONS, VID = [], [], [], []


def son(t, nom, vol=0.3):
    SONS.append((round(max(0, t), 2), nom, vol))


for i, (qui, txt) in enumerate(REP):
    a, b = T[i]
    nxt = T[i + 1][0] if i + 1 < len(T) else DUREE
    H.append(f'<div class="st" id="st{i}"><span>{html.escape(txt)}</span></div>')
    J.append(f'tl.fromTo("#st{i}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.18, ease: "power2.out" }}, {r(a)});')
    J.append(f'tl.to("#st{i}", {{ opacity: 0, duration: 0.12 }}, {r(min(b + 0.15, nxt - 0.02))});')

for p in PLANS[1:]:
    son(p["t0"] - 0.05, "souffle-air", 0.16)


def carte(cid, contenu, t_in, t_out, y=470, cls="", snd="pop-bulle"):
    H.append(f'<div class="carte {cls}" id="{cid}" style="top: {y}px">{contenu}</div>')
    J.append(f'tl.fromTo("#{cid}", {{ opacity: 0, y: 40, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(1.6)" }}, {r(t_in)});')
    J.append(f'tl.to("#{cid}", {{ opacity: 0, y: -20, scale: 0.97, duration: 0.25, ease: "power2.in" }}, {r(t_out)});')
    if snd:
        son(t_in, snd, 0.3)


def montre(sel, t, nom="coche", vol=0.3, dy=16):
    J.append(f'tl.fromTo("{sel}", {{ opacity: 0, y: {dy} }}, {{ opacity: 1, y: 0, duration: 0.25, ease: "power3.out" }}, {r(t)});')
    if nom:
        son(t, nom, vol)


def pop(sel, t, nom="pop-sec", vol=0.3):
    J.append(f'tl.fromTo("{sel}", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.2)" }}, {r(t)});')
    if nom:
        son(t, nom, vol)


def badge(bid, texte, t_in, t_out, snd="impact-basse", top=1280, cls=""):
    H.append(f'<div class="badge {cls}" id="{bid}" style="top: {top}px">{texte}</div>')
    J.append(f'tl.fromTo("#{bid}", {{ opacity: 0, scale: 2.4 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, {r(t_in)});')
    J.append(f'tl.to("#{bid}", {{ opacity: 0, duration: 0.2 }}, {r(t_out)});')
    if snd:
        son(t_in, snd, 0.36)


PISTE = [40]
COUPES = ["balaie-rapide", "fouet", "swoosh-court", "declencheur", "glitch-court", "whoosh-pop"]


def clips(prefixe, items, t_fin, sons=True, vol=0.3):
    """Pile de vraies vidéos (coupe sèche + léger zoom) : items = [(instant, fichier)]. Renvoie le HTML."""
    out = []
    for k, it in enumerate(items):
        t0, f = it[0], it[1]
        ms = f' data-media-start="{it[2]}"' if len(it) > 2 else ""
        t1 = items[k + 1][0] if k + 1 < len(items) else t_fin
        PISTE[0] += 1
        vid = f"{prefixe}-{k}"
        out.append(f'<div class="vp" id="{vid}"><video id="{vid}-v" src="assets/video/{f}.mp4" data-start="{r(t0)}" '
                   f'data-duration="{r(t1 - t0 + 0.1)}" data-track-index="{PISTE[0]}"{ms} muted playsinline></video></div>')
        J.append(f'tl.set("#{vid}", {{ opacity: 1 }}, {r(t0)});')
        J.append(f'tl.fromTo("#{vid}", {{ scale: 1.16 }}, {{ scale: 1.02, duration: {r(max(0.2, t1 - t0))}, ease: "power2.out", immediateRender: false }}, {r(t0)});')
        J.append(f'tl.set("#{vid}", {{ opacity: 0 }}, {r(t1 + 0.02)});')
        if sons and k > 0:
            son(t0, COUPES[k % len(COUPES)], vol)
        VID.append(f)
    return "".join(out)


def ecran(eid, items, t_in, t_out, y=470, h=560, titre="", barre="", snd="interrupteur", extra=""):
    """Écran vidéo dans la scène (fenêtre de lecteur) : apparaît en zoom, vraies vidéos dedans."""
    bar = f'<div class="lecteur">{barre}</div>' if barre else ""
    tit = f'<div class="ecran-titre">{titre}</div>' if titre else ""
    H.append(f'<div class="ecran" id="{eid}" style="top: {y}px; height: {h}px">{tit}<div class="ecran-in">'
             f'{clips(eid + "-c", items, t_out + 0.3)}{extra}</div>{bar}</div>')
    J.append(f'tl.fromTo("#{eid}", {{ opacity: 0, scale: 0.55 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.7)" }}, {r(t_in)});')
    J.append(f'tl.to("#{eid}", {{ opacity: 0, scale: 0.9, duration: 0.25, ease: "power2.in" }}, {r(t_out)});')
    if snd:
        son(t_in, snd, 0.36)


# ===== HOOK : rafale plein cadre de vraies vidéos (une par mot), qui se referme en fenêtre de lecteur
H.append('<div class="titre-haut" id="titre"><span class="c">2 h</span> de cours en <span class="g">30 s</span></div>')
J.append('tl.fromTo("#titre", { opacity: 1, scale: 1.3 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }, 0);')
J.append(f'tl.to("#titre", {{ opacity: 0, duration: 0.3 }}, {r(T[6][0])});')
mots0 = [mot(0, w) for w in ("Arrête", "regarder", "vidéos", "deux", "heures", "réviser", "Marc")]
mots0[0] = 0.0
hook = list(zip(mots0, ["horloge-noir", "amphi-prof", "cours-tableau", "sablier-noir", "dort-bureau", "etudiante-stress", "tombe-sommeil"]))
hook += list(zip([mot(1, "examen"), mot(1, "cours"), mot(1, "heures")], ["prof-equations", "insomnie-laptop", "dort-devoirs"]))
FIN_RAF = fin(1)
H.append(f'<div class="rafale" id="raf">{clips("raf", hook, FIN_RAF + 0.3)}'
         '<div class="lecteur-raf" id="raf-bar"><span>▶ cours-complet.mp4</span><span class="tc" id="raf-tc">0:40:12 / 2:00:00</span>'
         '<div class="prog"><i id="raf-prog"></i></div></div></div>')
FERME = mot(0, "réviser") - 0.05
J.append(f'tl.fromTo("#raf", {{ clipPath: "inset(0px 0px 0px 0px round 0px)" }}, {{ clipPath: "inset(470px 90px 860px 90px round 30px)", duration: 0.45, ease: "power3.inOut", immediateRender: false }}, {r(FERME)});')
J.append(f'tl.fromTo("#raf-bar", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, {r(FERME + 0.35)});')
J.append(f'tl.fromTo("#raf-prog", {{ scaleX: 0.05 }}, {{ scaleX: 0.34, duration: {r(FIN_RAF - FERME)}, ease: "none" }}, {r(FERME)});')
J.append(f'tl.to("#raf", {{ opacity: 0, scale: 0.92, duration: 0.25 }}, {r(FIN_RAF)});')
H.append('<div class="flash" id="flash"></div>')
J.append('tl.fromTo("#flash", { opacity: 0.0 }, { opacity: 0.5, duration: 0.05 }, 0.02);')
J.append('tl.to("#flash", { opacity: 0, duration: 0.3 }, 0.07);')
son(0.0, "whoosh-cine", 0.42); son(0.02, "trailer-impact", 0.45); son(0.05, "tic-tac", 0.3)
son(FERME, "zoom-air", 0.36)
son(mot(1, "examen") - 0.1, "sonnerie", 0.22)
badge("b-duree", "⏱️ 2 heures<small>de vidéo à regarder</small>", mot(1, "deux"), fin(1), snd="impact-basse", top=1150)

# 2-3 : endormi à la 40e minute
ecran("e-dort", [(T[2][0], "dort-bureau"), (mot(2, "quarantième"), "lit-laptop-dort"), (T[3][0], "tombe-sommeil")], T[2][0] - 0.05, fin(3),
      barre='<span>▶ cours-complet.mp4</span><span class="tc">0:40:00 / 2:00:00</span><div class="prog"><i style="transform: scaleX(0.33)"></i></div>')
badge("b-40", "😴 Endormi à la 40ᵉ minute", mot(2, "quarantième"), fin(3), snd="glitch-mini", top=1110)
son(mot(3, "fermés"), "surprise-cartoon", 0.24)

# 4-5 : 30 secondes
carte("c-30", '<div class="titre">📝 Résumé du même cours</div><div class="chiffre" id="c30">30 s<small>au lieu de 2 heures</small></div>',
      T[4][0], fin(5), snd="papier-glisse")
pop("#c30", mot(4, "trente"), "compteur", 0.32)
son(mot(5, "Comment"), "swoosh-accent", 0.25)

# 6-8 : Gemini Notebook
carte("c-gn", '<div class="logo-gn"><span class="ico">📓</span><div><b>Gemini Notebook</b><small id="gn-ex">l\'ancien NotebookLM · Google</small></div></div>',
      mot(6, "Gémini") - 0.1, fin(8), snd="revelation")
montre("#gn-ex", mot(6, "Notebook", 1), "tic")
son(mot(7, "Google"), "erreur-clic", 0.24)
badge("b-honnete", "🧡 Honnête, pas jaloux", mot(8, "honnête"), fin(8), snd="pop-cartoon", top=1160)

# 9-11 : la marche à suivre, révélée étape par étape
carte("c-etapes", '<div class="titre">📓 Gemini Notebook · en 4 gestes</div>'
      '<div class="ligne" id="et1"><span class="pastille">1</span> ➕ Nouveau notebook</div>'
      '<div class="ligne" id="et2"><span class="pastille">2</span> 📎 Ajouter une source</div>'
      '<div class="ligne" id="et3"><span class="pastille">3</span> <span class="yt">▶</span> YouTube</div>'
      '<div class="ligne" id="et4"><span class="pastille">4</span> 🔗 Coller le lien du cours</div>'
      '<div class="msg" id="et5">« Donne-moi les 10 points clés pour l\'examen »</div>',
      T[9][0] - 0.1, fin(11), y=440, snd="notif-positive")
montre("#et1", mot(9, "crées"), "clic-souris")
montre("#et2", mot(9, "ajoutes"), "clic-souris")
montre("#et3", mot(10, "YouTube"), "bouton-tech")
montre("#et4", mot(10, "colles"), "clic")
montre("#et5", mot(11, "donne-moi"), "notif-magique", 0.3)
for k in range(5):
    son(mot(11, "donne-moi") + 0.05 + k * 0.17, "touche", 0.2)

# 12-13 : le résumé tombe, chaque point montre d'où il vient
carte("c-res", '<div class="titre">✨ 10 points clés</div>'
      + "".join(f'<div class="ligne point" id="pt{k}"><span class="pastille">{k}</span><i class="barre" style="width: {w}px"></i>'
                f'<em class="cite" id="ci{k}">{k}</em></div>' for k, w in [(1, 420), (2, 360), (3, 470), (4, 300)])
      + '<div class="ligne petit gris" id="pt5">… jusqu\'au point 10</div>',
      mot(12, "sort") - 0.1, fin(13), snd="magie")
for k, tk in enumerate([mot(12, "tout"), mot(13, "Tout"), mot(13, "chaque"), mot(13, "point")], start=1):
    montre(f"#pt{k}", tk, "pop-sec", 0.24)
montre("#pt5", mot(13, "montre"), None)
for k, tk in enumerate([mot(13, "montre"), mot(13, "d'où"), mot(13, "il"), mot(13, "vient")], start=1):
    pop(f"#ci{k}", tk, "tic", 0.22)

# 14 : Marc soulagé
ecran("e-joie", [(T[14][0], "poings-joie"), (mot(14, "jamais"), "homme-ordi-joie")], T[14][0] - 0.05, fin(14), y=520, h=520, snd="jeu-victoire")
badge("b-plus", "Plus jamais de cours ?!", mot(14, "jamais"), fin(14), snd=None, top=1120)

# 15 : le piège (mystère)
son(T[15][0] - 0.4, "riser-synth", 0.3)
carte("c-piege", '<div class="titre" style="text-align:center">⚠️ Le piège</div><div class="cadenas" id="cad">?</div>'
      '<div class="ligne petit" id="pg1" style="justify-content:center">que personne ne te dit</div>', mot(15, "piège") - 0.15, fin(15), cls="orange", snd="coup-mystere")
pop("#cad", mot(15, "piège"), "verrou", 0.3)
montre("#pg1", mot(15, "personne"), "battement-mystere", 0.3)

# 16-17 : il ne regarde pas la vidéo, il lit la transcription
TRANS = ('<div class="trans" id="trans"><b>📄 Transcription</b><p>« … donc ici, on dérive les deux côtés… »</p>'
         '<p>« … retenez bien cette formule… »</p><p>« … passons à l\'exemple suivant… »</p></div>')
ecran("e-trans", [(T[16][0], "prof-equations"), (mot(16, "lit"), "cours-medecine")], T[16][0] - 0.05, fin(17), extra=TRANS,
      titre="🎓 cours-complet.mp4", snd="deverrouille")
badge("b-regarde", "👁️ Il ne regarde pas", mot(16, "regarde"), mot(16, "lit") - 0.05, snd="buzz-faux", top=1110, cls="rouge")
montre("#trans", mot(16, "transcription"), "papier-glisse", 0.32, dy=60)
badge("b-lit", "📄 Il lit ce qui est dit", mot(16, "transcription"), fin(17), snd="revelation", top=1110)
son(mot(17, "transcription"), "swoosh-accent", 0.22)

# 18-19 : conditions
carte("c-cond", '<div class="titre">✅ Pour que ça marche</div>'
      '<div class="ligne" id="cd1">🌍 Vidéo publique <i>✓</i></div>'
      '<div class="ligne" id="cd2">💬 Avec sous-titres <i>✓</i></div>'
      '<div class="ligne petit" id="cd3">🤖 Les automatiques suffisent <i>✓</i></div>'
      '<div class="ligne" id="cd4">🚫 Sans sous-titres <b class="non">pas de résumé</b></div>',
      T[18][0] - 0.1, fin(19), snd="papier-glisse")
montre("#cd1", mot(18, "publique"), "coche")
montre("#cd2", mot(18, "sous-titres"), "coche")
montre("#cd3", mot(19, "automatiques"), "coche")
montre("#cd4", mot(19, "Sans"), "erreur-clic", 0.3)

# 20-21 : ce qui est écrit au tableau sans être dit
ecran("e-tab", [(T[20][0], "prof-formule", 2.5), (mot(20, "dire"), "craie-interro"), (T[21][0], "prof-chimie")], T[20][0] - 0.05, fin(21),
      titre="🎓 cours-complet.mp4", extra='<div class="tampon" id="tamp">🙈 PAS VU</div>', snd="interrupteur")
pop("#tamp", mot(20, "voit"), "censure", 0.3)
son(mot(20, "tableau"), "stylo", 0.3)
badge("b-muet", "Prof muet = résumé vide", mot(21, "tableau"), fin(21), snd="impact-basse", top=1110, cls="rouge")

# 22 : alors regarde la vidéo
badge("b-regarde2", "👀 Là, tu regardes la vidéo", mot(22, "regardes"), fin(22), snd="pop-sec", top=1160)

# 23 : à retenir (mot pour mot, tenu jusqu'à la fin)
son(T[23][0] - 0.5, "riser-tech", 0.3)
carte("c-ret", '<div class="titre" style="text-align:center">À RETENIR</div>'
      '<div class="retenir"><span id="rt1">L\'IA résume ce qui est dit,</span> <span id="rt2">pas ce qui est montré.</span></div>',
      T[23][0] - 0.1, DUREE + 1, y=430, cls="orange", snd="revelation")
montre("#rt1", mot(23, "l'IA"), "tic")
montre("#rt2", mot(23, "pas"), "impact-basse", 0.32)

# 24 : Marc se rendort
badge("b-zzz", "💤 Zzz… réveil à 40:00", mot(24, "quarantième"), T[25][0] + 0.3, snd="sonnerie", top=1180)
son(mot(24, "Bon"), "swell-court", 0.2)

# 25 : question finale
carte("c-q", '<div class="titre gros" style="text-align:center;margin:0">Et toi, ta vidéo la plus longue pour réviser ? 💬</div>',
      mot(25, "vidéo") - 0.2, DUREE + 1, y=1150, cls="sans-cadre", snd="notif-magique")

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
print(DUREE, "s,", len(PLANS), "plans,", len(SONS), "bruitages,", len(VID), "vidéos")
