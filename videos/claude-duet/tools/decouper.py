#!/usr/bin/env python3
"""Découpe un audio Higgsfield qui contient plusieurs répliques d'un même personnage en fichiers lNN.wav.
Usage : decouper.py brut.wav 4,7,15,19   (indices des répliques, dans l'ordre où elles sont dites)
Méthode : Whisper (mots horodatés) ; on avance mot à mot dans le texte attendu, et on coupe au milieu du silence
entre la fin d'une réplique et le début de la suivante. Puis : silences de bord retirés, voix à −16 LUFS.
Sans liste d'indices (un seul fichier = une réplique) : decouper.py brut.wav 0  → nettoie seulement."""
import sys, json, re, subprocess
from pathlib import Path
import numpy as np

ICI = Path(__file__).resolve().parent.parent
REP = json.loads((ICI / "tools/script.json").read_text())["repliques"]
brut, idx = Path(sys.argv[1]), [int(x) for x in sys.argv[2].split(",")]


def lire(f):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "48000", "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768


def norm(m):
    return re.sub(r"[^a-zàâçéèêëîïôûùüÿœ0-9]", "", m.lower())


x = lire(brut)
coupes = [0.0]
if len(sys.argv) > 3:
    # coupes données (ex. horodatages ElevenLabs) : recalées sur le micro-silence le plus proche (±0,3 s)
    sd = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(brut), "-af", "silencedetect=n=-40dB:d=0.03", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    st = [float(v) for v in re.findall(r"silence_start: ([0-9.]+)", sd)]
    en = [float(v) for v in re.findall(r"silence_end: ([0-9.]+)", sd)]
    mil = [(a + b) / 2 for a, b in zip(st, en)]
    for tb in [float(v) for v in sys.argv[3].split(",")]:
        proche = min(mil, key=lambda m: abs(m - tb)) if mil else tb
        coupes.append(proche if abs(proche - tb) < 0.3 else tb)
elif len(idx) > 1:
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    x16 = x[::3]
    segs, _ = m.transcribe(x16, language="fr", word_timestamps=True)
    mots = [(w.start, w.end, norm(w.word)) for s in segs for w in s.words if norm(w.word)]
    attendus = [len([w for w in re.split(r"[\s'’\-]+", REP[i][1]) if norm(w)]) for i in idx]
    # nombre de mots de chaque réplique (Whisper peut couper autrement : on se cale sur le cumul)
    # silences du fichier brut (Whisper étire parfois un mot sur le silence : on coupe au milieu du vrai silence)
    sd = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(brut), "-af", "silencedetect=n=-40dB:d=0.25", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    st = [float(v) for v in re.findall(r"silence_start: ([0-9.]+)", sd)]
    en = [float(v) for v in re.findall(r"silence_end: ([0-9.]+)", sd)]
    silences = [(a, b) for a, b in zip(st, en) if a > 0.05]
    k = 0
    for n in attendus[:-1]:
        k = min(len(mots) - 1, k + n)
        tb = (mots[k - 1][1] + mots[k][0]) / 2
        if silences:
            a, b = min(silences, key=lambda s: 0 if s[0] <= tb <= s[1] else min(abs(tb - s[0]), abs(tb - s[1])) - (s[1] - s[0]) * 0.01)
            tb = (a + b) / 2
        coupes.append(tb)
coupes.append(len(x) / 48000)

for j, i in enumerate(idx):
    a, b = int(coupes[j] * 48000), int(coupes[j + 1] * 48000)
    seg = x[a:b]
    env = np.convolve(np.abs(seg), np.ones(480) / 480, "same")
    on = np.where(env > 0.01)[0]
    if len(on):
        seg = seg[max(0, on[0] - 1200): min(len(seg), on[-1] + 2400)]
    tmp = ICI / f"assets/voix/_tmp{i}.wav"
    import wave
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
        w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
    out = ICI / f"assets/voix/l{i:02d}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", str(out)], check=True)
    tmp.unlink()
    print(out.name, round(len(seg) / 48000, 2), "s :", REP[i][1])
