# Le montage, scène par scène (exécuté par construire.py après _tete.py). Chaque mot affiché arrive sur le mot dit (W(i)).
import math


def dits(L, idx, avance=0.06, son_cle=None, souligne_apres=0.22):
    """Comme dit(), mais chaque mot affiché arrive au moment exact où la voix le prononce."""
    lid, ids, sid, pid = L
    assert len(ids) == len(idx), (ids, idx)
    for m, i in zip(ids, idx):
        mot(m, W(i) - avance)
    fin = W(idx[-1]) - avance
    if sid:
        j(f'tl.to("#{sid}", {{ scaleX: 1, duration: 0.35, ease: "power3.inOut" }}, {r(fin + souligne_apres)});')
        if son_cle:
            son(fin, son_cle, 0.3)
    if pid:
        tp = fin + (souligne_apres + 0.3 if sid else 0.2)
        j(f'tl.fromTo("#{pid}", {{ opacity: 0, scale: 0.2 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }}, {r(tp)});')
        son(tp, "touche", 0.2)
    return fin


def punch(t, px, py, s=1.1, d=0.8):
    """Zoom avant de la caméra vers un point (px, py) qui reste fixe à l'écran ; zoom limité et point ramené vers le centre
    pour ne jamais sortir le texte du cadre (marge gauche à 150 px)."""
    px, py = min(max(px, 780), 1140), min(max(py, 420), 660)
    s = min(s, 1.055)
    j(f'tl.to("#recadre", {{ x: {(px - 960) * (1 - s):.0f}, y: {(py - 540) * (1 - s):.0f}, scale: {s}, duration: {d}, ease: "power2.inOut" }}, {r(t)});')
    son(t, "zoom-in", 0.16)


def retour(t, d=0.9):
    j(f'tl.to("#recadre", {{ x: 0, y: 0, scale: 1, duration: {d}, ease: "power2.inOut" }}, {r(t)});')


def premier(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def orbe(x, y, d, parent, teinte="bleu", op=1):
    oid = nid("ob")
    grad = {"bleu": "radial-gradient(circle at 32% 30%, #FFFFFF 0%, #9DB0FF 18%, #3B5BEA 55%, #12207A 100%)",
            "clair": "radial-gradient(circle at 32% 30%, #FFFFFF 0%, #DDE4FF 25%, #8EA2F5 65%, #4A63D8 100%)"}[teinte]
    parent.append(f'<div class="orbe" id="{oid}" data-layout-ignore style="left: {x}px; top: {y}px; width: {d}px; height: {d}px; background: {grad}; opacity: {op}"></div>')
    return oid


def verre(x, y, d, parent, op=1):
    vid = nid("vr")
    parent.append(f'<div class="verre" id="{vid}" data-layout-ignore style="left: {x}px; top: {y}px; width: {d}px; height: {d}px; opacity: {op}"></div>')
    return vid


def derive(sel, t0, t1, amp=30, rot=0, per=4.0):
    """Flottement doux (aller-retour) entre t0 et t1."""
    t, k = t0, 0
    while t < t1 - 0.1:
        d = min(per / 2, t1 - t)
        j(f'tl.to("{sel}", {{ y: {amp if k % 2 == 0 else -amp}, rotation: {rot if k % 2 == 0 else -rot}, duration: {r(d)}, ease: "sine.inOut" }}, {r(t)});')
        t += d
        k += 1


def tuile(texte, x, y, taille=120, parent=None, cls="tuile"):
    tid = nid("t")
    parent.append(f'<div class="{cls}" id="{tid}" style="left: {x}px; top: {y}px; width: {taille}px; height: {taille}px; font-size: {round(taille * 0.42)}px">{texte}</div>')
    return tid


def pop(sel, t, sfx="pop-sec", v=0.25):
    j(f'tl.fromTo("{sel}", {{ opacity: 0, scale: 0.3, filter: "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.32, ease: "back.out(1.8)", immediateRender: false }}, {r(t)});')
    if sfx:
        son(t, sfx, v)


def apparait(sel, t, dy=50, d=0.45):
    j(f'tl.fromTo("{sel}", {{ opacity: 0, y: {dy}, filter: "blur(12px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: {d}, ease: "power3.out", immediateRender: false }}, {r(t)});')




# ---------------------------------------------------------------- briques d'interface du tuto
def decoupe(src, x, y, h, parent, cls="decoupe", op=1, extra=""):
    did = nid("dc")
    parent.append(f'<img class="{cls}" id="{did}" src="assets/decoupes/{src}.png" alt="" style="left: {x}px; top: {y}px; height: {h}px; opacity: {op}{extra}" />')
    return did


def video_carte(vid, src, x, y, w, h, t0, t1, parent, depart=0.0, nb=False, cadre="sombre"):
    """Vraie vidéo (en couleur, ou en noir et blanc) dans une carte arrondie avec barre de lecture et lent zoom."""
    filtre = "grayscale(1) contrast(1.1)" if nb else "none"
    parent.append(f'<div class="carte-video {cadre}" id="{vid}" style="left: {x}px; top: {y}px; width: {w}px; height: {h}px; opacity: 0">'
                  f'<video id="{vid}-v" class="clip" src="{src}" data-start="{r(t0)}" data-duration="{r(t1 - t0)}" data-media-start="{depart}" '
                  f'data-track-index="{5 + N[0] % 5}" muted playsinline style="filter: {filtre}"></video>'
                  f'<div class="barre-lecture"><i id="{vid}-p"></i></div></div>')
    j(f'tl.fromTo("#{vid}-v", {{ scale: 1.12 }}, {{ scale: 1.0, duration: {r(t1 - t0)}, ease: "none", immediateRender: false }}, {r(t0)});')
    j(f'tl.fromTo("#{vid}-p", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {r(t1 - t0)}, ease: "none", immediateRender: false }}, {r(t0)});')
    return vid


def fenetre(cid, x, y, w, h, titre, contenu, parent, theme="sombre"):
    parent.append(f'<div class="fenetre {theme}" id="{cid}" style="left: {x}px; top: {y}px; width: {w}px; height: {h}px; opacity: 0">'
                  f'<div class="barre-fen"><i></i><i></i><i></i><span>{titre}</span></div><div class="corps-fen">{contenu}</div></div>')
    return cid


def dossier(fid, x, y, nom, parent, taille=1.0, couleur="#5B78FF"):
    parent.append(f'<div class="dossier" id="{fid}" style="left: {x}px; top: {y}px; transform: scale({taille}); opacity: 0">'
                  f'<div class="d-onglet" style="background: {couleur}"></div><div class="d-dos" style="background: {couleur}"></div>'
                  f'<div class="d-face"></div><b>{nom}</b></div>')
    return fid


def curseur(cid, x, y, parent):
    parent.append(f'<svg class="curseur" id="{cid}" viewBox="0 0 40 40" style="left: {x}px; top: {y}px; opacity: 0">'
                  '<path d="M4 2 L4 30 L12 23 L18 36 L23 34 L17 21 L28 21 Z" fill="#FFFFFF" stroke="#0B0F24" stroke-width="2.5" stroke-linejoin="round" /></svg>')
    return cid


def bouge(cid, t, x, y, d=0.7):
    j(f'tl.to("#{cid}", {{ x: {x}, y: {y}, duration: {d}, ease: "power3.inOut" }}, {r(t)});')


def clic(cid, t, cible=None):
    j(f'tl.to("#{cid}", {{ scale: 0.8, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.inOut" }}, {r(t)});')
    if cible:
        j(f'tl.to("{cible}", {{ scale: 0.94, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.inOut" }}, {r(t)});')
    son(t, "clic-souris", 0.3)


def etape(eid, num, x, y, parent):
    parent.append(f'<div class="etape" id="{eid}" style="left: {x}px; top: {y}px; opacity: 0"><span>ÉTAPE</span><b>{num}</b></div>')
    return eid


def fichier(fid, x, y, ext, parent, couleur="#2341C9"):
    parent.append(f'<div class="fichier" id="{fid}" style="left: {x}px; top: {y}px; opacity: 0"><i style="background: {couleur}"></i><b>{ext}</b></div>')
    return fid


def tache(tid, texte, x, y, parent, theme="clair"):
    """Ligne de tâche avec rond qui tourne puis coche."""
    parent.append(f'<div class="tache {theme}" id="{tid}" style="left: {x}px; top: {y}px; opacity: 0"><span class="rond" id="{tid}-r"></span>'
                  f'<span class="coche-t" id="{tid}-c">✓</span>{texte}</div>')
    return tid


def fait_tache(tid, t, d=0.9):
    apparait("#" + tid, t, dy=30, d=0.35)
    j(f'tl.to("#{tid}-r", {{ rotation: 540, duration: {d}, ease: "none" }}, {r(t)});')
    j(f'tl.to("#{tid}-r", {{ opacity: 0, duration: 0.15 }}, {r(t + d)});')
    j(f'tl.fromTo("#{tid}-c", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }}, {r(t + d)});')
    son(t + d, "coche", 0.25)


def monde(cid, couches, cam, flou=True):
    """Caméra qui traverse un décor en profondeur : couches = [(id, facteur)], cam = [(t, X, Y, échelle, durée)]."""
    for (t, X, Y, Sc, d) in cam:
        for lid, f in couches:
            j(f'tl.to("#{lid}", {{ x: {-X * f:.0f}, y: {-Y * f:.0f}, scale: {1 + (Sc - 1) * f:.3f}, duration: {d}, ease: "power2.inOut" }}, {r(t)});')
        if flou and abs(X) > 0:
            flou_geste("#" + couches[-1][0], t + 0.1, d * 0.8, 5)
            son(t, "whoosh-cine", 0.22)
