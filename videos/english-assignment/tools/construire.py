#!/usr/bin/env python3
"""Devoir d'anglais (Evaluation 1) — montage vertical 1080×1920.
Vidéo : assets/montage.mp4 (silences et reprises retirés, éclaircie, son débruité — tools/decouper.py).
Sous-titres sur fond sombre (mot en cours surligné), écran de titre à chaque question, bandeau de la question en haut."""
import json
from html import escape
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
W = json.load(open(ICI / "work/montage2-mots.json"))["montage2.wav"]
DUREE = 131.06


def r(x):
    return round(float(x), 3)


# corrections de la transcription automatique (index des mots -> texte ; "" = mot fusionné avec le précédent)
CORR = {12: "Actuarial", 15: "UFHB.", 16: "", 40: "Actuarial", 80: "doors",
        85: "best", 86: "and", 87: "worst", 88: "", 93: "holidays.", 101: "Grand-Bassam", 115: "laughed",
        141: "palu,", 142: "", 240: "Conclusion.", 241: "To", 242: "conclude,", 243: "English", 244: "is", 245: "a", 246: "key",
        247: "for my", 248: "", 249: "future."}
MOTS = []
for i, (s, e, w, p) in enumerate(W):
    t = CORR.get(i, w.strip())
    if t == "":
        MOTS[-1][1] = e
        continue
    MOTS.append([s, e, t, i])
# phrases : coupe à la ponctuation ou à 5 mots
PHR, cur = [], []
for m in MOTS:
    cur.append(m)
    if m[2][-1] in ".,?!" or len(cur) >= 5:
        PHR.append(cur); cur = []
if cur:
    PHR.append(cur)

H, J = [], []
# vidéo
H.append(f'<video id="vid" src="assets/montage.mp4" data-start="0" data-duration="{DUREE}" data-track-index="1" data-has-audio="true" data-volume="1" playsinline></video>')
H.append('<div class="degrade-haut"></div><div class="degrade-bas"></div>')

# questions : (index du 1er mot, index du dernier mot lu, numéro, texte)
QUESTIONS = [(23, 31, "QUESTION 1", "Importance of English for your future career"),
             (83, 93, "QUESTION 2", "Best and worst experience during your last holidays"),
             (169, 174, "QUESTION 3", "Your mistakes in learning English and the best tips to boost your English")]
T = lambda i: W[i][0]
TE = lambda i: W[i][1]
# bandeau du haut (intro puis questions)
BANDEAUX = [(0.0, T(23), "HOME ASSIGNMENT", "English · Evaluation 1")]
for k, (a, b, num, txt) in enumerate(QUESTIONS):
    fin = T(QUESTIONS[k + 1][0]) if k + 1 < len(QUESTIONS) else T(240)
    BANDEAUX.append((TE(b) + 0.3, fin, num, txt))
BANDEAUX.append((T(240), DUREE, "CONCLUSION", "English is a key for my future"))
for k, (t0, t1, a, b) in enumerate(BANDEAUX):
    H.append(f'<div class="bandeau" id="bd{k}"><span class="bd-a">{escape(a)}</span><span class="bd-b">{escape(b)}</span></div>')
    J.append(f'tl.fromTo("#bd{k}", {{ opacity: 0, y: -30 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, {r(t0)});')
    J.append(f'tl.to("#bd{k}", {{ opacity: 0, y: -20, duration: 0.2 }}, {r(t1 - 0.2)});')

# écran de titre pendant la lecture de chaque question
for k, (a, b, num, txt) in enumerate(QUESTIONS):
    t0, t1 = T(a) - 0.15, TE(b) + 0.3
    H.append(f'<div class="ecran" id="ec{k}"><div class="ec-num">{num}</div><div class="ec-txt">{escape(txt)}</div></div>')
    J.append(f'tl.fromTo("#ec{k}", {{ opacity: 0, scale: 0.85, y: 40 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.4, ease: "back.out(1.5)" }}, {r(t0)});')
    J.append(f'tl.to("#ec{k}", {{ opacity: 0, scale: 0.6, y: -520, duration: 0.35, ease: "power3.in" }}, {r(t1 - 0.35)});')
    J.append(f'tl.fromTo("#vid", {{ scale: 1 }}, {{ scale: 1.06, duration: 0.5, ease: "power2.out", immediateRender: false }}, {r(t0)});')
    J.append(f'tl.to("#vid", {{ scale: 1, duration: 0.5, ease: "power2.inOut" }}, {r(t1)});')
# carte conclusion
t0 = T(240) - 0.1
H.append('<div class="ecran petit" id="ecc"><div class="ec-num">CONCLUSION</div></div>')
J.append(f'tl.fromTo("#ecc", {{ opacity: 0, scale: 0.85 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.5)" }}, {r(t0)});')
J.append(f'tl.to("#ecc", {{ opacity: 0, duration: 0.25 }}, {r(TE(240) + 0.25)});')

# sous-titres
for k, ph in enumerate(PHR):
    t0 = ph[0][0]
    t1 = PHR[k + 1][0][0] if k + 1 < len(PHR) else DUREE
    t1 = min(t1, ph[-1][1] + 1.2)
    mots = "".join(f'<span class="w" id="w{k}_{j}">{escape(m[2])}</span> ' for j, m in enumerate(ph))
    H.append(f'<div class="st" id="st{k}"><div class="st-in">{mots.strip()}</div></div>')
    J.append(f'tl.fromTo("#st{k}", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.12 }}, {r(t0 - 0.05)});')
    J.append(f'tl.set("#st{k}", {{ opacity: 0 }}, {r(t1 - 0.02)});')
    for j, m in enumerate(ph):
        J.append(f'tl.set("#w{k}_{j}", {{ color: "#FFD54A" }}, {r(m[0])}); tl.set("#w{k}_{j}", {{ color: "#FFFFFF" }}, {r(max(m[0] + 0.05, m[1]))});')

CSS = (ICI / "tools/styles.css").read_text()
page = f'''<!doctype html>
<html lang="en">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUREE}" data-width="1080" data-height="1920">
{"".join(H)}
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
print("ok", len(PHR), "phrases")
