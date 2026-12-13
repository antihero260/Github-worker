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


# ================================================================ S1 (0 → 9,7) : sombre — HOOK : un monde en profondeur que la caméra traverse
S = []
scene("sc1", 0, 9.7)


def decoupe(src, x, y, h, parent, cls="decoupe", op=1, extra=""):
    did = nid("dc")
    parent.append(f'<img class="{cls}" id="{did}" src="assets/decoupes/{src}.png" alt="" style="left: {x}px; top: {y}px; height: {h}px; opacity: {op}{extra}" />')
    return did


LOIN, MILIEU, PRES = [], [], []
# plan lointain (parallaxe 0,5) : tuiles et formules floues un peu partout
LOIN_ELTS = [("2", -900, 180), ("ζ(s)", -500, 820), ("7", -150, 120), ("Σ 1/nˢ", 250, 900), ("13", 640, 90), ("π(x)", 1050, 940), ("½", 1500, 140),
             ("11", 1760, 560), ("ζ(s) = 0", 2300, 160), ("3", 2700, 720), ("29", 3050, 260), ("5", -1300, 560), ("Re(s)", 3300, 900), ("17", 800, 560)]
for k, (txt, x, y) in enumerate(LOIN_ELTS):
    LOIN.append(f'<div class="flotte" data-layout-ignore style="left: {x}px; top: {y}px; font-size: {44 + (k % 3) * 16}px">{txt}</div>')
# plan du milieu : halo derrière « IA », zone droite (équations + mathématicien au tableau), zone gauche (les génies)
MILIEU.append('<div class="anneau" id="anneau" style="left: 560px; top: 140px"></div>')
EQS = [("ζ(s) = Σ 1/nˢ", 1980, 240), ("Re(s) = ½", 2520, 640), ("π(x) ≈ x / ln x", 2080, 860)]
eq_ids = []
for txt, x, y in EQS:
    eid = nid("eq")
    eq_ids.append(eid)
    MILIEU.append(f'<div class="eq-carte" id="{eid}" style="left: {x}px; top: {y}px; opacity: 0">{txt}</div>')
prof = decoupe("prof-dos", 2280, 170, 640, MILIEU, op=0)
GENIES = [("euler", "Euler", -560), ("gauss", "Gauss", -280), ("riemann", "Riemann", 0), ("hilbert", "Hilbert", 290)]
gen_ids = []
for src, nom, x in GENIES:
    from PIL import Image as _Im
    _w, _h = _Im.open(ICI / f"assets/decoupes/{src}.png").size
    larg = round(_w * 360 / _h)
    gid = decoupe(src, x, 300, 360, MILIEU, op=0)
    lid = nid("gl")
    MILIEU.append(f'<div class="nom-genie" id="{lid}" style="left: {x + larg // 2 - 150}px; top: 680px; opacity: 0">{nom}</div>')
    gen_ids.append((gid, lid))
# plan proche (parallaxe 1,25) : tuiles nettes qui passent devant
PRES_ELTS = [("3", 1650, 300), ("5", 2350, 120), ("7", 2900, 480), ("2", -260, 820), ("11", 1250, 60)]
for k, (txt, x, y) in enumerate(PRES_ELTS):
    PRES.append(f'<div class="tuile proche" data-layout-ignore style="left: {x}px; top: {y}px">{txt}</div>')
DECOR1 = [orbe(330, 760, 150, MILIEU), orbe(1640, 90, 90, MILIEU), orbe(2650, 900, 120, MILIEU), orbe(-900, 820, 110, MILIEU),
          verre(1430, 760, 130, MILIEU), verre(-380, 110, 120, MILIEU), verre(2950, 150, 140, MILIEU), orbe(900, 880, 60, LOIN, op=0.6), orbe(2200, 520, 70, LOIN, op=0.6)]
for k, oid in enumerate(DECOR1):
    derive("#" + oid, 0.2 * k, 9.7, amp=25 + 8 * (k % 3), rot=10 if "vr" in oid else 0, per=3.6 + 0.4 * (k % 3))
S.append('<div class="couche" id="c1loin">' + "".join(LOIN) + '</div><div class="couche" id="c1milieu">' + "".join(MILIEU) + '</div>'
         '<div class="couche" id="c1pres">' + "".join(PRES) + "</div>")
# la caméra du monde : (instant, X, Y, échelle, durée) ; chaque couche suit avec son facteur de parallaxe
CAM1 = [(0.0, 0, 0, 1.0, 0.75), (W(6) - 0.1, 0, 0, 1.16, 0.7), (W(9) - 0.15, 720, 30, 1.0, 1.3), (W(15) + 0.2, 820, 30, 1.06, 1.6),
        (W(19) - 0.35, -700, -40, 1.0, 1.2), (W(25) - 0.1, -740, -40, 1.08, 1.0), (W(29) - 0.25, 0, 0, 0.84, 1.0)]
j('tl.set(["#c1loin", "#c1milieu", "#c1pres"], { scale: 1.3, transformOrigin: "50% 50%" }, 0);')
for (t, X, Y, Sc, d) in CAM1:
    for lid, f in (("c1loin", 0.5), ("c1milieu", 1.0), ("c1pres", 1.25)):
        j(f'tl.to("#{lid}", {{ x: {-X * f:.0f}, y: {-Y * f:.0f}, scale: {1 + (Sc - 1) * f:.3f}, duration: {d}, ease: "power2.inOut" }}, {r(t)});')
    if t > 0.5 and abs(X) > 0:
        flou_geste("#c1pres", t + 0.1, d * 0.8, 6)
son(0.0, "trailer-impact", 0.26)
son(0.02, "souffle-cine", 0.3)
for (t, X, Y, Sc, d) in CAM1[2:]:
    son(t, "whoosh-cine", 0.24)
# l'anneau lumineux respire derrière « IA »
j(f'tl.fromTo("#anneau", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.8, ease: "power3.out", immediateRender: false }}, {r(W(6))});')
j(f'tl.to("#anneau", {{ rotation: 90, duration: 3, ease: "none" }}, {r(W(6))});')
# textes (fixes à l'écran, au-dessus du monde)
L1 = ligne("Et si une", 0, 300, 76, align="center", w=1920, parent=S)
L2 = ligne("IA", 0, 390, 260, align="center", w=1920, cle=True, parent=S)
dits(L1, [0, 1, 6]); dits(L2, [7], son_cle="impact-basse")
H.append('<div class="flash" id="flash1"></div>')
j(f'tl.fromTo("#flash1", {{ opacity: 0.45 }}, {{ opacity: 0, duration: 0.3, immediateRender: false }}, {r(W(7) - 0.06)});')
sort([L1[0], L2[0]], W(9) - 0.25, dy=-40)
L3 = ligne("venait de résoudre", 150, 640, 76, parent=S)
L4 = ligne("un problème mathématique", 150, 740, 96, cle=True, parent=S)
dits(L3, [9, 12, 13]); dits(L4, [14, 15, 16])
for k, eid in enumerate(eq_ids):
    pop("#" + eid, W(12) + 0.25 * k, "pop-sec", 0.2)
j(f'tl.fromTo("#{prof}", {{ opacity: 0, y: 80, filter: "blur(10px) grayscale(1)" }}, {{ opacity: 1, y: 0, filter: "blur(0px) grayscale(1)", duration: 0.6, ease: "power3.out", immediateRender: false }}, {r(W(14))});')
sort([L3[0], L4[0]], W(19) - 0.45, dy=40)
L5 = ligne("Les plus grands", 1300, 380, 76, parent=S)
L6 = ligne("génies", 1300, 470, 170, cle=True, parent=S)
L7 = ligne("du monde", 1300, 660, 76, parent=S)
dits(L5, [19, 20, 21]); dits(L6, [22]); dits(L7, [23, 24])
for k, (gid, lid) in enumerate(gen_ids):
    t = W(19) + 0.28 * k
    j(f'tl.fromTo("#{gid}", {{ opacity: 0, y: 120, scale: 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.55, ease: "power3.out", immediateRender: false }}, {r(t)});')
    j(f'tl.fromTo("#{lid}", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out", immediateRender: false }}, {r(t + 0.2)});')
    son(t, "swoosh-court", 0.2)
L8 = ligne("se cassent la tête", 1300, 800, 56, parent=S)
dits(L8, [25, 26, 27, 28])
sort([L5[0], L6[0], L7[0], L8[0]], W(29) - 0.4, dy=40)
j(f'tl.to(["#c1loin", "#c1milieu", "#c1pres"], {{ opacity: 0.35, filter: "blur(3px)", duration: 0.8 }}, {r(W(29) - 0.2)});')
S.append('<div class="ligne" id="big167" style="opacity: 0; left: 0; top: 300px; width: 1920px; text-align: center; font-size: 300px; color: #fff; font-weight: 800; letter-spacing: -0.045em"><span id="ans">0</span></div>')
apparait("#big167", W(30) - 0.1, dy=30, d=0.3)
compteur("ans", W(30) - 0.1, 0, 167, 0.9)
L9 = ligne("ans ?", 0, 640, 100, align="center", w=1920, parent=S)
dits(L9, [31])
H.append('<div class="scene" id="sc1">' + "".join(S) + "</div>")
raccord_rideau("#2645B6", 9.35, "bleu")

# ================================================================ S2 (9,7 → 14,9) : bleu — pas de la science-fiction : Claude
S = []
scene("sc2", 9.7, 14.9)
L6 = ligne("Ce n'est pas", 0, 170, 80, align="center", w=1920, parent=S)
dits(L6, [35, 37, 38])
c = puce("science-fiction", 760, 320, parent=S)
S[-1] = S[-1].replace('class="puce"', 'class="puce grosse-puce"')
montre_puce(c, W(41) - 0.05)
barre_puce(c, WE(42) - 0.05)
sort([L6[0], c], W(43) - 0.2)
orb = ['<div id="orbite2" style="position: absolute; left: 960px; top: 540px; width: 0; height: 0; opacity: 0">']
for k in range(14):
    ang = 2 * math.pi * k / 14
    rr = 330 + (k % 3) * 40
    orb.append(f'<i class="particule" style="left: {rr * math.cos(ang):.0f}px; top: {rr * 0.62 * math.sin(ang):.0f}px; width: {10 + (k % 4) * 5}px; height: {10 + (k % 4) * 5}px"></i>')
orb.append("</div>")
S.append("".join(orb))
j(f'tl.fromTo("#orbite2", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.8, ease: "power3.out", immediateRender: false }}, {r(W(46) + 0.1)});')
j(f'tl.to("#orbite2", {{ rotation: 120, duration: 4.5, ease: "none" }}, {r(W(46) + 0.1)});')
ecl = ['<div id="eclat2" style="position: absolute; left: 960px; top: 540px; width: 0; height: 0; opacity: 0">']
for k in range(16):
    ecl.append(f'<i class="rayon" style="transform: rotate({k * 22.5}deg) translateX(250px)"></i>')
ecl.append("</div>")
S.append("".join(ecl))
j(f'tl.fromTo("#eclat2", {{ opacity: 1, scale: 0.5 }}, {{ opacity: 0, scale: 1.6, duration: 0.7, ease: "power2.out", immediateRender: false }}, {r(W(49) - 0.05)});')
S.append('<div class="carte claire" id="claude" style="left: 690px; top: 330px; width: 540px; height: 420px; opacity: 0">'
         '<div class="halo"></div><img class="logo-grand" src="assets/img/logo-claude.svg" alt="" /></div>')
L7 = ligne("L'IA en question :", 0, 150, 72, align="center", w=1920, parent=S)
dits(L7, [44, 45, 46])
entre_carte("claude", W(46) + 0.1, "bas")
L8 = ligne("Claude.", 0, 800, 150, align="center", w=1920, cle=True, parent=S)
dits(L8, [49], son_cle="impact-basse")
punch(W(49) - 0.2, 960, 560, 1.1)
j(f'tl.fromTo("#claude .logo-grand", {{ rotation: -90, scale: 0.6 }}, {{ rotation: 0, scale: 1, duration: 0.8, ease: "power3.out", immediateRender: false }}, {r(W(46) + 0.1)});')
j(f'tl.to("#claude .logo-grand", {{ rotation: 45, duration: 1.4, ease: "power2.inOut" }}, {r(W(49))});')
son(W(49) - 0.05, "scintille", 0.22)
H.append('<div class="scene" id="sc2">' + "".join(S) + "</div>")
raccord_carte((690, 330, 540, 420), "#0B0F24", 14.45, "sombre", rayon=34)

# ================================================================ S3 (14,9 → 24,1) : sombre — 1859, Riemann, les nombres premiers
S = []
scene("sc3", 14.9, 24.1)
L9 = ligne("1859.", 150, 230, 230, cle=True, parent=S)
dits(L9, [53], son_cle="impact-basse")
S.append('<div class="anneau" id="anneau3" style="left: 1100px; top: 60px; width: 760px; height: 760px"></div>')
S.append('<img class="decoupe" id="riem3" src="assets/decoupes/riemann.png" alt="" style="left: 1130px; top: 200px; height: 860px; opacity: 0" />')
j(f'tl.fromTo("#anneau3", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.9, ease: "power3.out", immediateRender: false }}, {r(W(54) - 0.3)});')
j(f'tl.to("#anneau3", {{ rotation: -120, duration: 8, ease: "none" }}, {r(W(54))});')
j(f'tl.fromTo("#riem3", {{ opacity: 0, y: 260, scale: 0.9, filter: "blur(12px) grayscale(1)" }}, {{ opacity: 1, y: 0, scale: 1, filter: "blur(0px) grayscale(1)", duration: 0.9, ease: "power3.out", immediateRender: false }}, {r(W(54) - 0.3)});')
j(f'tl.to("#riem3", {{ y: -30, duration: 6, ease: "sine.inOut" }}, {r(W(55))});')
son(W(54) - 0.3, "swell-court", 0.24)
punch(W(58) - 0.2, 1550, 420, 1.12)
retour(W(62) - 0.3)
for k, (n, dx, dy) in enumerate([("2", -230, -180), ("3", -380, -40), ("5", -250, 100), ("7", -420, -250)]):
    tid = tuile(n, 1480, 360, 110, parent=S, cls="tuile bleue")
    j(f'tl.fromTo("#{tid}", {{ opacity: 0, x: 0, y: 0, scale: 0.3 }}, {{ opacity: 1, x: {dx - 300}, y: {dy}, scale: 1, duration: 0.8, ease: "power3.out", immediateRender: false }}, {r(W(65) + 0.12 * k)});')
    son(W(65) + 0.12 * k, "pop-bulle", 0.18)
c3 = puce("Bernhard Riemann, mathématicien allemand", 1180, 900, parent=S)
montre_puce(c3, W(58) - 0.1)
L10 = ligne("Son obsession :", 150, 520, 70, parent=S)
L11 = ligne("les nombres", 150, 610, 110, parent=S)
L12 = ligne("premiers.", 150, 730, 110, cle=True, parent=S)
dits(L10, [60, 61]); dits(L11, [64, 65]); dits(L12, [66], son_cle="impact-basse")
H.append('<div class="scene" id="sc3">' + "".join(S) + "</div>")
raccord_rideau("#F1F3F8", 23.75, "clair")

# ================================================================ S4 (24,1 → 36,5) : clair — 2, 3, 5, 7, 11, 13… puis le désordre
S = []
scene("sc4", 24.1, 36.5)
L13 = ligne("Les nombres premiers", 0, 120, 64, couleur="#0F1A4F", align="center", w=1920, parent=S)
dits(L13, [71, 72, 73])
PRE = ["2", "3", "5", "7", "11", "13"]
tids = []
for k, p in enumerate(PRE):
    tids.append(tuile(p, 345 + k * 210, 260, 170, parent=S))
for k, i in enumerate([74, 75, 76, 77, 78, 79]):
    pop("#" + tids[k], W(i) - 0.05, "pop-bulle", 0.3)
d_html, d_fin = tape("def", "Divisible seulement par 1 et par lui-même", W(80) - 0.1, 0.06)
S.append(f'<div class="carte claire" id="defi" style="left: 150px; top: 560px; width: 820px; height: 230px; opacity: 0">'
         f'<div class="label">Un nombre premier, c\'est…</div><div class="formule" style="font-family: \'Inter Tight\'; font-weight: 800; font-size: 42px; letter-spacing: -0.02em; white-space: normal; width: 740px; line-height: 1.15">{d_html}</div></div>')
crible = ['<div id="crible" style="position: absolute; left: 1060px; top: 490px; width: 720px; height: 432px; opacity: 0">']
for n in range(1, 61):
    cx, cy = ((n - 1) % 10) * 72, ((n - 1) // 10) * 72
    cls = "case premier-c" if premier(n) else "case"
    crible.append(f'<div class="{cls}" id="cr{n}" style="left: {cx}px; top: {cy}px">{n}</div>')
crible.append("</div>")
S.append("".join(crible))
apparait("#crible", W(83), dy=40)
son(W(83), "swoosh-court", 0.22)
for k, (pdiv, i) in enumerate([(2, 84), (3, 86), (5, 87), (7, 89)]):
    mult = [f"#cr{m}" for m in range(2 * pdiv, 61, pdiv)]
    j(f'tl.to({mult!r}, {{ opacity: 0.12, scale: 0.85, duration: 0.35, stagger: 0.012, ease: "power2.out" }}, {r(W(i))});')
    son(W(i), "balaie-petit", 0.18)
j(f'tl.set("#cr1", {{ opacity: 0.12 }}, {r(W(84))});')
j(f'tl.to(".premier-c", {{ backgroundColor: "#2341C9", color: "#FFFFFF", duration: 0.3, stagger: 0.02 }}, {r(W(90))});')
son(W(90), "scintille", 0.2)
entre_carte("defi", W(80) - 0.5, "bas")
# à première vue : désordre — les tuiles se dispersent, d'autres premiers surgissent un peu partout
sort(["defi", L13[0], "crible"], W(91) - 0.3)
L14 = ligne("À première vue :", 150, 820, 64, couleur="#0F1A4F", parent=S)
L15 = ligne("désordonnée.", 700, 790, 110, couleur="#1B37A5", cle=True, accent="#1B37A5", parent=S)
dits(L14, [91, 92, 93]); dits(L15, [98], son_cle="glitch-mini")
POS = [(180, 130), (1500, 520), (820, 610), (380, 470), (1650, 160), (1100, 300)]
for k, (x, y) in enumerate(POS):
    j(f'tl.to("#{tids[k]}", {{ x: {x - (345 + k * 210)}, y: {y - 260}, rotation: {(-1) ** k * (12 + 5 * k)}, duration: 0.6, ease: "power3.inOut" }}, {r(W(95) + 0.05 * k)});')
flou_geste(".tuile", W(95), 0.6, 10)
son(W(95), "whoosh-cine", 0.28)
AUTRES = [("17", 620, 130), ("19", 1290, 640), ("23", 1000, 110), ("29", 120, 640), ("31", 1720, 380), ("37", 560, 400), ("41", 1380, 120), ("43", 860, 330)]
for k, (p, x, y) in enumerate(AUTRES):
    tid = tuile(p, x, y, 120, parent=S, cls="tuile petite")
    pop("#" + tid, W(96) + 0.12 * k, "tic" if k % 2 == 0 else None, 0.18)
    j(f'tl.set("#{tid}", {{ rotation: {(-1) ** k * (8 + 3 * k)} }}, {r(W(96) + 0.12 * k + 0.33)});')
H.append('<div class="scene" id="sc4">' + "".join(S) + "</div>")
raccord_rideau("#2645B6", 36.2, "bleu")

# ================================================================ S5 (36,5 → 40,8) : bleu — une structure cachée derrière le désordre
S = []
scene("sc5", 36.5, 40.8)
L16 = ligne("Mais Riemann soupçonnait", 150, 260, 66, parent=S)
L17 = ligne("une structure", 150, 350, 120, parent=S)
L18 = ligne("cachée.", 150, 490, 120, cle=True, parent=S)
pts5 = ['<div id="points5" data-layout-ignore style="position: absolute; left: 0; top: 0; width: 1920px; height: 1080px">']
for k in range(34):
    x0, y0 = 760 + (k * 137) % 520, 120 + (k * 211) % 820
    pts5.append(f'<i class="point5" id="p5_{k}" style="left: {x0}px; top: {y0}px"></i>')
pts5.append("</div>")
S.append("".join(pts5))
for k in range(34):
    x0, y0 = 760 + (k * 137) % 520, 120 + (k * 211) % 820
    j(f'tl.fromTo("#p5_{k}", {{ opacity: 0 }}, {{ opacity: 0.8, duration: 0.3, immediateRender: false }}, {r(36.6 + 0.02 * k)});')
    j(f'tl.to("#p5_{k}", {{ x: {1010 - x0}, y: {130 + k * 24 - y0}, duration: 1.0, ease: "power3.inOut" }}, {r(W(104) + 0.015 * k)});')
son(W(104), "swell-court", 0.2)
dits(L16, [99, 100, 101]); dits(L17, [103, 104]); dits(L18, [107], son_cle="impact-basse")
S.append('<img class="decoupe" id="sci5" src="assets/decoupes/scientifique.png" alt="" style="left: 1260px; top: 140px; height: 680px; opacity: 0" />')
j(f'tl.fromTo("#sci5", {{ opacity: 0, x: 200, filter: "blur(12px) grayscale(1)" }}, {{ opacity: 1, x: 0, filter: "blur(0px) grayscale(1)", duration: 0.8, ease: "power3.out", immediateRender: false }}, 36.6);')
son(36.6, "swoosh-court", 0.24)
for k, (txt, x, y) in enumerate([("ζ(s)", 1080, 220), ("Σ 1/nˢ", 1640, 330), ("½", 1150, 520), ("π(x)", 1700, 600)]):
    eid = nid("eq")
    S.append(f'<div class="eq-carte" id="{eid}" style="left: {x}px; top: {y}px; opacity: 0; font-size: 34px; padding: 16px 26px">{txt}</div>')
    pop("#" + eid, W(104) + 0.2 * k, "pop-sec", 0.18)
    j(f'tl.to("#{eid}", {{ y: {-30 if k % 2 else 30}, duration: 3, ease: "sine.inOut" }}, {r(W(104) + 0.2 * k + 0.3)});')
punch(W(104) - 0.2, 1450, 420, 1.08)
rang = ["2", "3", "5", "7", "11", "13", "17", "19", "23", "29"]
for k, p in enumerate(rang):
    tid = tuile(p, 150 + k * 165, 820, 130, parent=S, cls="tuile bleue")
    j(f'tl.fromTo("#{tid}", {{ opacity: 0, x: {(-1) ** k * 300}, y: {(-1) ** (k // 2) * 200}, rotation: {(-1) ** k * 30}, filter: "blur(10px)" }}, '
      f'{{ opacity: 1, x: 0, y: 0, rotation: 0, filter: "blur(0px)", duration: 0.6, ease: "power3.out", immediateRender: false }}, {r(W(108) + 0.04 * k)});')
son(W(108), "swoosh-vol", 0.26)
son(W(110), "bonne-reponse", 0.18)
H.append('<div class="scene" id="sc5">' + "".join(S) + "</div>")
raccord_flou(40.5, "sombre")

# ================================================================ S6 (40,8 → 53,9) : sombre — la route des nombres premiers
S = []
scene("sc6", 40.8, 53.9)
L19 = ligne("Imagine une immense", 150, 150, 66, parent=S)
L20 = ligne("route.", 150, 230, 120, cle=True, parent=S)
dits(L19, [111, 112, 113]); dits(L20, [114])


def premier(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


PAS = 46  # pixels par entier
NMAX = 220
route = [f'<div id="route" style="position: absolute; left: 0; top: 560px; width: {NMAX * PAS + 400}px; height: 300px">',
         f'<div class="asphalte" style="width: {NMAX * PAS + 400}px"></div>']
for n in range(1, NMAX + 1):
    x = 150 + n * PAS
    if premier(n):
        route.append(f'<div class="borne" style="left: {x - 26}px"><b>{n}</b></div>')
    elif n % 10 == 0:
        route.append(f'<div class="graduation" style="left: {x}px"><i>{n}</i></div>')
    else:
        route.append(f'<div class="point-route" style="left: {x - 3}px"></div>')
route.append(f'<div class="comete" id="comete" style="left: {150 + 6 * PAS}px"></div>')
route.append("</div>")
S.append("".join(route))
apparait("#route", W(114) - 0.3, dy=80, d=0.6)
son(W(114) - 0.3, "swoosh-court", 0.25)
# la caméra suit la route : lent → rapide → lent
j(f'tl.fromTo("#route", {{ x: 0 }}, {{ x: {-(150 * PAS - 1700)}, duration: {r(W(141) - W(115))}, ease: "power2.inOut", immediateRender: false }}, {r(W(115))});')
flou_geste("#route", W(115) + 3, 6, 3)
j(f'tl.fromTo("#comete", {{ x: 0, opacity: 0 }}, {{ x: {150 * PAS - 1700 + 900}, opacity: 1, duration: {r(W(141) - W(115))}, ease: "power2.inOut", immediateRender: false }}, {r(W(115))});')
son(W(118), "vent-roulement" if False else "souffle-air", 0.18)
L21 = ligne("des endroits presque aléatoires…", 150, 930, 56, parent=S)
dits(L21, [122, 123, 126, 127])
sort([L21[0]], W(128) - 0.3, dy=30)
L22 = ligne("de plus en plus rares.", 150, 930, 56, cle=True, parent=S)
dits(L22, [133, 134, 135, 136, 137])
sort([L19[0], L20[0], L22[0]], W(142) - 0.35)
j(f'tl.to("#route", {{ opacity: 0.25, filter: "blur(4px)", duration: 0.4 }}, {r(W(142) - 0.2)});')
L23 = ligne("Peut-on la", 0, 200, 80, align="center", w=1920, parent=S)
L24 = ligne("prédire ?", 0, 300, 200, align="center", w=1920, cle=True, parent=S)
dits(L23, [143, 147]); dits(L24, [145], son_cle="impact-basse")
punch(W(145) - 0.2, 960, 380, 1.12)
coins("co6", 560, 170, 800, 380, W(146), parent=S)
H.append('<div class="scene" id="sc6">' + "".join(S) + "</div>")
raccord_rideau("#F1F3F8", 53.6, "clair")

# ================================================================ S7 (53,9 → 64,1) : clair — l'hypothèse de Riemann, la fonction zêta, ses zéros
S = []
scene("sc7", 53.9, 64.1)
L25 = ligne("L'hypothèse", 0, 300, 150, couleur="#0F1A4F", align="center", w=1920, parent=S)
L26 = ligne("de Riemann.", 0, 470, 150, couleur="#1B37A5", align="center", w=1920, cle=True, accent="#1B37A5", parent=S)
dits(L25, [156]); dits(L26, [157, 158], son_cle="impact-basse")
j(f'tl.to("#{L25[0]}", {{ scale: 0.42, y: -250, duration: 0.6, ease: "power3.inOut", transformOrigin: "50% 0%" }}, {r(W(159) - 0.3)});')
j(f'tl.to("#{L26[0]}", {{ scale: 0.42, y: -352, duration: 0.6, ease: "power3.inOut", transformOrigin: "50% 0%" }}, {r(W(159) - 0.3)});')
f_html, _ = tape("zeta", "ζ(s) = 1 + 1/2ˢ + 1/3ˢ + 1/4ˢ + 1/5ˢ + …", W(163), 0.045)
S.append(f'<div class="carte claire" id="formz" style="left: 360px; top: 470px; width: 1200px; height: 240px; opacity: 0">'
         f'<div class="label">La fonction zêta</div><div class="formule" style="font-size: 43px; top: 108px">{f_html}</div></div>')
entre_carte("formz", W(161) - 0.2, "bas")
punch(W(163), 960, 590, 1.08, d=1.2)
import json as _json
ZL = _json.loads((ICI / "assets/zeta-ligne.json").read_text())
ZC = " ".join(f"{1560 + 125 * a:.1f},{860 - 125 * b:.1f}" for a, b in ZL)
S.insert(next(k for k, x in enumerate(S) if 'id="formz"' in x), f'<svg id="spirale" data-layout-ignore viewBox="0 0 1920 1080" style="position: absolute; inset: 0; width: 1920px; height: 1080px; opacity: 0">'
         f'<polyline id="zcourbe" points="{ZC}" fill="none" stroke="#3B5BEA" stroke-width="4" stroke-opacity="0.55" stroke-dasharray="12000" stroke-dashoffset="12000" />'
         f'<circle id="zorig" cx="1560" cy="860" r="16" fill="none" stroke="#1B37A5" stroke-width="5" opacity="0" /></svg>')
j(f'tl.set("#spirale", {{ opacity: 1 }}, {r(W(166) - 0.3)});')
j(f'tl.to("#zcourbe", {{ strokeDashoffset: 0, duration: {r(W(176) + 1.2 - W(166))}, ease: "power1.inOut" }}, {r(W(166) - 0.3)});')
son(W(166) - 0.3, "papier-glisse", 0.16)
j(f'tl.fromTo("#zorig", {{ opacity: 0, scale: 0.4, transformOrigin: "50% 50%" }}, {{ opacity: 1, scale: 1.4, duration: 0.4, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }}, {r(W(176) - 0.1)});')
L27 = ligne("la fonction zêta", 360, 760, 56, couleur="#0F1A4F", cle=True, accent="#1B37A5", parent=S)
dits(L27, [165, 166, 167])
L28 = ligne("Ses points particuliers : les zéros.", 360, 860, 56, couleur="#0F1A4F", cle=True, accent="#1B37A5", parent=S)
dits(L28, [168, 172, 173, 175, 176])
for k in range(6):
    did = nid("d")
    S.append(f'<div class="zero-pt" id="{did}" style="left: {1300 + (k % 3) * 70}px; top: {800 + (k // 3) * 70}px"></div>')
    pop("#" + did, W(176) + 0.1 * k, "tic" if k % 2 == 0 else None, 0.16)
j('tl.to("#sc7", { opacity: 0, filter: "blur(12px)", duration: 0.3, ease: "power2.in" }, 63.8);')
H.append('<div class="scene" id="sc7">' + "".join(S) + "</div>")

# ================================================================ S8 (64,1 → 73,7) : clair — tous les zéros sur la ligne Re(s) = ½
S = []
scene("sc8", 64.1, 73.7)
son(64.0, "souffle-cine", 0.22)
L29 = ligne("Tous ses zéros", 150, 250, 76, couleur="#0F1A4F", parent=S)
L30 = ligne("non triviaux", 150, 340, 76, couleur="#0F1A4F", parent=S)
L31 = ligne("sur une même", 150, 470, 76, couleur="#0F1A4F", parent=S)
L32 = ligne("ligne.", 150, 560, 150, couleur="#1B37A5", cle=True, accent="#1B37A5", parent=S)
dits(L29, [181, 182, 183]); dits(L30, [184, 185]); dits(L31, [189, 190, 191]); dits(L32, [192], son_cle="impact-basse")
punch(W(192) - 0.2, 1420, 520, 1.1)
retour(W(197) - 0.2)
L33 = ligne("Re(s) = ½", 150, 790, 90, couleur="#1B37A5", parent=S, poids=800)
dits(L33, [197, 199, 201])
ZEROS = [14.13, 21.02, 25.01, 30.42, 32.94, 37.59, 40.92, 43.33, 48.01, 49.77]
PX, PY, PW, PH = 1060, 90, 720, 900
svg = [f'<svg id="plan" viewBox="0 0 {PW} {PH}" style="position: absolute; left: {PX}px; top: {PY}px; width: {PW}px; height: {PH}px; opacity: 0">',
       f'<rect x="0" y="0" width="{PW}" height="{PH}" rx="34" fill="#FFFFFF" />',
       f'<rect id="bande" x="260" y="40" width="200" height="{PH - 80}" fill="#E8ECFA" />',
       f'<text x="270" y="72" font-size="24" font-weight="700" fill="#7A84A8" font-family="Inter Tight">bande critique</text>',
       f'<line x1="60" y1="{PH - 90}" x2="{PW - 40}" y2="{PH - 90}" stroke="#9AA3C2" stroke-width="3" />',
       f'<line x1="260" y1="40" x2="260" y2="{PH - 40}" stroke="#9AA3C2" stroke-width="3" />',
       f'<line id="critique" x1="360" y1="{PH - 60}" x2="360" y2="40" stroke="#1B37A5" stroke-width="6" stroke-linecap="round" stroke-dasharray="900" stroke-dashoffset="900" />',
       f'<text id="relab" x="380" y="{PH - 30}" font-size="32" font-weight="800" fill="#1B37A5" font-family="Inter Tight">Re(s) = ½</text>',
       f'<text x="272" y="{PH - 104}" font-size="24" fill="#7A84A8" font-family="Inter Tight">0</text>',
       f'<text x="462" y="{PH - 104}" font-size="24" fill="#7A84A8" font-family="Inter Tight">1</text>']
for k, z in enumerate(ZEROS):
    svg.append(f'<circle id="z{k}" cx="360" cy="{PH - 90 - z * 14.5:.0f}" r="13" fill="#2341C9" opacity="0" />')
svg.append(f'<text id="zlab" x="390" y="{PH - 90 - 14.13 * 14.5 + 10:.0f}" font-size="28" font-weight="700" fill="#0F1A4F" font-family="JB Mono" opacity="0">½ + 14,13 i</text>')
svg.append("</svg>")
S.append("".join(svg))
j(f'tl.fromTo("#plan", {{ opacity: 0, x: 140, rotationY: 14, transformPerspective: 1400, filter: "blur(14px)" }}, {{ opacity: 1, x: 0, rotationY: 0, filter: "blur(0px)", duration: 0.6, ease: "power3.out", immediateRender: false }}, 64.2);')
son(64.2, "swoosh-court", 0.26)
for k in range(len(ZEROS)):
    t = W(181) + 0.32 * k
    j(f'tl.fromTo("#z{k}", {{ opacity: 0, scale: 0, transformOrigin: "50% 50%" }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2.5)", immediateRender: false }}, {r(t)});')
    if k % 2 == 0:
        son(t, "tic", 0.2)
j(f'tl.to("#critique", {{ strokeDashoffset: 0, duration: 1.0, ease: "power3.inOut" }}, {r(W(192) - 0.2)});')
S.append('<div class="impulsion" id="imp8" data-layout-ignore style="left: 1408px; top: 900px"></div>')
for k in range(3):
    j(f'tl.fromTo("#imp8", {{ y: 0, opacity: 0 }}, {{ y: -820, opacity: 1, duration: 1.1, ease: "power2.inOut", immediateRender: false }}, {r(W(193) + 0.2 + 1.2 * k)});')
    j(f'tl.to("#imp8", {{ opacity: 0, duration: 0.15 }}, {r(W(193) + 1.15 + 1.2 * k)});')
son(W(192) - 0.2, "swell-court", 0.22)
j(f'tl.fromTo("#relab", {{ scale: 1 }}, {{ scale: 1.25, duration: 0.25, yoyo: true, repeat: 1, ease: "power2.inOut", transformOrigin: "0% 50%", immediateRender: false }}, {r(W(201) - 0.1)});')
j(f'tl.to("#zlab", {{ opacity: 1, duration: 0.3 }}, {r(W(201))});')
son(W(201), "coche", 0.25)
H.append('<div class="scene" id="sc8">' + "".join(S) + "</div>")
raccord_carte((PX, PY, PW, PH), "#2645B6", 73.35, "bleu", rayon=34)

# ================================================================ S9 (73,7 → 83,3) : bleu — pourquoi c'est important : les écarts
S = []
scene("sc9", 73.7, 83.3)
L34 = ligne("Pourquoi c'est", 150, 200, 76, parent=S)
L35 = ligne("important ?", 150, 290, 140, cle=True, parent=S)
dits(L34, [203, 204]); dits(L35, [206], son_cle="impact-basse")
# courbe : π(x) en escalier contre l'estimation Li(x)
CX, CY, CW, CH = 960, 140, 820, 640
XM = 120


def li(x):
    if x <= 2:
        return 0.0
    n, s = 400, 0.0
    for k in range(n):
        u = 2 + (x - 2) * (k + 0.5) / n
        s += 1 / math.log(u)
    return s * (x - 2) / n + 1.045


gx = lambda x: 70 + x / XM * (CW - 110)
gy = lambda y: CH - 70 - y / 32 * (CH - 130)
esc, cpt = [], 0
for x in range(0, XM + 1):
    if premier(x):
        esc.append(f"{gx(x):.1f},{gy(cpt):.1f}")
        cpt += 1
    esc.append(f"{gx(x):.1f},{gy(cpt):.1f}")
est = " ".join(f"{gx(x):.1f},{gy(li(x)):.1f}" for x in [2 + k * 1.0 for k in range(XM - 1)])
S.append(f'<svg id="graphe" viewBox="0 0 {CW} {CH}" style="position: absolute; left: {CX}px; top: {CY}px; width: {CW}px; height: {CH}px; opacity: 0">'
         f'<rect width="{CW}" height="{CH}" rx="34" fill="#FFFFFF" />'
         f'<line x1="70" y1="{CH - 70}" x2="{CW - 40}" y2="{CH - 70}" stroke="#9AA3C2" stroke-width="3" />'
         f'<line x1="70" y1="{CH - 70}" x2="70" y2="50" stroke="#9AA3C2" stroke-width="3" />'
         f'<polyline id="estim" points="{est}" fill="none" stroke="#9DB0FF" stroke-width="6" stroke-dasharray="2000" stroke-dashoffset="2000" />'
         f'<polyline id="vraie" points="{" ".join(esc)}" fill="none" stroke="#1B37A5" stroke-width="5" stroke-dasharray="2600" stroke-dashoffset="2600" />'
         f'<text id="lab1" x="{CW - 330}" y="120" font-size="28" font-weight="700" fill="#7A8CE8" font-family="Inter Tight" opacity="0">l\'estimation</text>'
         f'<text id="lab2" x="{CW - 330}" y="165" font-size="28" font-weight="800" fill="#1B37A5" font-family="Inter Tight" opacity="0">la vraie répartition</text>'
         f'<text x="{CW - 70}" y="{CH - 30}" font-size="24" fill="#7A84A8" font-family="Inter Tight">{XM}</text></svg>')
j(f'tl.fromTo("#graphe", {{ opacity: 0, x: 140, rotationY: 14, transformPerspective: 1400, filter: "blur(14px)" }}, {{ opacity: 1, x: 0, rotationY: 0, filter: "blur(0px)", duration: 0.6, ease: "power3.out", immediateRender: false }}, {r(W(208) - 0.3)});')
son(W(208) - 0.3, "swoosh-court", 0.26)
j(f'tl.to("#estim", {{ strokeDashoffset: 0, duration: 1.4, ease: "power2.inOut" }}, {r(W(219))});')
j(f'tl.to("#lab1", {{ opacity: 1, duration: 0.3 }}, {r(W(221))});')
j(f'tl.to("#vraie", {{ strokeDashoffset: 0, duration: 1.8, ease: "power2.inOut" }}, {r(W(223))});')
j(f'tl.to("#lab2", {{ opacity: 1, duration: 0.3 }}, {r(W(225))});')
S.append('<div class="loupe" id="loupe9" data-layout-ignore style="left: 1180px; top: 520px"></div>')
j(f'tl.fromTo("#loupe9", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.6)", immediateRender: false }}, {r(W(225) + 0.2)});')
j(f'tl.to("#loupe9", {{ x: 360, y: -230, duration: 1.4, ease: "power2.inOut" }}, {r(W(225) + 0.6)});')
son(W(225) + 0.2, "zoom-in", 0.18)
son(W(219), "stylo" if False else "papier-glisse", 0.2)
son(W(223), "papier-glisse", 0.2)
L36 = ligne("mieux comprendre", 150, 560, 66, parent=S)
L37 = ligne("contrôler les écarts.", 150, 650, 66, cle=True, parent=S)
dits(L36, [213, 214]); dits(L37, [216, 217, 218])
punch(W(219), 1370, 460, 1.1, d=1.2)
H.append('<div class="scene" id="sc9">' + "".join(S) + "</div>")
raccord_flou(83.0, "sombre")

# ================================================================ S10 (83,3 → 92,6) : sombre — 2026 : Levent Alpöge et Claude
S = []
scene("sc10", 83.3, 92.6)
L38 = ligne("Retour en", 150, 230, 76, parent=S)
L39 = ligne("2026.", 150, 320, 230, cle=True, parent=S)
dits(L38, [231, 232]); dits(L39, [233], son_cle="trailer-impact")
punch(W(233) - 0.15, 480, 430, 1.1)
retour(W(235) - 0.3)
H.append('<div class="flash" id="flash10"></div>')
j(f'tl.fromTo("#flash10", {{ opacity: 0.55 }}, {{ opacity: 0, duration: 0.35, immediateRender: false }}, {r(W(233) - 0.06)});')
NOE = [(1040, 200), (1250, 130), (1500, 170), (1760, 120), (1850, 330), (1840, 620), (1700, 800), (1430, 860), (1150, 820), (1010, 560), (1300, 470), (1600, 480)]
res = ['<svg id="reseau" data-layout-ignore viewBox="0 0 1920 1080" style="position: absolute; inset: 0; width: 1920px; height: 1080px">']
LIENS = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 0), (10, 1), (10, 8), (11, 2), (11, 5), (10, 11), (9, 10), (6, 11)]
for k, (a, b) in enumerate(LIENS):
    (x1, y1), (x2, y2) = NOE[a], NOE[b]
    ln = math.hypot(x2 - x1, y2 - y1)
    res.append(f'<line id="rl{k}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#7C92FF" stroke-opacity="0.45" stroke-width="2" stroke-dasharray="{ln:.0f}" stroke-dashoffset="{ln:.0f}" />')
for k, (x, y) in enumerate(NOE):
    res.append(f'<circle id="rn{k}" cx="{x}" cy="{y}" r="9" fill="#9DB0FF" opacity="0" />')
res.append("</svg>")
S.append("".join(res))
for k in range(len(NOE)):
    j(f'tl.fromTo("#rn{k}", {{ opacity: 0, scale: 0, transformOrigin: "50% 50%" }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }}, {r(W(234) + 0.08 * k)});')
for k in range(len(LIENS)):
    j(f'tl.to("#rl{k}", {{ strokeDashoffset: 0, duration: 0.6, ease: "power2.inOut" }}, {r(W(236) + 0.07 * k)});')
for k in range(4):
    j(f'tl.to("#rn{(k * 5) % len(NOE)}", {{ attr: {{ r: 16 }}, duration: 0.3, yoyo: true, repeat: 1 }}, {r(W(240) + 0.6 * k)});')
son(W(234), "scintille", 0.18)
S.append('<div class="carte claire" id="duo" style="left: 1090px; top: 260px; width: 680px; height: 430px; opacity: 0">'
         '<div class="pers"><div class="avatar">LA</div><div><b>Levent Alpöge</b><span>Mathématicien, Anthropic</span></div></div>'
         '<div class="lien" id="lien"></div>'
         '<div class="pers ia"><div class="avatar ia"><img src="assets/img/logo-claude.svg" alt="" /></div><div><b>Claude</b><span>Assistant IA, Anthropic</span></div></div></div>')
entre_carte("duo", W(235) - 0.2, "droite")
j(f'tl.fromTo("#lien", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.5, ease: "power3.inOut", immediateRender: false }}, {r(W(245))});')
son(W(245), "scintille", 0.2)
L40 = ligne("affirme avoir trouvé", 150, 640, 66, parent=S)
L41 = ligne("une démonstration.", 150, 730, 100, cle=True, parent=S)
dits(L40, [240, 241, 242]); dits(L41, [243, 244])
c10 = puce("avec l'aide de Claude", 1090, 740, parent=S)
montre_puce(c10, W(248))
c10b = puce("annoncée le 20 nov. 2026", 1090, 830, parent=S)
montre_puce(c10b, W(249) + 0.3)
H.append('<div class="scene" id="sc10">' + "".join(S) + "</div>")
raccord_rideau("#F1F3F8", 92.3, "clair")

# ================================================================ S11 (92,6 → 101,5) : clair — formalisée en Lean, vérifiée par ordinateur
S = []
scene("sc11", 92.6, 101.5)
L42 = ligne("Le plus", 150, 150, 66, couleur="#0F1A4F", parent=S)
L43 = ligne("impressionnant ?", 150, 230, 110, couleur="#1B37A5", parent=S)
dits(L42, [250, 251]); dits(L43, [252])
CODE = ["theorem riemann_hypothesis :", "  ∀ s : ℂ, riemannZeta s = 0 →", "  ¬ trivialZero s → s.re = 1 / 2 := by", "  …"]
lc, tc = [], W(254)
for k, c in enumerate(CODE):
    sp, tc2 = tape(f"lc{k}", c, tc, 0.028)
    lc.append(f'<div class="code-l"><i>{k + 1}</i>{sp}</div>')
    tc = tc2 + 0.1
S.append('<div class="carte sombre" id="lean" style="left: 150px; top: 420px; width: 880px; height: 400px; opacity: 0">'
         '<div class="haut"><span><span class="point-rec"></span>Lean</span><b>illustration</b></div><div class="code">' + "".join(lc) + "</div></div>")
entre_carte("lean", W(254) - 0.4, "gauche")
S.append('<img class="decoupe" id="mains11" src="assets/decoupes/mains.png" alt="" style="left: 760px; top: 700px; height: 380px; opacity: 0" />')
j(f'tl.fromTo("#mains11", {{ opacity: 0, y: 160, filter: "blur(10px) grayscale(1)" }}, {{ opacity: 1, y: 0, filter: "blur(0px) grayscale(1)", duration: 0.7, ease: "power3.out", immediateRender: false }}, {r(W(254) - 0.1)});')
j(f'tl.to("#mains11", {{ y: 12, duration: 0.25, yoyo: true, repeat: 9, ease: "sine.inOut" }}, {r(W(255))});')
L44 = ligne("Lean.", 150, 860, 90, couleur="#0F1A4F", cle=True, accent="#1B37A5", parent=S)
dits(L44, [260])
VERIF = ["Vérifie chaque étape", "175 187 fichiers", "≈ 17 millions de lignes"]
rows = []
for k, v in enumerate(VERIF):
    rows.append(f'<div class="verif" style="top: {110 + k * 100}px"><span class="ok" id="ok{k}">✓</span>{v}<span class="inter" id="iv{k}"><i></i></span></div>')
for k in range(3):
    S.append(f'<div class="cube" id="cube{k}" data-layout-ignore style="left: {1560 - (k % 2) * 60}px; top: {200 - k * 95}px; opacity: 0"></div>')
S.append('<div class="carte claire" id="check" style="left: 1100px; top: 330px; width: 680px; height: 440px; opacity: 0">'
         '<div class="label">Un système informatique</div>' + "".join(rows) + "</div>")
entre_carte("check", W(262) - 0.3, "droite")
for k, i in enumerate([266, 267, 269]):
    t = W(i) - 0.05
    j(f'tl.to("#iv{k}", {{ backgroundColor: "#2341C9", duration: 0.2, ease: "power2.inOut" }}, {r(t)});')
    j(f'tl.to("#iv{k} i", {{ x: 42, duration: 0.22, ease: "power3.inOut" }}, {r(t)});')
    j(f'tl.fromTo("#ok{k}", {{ opacity: 0.2, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }}, {r(t)});')
    son(t, "interrupteur", 0.28)
    j(f'tl.fromTo("#cube{k}", {{ opacity: 0, y: -300, rotation: -25 }}, {{ opacity: 1, y: 0, rotation: 0, duration: 0.55, ease: "bounce.out", immediateRender: false }}, {r(t + 0.05)});')
    son(t + 0.08, "coche", 0.22)
H.append('<div class="scene" id="sc11">' + "".join(S) + "</div>")
raccord_carte((1100, 330, 680, 440), "#2645B6", 101.2, "bleu", rayon=34)

# ================================================================ S12 (101,5 → 109,6) : bleu — un des plus grands mystères : potentiellement historique
S = []
scene("sc12", 101.5, 109.6)
L45 = ligne("L'IA vient-elle de résoudre", 0, 180, 70, align="center", w=1920, parent=S)
L46 = ligne("un des plus grands mystères", 0, 270, 70, align="center", w=1920, parent=S)
L47 = ligne("des maths ?", 0, 360, 70, align="center", w=1920, parent=S)
dits(L45, [276, 278, 279, 280]); dits(L46, [281, 282, 283, 284, 285]); dits(L47, [286, 287])
for x in (L45[0], L46[0], L47[0]):
    reduit(x, W(290), s=0.8, dy=-90, op=0.6)
j(f'tl.set(["#{L45[0]}", "#{L46[0]}", "#{L47[0]}"], {{ transformOrigin: "50% 50%" }}, 101.5);')
S.append('<div class="rayons" id="rayons12" data-layout-ignore></div>')
j(f'tl.fromTo("#rayons12", {{ opacity: 0, scale: 0.6, rotation: 0 }}, {{ opacity: 0.9, scale: 1, rotation: 25, duration: 1.6, ease: "power2.out", immediateRender: false }}, {r(W(292) - 0.1)});')
j(f'tl.to("#rayons12", {{ rotation: 45, duration: 2, ease: "none" }}, {r(W(292) + 1.5)});')
L48 = ligne("Potentiellement", 0, 520, 90, align="center", w=1920, parent=S)
L49 = ligne("historique.", 0, 640, 210, align="center", w=1920, cle=True, parent=S)
dits(L48, [291]); dits(L49, [292], son_cle="impact-basse")
punch(W(292) - 0.2, 960, 740, 1.12)
son(W(292), "revelation", 0.22)
H.append('<div class="scene" id="sc12">' + "".join(S) + "</div>")
raccord_flou(109.3, "sombre")

# ================================================================ S13 (109,6 → 114,6) : sombre — mais il reste à examiner et comprendre
S = []
scene("sc13", 109.6, 114.6)
L50 = ligne("Mais", 150, 170, 200, cle=True, parent=S)
dits(L50, [293], son_cle="impact-basse")
L51 = ligne("les mathématiciens doivent encore…", 150, 410, 52, parent=S)
dits(L51, [294, 295, 296, 297])
S.append('<img class="decoupe" id="pf13" src="assets/decoupes/prof-profil.png" alt="" style="left: 160px; top: 520px; height: 560px; opacity: 0" />')
S.append('<img class="decoupe" id="pf13b" src="assets/decoupes/prof-face.png" alt="" style="left: 480px; top: 500px; height: 580px; opacity: 0" />')
for k, sel in enumerate(["#pf13", "#pf13b"]):
    j(f'tl.fromTo("{sel}", {{ opacity: 0, y: 200, filter: "blur(10px) grayscale(1)" }}, {{ opacity: 0.95, y: 0, filter: "blur(0px) grayscale(1)", duration: 0.8, ease: "power3.out", immediateRender: false }}, {r(W(295) - 0.3 + 0.2 * k)});')
son(W(295) - 0.3, "swoosh-court", 0.22)
S.append('<div class="anneau-cours" id="cours13" data-layout-ignore style="left: 1560px; top: 140px"></div>')
apparait("#cours13", W(295), dy=20, d=0.4)
j(f'tl.to("#cours13", {{ rotation: 720, duration: 4.5, ease: "none" }}, {r(W(295))});')
STAT = [("Examiner la démonstration", 298), ("La comprendre", 300), ("En profondeur", 304)]
st = []
for k, (a, i) in enumerate(STAT):
    st.append(f'<div class="statut" id="st{k}" style="top: {k * 120}px; opacity: 0"><span class="pastille">{k + 1}</span>{a}<b>en cours</b></div>')
S.append('<div id="statuts" style="position: absolute; left: 1040px; top: 520px; width: 720px">' + "".join(st) + "</div>")
for k, (a, i) in enumerate(STAT):
    j(f'tl.fromTo("#st{k}", {{ opacity: 0, x: 80, filter: "blur(10px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.4, ease: "power3.out", immediateRender: false }}, {r(W(i) - 0.1)});')
    son(W(i) - 0.1, "bouton-tech", 0.24)
H.append('<div class="scene" id="sc13">' + "".join(S) + "</div>")
raccord_rideau("#2645B6", 114.3, "bleu")

# ================================================================ S14 (114,6 → 122,6) : bleu — fin
S = []
scene("sc14", 114.6, DUREE)
L52 = ligne("Une chose est sûre :", 0, 200, 70, align="center", w=1920, parent=S)
dits(L52, [305, 306, 307, 308])
L53 = ligne("l'IA est peut-être en train", 0, 320, 80, align="center", w=1920, parent=S)
L54 = ligne("de changer notre façon", 0, 420, 80, align="center", w=1920, parent=S)
L55 = ligne("de faire des maths.", 0, 540, 170, align="center", w=1920, cle=True, parent=S)
dits(L53, [310, 312, 313, 315, 316]); dits(L54, [317, 318, 319, 320]); dits(L55, [321, 322, 323, 324], son_cle="impact-basse")
punch(W(324) - 0.2, 960, 640, 1.08, d=1.4)
for k, (x, y, d) in enumerate([(180, 180, 120), (1650, 260, 90), (1500, 760, 140), (300, 760, 80)]):
    oid = orbe(x, y, d, S, teinte="clair")
    pop("#" + oid, 114.8 + 0.2 * k, None)
    derive("#" + oid, 115.2 + 0.2 * k, DUREE, amp=26, per=3.8)
S.append('<div class="pilule" id="pil" style="top: 900px">Sources : AFP, IBM, Université de Waterloo · nov. 2026</div>')
apparait("#pil", WE(324) + 0.5, dy=30, d=0.4)
H.append('<div class="scene" id="sc14">' + "".join(S) + "</div>")
