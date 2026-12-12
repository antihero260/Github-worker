#!/usr/bin/env python3
"""« THE BEST PROFESSIONS » — version actuaire (1080×1080, ~17 s), même style et même musique que la tendance TikTok.
Partie 1 : pictogrammes noirs sur fond gris, chaque métier est rejeté en rouge sur un temps, l'actuaire ressort en or.
Partie 2 : groupe d'hommes en costume détourés, l'emblème Σ doré fonce vers la caméra.
Partie 3 : plans cinéma Mixkit (costumes, équations, bourse, ville de nuit) coupés sur les temps, transitions floues.
Musique : extraite de la vidéo de référence (≈109 BPM, un temps = 0,545 s)."""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
DUREE = 18.3
H, J = [], []


def r(x):
    return round(float(x), 3)


# ------------------------------------------------------------------ pictogrammes (SVG 600×600)
NOIR, BLANC = "#111111", "#FFFFFF"
TETE = '<circle cx="300" cy="265" r="100" fill="{B}" stroke="{N}" stroke-width="16"/>'
YEUX = ('<circle cx="265" cy="272" r="10" fill="{N}"/><circle cx="335" cy="272" r="10" fill="{N}"/>'
        '<path d="M266 312 Q300 338 334 312" stroke="{N}" stroke-width="10" fill="none" stroke-linecap="round"/>')
CORPS = '<path d="M110 600 C110 468 190 418 300 418 C410 418 490 468 490 600 Z" fill="{C}" stroke="{N}" stroke-width="16"/>'
CHEVEUX = '<path d="M198 262 C192 150 408 150 402 262 C388 214 340 196 300 200 C256 204 214 220 198 262 Z" fill="{N}"/>'
COL = '<path d="M248 424 L300 486 L352 424 Z" fill="{B}" stroke="{N}" stroke-width="10"/>'
CRAVATE = '<path d="M290 470 L310 470 L322 560 L300 590 L278 560 Z" fill="{N}"/>'
CASQUETTE = ('<path d="M188 212 L412 212 L398 148 C352 112 248 112 202 148 Z" fill="{N}"/>'
             '<path d="M196 210 Q300 246 404 210 L404 226 Q300 262 196 226 Z" fill="{N}" stroke="{B}" stroke-width="4"/>')
PICTOS = {
    "medecin": CORPS.replace("{C}", "{B}") + '<path d="M240 424 L300 560 L360 424" fill="{N}"/>'
               + '<path d="M236 440 C220 520 262 556 300 548 M300 548 L300 520" stroke="{N}" stroke-width="10" fill="none"/>'
               + '<circle cx="300" cy="512" r="14" fill="{B}" stroke="{N}" stroke-width="8"/>' + TETE + CHEVEUX + YEUX
               + '<circle cx="300" cy="176" r="26" fill="{B}" stroke="{N}" stroke-width="9"/>',
    "policier": CORPS.replace("{C}", "{N}") + COL + CRAVATE + '<path d="M392 488 l12 24 26 4 -19 18 5 26 -24 -13 -24 13 5 -26 -19 -18 26 -4 Z" fill="{B}"/>'
                + TETE + YEUX + CASQUETTE + '<circle cx="300" cy="170" r="15" fill="{B}"/>',
    "cuisinier": CORPS.replace("{C}", "{B}") + "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{{N}}"/>' for x in (262, 338) for y in (480, 525, 570))
                 + TETE + YEUX + '<circle cx="240" cy="132" r="46" fill="{B}" stroke="{N}" stroke-width="12"/>'
                 + '<circle cx="360" cy="132" r="46" fill="{B}" stroke="{N}" stroke-width="12"/><circle cx="300" cy="104" r="56" fill="{B}" stroke="{N}" stroke-width="12"/>'
                 + '<rect x="214" y="150" width="172" height="52" rx="10" fill="{B}" stroke="{N}" stroke-width="12"/>'
                 + '<path d="M276 300 Q290 290 300 300 Q310 290 324 300" stroke="{N}" stroke-width="9" fill="none"/>',
    "ouvrier": CORPS.replace("{C}", "{N}") + '<rect x="218" y="440" width="34" height="160" fill="{B}"/><rect x="348" y="440" width="34" height="160" fill="{B}"/>'
               + '<rect x="150" y="530" width="300" height="26" fill="{B}"/>' + TETE + YEUX
               + '<path d="M196 214 C196 116 404 116 404 214 Z" fill="{N}"/><rect x="176" y="204" width="248" height="26" rx="10" fill="{N}"/>'
               + '<rect x="290" y="128" width="20" height="80" fill="{B}"/>',
    "pilote": CORPS.replace("{C}", "{N}") + COL + CRAVATE + '<rect x="132" y="470" width="70" height="12" fill="{B}"/><rect x="398" y="470" width="70" height="12" fill="{B}"/>'
              + TETE + YEUX + CASQUETTE + '<path d="M262 168 Q300 150 338 168 Q300 160 262 168 Z" fill="{B}" stroke="{B}" stroke-width="8"/>',
    "actuaire": CORPS.replace("{C}", "{N}") + COL + CRAVATE + TETE + CHEVEUX
                + '<path d="M300 198 C330 196 372 206 396 236" stroke="{B}" stroke-width="6" fill="none"/>'
                + '<rect x="234" y="250" width="58" height="42" rx="12" fill="none" stroke="{N}" stroke-width="9"/>'
                + '<rect x="308" y="250" width="58" height="42" rx="12" fill="none" stroke="{N}" stroke-width="9"/>'
                + '<path d="M292 266 L308 266" stroke="{N}" stroke-width="8"/>'
                + '<circle cx="263" cy="272" r="7" fill="{N}"/><circle cx="337" cy="272" r="7" fill="{N}"/>'
                + '<path d="M272 318 Q300 334 328 314" stroke="{N}" stroke-width="10" fill="none" stroke-linecap="round"/>'
                + '<g transform="rotate(-8 430 520)"><rect x="350" y="450" width="178" height="132" rx="12" fill="{B}" stroke="{N}" stroke-width="10"/>'
                + '<path d="M368 560 L512 560 M368 470 L368 560" stroke="{N}" stroke-width="6"/>'
                + '<path d="M372 556 C410 556 418 478 440 478 C462 478 470 556 508 556" stroke="{N}" stroke-width="8" fill="none"/></g>',
}


def svg(nom, rouge=False, gold=False):
    n, b = NOIR, BLANC
    if rouge:
        n, b = "#6E0A0A", "#FFC9C9"
    corps = PICTOS[nom].replace("{N}", n).replace("{B}", b)
    return f'<svg viewBox="0 0 600 600" class="picto-svg">{corps}</svg>'


# ------------------------------------------------------------------ partie 1 : rejets puis l'actuaire
H.append('<div id="p1" class="scene p1"><div class="vignette"></div></div>')
H.append('<div class="titre" id="titre">THE BEST PROFESSIONS</div><div class="titre or" id="titre-or">THE BEST PROFESSIONS</div>')
J.append('tl.fromTo("#titre", { opacity: 1, scale: 1.12 }, { opacity: 1, scale: 1, duration: 0.3, ease: "power3.out" }, 0);')

REJETS = [("medecin", 0.0, 0.53), ("policier", 1.08, 1.63), ("cuisinier", 2.17, 2.72), ("ouvrier", 3.26, 3.53), ("pilote", 3.81, 4.06)]
for k, (nom, ta, tr) in enumerate(REJETS):
    sortie = tr + 0.2 if k < len(REJETS) - 1 else 4.29
    H.append(f'<div class="picto" id="pi{k}"><div class="disque" id="di{k}"></div>'
             f'<div class="pic n" id="pn{k}">{svg(nom)}</div><div class="pic rg" id="pr{k}">{svg(nom, rouge=True)}</div></div>')
    o0 = 1 if k == 0 else 0
    J.append(f'tl.fromTo("#pi{k}", {{ opacity: {o0}, scale: 0.55, filter: "blur({0 if k == 0 else 14}px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.2, ease: "back.out(1.8)" }}, {r(ta)});')
    J.append(f'tl.fromTo("#pi{k}", {{ y: 0 }}, {{ y: -14, duration: {r(tr - ta)}, ease: "sine.inOut", immediateRender: false }}, {r(ta)});')
    J.append(f'tl.fromTo("#di{k}", {{ scale: 0, opacity: 1 }}, {{ scale: 1, duration: 0.16, ease: "power3.out" }}, {r(tr)});')
    J.append(f'tl.set("#pn{k}", {{ opacity: 0 }}, {r(tr + 0.04)}); tl.set("#pr{k}", {{ opacity: 1 }}, {r(tr + 0.04)});')
    J.append(f'tl.to("#pi{k}", {{ x: 620, scale: 0.8, filter: "blur(26px)", opacity: 0, duration: 0.18, ease: "power2.in" }}, {r(sortie)});')

# l'actuaire
H.append(f'<div class="picto" id="pa"><div class="halo" id="halo"></div><div class="pic n">{svg("actuaire")}</div></div>')
H.append('<div class="metier" id="metier">ACTUARY</div>')
TA = 4.31
J.append(f'tl.fromTo("#pa", {{ opacity: 0, scale: 1.6, filter: "blur(18px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.22, ease: "power4.out" }}, {TA});')
J.append(f'tl.fromTo("#pa", {{ scale: 1 }}, {{ scale: 1.07, duration: 0.8, ease: "sine.out", immediateRender: false }}, {TA + 0.22});')
J.append(f'tl.fromTo("#halo", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "power2.out" }}, {TA});')
J.append(f'tl.fromTo("#titre-or", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12 }}, {TA}); tl.set("#titre", {{ opacity: 0 }}, {TA + 0.12});')
J.append(f'tl.fromTo("#metier", {{ opacity: 0, scale: 2.2 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(1.6)" }}, 4.38);')
H.append('<div class="flash" id="fl1"></div>')
J.append(f'tl.fromTo("#fl1", {{ opacity: 0.85 }}, {{ opacity: 0, duration: 0.35, immediateRender: false }}, {TA});')
J.append(f'tl.fromTo("#root-cam", {{ x: -10 }}, {{ x: 0, duration: 0.3, ease: "elastic.out(1.2, 0.3)", immediateRender: false }}, 4.38);')

# ------------------------------------------------------------------ partie 2 : le groupe et l'emblème Σ
TG = 5.42
H.append('<div id="p2" class="scene p2"><div class="vignette"></div>'
         '<img class="hom g" id="hg" src="assets/img/homme-g.png"><img class="hom d" id="hd" src="assets/img/homme-d.png">'
         '<img class="hom c" id="hc" src="assets/img/homme.png">'
         '<div class="sigma" id="sig"><span>Σ</span></div></div>')
J.append(f'tl.to("#pa", {{ opacity: 0, scale: 1.3, filter: "blur(20px)", duration: 0.12 }}, {TG - 0.08});')
J.append(f'tl.to("#metier", {{ scale: 1.1, duration: 0.25, ease: "power3.inOut" }}, {TG - 0.05});')
J.append(f'tl.fromTo("#p2", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.08 }}, {TG});')
J.append(f'tl.fromTo("#hc", {{ scale: 1.18, y: 60 }}, {{ scale: 1, y: 0, duration: 1.6, ease: "power2.out" }}, {TG});')
J.append(f'tl.fromTo("#hg", {{ x: -160, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.5, ease: "power3.out" }}, {TG + 0.1});')
J.append(f'tl.fromTo("#hd", {{ x: 160, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.5, ease: "power3.out" }}, {TG + 0.1});')
J.append(f'tl.fromTo("#fl1", {{ opacity: 0.7 }}, {{ opacity: 0, duration: 0.3, immediateRender: false }}, {TG});')
TS = 5.96
J.append(f'tl.fromTo("#sig", {{ opacity: 0, scale: 0.15, rotationY: -90 }}, {{ opacity: 1, scale: 1, rotationY: 0, duration: 1.1, ease: "power3.out" }}, {TS});')
J.append(f'tl.to("#sig", {{ scale: 7, filter: "blur(18px)", duration: 0.55, ease: "power3.in" }}, 7.08);')
J.append('tl.to("#hc", { scale: 1.35, filter: "blur(12px)", duration: 0.55, ease: "power3.in" }, 7.08);')
J.append('tl.to(["#hg", "#hd"], { opacity: 0, duration: 0.4 }, 7.15);')
H.append('<div class="flash" id="fl2"></div>')
J.append('tl.fromTo("#fl2", { opacity: 0 }, { opacity: 1, duration: 0.1 }, 7.5); tl.to("#fl2", { opacity: 0, duration: 0.25 }, 7.62);')
J.append('tl.to(["#titre-or", "#metier"], { opacity: 0, duration: 0.1 }, 7.58);')
J.append('tl.set("#p2", { opacity: 0 }, 7.64); tl.set("#sig", { opacity: 0 }, 7.64); tl.set("#p3", { opacity: 1 }, 7.6);')

# ------------------------------------------------------------------ partie 3 : plans cinéma sur les temps
PLANS = [(7.63, "m4616", "PROBABILITY"), (8.72, "m47792", "DATA"), (9.26, "m47948", "RISK"), (9.80, "m44981", "CATASTROPHES"),
         (10.36, "m9269", "CLAIMS"), (10.90, "m9448", "MODELS", 1.3), (11.44, "m25370", "INSURANCE"), (11.98, "m49226", "LIFE"),
         (12.54, "m6213", "PENSIONS"), (13.08, "m4623", "PRICING"), (13.62, "m50812", "SIMULATION"), (14.16, "m47793", "INVESTMENTS"),
         (14.72, "m8846", ""), (15.26, "m26518", "FORECASTS"), (15.81, "m15795", "TRUST")]
FIN_CINE = 16.35
H.append('<div id="p3" class="scene p3">')
MOTS_H = []
for k, (t0, f, mot, *ms) in enumerate(PLANS):
    t1 = PLANS[k + 1][0] if k + 1 < len(PLANS) else FIN_CINE
    dd = f'data-start="{r(t0)}" data-duration="{r(t1 - t0 + 0.05)}"' + (f' data-media-start="{ms[0]}"' if ms else '')
    cut = ICI / f"assets/cut/c{f[1:]}.webm"
    sujet = (f'<video class="sujet" id="s{k}" src="assets/cut/{cut.name}" {dd} data-track-index="{9 + k % 2}" muted playsinline></video>'
             if cut.exists() else "")
    H.append(f'<div class="plan{" cut" if sujet else ""}" id="pl{k}"><div class="in" id="v{k}"><video class="fond" id="f{k}" src="assets/video/{f}.mp4" {dd} '
             f'data-track-index="{5 + k % 2}" muted playsinline></video>{sujet}</div></div>')
    if sujet:
        J.append(f'tl.fromTo("#s{k}", {{ opacity: 0.4 }}, {{ opacity: 1, duration: 0.25, ease: "power2.out", immediateRender: false }}, {r(t0)});')
    d = -1 if k % 2 else 1
    J.append(f'tl.set("#pl{k}", {{ opacity: 1 }}, {r(t0)}); tl.set("#pl{k}", {{ opacity: 0 }}, {r(t1)});')
    J.append(f'tl.fromTo("#pl{k}", {{ x: {-90 * d}, filter: "blur(16px) brightness(1.5)" }}, {{ x: 0, filter: "blur(0px) brightness(1)", duration: 0.16, ease: "power3.out", immediateRender: false }}, {r(t0)});')
    if mot:
        MOTS_H.append(f'<div class="mot" id="mo{k}">{mot}</div>')
        J.append(f'tl.fromTo("#mo{k}", {{ opacity: 0, scale: 1.5, filter: "blur(10px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.14, ease: "power3.out" }}, {r(t0 + 0.03)});')
        J.append(f'tl.set("#mo{k}", {{ opacity: 0 }}, {r(t1 - 0.02)});')
    J.append(f'tl.fromTo("#v{k}", {{ scale: 1.04 }}, {{ scale: 1.13, duration: {r(t1 - t0)}, ease: "none", immediateRender: false }}, {r(t0)});')
H.append('<div class="grade"></div><div class="vignette sombre"></div></div>')
H.extend(MOTS_H)

# ------------------------------------------------------------------ fin
H.append('<div class="scene fin" id="fin"><div class="sigma petit"><span>Σ</span></div><div class="metier final">ACTUARY</div>'
         '<div class="slogan" id="slog">They calculate the future.</div></div>')
J.append(f'tl.fromTo("#fin", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, {FIN_CINE});')
J.append(f'tl.fromTo("#fin .metier", {{ scale: 1.5, filter: "blur(10px)" }}, {{ scale: 1, filter: "blur(0px)", duration: 0.3, ease: "power3.out" }}, {FIN_CINE});')
J.append(f'tl.fromTo("#slog", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.3 }}, {FIN_CINE + 0.15});')

CSS = (ICI / "tools/styles.css").read_text()
page = f'''<!doctype html>
<html lang="en">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1080" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUREE}" data-width="1080" data-height="1080">
<div id="root-cam">{"".join(H)}</div>
<audio id="musique" src="assets/music/musique.mp3" data-start="0" data-duration="17.44" data-volume="1" data-track-index="2"></audio>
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
print("ok", DUREE, "s,", len(PLANS), "plans")
