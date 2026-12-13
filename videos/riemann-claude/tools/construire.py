#!/usr/bin/env python3
"""« L'hypothèse de Riemann et Claude » : vidéo horizontale 1920×1080, sans voix, musique + bruitages.
Style « Motion bleu » (hyperframes-style/style-motion-bleu.md). Écrit index.html.
Faits (sources : AFP/Phys.org 20 nov. 2026, IBM Think, page de M. Rubinstein à Waterloo) : annonce de Levent Alpöge
(Anthropic) le 20 nov. 2026, note de 4 pages ; preuve en Lean de 175 187 fichiers, ~17 millions de lignes ; vérification
machine sans erreur (21 nov.), 1 484 729 déclarations ; version compacte ~76 000 lignes (25 nov.), acceptée par 6 noyaux
(26 nov.) ; pas encore de relecture humaine ni de publication. Premiers zéros de ζ : 14,13 ; 21,02 ; 25,01 ; 30,42 ; ..."""
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
B = lambda k: round(0.193 + 0.4651 * k, 3)  # grille de temps de la musique (129 BPM)
DUREE = 63.6
H, J, SONS = [], [], []
N = [0]


def j(s):
    J.append(s)


def r(x):
    return round(x, 3)


def son(t, f, v=0.4, d=None):
    SONS.append((r(t), f, v, d))


def nid(p="e"):
    N[0] += 1
    return f"{p}{N[0]}"


# ---------------------------------------------------------------- briques
def ligne(texte, x, y, taille, couleur="#fff", cle=False, align="left", w=900, poids=800, parent=None, accent=None, ls=None):
    """Une ligne de mots ; renvoie (id_ligne, [ids des mots], id_souligne, id_point)."""
    lid = nid("l")
    mots = texte.split(" ")
    pt = ""
    if mots[-1][-1] in ".,?!" and len(mots[-1]) > 1:
        pt = mots[-1][-1]
        mots[-1] = mots[-1][:-1]
    ids, spans = [], []
    for k, m in enumerate(mots):
        mid = nid("m")
        ids.append(mid)
        if cle and k == len(mots) - 1:
            sid = nid("s")
            col = accent or couleur
            spans.append(f'<span class="cle"><span class="mot" id="{mid}">{m}</span><span class="souligne" id="{sid}" style="background: {col}"></span></span>')
        else:
            spans.append(f'<span class="mot" id="{mid}">{m}</span>')
    sid = sid if cle else None
    pid = None
    html = " ".join(spans)
    if pt:
        pid = nid("p")
        html += f'<span class="pt" id="{pid}">{pt}</span>'
    lsp = ls if ls is not None else (-0.035 if taille >= 90 else -0.02)
    st = (f"left: {x}px; top: {y}px; width: {w}px; text-align: {align}; font-size: {taille}px; color: {couleur}; "
          f"font-weight: {poids}; letter-spacing: {lsp}em")
    (parent if parent is not None else H).append(f'<div class="ligne" id="{lid}" style="{st}">{html}</div>')
    return lid, ids, sid, pid


def mot(mid, t):
    j(f'tl.fromTo("#{mid}", {{ opacity: 0, y: 34, filter: "blur(14px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.32, ease: "power3.out", immediateRender: false }}, {r(t)});')


def dit(L, t, pas=0.16, souligne_apres=0.22, son_cle=None):
    """Fait arriver les mots d'une ligne à partir de t ; souligne et point à la fin."""
    lid, ids, sid, pid = L
    for k, m in enumerate(ids):
        mot(m, t + pas * k)
    fin = t + pas * (len(ids) - 1)
    if sid:
        j(f'tl.to("#{sid}", {{ scaleX: 1, duration: 0.35, ease: "power3.inOut" }}, {r(fin + souligne_apres)});')
        if son_cle:
            son(fin + 0.02, son_cle, 0.3)
    if pid:
        tp = fin + (souligne_apres + 0.3 if sid else 0.18)
        j(f'tl.fromTo("#{pid}", {{ opacity: 0, scale: 0.2 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }}, {r(tp)});')
        son(tp, "touche", 0.22)
    return fin


def reduit(lid, t, s=0.55, dy=-40, op=0.75):
    j(f'tl.to("#{lid}", {{ scale: {s}, y: {dy}, opacity: {op}, duration: 0.45, ease: "power3.inOut" }}, {r(t)});')


def sort(sels, t, d=0.3, dy=-50):
    s = ", ".join("#" + x for x in sels)
    j(f'tl.to("{s}", {{ opacity: 0, y: "+={dy}", filter: "blur(12px)", duration: {d}, ease: "power2.in" }}, {r(t)});')


def entre_carte(cid, t, depuis="droite", d=0.6):
    rot = {"droite": 14, "gauche": -14, "bas": 0}[depuis]
    dx = {"droite": 160, "gauche": -160, "bas": 0}[depuis]
    dy = 120 if depuis == "bas" else 30
    j(f'tl.fromTo("#{cid}", {{ opacity: 0, x: {dx}, y: {dy}, rotationY: {rot}, transformPerspective: 1400, scale: 0.92, filter: "blur(14px)" }}, '
      f'{{ opacity: 1, x: 0, y: 0, rotationY: 0, scale: 1, filter: "blur(0px)", duration: {d}, ease: "power3.out", immediateRender: false }}, {r(t)});')
    son(t, "swoosh-court", 0.28)


def flou_geste(sel, t, d, pic):
    j(f'tl.to("{sel}", {{ keyframes: [{{ filter: "blur({pic}px)", duration: {d / 2}, ease: "power2.in" }}, {{ filter: "blur(0px)", duration: {d / 2}, ease: "power2.out" }}] }}, {r(t)});')


FONDS = {"sombre": "#fond-sombre", "bleu": "#fond-bleu", "clair": "#fond-clair"}


def fond(nom, t):
    for k, sel in FONDS.items():
        j(f'tl.set("{sel}", {{ opacity: {1 if k == nom else 0} }}, {r(t)});')


def raccord_carte(rect, couleur, t, nom_fond, rayon=32, d=0.55):
    """La carte (rect = x, y, w, h) prend la couleur du fond suivant et remplit l'écran."""
    x, y, w, h = rect
    rid = nid("r")
    H.append(f'<div class="raccord" id="{rid}" style="opacity: 0; background: {couleur}; clip-path: inset({y}px {1920 - x - w}px {1080 - y - h}px {x}px round {rayon}px)"></div>')
    j(f'tl.fromTo("#{rid}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12, immediateRender: false }}, {r(t)});')
    j(f'tl.to("#{rid}", {{ clipPath: "inset(0px 0px 0px 0px round 0px)", duration: {d}, ease: "power3.inOut" }}, {r(t + 0.1)});')
    flou_geste("#" + rid, t + 0.1, d, 16)
    camera_coup(t + 0.1, d)
    fond(nom_fond, t + 0.1 + d)
    j(f'tl.set("#{rid}", {{ opacity: 0 }}, {r(t + 0.12 + d)});')
    son(t + 0.05, "whoosh-cine", 0.32)
    traits(t + 0.3)


def raccord_rideau(couleur, t, nom_fond, d=0.5):
    """Un panneau monte du bas avec un flou de vitesse et devient le fond."""
    rid = nid("r")
    H.append(f'<div class="raccord" id="{rid}" style="opacity: 0; background: {couleur}; border-radius: 40px 40px 0 0"></div>')
    j(f'tl.set("#{rid}", {{ opacity: 1 }}, {r(t)});')
    j(f'tl.fromTo("#{rid}", {{ y: 1100 }}, {{ y: 0, duration: {d}, ease: "power3.inOut", immediateRender: false }}, {r(t)});')
    flou_geste("#" + rid, t, d, 22)
    fond(nom_fond, t + d)
    j(f'tl.set("#{rid}", {{ opacity: 0 }}, {r(t + d + 0.02)});')
    son(t, "souffle-air", 0.3)
    traits(t + 0.2)


def raccord_rond(cx, cy, couleur, t, nom_fond, d=0.55):
    rid = nid("r")
    H.append(f'<div class="raccord" id="{rid}" style="opacity: 0; background: {couleur}; clip-path: circle(40px at {cx}px {cy}px)"></div>')
    j(f'tl.set("#{rid}", {{ opacity: 1 }}, {r(t)});')
    j(f'tl.to("#{rid}", {{ clipPath: "circle(2300px at {cx}px {cy}px)", duration: {d}, ease: "power3.in" }}, {r(t)});')
    fond(nom_fond, t + d)
    j(f'tl.set("#{rid}", {{ opacity: 0 }}, {r(t + d + 0.02)});')
    son(t, "zoom-in", 0.35)


def raccord_flou(t, nom_fond):
    """Zoom avant rapide flouté ; le fond change au pic du flou."""
    j(f'tl.to("#camera", {{ keyframes: [{{ scale: 1.12, filter: "blur(18px)", duration: 0.25, ease: "power2.in" }}, {{ scale: 1, filter: "blur(0px)", duration: 0.3, ease: "power2.out" }}] }}, {r(t)});')
    fond(nom_fond, t + 0.25)
    son(t, "souffle-cine", 0.32)


def camera_coup(t, d):
    j(f'tl.to("#camera", {{ keyframes: [{{ scale: 1.035, duration: {d / 2}, ease: "power2.in" }}, {{ scale: 1, duration: {d / 2}, ease: "power2.out" }}] }}, {r(t)});')


def traits(t):
    j(f'tl.fromTo(".trait", {{ x: -400, opacity: 0.8 }}, {{ x: 2400, opacity: 0, duration: 0.7, ease: "power2.in", stagger: 0.05, immediateRender: false }}, {r(t)});')


def poussee(t, d):
    j(f'tl.fromTo("#pousse", {{ scale: 1 }}, {{ scale: 1.035, duration: {r(d)}, ease: "none", immediateRender: false }}, {r(t)});')


def scene(sid, t0, t1):
    j(f'tl.set("#{sid}", {{ opacity: 1 }}, {r(t0)});')
    j(f'tl.set("#{sid}", {{ opacity: 0 }}, {r(t1)});')
    poussee(t0, t1 - t0)


def carte_media(cid, src, x, y, w, h, t0, t1, video=True, depart=0.5, teinte="bleu", parent=None):
    """Image ou vraie vidéo en noir et blanc, teintée, dans une carte arrondie, avec un lent zoom (image animée)."""
    tag = (f'<video id="{cid}-v" class="clip media" src="{src}" data-start="{r(t0)}" data-duration="{r(t1 - t0)}" data-media-start="{depart}" '
           f'data-track-index="{5 + N[0] % 4}" muted playsinline></video>') if video else f'<img id="{cid}-v" class="media" src="{src}" alt="" />'
    voile = {"bleu": "rgba(38,69,182,0.55)", "sombre": "rgba(20,32,90,0.5)", "clair": "rgba(0,0,0,0)"}[teinte]
    (parent if parent is not None else H).append(
        f'<div class="carte-media" id="{cid}" style="left: {x}px; top: {y}px; width: {w}px; height: {h}px; opacity: 0">{tag}'
        f'<div class="teinte" style="background: {voile}"></div></div>')
    j(f'tl.fromTo("#{cid}-v", {{ scale: 1.18 }}, {{ scale: 1.02, duration: {r(t1 - t0)}, ease: "none", immediateRender: false }}, {r(t0)});')


def coins(cid, x, y, w, h, t, parent=None):
    """Quatre équerres de viseur qui se resserrent autour d'un objet."""
    (parent if parent is not None else H).append(
        f'<div class="coins" id="{cid}" style="left: {x}px; top: {y}px; width: {w}px; height: {h}px; opacity: 0">'
        '<i class="c1"></i><i class="c2"></i><i class="c3"></i><i class="c4"></i></div>')
    j(f'tl.fromTo("#{cid}", {{ opacity: 0, scale: 1.25 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "power3.out", immediateRender: false }}, {r(t)});')
    son(t, "zoom-in", 0.22)


def puce(texte, x, y, sombre=True, parent=None):
    pid = nid("c")
    cls = "puce" + ("" if sombre else " clair")
    (parent if parent is not None else H).append(f'<div class="{cls}" id="{pid}" style="left: {x}px; top: {y}px">{texte}<span class="barre"></span></div>')
    return pid


def montre_puce(pid, t, s=True):
    j(f'tl.fromTo("#{pid}", {{ opacity: 0, y: 26, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out", immediateRender: false }}, {r(t)});')
    if s:
        son(t, "pop-click", 0.2)


def barre_puce(pid, t):
    j(f'tl.to("#{pid} .barre", {{ scaleX: 1, duration: 0.22, ease: "power2.inOut" }}, {r(t)});')
    j(f'tl.to("#{pid}", {{ opacity: 0.45, duration: 0.2 }}, {r(t + 0.1)});')
    son(t, "clic", 0.3)


def compteur(eid, t, a, b, d, fmt="espaces", suffixe=""):
    j(f'(() => {{ const o = {{ v: {a} }}; tl.to(o, {{ v: {b}, duration: {d}, ease: "power2.out", onUpdate: () => {{ '
      f'document.getElementById("{eid}").textContent = nombre(o.v) + "{suffixe}"; }} }}, {r(t)}); }})();')
    son(t, "compteur", 0.22, d=min(d, 3.0))


def tape(eid, texte, t, pas=0.045, parent_html=None):
    """Texte tapé lettre par lettre (spans) ; renvoie le html et l'instant de fin."""
    spans = "".join(f'<span id="{eid}-{k}" style="opacity: 0">{"&nbsp;" if c == " " else c}</span>' for k, c in enumerate(texte))
    for k in range(len(texte)):
        j(f'tl.set("#{eid}-{k}", {{ opacity: 1 }}, {r(t + pas * k)});')
    son(t, "clavier-doux", 0.22, d=r(pas * len(texte) + 0.1))
    return spans, t + pas * len(texte)


# ================================================================ SCÈNE 1 (0 → 4,85) : sombre — 1859, Riemann
S1 = []
scene("sc1", 0, B(10))
carte_media("riem", "assets/img/riemann.jpg", 1100, 150, 600, 680, 0, B(11), video=False, teinte="sombre", parent=S1)
coins("co1", 1080, 130, 640, 720, B(4), parent=S1)
entre_carte("riem", 0.25, "droite", 0.7)
L1 = ligne("Une question", 150, 330, 76, parent=S1)
L2 = ligne("posée en", 150, 420, 76, parent=S1)
L3 = ligne("1859.", 150, 500, 190, cle=True, parent=S1)
dit(L1, B(2)); dit(L2, B(3)); dit(L3, B(4), son_cle="impact-basse")
c1 = puce("Bernhard Riemann, mathématicien", 1150, 880, parent=S1)
montre_puce(c1, B(6))
H.append('<div class="scene" id="sc1">' + "".join(S1) + "</div>")
raccord_carte((1100, 150, 600, 680), "#F1F3F8", B(9.4), "clair")

# ================================================================ SCÈNE 2 (4,85 → 9,5) : clair — la fonction zêta et ses zéros
S2 = []
t2 = B(10)
scene("sc2", t2, B(20))
f_html, f_fin = tape("zeta", "ζ(s) = 1 + 1/2ˢ + 1/3ˢ + 1/4ˢ + …", t2 + 0.5, 0.04)
S2.append(f'<div class="carte claire" id="form" style="left: 150px; top: 520px; width: 760px; height: 230px; opacity: 0">'
          f'<div class="label">La fonction zêta</div><div class="formule">{f_html}</div></div>')
entre_carte("form", t2 + 0.15, "gauche")
L4 = ligne("Ses zéros", 150, 210, 64, couleur="#0F1A4F", parent=S2)
L5 = ligne("sur une seule", 150, 290, 64, couleur="#0F1A4F", parent=S2)
L6 = ligne("ligne ?", 150, 360, 130, couleur="#1B37A5", cle=True, accent="#1B37A5", parent=S2)
dit(L4, B(13)); dit(L5, B(14)); dit(L6, B(15), son_cle="impact-basse")
# plan complexe : bande critique, droite Re(s) = 1/2, zéros qui apparaissent
ZEROS = [14.13, 21.02, 25.01, 30.42, 32.94, 37.59, 40.92, 43.33, 48.01, 49.77]
PX, PY, PW, PH = 1060, 120, 700, 840
svg = [f'<svg id="plan" viewBox="0 0 {PW} {PH}" style="position: absolute; left: {PX}px; top: {PY}px; width: {PW}px; height: {PH}px; opacity: 0">',
       f'<rect x="0" y="0" width="{PW}" height="{PH}" rx="34" fill="#FFFFFF" />',
       f'<rect x="250" y="40" width="200" height="{PH - 80}" fill="#E8ECFA" />',
       f'<line x1="60" y1="{PH - 90}" x2="{PW - 40}" y2="{PH - 90}" stroke="#9AA3C2" stroke-width="3" />',
       f'<line x1="250" y1="40" x2="250" y2="{PH - 40}" stroke="#9AA3C2" stroke-width="3" />',
       f'<line id="critique" x1="350" y1="{PH - 60}" x2="350" y2="40" stroke="#1B37A5" stroke-width="6" stroke-linecap="round" stroke-dasharray="900" stroke-dashoffset="900" />',
       f'<text x="370" y="{PH - 30}" font-size="30" font-weight="800" fill="#1B37A5" font-family="Inter Tight">Re(s) = ½</text>',
       f'<text x="262" y="{PH - 104}" font-size="24" fill="#7A84A8" font-family="Inter Tight">0</text>',
       f'<text x="452" y="{PH - 104}" font-size="24" fill="#7A84A8" font-family="Inter Tight">1</text>']
for k, z in enumerate(ZEROS):
    y = PH - 90 - z * 13.2
    svg.append(f'<circle id="z{k}" cx="350" cy="{y:.0f}" r="13" fill="#2341C9" opacity="0" />')
svg.append(f'<text id="zlab" x="380" y="{PH - 90 - 14.13 * 13.2 + 10:.0f}" font-size="28" font-weight="700" fill="#0F1A4F" font-family="JB Mono" opacity="0">½ + 14,13 i</text>')
svg.append("</svg>")
S2.append("".join(svg))
j(f'tl.fromTo("#plan", {{ opacity: 0, x: 140, rotationY: 14, transformPerspective: 1400, filter: "blur(14px)" }}, {{ opacity: 1, x: 0, rotationY: 0, filter: "blur(0px)", duration: 0.6, ease: "power3.out", immediateRender: false }}, {r(B(12))});')
son(B(12), "swoosh-court", 0.28)
j(f'tl.to("#critique", {{ strokeDashoffset: 0, duration: 0.9, ease: "power3.inOut" }}, {r(B(13))});')
son(B(13), "swell-court", 0.25)
for k in range(len(ZEROS)):
    t = B(14.5) + 0.2 * k
    j(f'tl.fromTo("#z{k}", {{ opacity: 0, scale: 0, transformOrigin: "50% 50%" }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2.5)", immediateRender: false }}, {r(t)});')
    if k % 2 == 0:
        son(t, "tic", 0.22)
j(f'tl.to("#zlab", {{ opacity: 1, duration: 0.3 }}, {r(B(15) + 0.1)});')
H.append('<div class="scene" id="sc2">' + "".join(S2) + "</div>")
raccord_flou(B(19.5), "sombre")

# ================================================================ SCÈNE 3 (9,5 → 14,1) : sombre — 167 ans, mur d'images
S3 = []
t3 = B(20)
scene("sc3", t3, B(30))
mur = ['<div id="mur" style="position: absolute; left: 980px; top: 110px; width: 820px; height: 860px; opacity: 0">']
imgs = [f"assets/img/murs/m{k}.jpg" for k in range(1, 15)] + ["assets/img/riemann.jpg", "assets/img/hilbert.jpg"]
for k in range(20):
    col, row = k % 4, k // 4
    src = imgs[(k * 7) % len(imgs)]
    mur.append(f'<div class="vignette" id="v{k}" style="left: {col * 205}px; top: {row * 172}px"><img src="{src}" alt="" /></div>')
mur.append('<div id="lueur" class="vignette allumee" style="left: 205px; top: 172px"><img src="assets/img/hilbert.jpg" alt="" /></div></div>')
S3.append("".join(mur))
j(f'tl.fromTo("#mur", {{ opacity: 0, scale: 1.08, filter: "blur(12px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.7, ease: "power3.out", immediateRender: false }}, {r(t3 + 0.1)});')
son(t3 + 0.1, "swell-court", 0.25)
for k, (cx, cy) in enumerate([(410, 344), (615, 516), (0, 516), (410, 688), (615, 0)]):
    j(f'tl.to("#lueur", {{ x: {cx - 205}, y: {cy - 172}, duration: 0.5, ease: "power3.inOut" }}, {r(B(22) + 0.93 * k)});')
    son(B(22) + 0.93 * k, "balaie-petit", 0.18)
S3.append('<div class="ligne" style="left: 150px; top: 300px; width: 800px; font-size: 230px; color: #fff; font-weight: 800; letter-spacing: -0.04em"><span id="ans">0</span></div>')
j(f'tl.fromTo("#ans", {{ opacity: 0, filter: "blur(14px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.3, immediateRender: false }}, {r(t3 + 0.2)});')
compteur("ans", t3 + 0.2, 0, 167, 1.6)
L7 = ligne("ans sans réponse.", 150, 540, 76, parent=S3)
dit(L7, B(24))
for k, txt in enumerate(["Hilbert la met sur sa liste, 1900", "Prix du millénaire : 1 million $"]):
    c = puce(txt, 150, 690 + 90 * k, parent=S3)
    montre_puce(c, B(25) + 0.45 * k)
H.append('<div class="scene" id="sc3">' + "".join(S3) + "</div>")
raccord_rideau("#2645B6", B(29.4), "bleu")

# ================================================================ SCÈNE 4 (14,1 → 18,8) : bleu — tableaux noirs, avancées
S4 = []
t4 = B(30)
scene("sc4", t4, B(40))
carte_media("tab", "assets/video/4616.mp4", 150, 200, 860, 520, t4, B(41), teinte="bleu", depart=0.5, parent=S4)
entre_carte("tab", t4 + 0.1, "gauche")
L8 = ligne("Des avancées,", 1090, 300, 70, parent=S4)
L9 = ligne("pas de preuve.", 1090, 380, 120, cle=True, parent=S4)
dit(L8, B(31)); dit(L9, B(33), son_cle="impact-basse")
for k, txt in enumerate(["1914 · une infinité de zéros sur la ligne", "1989 · plus de 40 % des zéros", "2018 · une preuve annoncée, non acceptée"]):
    c = puce(txt, 1090, 590 + 88 * k, parent=S4)
    montre_puce(c, B(34) + 0.4 * k)
    if k == 2:
        barre_puce(c, B(38))
H.append('<div class="scene" id="sc4">' + "".join(S4) + "</div>")
raccord_carte((150, 200, 860, 520), "#F1F3F8", B(39.4), "clair")

# ================================================================ SCÈNE 5 (18,8 → 23,4) : clair — un mathématicien et Claude
S5 = []
t5 = B(40)
scene("sc5", t5, B(50))
L10 = ligne("Puis un mathématicien", 150, 330, 66, couleur="#0F1A4F", parent=S5)
L11 = ligne("s'allie à une", 150, 410, 66, couleur="#0F1A4F", parent=S5)
L12 = ligne("IA.", 150, 480, 170, couleur="#1B37A5", cle=True, accent="#1B37A5", parent=S5)
dit(L10, B(41)); dit(L11, B(43)); dit(L12, B(44), son_cle="impact-basse")
S5.append('<div class="carte claire" id="duo" style="left: 1080px; top: 300px; width: 660px; height: 420px; opacity: 0">'
          '<div class="pers"><div class="avatar">LA</div><div><b>Levent Alpöge</b><span>Mathématicien, Anthropic</span></div></div>'
          '<div class="lien" id="lien"></div>'
          '<div class="pers ia"><div class="avatar ia"><img src="assets/img/logo-claude.svg" alt="" /></div><div><b>Claude</b><span>Assistant IA, Anthropic</span></div></div></div>')
entre_carte("duo", B(42), "droite")
j(f'tl.fromTo("#lien", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.5, ease: "power3.inOut", immediateRender: false }}, {r(B(45))});')
son(B(45), "scintille", 0.22)
H.append('<div class="scene" id="sc5">' + "".join(S5) + "</div>")
raccord_rideau("#0B0F24", B(49.4), "sombre")

# ================================================================ SCÈNE 6 (23,4 → 28,1) : sombre — la preuve s'écrit en Lean (montée vers le temps fort)
S6 = []
t6 = B(50)
scene("sc6", t6, B(60))
CODE = ["theorem riemann_hypothesis :", "  ∀ s : ℂ, riemannZeta s = 0 →", "  ¬ trivialZero s → s.re = 1 / 2 := by", "  intro s hs htriv", "  …"]
lignes_code = []
tc = t6 + 0.7
for k, c in enumerate(CODE):
    sp, tc2 = tape(f"lc{k}", c, tc, 0.03)
    lignes_code.append(f'<div class="code-l"><i>{k + 1}</i>{sp}</div>')
    tc = tc2 + 0.12
S6.append('<div class="carte sombre" id="lean" style="left: 150px; top: 230px; width: 980px; height: 520px; opacity: 0">'
          '<div class="haut"><span><span class="point-rec"></span>Lean 4</span><b>illustration</b></div><div class="code">' + "".join(lignes_code) + "</div></div>")
entre_carte("lean", t6 + 0.2, "gauche")
L13 = ligne("La preuve", 1230, 340, 66, parent=S6)
L14 = ligne("s'écrit en", 1230, 420, 66, parent=S6)
L15 = ligne("code.", 1230, 500, 150, cle=True, parent=S6)
dit(L13, B(53)); dit(L14, B(54)); dit(L15, B(55), son_cle="impact-basse")
coins("co6", 130, 210, 1020, 560, B(57), parent=S6)
son(B(56), "riser-synth", 0.34, d=r(B(60) - B(56)))
H.append('<div class="scene" id="sc6">' + "".join(S6) + "</div>")
raccord_carte((150, 230, 980, 520), "#2645B6", B(59.4), "bleu")

# ================================================================ SCÈNE 7 (28,1 → 32,7) : bleu — TEMPS FORT : 20 novembre 2026
S7 = []
t7 = B(60)
scene("sc7", t7, B(70))
son(t7, "trailer-impact", 0.32)
H.append('<div class="flash" id="flash7"></div>')
j(f'tl.fromTo("#flash7", {{ opacity: 0.7 }}, {{ opacity: 0, duration: 0.35, immediateRender: false }}, {r(t7)});')
L16 = ligne("20 novembre", 0, 150, 150, align="center", w=1920, parent=S7)
L17 = ligne("2026.", 0, 300, 150, align="center", w=1920, cle=True, parent=S7)
dit(L16, t7 + 0.05, pas=0.2); dit(L17, B(62))
S7.append('<div class="carte claire" id="note" style="left: 360px; top: 560px; width: 1200px; height: 330px; opacity: 0">'
          '<div class="label">remark.pdf · 4 pages · Levent Alpöge</div>'
          '<div class="citation" id="cit">« Je crois avoir, avec Claude, découvert une preuve de l\'hypothèse de Riemann. »</div></div>')
entre_carte("note", B(63), "bas")
j(f'tl.fromTo("#cit", {{ opacity: 0, filter: "blur(10px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.6, ease: "power2.out", immediateRender: false }}, {r(B(63.6))});')
son(B(63.6), "revelation", 0.3)
H.append('<div class="scene" id="sc7">' + "".join(S7) + "</div>")
raccord_flou(B(69.5), "sombre")

# ================================================================ SCÈNE 8 (32,7 → 37,3) : sombre — 175 187 fichiers, 17 millions de lignes
S8 = []
t8 = B(70)
scene("sc8", t8, B(80))
mur_code = ['<div id="murcode">']
for k in range(16):
    mur_code.append(f'<div class="ligne-code" style="top: {k * 70}px; width: {420 + (k * 137) % 700}px"></div>')
mur_code.append("</div>")
S8.append("".join(mur_code))
j(f'tl.fromTo("#murcode", {{ y: 0, opacity: 0 }}, {{ y: -500, opacity: 1, duration: {r(B(80) - t8)}, ease: "none", immediateRender: false }}, {r(t8)});')
S8.append('<div class="chiffre" style="top: 200px"><span id="n1">0</span><small>fichiers</small></div>')
S8.append('<div class="chiffre gros-chiffre" style="top: 430px"><span id="n2">0</span><small>lignes de code</small></div>')
j(f'tl.fromTo("#n1", {{ opacity: 0, filter: "blur(12px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.3, immediateRender: false }}, {r(t8 + 0.15)});')
compteur("n1", t8 + 0.15, 0, 175187, 1.4)
j(f'tl.fromTo("#n2", {{ opacity: 0, filter: "blur(12px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.3, immediateRender: false }}, {r(B(74))});')
compteur("n2", B(74), 0, 17000000, 1.8)
L18 = ligne("Bien trop long pour être relu à la main.", 0, 830, 56, align="center", w=1920, parent=S8)
dit(L18, B(75.5), pas=0.1)
H.append('<div class="scene" id="sc8">' + "".join(S8) + "</div>")
raccord_rideau("#F1F3F8", B(79.4), "clair")

# ================================================================ SCÈNE 9 (37,3 → 42,0) : clair — vérifiée par la machine
S9 = []
t9 = B(80)
scene("sc9", t9, B(90))
L19 = ligne("Alors c'est la", 150, 320, 66, couleur="#0F1A4F", parent=S9)
L20 = ligne("machine", 150, 400, 150, couleur="#1B37A5", parent=S9, ls=-0.04)
L21 = ligne("qui vérifie.", 150, 560, 66, couleur="#0F1A4F", cle=True, accent="#1B37A5", parent=S9)
dit(L19, B(81)); dit(L20, B(82)); dit(L21, B(83))
VERIF = ["Compile sans aucune erreur", "3 axiomes standard seulement", "1 484 729 déclarations vérifiées", "Validée par 6 vérificateurs différents"]
rows = []
for k, v in enumerate(VERIF):
    rows.append(f'<div class="verif" style="top: {110 + k * 100}px"><span class="ok" id="ok{k}">✓</span>{v}<span class="inter" id="iv{k}"><i></i></span></div>')
S9.append('<div class="carte claire" id="check" style="left: 1000px; top: 260px; width: 780px; height: 540px; opacity: 0">'
          '<div class="label">Vérification · 21–26 nov. 2026</div>' + "".join(rows) + "</div>")
entre_carte("check", B(81.5), "droite")
for k in range(len(VERIF)):
    t = B(84) + 0.62 * k
    j(f'tl.to("#iv{k}", {{ backgroundColor: "#2341C9", duration: 0.2, ease: "power2.inOut" }}, {r(t)});')
    j(f'tl.to("#iv{k} i", {{ x: 42, duration: 0.22, ease: "power3.inOut" }}, {r(t)});')
    j(f'tl.fromTo("#ok{k}", {{ opacity: 0.2, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }}, {r(t)});')
    son(t, "interrupteur", 0.3)
    son(t + 0.08, "coche", 0.25)
H.append('<div class="scene" id="sc9">' + "".join(S9) + "</div>")
raccord_carte((1000, 260, 780, 540), "#2645B6", B(89.4), "bleu")

# ================================================================ SCÈNE 10 (42,0 → 46,6) : bleu — la version compacte
S10 = []
t10 = B(90)
scene("sc10", t10, B(100))
L22 = ligne("5 jours plus tard, plus de", 150, 230, 66, parent=S10)
L23 = ligne("200 fois plus courte.", 150, 310, 120, cle=True, parent=S10)
dit(L22, t10 + 0.1); dit(L23, B(92), son_cle="impact-basse")
S10.append('<div class="barres" style="top: 560px">'
           '<div class="barre-l"><span>Preuve d\'origine · 20 nov.</span><div class="jauge"><i id="j1"></i></div><b>17 000 000 lignes</b></div>'
           '<div class="barre-l"><span>Version compacte · 25 nov.</span><div class="jauge"><i id="j2"></i></div><b>76 000 lignes</b></div></div>')
j(f'tl.fromTo(".barres", {{ opacity: 0, y: 60, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "power3.out", immediateRender: false }}, {r(B(93))});')
son(B(93), "swoosh-court", 0.25)
j(f'tl.fromTo("#j1", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.8, ease: "power3.inOut", immediateRender: false }}, {r(B(94))});')
j(f'tl.fromTo("#j2", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power3.inOut", immediateRender: false }}, {r(B(96))});')
son(B(94), "swell-court", 0.2)
son(B(96), "clic", 0.3)
H.append('<div class="scene" id="sc10">' + "".join(S10) + "</div>")
raccord_rideau("#F1F3F8", B(99.4), "clair")

# ================================================================ SCÈNE 11 (46,6 → 51,3) : clair — réactions
S11 = []
t11 = B(100)
scene("sc11", t11, B(110))
L24 = ligne("Les mathématiciens", 0, 130, 66, couleur="#0F1A4F", align="center", w=1920, parent=S11)
L25 = ligne("sont stupéfaits.", 0, 210, 120, couleur="#1B37A5", align="center", w=1920, cle=True, accent="#1B37A5", parent=S11)
dit(L24, t11 + 0.1); dit(L25, B(102))
QUOTES = [("« Sans doute la plus grande chose jamais arrivée en mathématiques. »", "Brian Conrey, spécialiste de la fonction zêta"),
          ("« Si tout se confirme, c'est clairement une étape historique. »", "James Maynard, médaille Fields 2022")]
for k, (q, a) in enumerate(QUOTES):
    S11.append(f'<div class="carte claire citation-carte" id="q{k}" style="left: {200 + k * 790}px; top: 470px; width: 730px; height: 380px; opacity: 0">'
               f'<div class="guillemet">“</div><div class="qtxt">{q}</div><div class="qaut">{a}</div></div>')
    entre_carte(f"q{k}", B(102.6) + 1.0 * k, "bas")
H.append('<div class="scene" id="sc11">' + "".join(S11) + "</div>")
raccord_flou(B(109.5), "sombre")

# ================================================================ SCÈNE 12 (51,3 → 56,0) : sombre — mais rien n'est encore acquis
S12 = []
t12 = B(110)
scene("sc12", t12, B(120))
L26 = ligne("Mais", 150, 300, 190, cle=True, parent=S12)
L27 = ligne("rien n'est encore acquis.", 150, 520, 66, parent=S12)
dit(L26, t12 + 0.1, son_cle="impact-basse"); dit(L27, B(112))
STATUTS = [("Relecture par des mathématiciens", "en cours"), ("Publication dans une revue", "pas encore"), ("Prix du millénaire", "2 ans d'examen")]
st = []
for k, (a, b) in enumerate(STATUTS):
    st.append(f'<div class="statut" id="st{k}" style="top: {k * 120}px; opacity: 0"><span class="pastille">{k + 1}</span>{a}<b>{b}</b></div>')
S12.append('<div id="statuts" style="position: absolute; left: 1060px; top: 330px; width: 720px">' + "".join(st) + "</div>")
for k in range(3):
    t = B(112.5) + 0.6 * k
    j(f'tl.fromTo("#st{k}", {{ opacity: 0, x: 80, filter: "blur(10px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.4, ease: "power3.out", immediateRender: false }}, {r(t)});')
    son(t, "bouton-tech", 0.25)
coins("co12", 1030, 300, 780, 400, B(117), parent=S12)
H.append('<div class="scene" id="sc12">' + "".join(S12) + "</div>")
raccord_rideau("#2645B6", B(119.4), "bleu")

# ================================================================ SCÈNE 13 (56,0 → 63,6) : bleu — fin
S13 = []
t13 = B(120)
scene("sc13", t13, DUREE)
L28 = ligne("La machine a vérifié.", 0, 330, 76, align="center", w=1920, parent=S13)
L29 = ligne("Aux humains", 0, 450, 76, align="center", w=1920, parent=S13)
L30 = ligne("de comprendre.", 0, 540, 170, align="center", w=1920, cle=True, parent=S13)
dit(L28, t13 + 0.15); dit(L29, B(124)); dit(L30, B(125), son_cle="impact-basse")
S13.append('<div class="pilule" id="pil">Sources : AFP, IBM, Université de Waterloo · nov. 2026</div>')
j(f'tl.fromTo("#pil", {{ opacity: 0, y: 30, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.4, ease: "power3.out", immediateRender: false }}, {r(B(128))});')
son(B(128), "pop-click", 0.22)
H.append('<div class="scene" id="sc13">' + "".join(S13) + "</div>")

# caméra : sans dérive à l'ouverture, la soie bouge lentement
j(f'tl.to("#soie", {{ x: -160, y: -40, rotation: 3, duration: {DUREE}, ease: "none" }}, 0);')

# ---------------------------------------------------------------- audio
import subprocess, functools


@functools.lru_cache(None)
def DUREES_SFX(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ICI / f"assets/sfx/{f}.mp3")],
                         capture_output=True, text=True).stdout
    return round(float(out) - 0.05, 2)


audio = [f'<audio id="musique" src="assets/music/melodie-riemann.wav" data-start="0" data-duration="{DUREE}" data-volume="0.32" data-track-index="20"></audio>']
pistes = {}
for n, (t, f, v, d) in enumerate(sorted(SONS), start=1):
    duree = DUREES_SFX(f)
    dd = d if d else duree
    dd = min(dd, DUREE - t)
    p = 30
    while pistes.get(p, -1) > t - 0.01:
        p += 1
    pistes[p] = t + dd
    audio.append(f'<audio id="sfx-{n:03d}" src="assets/sfx/{f}.mp3" data-start="{t}" data-duration="{r(dd)}" data-volume="{v}" data-track-index="{p}"></audio>')

CSS = (ICI / "tools/styles.css").read_text()
page = f"""<!doctype html>
<html lang="fr" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
{CSS}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUREE}" data-width="1920" data-height="1080">
      <div id="camera">
        <div id="pousse">
          <div id="fond-sombre" class="plein">
            <svg id="soie" viewBox="0 0 2600 1700" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <filter id="flou" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="30" /></filter>
                <filter id="flou2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5" /></filter>
                <linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9AA6C8" stop-opacity="0" /><stop offset="0.5" stop-color="#C9D1E8" stop-opacity="0.5" /><stop offset="1" stop-color="#9AA6C8" stop-opacity="0" /></linearGradient>
              </defs>
              <g filter="url(#flou)" fill="none" stroke="url(#g1)">
                <path d="M-100 500 C 500 200, 1000 900, 1600 600 S 2400 300, 2700 700" stroke-width="190" />
                <path d="M-100 1100 C 600 800, 1200 1500, 1800 1150 S 2500 900, 2700 1300" stroke-width="160" />
              </g>
              <g filter="url(#flou2)" fill="none" stroke="#DCE2F5" stroke-opacity="0.32">
                <path d="M-100 440 C 500 140, 1000 840, 1600 540 S 2400 240, 2700 640" stroke-width="5" />
                <path d="M-100 1040 C 600 740, 1200 1440, 1800 1090 S 2500 840, 2700 1240" stroke-width="4" />
              </g>
            </svg>
          </div>
          <div id="fond-bleu" class="plein"></div>
          <div id="fond-clair" class="plein"></div>
          <div class="trait" style="top: 250px; width: 900px"></div>
          <div class="trait" style="top: 540px; width: 1300px"></div>
          <div class="trait" style="top: 830px; width: 800px"></div>
          {"".join(H)}
        </div>
      </div>
      {chr(10).join("      " + a for a in audio)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      gsap.set(".barre, .souligne", {{ scaleX: 0 }});
      tl.set("#fond-sombre", {{ opacity: 1 }}, 0);
      const nombre = (v) => Math.round(v).toString().replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, "\\u202f");
{chr(10).join("      " + l for l in J)}
    </script>
  </body>
</html>
"""
(ICI / "index.html").write_text(page, encoding="utf-8")
print(f"{DUREE} s, {len(SONS)} bruitages")
