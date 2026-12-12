#!/usr/bin/env python3
"""Coupe chaque voix brute ElevenLabs (une génération = toutes les répliques d'un personnage) en lNN.wav,
grâce aux horodatages des mots fournis par ElevenLabs (assets/voix/brut/<perso>.json), recalés sur l'énergie du son.
Écrit aussi tools/mots.json : pour chaque réplique, les mots et leurs temps relatifs au début du fichier lNN.wav."""
import json, subprocess, wave
from pathlib import Path
import numpy as np

ICI = Path(__file__).resolve().parent.parent
S = json.loads((ICI / "tools/script.json").read_text())
REP = S["repliques"]
SR = 48000


def lire(f):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768


MOTS = {}
DIT = {int(k): v for k, v in S.get("dit", {}).items()}
garde = lambda t: not t.startswith("[") and t.strip("«»?!…,.")
for perso, nom in [("GPT", "gpt"), ("LEA", "lea"), ("MARC", "marc"), ("CLAUDE", "claude")]:
    x = lire(ICI / f"assets/voix/brut/{nom}.mp3")
    W = json.loads((ICI / f"assets/voix/brut/{nom}.json").read_text())
    # regroupe les mots par réplique en comptant les mots de chaque réplique (les indications [..] ne sont pas sur toutes)
    mots = [(txt, a, b) for txt, a, b in W if garde(txt)]
    groupes, k = [], 0
    for i, (q, txt) in enumerate(REP):
        if q != perso:
            continue
        n = len([m for m in DIT.get(i, txt).split() if garde(m)])
        groupes.append(mots[k:k + n]); k += n
    assert k == len(mots), (perso, k, len(mots))
    idx = [i for i, (q, _) in enumerate(REP) if q == perso]
    assert len(idx) == len(groupes), (perso, len(idx), len(groupes))
    env = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same"))
    seuil = 0.012
    for j, i in enumerate(idx):
        g = groupes[j]
        a, b = g[0][1], g[-1][2]
        lim_a = groupes[j - 1][-1][2] if j else 0.0
        lim_b = groupes[j + 1][0][1] if j + 1 < len(groupes) else len(x) / SR
        # début : on recule tant qu'il y a du son (sans dépasser la réplique précédente)
        ia = int(a * SR)
        while ia > int(lim_a * SR) + 2400 and env[ia - 1] > seuil:
            ia -= 240
        ib = int(b * SR)
        while ib < int(lim_b * SR) - 2400 and env[ib] > seuil:
            ib += 240
        ia = max(0, ia - int(0.04 * SR)); ib = min(len(x), ib + int(0.10 * SR))
        seg = x[ia:ib]
        f = 64; seg[:f * 10] *= np.linspace(0, 1, f * 10); seg[-f * 30:] *= np.linspace(1, 0, f * 30)
        tmp = ICI / f"assets/voix/_t{i}.wav"
        with wave.open(str(tmp), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
        out = ICI / f"assets/voix/l{i:02d}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), str(out)], check=True)
        tmp.unlink()
        d0 = ia / SR
        MOTS[i] = [(t, round(a0 - d0, 3), round(b0 - d0, 3)) for t, a0, b0 in g]
        print(f"l{i:02d}", perso, round(len(seg) / SR, 2), "s :", " ".join(t for t, _, _ in g))
(ICI / "tools/mots.json").write_text(json.dumps({str(k): MOTS[k] for k in sorted(MOTS)}, ensure_ascii=False))
