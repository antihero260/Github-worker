#!/usr/bin/env python3
"""« THE BEST PROFESSIONS » — version 2 « avec moi » (1080×1080, 18,3 s).
Même musique et même style que la tendance, plus rythmé :
- début : 7 métiers dessinés (illustrations générées) rejetés un par temps, avec rotations et coups de caméra,
  puis tous les rejetés d'un coup, puis l'actuaire en or ;
- l'utilisateur détouré (contour doré) au centre du groupe d'actuaires, gros plans visage et montre ;
- plans vidéo coupés sur chaque temps (et demi-temps dans la partie rapide), détourages dorés ;
- carte de fin avec l'utilisateur.
Grille de la musique : temps n = 0,03 + 0,5445 × n."""
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
DUREE = 18.9
H, J, A = [], [], []


def r(x):
    return round(float(x), 3)


def b(n):
    return r(0.03 + 0.5445 * n)


def son(nom, t, vol=0.35, fin=None):
    d = {"balaie-rapide": 1.95, "buzz-faux": 1.77, "impact-basse": 1.14, "revelation": 3.0, "riser-synth": 4.0,
         "swoosh-court": 1.27, "swoosh-vol": 1.66, "trailer-impact": 4.9, "whoosh-cine": 1.38}[nom]
    if fin:
        d = min(d, r(fin - t))
    k = len(A)
    A.append(f'<audio id="sx{k}" src="assets/sfx/{nom}.mp3" data-start="{r(max(0, t))}" data-duration="{d}" '
             f'data-volume="{vol}" data-track-index="{20 + k}"></audio>')


def punch(t, rot=0.0, sc=1.07, d=0.24):
    """coup de caméra sur le temps : léger zoom + rotation qui reviennent."""
    J.append(f'tl.fromTo("#cam", {{ scale: {sc}, rotation: {rot} }}, {{ scale: 1, rotation: 0, duration: {d}, ease: "power3.out", immediateRender: false }}, {r(t)});')


# ------------------------------------------------------------------ partie 1 : les rejets
H.append('<div id="p1" class="scene p1"><div class="vignette"></div>')
METIERS = ["medecin", "policier", "cuisinier", "ouvrier", "pilote", "pompier", "prof"]
for k, nom in enumerate(METIERS):
    H.append(f'<div class="picto" id="pi{k}"><div class="disque" id="di{k}"></div>'
             f'<img class="pic" id="pn{k}" src="assets/picto/{nom}-n.png"><img class="pic rg" id="pr{k}" src="assets/picto/{nom}-r.png"></div>')
# tous les rejetés d'un coup
H.append('<div id="tous">' + "".join(f'<img class="mini" id="mi{k}" src="assets/picto/{n}-r.png">' for k, n in enumerate(METIERS))
         + '<div class="croix" id="croix">✕</div></div>')
H.append('<div class="rayons" id="rayons" data-layout-allow-overflow></div><div class="halo" id="halo"></div>'
         '<div class="picto" id="pa"><img class="pic" src="assets/picto/actuaire-o.png"></div></div>')
H.append('<div class="titre" id="titre">THE BEST PROFESSIONS</div><div class="titre or" id="titre-or">THE BEST PROFESSIONS</div>')

for k in range(7):
    ta, tr, ts = b(k), r(b(k) + 0.272), r(b(k + 1) - 0.07)
    s = 1 if k % 2 == 0 else -1
    if k == 0:
        J.append('tl.fromTo("#pi0", { opacity: 1, scale: 1.35, rotation: -8 }, { opacity: 1, scale: 1, rotation: 0, duration: 0.3, ease: "back.out(1.6)" }, 0);')
    else:
        J.append(f'tl.fromTo("#pi{k}", {{ opacity: 0, x: {420 * s}, rotation: {22 * s}, scale: 0.7, filter: "blur(14px)" }}, '
                 f'{{ opacity: 1, x: 0, rotation: 0, scale: 1, filter: "blur(0px)", duration: 0.17, ease: "power3.out" }}, {ta});')
        son("swoosh-court", ta - 0.05, 0.3)
    # balancement pendant qu'il est là
    J.append(f'tl.fromTo("#pi{k}", {{ y: 0 }}, {{ y: -16, duration: {r(ts - ta)}, ease: "sine.inOut", immediateRender: false }}, {ta});')
    # rejet en rouge sur le demi-temps
    J.append(f'tl.fromTo("#di{k}", {{ scale: 0, opacity: 1 }}, {{ scale: 1, duration: 0.15, ease: "back.out(2)" }}, {tr});')
    J.append(f'tl.set("#pn{k}", {{ opacity: 0 }}, {r(tr + 0.03)}); tl.set("#pr{k}", {{ opacity: 1 }}, {r(tr + 0.03)});')
    J.append(f'tl.fromTo("#pi{k}", {{ rotation: 0 }}, {{ rotation: {-5 * s}, duration: 0.12, ease: "power2.out", immediateRender: false }}, {tr});')
    son("buzz-faux", tr, 0.16)
    # sortie fouettée
    J.append(f'tl.to("#pi{k}", {{ x: {-760 * s}, rotation: {-30 * s}, scale: 0.75, filter: "blur(22px)", opacity: 0, duration: 0.14, ease: "power2.in" }}, {ts});')
    punch(ta, rot=(2.5 * s if k else 0), sc=1.06)
    punch(tr, rot=-1.5 * s, sc=1.04, d=0.2)
    J.append(f'tl.fromTo("#titre", {{ scale: 1.07 }}, {{ scale: 1, duration: 0.22, ease: "power2.out", immediateRender: false }}, {ta});')

# tous rejetés (temps 7)
T7 = b(7)
for k in range(7):
    J.append(f'tl.fromTo("#mi{k}", {{ opacity: 0, scale: 0.2, rotation: {(-1) ** k * 30} }}, {{ opacity: 1, scale: 1, rotation: {(-1) ** k * 4}, duration: 0.16, ease: "back.out(2)" }}, {r(T7 + 0.025 * k)});')
J.append(f'tl.fromTo("#croix", {{ opacity: 0, scale: 3, rotation: -40 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.14, ease: "power4.out" }}, {r(T7 + 0.27)});')
J.append(f'tl.to("#tous", {{ scale: 0.2, opacity: 0, filter: "blur(20px)", rotation: 25, duration: 0.1, ease: "power2.in" }}, 4.27);')
punch(T7, rot=-3, sc=1.1)
punch(T7 + 0.27, rot=2, sc=1.06, d=0.2)
son("balaie-rapide", T7 - 0.1, 0.35)
son("buzz-faux", T7 + 0.27, 0.22)

# ------------------------------------------------------------------ révélation : l'actuaire en or
TA = b(8)  # 4.386
H.append('<div class="metier" id="metier">ACTUARY</div>')
J.append(f'tl.fromTo("#pa", {{ opacity: 0, scale: 2.1, rotation: -14, filter: "blur(22px)" }}, {{ opacity: 1, scale: 1, rotation: 0, filter: "blur(0px)", duration: 0.26, ease: "back.out(1.4)" }}, {TA});')
J.append(f'tl.fromTo("#pa", {{ scale: 1 }}, {{ scale: 1.08, rotation: 2, duration: 0.2, ease: "sine.out", immediateRender: false }}, {r(TA + 0.26)});')
J.append(f'tl.fromTo("#halo", {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "power2.out" }}, {TA});')
J.append(f'tl.fromTo("#rayons", {{ opacity: 0, rotation: 0 }}, {{ opacity: 1, rotation: 70, duration: 3.2, ease: "none" }}, {TA});')
J.append(f'tl.fromTo("#titre-or", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1 }}, {TA}); tl.set("#titre", {{ opacity: 0 }}, {r(TA + 0.1)});')
J.append(f'tl.fromTo("#metier", {{ opacity: 0, scale: 2.4, rotation: 6 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.24, ease: "back.out(1.7)" }}, {r(TA + 0.06)});')
H.append('<div class="flash" id="fl1"></div>')
J.append(f'tl.fromTo("#fl1", {{ opacity: 0.9 }}, {{ opacity: 0, duration: 0.3, immediateRender: false }}, {TA});')
J.append(f'tl.fromTo("#cam", {{ x: -18, scale: 1.12, rotation: -3 }}, {{ x: 0, scale: 1, rotation: 0, duration: 0.45, ease: "elastic.out(1.1, 0.35)", immediateRender: false }}, {TA});')
son("trailer-impact", TA - 0.02, 0.55)
son("revelation", TA, 0.3)

# ------------------------------------------------------------------ partie 2 : le groupe d'actuaires (l'utilisateur sur le côté gauche)
T9, T10, T11, T12, T13 = b(9), b(10), b(11), b(12), b(13)
H.append('<div id="p2" class="scene p2"><div class="vignette"></div><div class="rayons r2" id="rayons2" data-layout-allow-overflow></div>'
         '<div class="sigma" id="sig"><span>Σ</span></div><div id="grp">'
         '<img class="moi-cote" id="hg" src="assets/img/moi-buste.png"><img class="hom d" id="hd" src="assets/img/homme-d.png">'
         '<img class="hom c" id="hc" src="assets/img/homme-or.png"></div></div>')
J.append(f'tl.to("#pa", {{ opacity: 0, scale: 1.4, filter: "blur(20px)", duration: 0.1 }}, {r(T9 - 0.06)});')
J.append(f'tl.fromTo("#p2", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.06 }}, {T9});')
J.append(f'tl.fromTo("#fl1", {{ opacity: 0.85 }}, {{ opacity: 0, duration: 0.25, immediateRender: false }}, {T9});')
J.append(f'tl.fromTo("#hc", {{ scale: 1.35, y: 120, rotation: 4, filter: "blur(16px)" }}, {{ scale: 1, y: 0, rotation: 0, filter: "blur(0px)", duration: 0.35, ease: "power4.out" }}, {T9});')
J.append(f'tl.fromTo("#rayons2", {{ rotation: 0 }}, {{ rotation: -60, duration: {r(b(14) - T9)}, ease: "none" }}, {T9});')
J.append(f'tl.to("#metier", {{ y: 10, duration: 0.3, ease: "power3.out" }}, {T9});')
son("impact-basse", T9, 0.5)
punch(T9, rot=3, sc=1.1, d=0.3)
# les deux autres arrivent sur les côtés
J.append(f'tl.fromTo("#hg", {{ x: -320, opacity: 0, rotation: -6 }}, {{ x: 0, opacity: 1, rotation: 0, duration: 0.3, ease: "power3.out" }}, {T10});')
J.append(f'tl.fromTo("#hd", {{ x: 320, opacity: 0, rotation: 6 }}, {{ x: 0, opacity: 1, rotation: 0, duration: 0.3, ease: "power3.out" }}, {r(T10 + 0.06)});')
J.append(f'tl.fromTo("#sig", {{ opacity: 0, scale: 0.2, rotationY: -120 }}, {{ opacity: 0.95, scale: 1, rotationY: 0, duration: 0.5, ease: "back.out(1.4)" }}, {T10});')
son("whoosh-cine", T10 - 0.08, 0.35)
punch(T10, rot=-2.5, sc=1.08)
# mouvements de caméra sur le groupe : poussée sur le centre, panoramique, retour large
J.append(f'tl.fromTo("#grp", {{ scale: 1, x: 0, y: 0, rotation: 0 }}, {{ scale: 1.32, y: 170, rotation: -2, duration: 0.2, ease: "power3.out", immediateRender: false }}, {T11});')
J.append(f'tl.to("#grp", {{ x: -230, scale: 1.26, y: 150, rotation: 2.5, duration: 0.2, ease: "power3.out" }}, {T12});')
J.append(f'tl.to("#grp", {{ x: 0, scale: 1, y: 0, rotation: 0, duration: 0.18, ease: "power3.out" }}, {T13});')
son("swoosh-court", T11 - 0.05, 0.3)
son("swoosh-court", T12 - 0.05, 0.3)
punch(T11, rot=3, sc=1.08)
punch(T12, rot=-3, sc=1.08)
# le Σ fonce vers la caméra
J.append(f'tl.to("#hc", {{ scale: 1.3, filter: "blur(10px)", duration: 0.5, ease: "power3.in" }}, {r(T13 + 0.03)});')
J.append(f'tl.to("#sig", {{ scale: 8, rotation: 30, filter: "blur(16px)", duration: 0.5, ease: "power3.in" }}, {r(T13 + 0.03)});')
J.append(f'tl.set("#sig", {{ zIndex: 9 }}, {T13});')
J.append(f'tl.to(["#hg", "#hd", "#metier", "#titre-or"], {{ opacity: 0, duration: 0.3 }}, {r(T13 + 0.15)});')
son("riser-synth", T12, 0.22)
punch(T13, rot=2, sc=1.06)
H.append('<div class="flash" id="fl2"></div>')
T14 = b(14)
J.append(f'tl.fromTo("#fl2", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.08 }}, {r(T14 - 0.08)}); tl.to("#fl2", {{ opacity: 0, duration: 0.22 }}, {T14});')
J.append(f'tl.set("#p2", {{ opacity: 0 }}, {r(T14 + 0.01)}); tl.set("#p1", {{ opacity: 0 }}, {r(T14 + 0.01)}); tl.set("#p3", {{ opacity: 1 }}, {r(T14 - 0.03)});')
son("impact-basse", T14, 0.45)

# ------------------------------------------------------------------ partie 3 : plans sur les temps et demi-temps
# (début, vidéo ou "moi:<image>", mot, media-start)
PLANS = [(b(14), "m4616", "PROBABILITY"), (b(15), "m47792", "DATA"), (b(16), "m47948", "RISK"),
         (b(17), "m44981", "CATASTROPHES"), (b(17) + 0.272, "m9269", "="),
         (b(18), "m9448", "MODELS", 1.3), (b(18) + 0.272, "m4623", "="),
         (b(19), "moi:moi-or", ""),
         (b(20), "m25370", "INSURANCE"), (b(21), "m49226", "LIFE"), (b(22), "m6213", "PENSIONS"),
         (b(23), "m4832", "STRATEGY"), (b(24), "m50812", "SIMULATION"),
         (b(25), "m47793", "INVESTMENTS"), (b(25) + 0.272, "m3672", "="),
         (b(26), "m26518", "FORECASTS"), (b(26) + 0.272, "m307", "="),
         (b(27), "m16109", "DECISIONS"), (b(28), "m8846", ""), (b(29), "m15795", "TRUST")]
# plans Higgsfield « cameo » (l'utilisateur à la place de l'acteur) quand ils existent
if (ICI / "assets/video/mx4623.mp4").exists():
    PLANS[6] = (b(18) + 0.272, "mx4623b", "=")
    PLANS[7] = (b(19), "mx4623", "")
FIN = b(30)  # 16.365
H.append('<div id="p3" class="scene p3">')
MOTS = []
for k, (t0, f, mot, *ms) in enumerate(PLANS):
    t0 = r(t0)
    t1 = r(PLANS[k + 1][0]) if k + 1 < len(PLANS) else FIN
    dd = f'data-start="{t0}" data-duration="{r(t1 - t0 + 0.05)}"' + (f' data-media-start="{ms[0]}"' if ms else '')
    if f.startswith("moi:"):
        img, *cl = f[4:].split()
        contenu = (f'<video class="fond" id="f{k}" src="assets/video/m40654.mp4" {dd} data-track-index="{5 + k % 2}" muted playsinline></video>'
                   f'<img class="sujet-moi {" ".join(cl)}" id="s{k}" src="assets/img/{img}.png">')
        classe = "plan cut"
        J.append(f'tl.fromTo("#s{k}", {{ y: 160, scale: 1.25, rotation: {-5 if k % 2 else 5} }}, {{ y: 0, scale: 1, rotation: 0, duration: 0.3, ease: "power4.out", immediateRender: false }}, {t0});')
        J.append(f'tl.fromTo("#s{k}", {{ scale: 1 }}, {{ scale: 1.07, duration: {r(t1 - t0 - 0.3)}, ease: "sine.out", immediateRender: false }}, {r(t0 + 0.3)});')
        son("impact-basse", t0, 0.45)
    else:
        cut = ICI / f"assets/cut/c{f[1:]}.webm"
        sujet = (f'<video class="sujet" id="s{k}" src="assets/cut/{cut.name}" {dd} data-track-index="{9 + k % 2}" muted playsinline></video>'
                 if cut.exists() else "")
        contenu = f'<video class="fond" id="f{k}" src="assets/video/{f}.mp4" {dd} data-track-index="{5 + k % 2}" muted playsinline></video>{sujet}'
        classe = "plan cut" if sujet else "plan"
        son("swoosh-court" if k % 2 else "swoosh-vol", t0 - 0.05, 0.2)
    H.append(f'<div class="{classe}" id="pl{k}"><div class="in" id="v{k}">{contenu}</div></div>')
    d = -1 if k % 2 else 1
    court = (t1 - t0) < 0.4
    J.append(f'tl.set("#pl{k}", {{ opacity: 1 }}, {t0}); tl.set("#pl{k}", {{ opacity: 0 }}, {t1});')
    J.append(f'tl.fromTo("#pl{k}", {{ x: {-130 * d}, rotation: {4 * d}, scale: 1.12, filter: "blur(16px) brightness(1.6)" }}, '
             f'{{ x: 0, rotation: 0, scale: 1, filter: "blur(0px) brightness(1)", duration: {0.12 if court else 0.16}, ease: "power3.out", immediateRender: false }}, {t0});')
    J.append(f'tl.fromTo("#v{k}", {{ scale: 1.05, rotation: 0 }}, {{ scale: {1.11 if court else 1.15}, rotation: {-1.6 * d}, duration: {r(t1 - t0)}, ease: "none", immediateRender: false }}, {t0});')
    punch(t0, rot=1.8 * d, sc=1.05 if court else 1.07, d=0.2)
    if mot and mot != "=":
        if k + 1 < len(PLANS) and PLANS[k + 1][2] == "=":
            t1 = r(PLANS[k + 2][0]) if k + 2 < len(PLANS) else FIN
        MOTS.append(f'<div class="mot" id="mo{k}">{mot}</div>')
        J.append(f'tl.fromTo("#mo{k}", {{ opacity: 0, scale: 1.6, rotation: {3 * d}, filter: "blur(10px)" }}, {{ opacity: 1, scale: 1, rotation: 0, filter: "blur(0px)", duration: 0.13, ease: "power3.out" }}, {r(t0 + 0.02)});')
        J.append(f'tl.set("#mo{k}", {{ opacity: 0 }}, {r(t1 - 0.02)});')
H.append('<div class="grade"></div><div class="vignette sombre"></div></div>')
H.extend(MOTS)

# ------------------------------------------------------------------ fin : le groupe, ACTUARY
H.append('<div class="scene fin" id="fin"><div class="rayons r3" id="rayons3" data-layout-allow-overflow></div><div class="sigma geant"><span>Σ</span></div>'
         '<img class="moi-cote fin-g" id="fing" src="assets/img/moi-buste.png"><img class="hom d fin-d" id="find" src="assets/img/homme-d.png">'
         '<img class="hom c" id="finc" src="assets/img/homme-or.png">'
         '<div class="metier final" id="finm">ACTUARY</div><div class="slogan" id="slog">They calculate the future.</div></div>')
J.append(f'tl.fromTo("#fin", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12 }}, {FIN});')
J.append(f'tl.fromTo("#fl2", {{ opacity: 0.8 }}, {{ opacity: 0, duration: 0.3, immediateRender: false }}, {FIN});')
J.append(f'tl.fromTo("#finc", {{ y: 200, scale: 1.2, filter: "blur(14px)" }}, {{ y: 0, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "power4.out" }}, {FIN});')
J.append(f'tl.fromTo("#fing", {{ x: -260, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.35, ease: "power3.out" }}, {r(FIN + 0.08)});')
J.append(f'tl.fromTo("#find", {{ x: 260, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.35, ease: "power3.out" }}, {r(FIN + 0.12)});')
J.append(f'tl.fromTo("#fin", {{ scale: 1 }}, {{ scale: 1.05, duration: {r(DUREE - FIN - 0.4)}, ease: "sine.out", immediateRender: false }}, {r(FIN + 0.4)});')
J.append(f'tl.fromTo("#finm", {{ opacity: 0, scale: 2, rotation: -5 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.28, ease: "back.out(1.6)" }}, {r(FIN + 0.1)});')
J.append(f'tl.fromTo("#slog", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.3 }}, {r(FIN + 0.45)});')
J.append(f'tl.fromTo("#rayons3", {{ rotation: 0 }}, {{ rotation: 50, duration: {r(DUREE - FIN)}, ease: "none" }}, {FIN});')
punch(FIN, rot=-2, sc=1.1, d=0.35)
son("trailer-impact", FIN - 0.02, 0.5, fin=DUREE)

CSS = (ICI / "tools/styles-moi.css").read_text()
page = f'''<!doctype html>
<html lang="en">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1080" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUREE}" data-width="1080" data-height="1080">
<div id="cam">{"".join(H)}</div>
<audio id="musique" src="assets/music/musique.mp3" data-start="0" data-duration="17.44" data-volume="1" data-track-index="2"></audio>
{"".join(A)}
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
print("ok", DUREE, "s,", len(PLANS), "plans,", len(A), "sons")
