"""Nouvelle prise unique (work/v2/src.mp4) : silences > 0,35 s retirés, image et son nettoyés.
Sortie : assets/montage-v2.mp4 + work/v2/segments.json"""
import json, wave, subprocess, os, numpy as np
PAS = 0.01
w = wave.open("work/v2/src.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
n = int(16000 * PAS); k = len(a) // n
e = 20 * np.log10(np.sqrt((a[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-6)
e = np.convolve(e, np.ones(5) / 5, mode="same")
seuil = np.percentile(e, 15) + 9
T0, T1 = 0.0, 198.0
parle = e[int(T0 / PAS):int(T1 / PAS)] > seuil
# reprises retirées (on garde la meilleure prise)
REPRISES = [(36.6, 41.6), (46.3, 49.5), (116.75, 118.4), (146.05, 159.12), (174.55, 179.25)]
for x, y in REPRISES:
    parle[int((x - T0) / PAS):int((y - T0) / PAS)] = False
sil, j = [], 0
while j < len(parle):
    if not parle[j]:
        q = j
        while q < len(parle) and not parle[q]: q += 1
        sil.append((j, q)); j = q
    else: j += 1
segs, cur = [], 0
for a_, b_ in sil:
    if (b_ - a_) * PAS > 0.35:
        fin = a_ * PAS + 0.12 if a_ > 0 else 0
        if fin > cur * PAS + 0.05 and a_ > 0: segs.append((cur * PAS, fin))
        cur = max(0, b_ - 12) if b_ < len(parle) else len(parle)
if cur < len(parle): segs.append((cur * PAS, len(parle) * PAS))
segs = [(round(T0 + x, 3), round(T0 + y, 3)) for x, y in segs if y - x > 0.08]
print(len(segs), "morceaux,", round(sum(y - x for x, y in segs), 1), "s")
json.dump(segs, open("work/v2/segments.json", "w"))
os.makedirs("work/v2/m", exist_ok=True)
VF = "hqdn3d=2:2:4:4,eq=brightness=0.03:gamma=1.12:contrast=1.05:saturation=1.1,unsharp=5:5:0.35,fps=30,format=yuv420p"
L = []
for i, (x, y) in enumerate(segs):
    d = y - x; out = f"work/v2/m/{i:03d}.mkv"
    af = f"afade=t=in:d=0.015,afade=t=out:st={max(0, d - 0.02):.3f}:d=0.02"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(x), "-i", "work/v2/src.mp4", "-t", f"{d:.3f}", "-vf", VF, "-af", af,
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "17", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "1", out], check=True)
    L.append(f"file 'm/{i:03d}.mkv'")
open("work/v2/liste.txt", "w").write("\n".join(L) + "\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "work/v2/liste.txt", "-c:v", "copy",
                "-af", "highpass=f=90,lowpass=f=9000,afftdn=nf=-28:tn=1,anlmdn=s=4,loudnorm=I=-16:TP=-1.5:LRA=9",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "assets/montage-v2.mp4"], check=True)
print("ok")
