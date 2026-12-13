#!/usr/bin/env python3
"""Briques communes (copiées de videos/riemann-claude/tools/construire.py) : style « Motion bleu »."""
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
import json
MOTS = json.loads((ICI / "assets/mots.json").read_text())
W = lambda i: MOTS[i]["start"]
WE = lambda i: MOTS[i]["end"]
DUREE = 130.6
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
    texte = texte.replace(" ?", "\u202f?").replace(" :", "\u202f:").replace(" !", "\u202f!")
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
    recadre(t + 0.1, {"droite": -20, "gauche": 20, "bas": 0}[depuis], -15 if depuis == "bas" else 0)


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
    H.append(f'<div class="raccord" id="{rid}" style="opacity: 0; background: {couleur}; clip-path: inset({y + 160}px {1920 - x - w + 160}px {1080 - y - h + 160}px {x + 160}px round {rayon}px)"></div>')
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
    H.append(f'<div class="raccord" id="{rid}" style="opacity: 0; background: {couleur}; clip-path: circle(40px at {cx + 160}px {cy + 160}px)"></div>')
    j(f'tl.set("#{rid}", {{ opacity: 1 }}, {r(t)});')
    j(f'tl.to("#{rid}", {{ clipPath: "circle(2500px at {cx + 160}px {cy + 160}px)", duration: {d}, ease: "power3.in" }}, {r(t)});')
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


CAM_N = [0]
# règle de l'utilisateur (5 déc. 2026) : un plan statique fait partir le spectateur ; la caméra bouge toujours,
# ni trop vite ni trop lentement (zoom de 6 à 8 % et panoramique de 60 à 80 px sur la durée du plan, en douceur).
CAM_MOTIFS = [(1.00, 1.05, -30, 30, -0.25, 0.25), (1.05, 1.00, 30, -30, 0.2, -0.2), (1.00, 1.05, 25, -30, 0.0, 0.3),
              (1.01, 1.055, -28, 28, 0.25, -0.15)]


def poussee(t, d):
    s0, s1, x0, x1, r0, r1 = CAM_MOTIFS[CAM_N[0] % len(CAM_MOTIFS)]
    CAM_N[0] += 1
    j(f'tl.fromTo("#pousse", {{ scale: {s0}, x: {x0}, rotation: {r0} }}, {{ scale: {s1}, x: {x1}, rotation: {r1}, duration: {r(d)}, ease: "sine.inOut", immediateRender: false }}, {r(t)});')
    j(f'tl.to("#recadre", {{ x: 0, y: 0, duration: 0.6, ease: "power2.inOut" }}, {r(t)});')


def recadre(t, x, y=0, d=1.4):
    """La caméra glisse vers l'élément qui vient d'arriver (suivi), en douceur."""
    j(f'tl.to("#recadre", {{ x: {x}, y: {y}, duration: {d}, ease: "power2.inOut" }}, {r(t)});')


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
    import html as _h
    spans = "".join(f'<span id="{eid}-{k}" style="opacity: 0">{"&nbsp;" if c == " " else _h.escape(c)}</span>' for k, c in enumerate(texte))
    for k in range(len(texte)):
        j(f'tl.set("#{eid}-{k}", {{ opacity: 1 }}, {r(t + pas * k)});')
    son(t, "clavier-doux", 0.22, d=r(pas * len(texte) + 0.1))
    return spans, t + pas * len(texte)


