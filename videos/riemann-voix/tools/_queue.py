# caméra : sans dérive à l'ouverture, la soie bouge lentement
j(f'tl.to("#soie", {{ x: -160, y: -40, rotation: 3, duration: {DUREE}, ease: "none" }}, 0);')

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
