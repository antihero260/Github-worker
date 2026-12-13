"""Découpe : garde les passages choisis de chaque prise, enlève les silences internes (> 0,35 s), concatène.
Sortie : work/montage.mp4 (vidéo éclaircie + débruitée) et work/segments.json (correspondance des temps)."""
import json, wave, subprocess, numpy as np
SRC = "assets/src/"
# (prise, début, fin) — passages gardés (reprises et faux départs retirés)
GARDE = [
    ("20261213_190818", 0.0, 12.6),    # Hello ... three questions
    ("20261213_190818", 14.6, 20.95),  # Question one, importance of English for your future career
    ("20261213_190916", 11.5, 14.35),  # English is very important for my career (2e prise)
    ("20261213_190916", 14.7, 16.2),   # In actuarial science,
    ("20261213_190916", 17.45, 23.6),  # most books, articles and software are in English
    ("20261213_190916", 27.4, 45.75),  # study abroad ... opens many doors for me
    ("20261213_190916", 54.95, 61.6),  # Question 2. Best and worst experience during your last holiday
    ("20261213_190916", 62.05, 84.25), # My best experience ...
    ("20261213_191131", 0.0, 5.6),     # My worst experience ... one week
    ("20261213_191131", 7.8, 28.45),   # I had palu ... my health
    ("20261213_191131", 32.9, 38.45),  # Identify your mistake in learning English (1re prise)
    ("20261213_191131", 64.1, 122.2),  # First ... Thank you for watching
]
PAS = 0.01
def energie(nom):
    w = wave.open(f"work/{nom}.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    n = int(16000 * PAS); k = len(a) // n
    e = 20 * np.log10(np.sqrt((a[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-6)
    return np.convolve(e, np.ones(5) / 5, mode="same")
morceaux = []
for nom, t0, t1 in GARDE:
    e = energie(nom)
    fond = np.percentile(e, 15); seuil = fond + 9
    i0, i1 = int(t0 / PAS), min(int(t1 / PAS), len(e))
    parle = e[i0:i1] > seuil
    # trous de silence > 0.35 s -> on les retire en gardant 0.12 s de chaque côté
    segs, debut, i = [], 0, 0
    sil = []
    j = 0
    while j < len(parle):
        if not parle[j]:
            k = j
            while k < len(parle) and not parle[k]: k += 1
            sil.append((j, k)); j = k
        else: j += 1
    cur = 0
    for a_, b_ in sil:
        if (b_ - a_) * PAS > 0.35:
            fin = a_ * PAS + 0.12 if a_ > 0 else 0
            if fin > cur * PAS + 0.05 and a_ > 0: segs.append((cur * PAS, fin))
            cur = max(0, b_ - 12) if b_ < len(parle) else len(parle)
    if cur < len(parle): segs.append((cur * PAS, len(parle) * PAS))
    for a_, b_ in segs:
        if b_ - a_ > 0.08: morceaux.append((nom, round(t0 + a_, 3), round(t0 + b_, 3)))
print(len(morceaux), "morceaux,", round(sum(b - a for _, a, b in morceaux), 1), "s")
json.dump(morceaux, open("work/segments.json", "w"))
# chaque morceau encodé à part (mémoire), puis concaténation
import os
os.makedirs("work/m", exist_ok=True)
VF = "hqdn3d=3:3:6:6,eq=brightness=0.07:gamma=1.35:contrast=1.06:saturation=1.12,unsharp=5:5:0.4,fps=30,format=yuv420p"
liste = []
for k, (n, a, b) in enumerate(morceaux):
    d = b - a; out = f"work/m/{k:03d}.mp4"
    af = f"afade=t=in:d=0.015,afade=t=out:st={max(0, d - 0.02):.3f}:d=0.02"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", SRC + n + ".mp4", "-t", f"{d:.3f}", "-vf", VF, "-af", af,
                    "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "1", out.replace(".mp4", ".mkv")], check=True)
    liste.append(f"file 'm/{k:03d}.mkv'")
open("work/liste.txt", "w").write("\n".join(liste) + "\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "work/liste.txt", "-c:v", "copy",
                "-af", "highpass=f=90,lowpass=f=9000,afftdn=nf=-28:tn=1,anlmdn=s=4,loudnorm=I=-16:TP=-1.5:LRA=9",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "work/montage.mp4"], check=True)
print("ok")
