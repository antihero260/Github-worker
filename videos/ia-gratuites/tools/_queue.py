# ---------------------------------------------------------------- fonds vivants (retour du 5 déc. 2026 : les vagues doivent bouger)
import math as _m


def _vague(base, A, lam, phi, n=7):
    xs = [-250 + k * (3100 / (n - 1)) for k in range(n)]
    pts = [(x, base + A * _m.sin(x / lam + phi) + 0.35 * A * _m.sin(x / (lam * 0.53) + 1.7 * phi)) for x in xs]
    d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.0f} {c1[1]:.0f} {c2[0]:.0f} {c2[1]:.0f} {p2[0]:.0f} {p2[1]:.0f}"
    return d


VAGUES = {  # id : (base, amplitude, longueur, période en s, déphasage)
    "va1": (520, 170, 520, 13.0, 0.0), "va2": (1120, 150, 610, 16.0, 2.1), "va3": (460, 170, 520, 13.0, 0.25), "va4": (1060, 150, 610, 16.0, 2.35),
    "vb1": (330, 90, 700, 18.0, 1.0), "vb2": (780, 110, 560, 15.0, 3.0)}
PAS_V = 2.0


def _d(v, t):
    base, A, lam, per, ph = VAGUES[v]
    return _vague(base, A, lam, ph + 2 * _m.pi * t / per)


for v in VAGUES:
    t = 0.0
    while t < DUREE:
        j(f'tl.to("#{v}", {{ attr: {{ d: "{_d(v, t + PAS_V)}" }}, duration: {PAS_V}, ease: "none" }}, {r(t)});')
        t += PAS_V
# taches de lumière qui dérivent sur les fonds bleu et clair
BLOBS = {"bl1": (300, 200, 260, 140, 11.0), "bl2": (1300, 600, 220, 160, 14.0), "cl1": (250, 250, 240, 150, 12.0), "cl2": (1350, 650, 260, 130, 15.0)}
for b, (x0, y0, ax, ay, per) in BLOBS.items():
    t = 0.0
    while t < DUREE:
        tt = t + 3.0
        j(f'tl.to("#{b}", {{ x: {ax * _m.sin(2 * _m.pi * tt / per):.0f}, y: {ay * _m.sin(2 * _m.pi * tt / per * 0.7 + 1):.0f}, duration: 3, ease: "none" }}, {r(t)});')
        t = tt

# ---------------------------------------------------------------- audio
import subprocess, functools


@functools.lru_cache(None)
def DUREES_SFX(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ICI / f"assets/sfx/{f}.mp3")],
                         capture_output=True, text=True).stdout
    return round(float(out) - 0.05, 2)


audio = [f'<audio id="voix" src="assets/voix/voix.wav" data-start="0" data-duration="{round(MOTS[-1]["end"] + 0.6, 2)}" data-volume="1" data-track-index="19"></audio>']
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
        <div id="recadre">
        <div id="pousse">
          <div id="fond-sombre" class="plein">
            <svg id="soie" viewBox="0 0 2600 1700" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <filter id="flou" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="30" /></filter>
                <filter id="flou2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5" /></filter>
                <linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9AA6C8" stop-opacity="0" /><stop offset="0.5" stop-color="#C9D1E8" stop-opacity="0.5" /><stop offset="1" stop-color="#9AA6C8" stop-opacity="0" /></linearGradient>
              </defs>
              <g filter="url(#flou)" fill="none" stroke="url(#g1)">
                <path id="va1" d="{_d('va1', 0)}" stroke-width="190" />
                <path id="va2" d="{_d('va2', 0)}" stroke-width="160" />
              </g>
              <g filter="url(#flou2)" fill="none" stroke="#DCE2F5" stroke-opacity="0.32">
                <path id="va3" d="{_d('va3', 0)}" stroke-width="5" />
                <path id="va4" d="{_d('va4', 0)}" stroke-width="4" />
              </g>
            </svg>
          </div>
          <div id="fond-bleu" class="plein">
            <div class="blob" id="bl1" style="left: 200px; top: 50px; background: radial-gradient(circle, rgba(130,160,255,0.45) 0%, rgba(130,160,255,0) 70%)"></div>
            <div class="blob" id="bl2" style="left: 1100px; top: 450px; background: radial-gradient(circle, rgba(20,30,120,0.5) 0%, rgba(20,30,120,0) 70%)"></div>
            <svg class="plein" viewBox="0 0 2600 1100" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg" style="opacity: 0.5">
              <path id="vb1" d="{_d('vb1', 0)}" fill="none" stroke="rgba(255,255,255,0.18)" stroke-width="3" />
              <path id="vb2" d="{_d('vb2', 0)}" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="2" />
            </svg>
          </div>
          <div id="fond-clair" class="plein">
            <div class="blob" id="cl1" style="left: 100px; top: 100px; background: radial-gradient(circle, rgba(190,200,245,0.7) 0%, rgba(190,200,245,0) 70%)"></div>
            <div class="blob" id="cl2" style="left: 1200px; top: 500px; background: radial-gradient(circle, rgba(205,212,248,0.7) 0%, rgba(205,212,248,0) 70%)"></div>
          </div>
          <div class="trait" style="top: 250px; width: 900px"></div>
          <div class="trait" style="top: 540px; width: 1300px"></div>
          <div class="trait" style="top: 830px; width: 800px"></div>
          {"".join(H)}
        </div>
        </div>
      </div>
      {chr(10).join("      " + a for a in audio)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      gsap.set(".barre, .souligne, .barre-o", {{ scaleX: 0 }});
      tl.set("#fond-sombre", {{ opacity: 1 }}, 0);
      const nombre = (v) => Math.round(v).toString().replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, "\\u202f");
{chr(10).join("      " + l for l in J)}
    </script>
  </body>
</html>
"""
(ICI / "index.html").write_text(page, encoding="utf-8")
print(f"{DUREE} s, {len(SONS)} bruitages")
