#!/usr/bin/env python3
"""Musique calme originale de la version avec voix (« L'IA a-t-elle résolu l'hypothèse de Riemann ? »), composée par code.
Version plus lente (84 BPM), sans grosse caisse, encore plus douce que celle de videos/riemann-claude.
Retour de l'utilisateur (5 déc. 2026) : la musique des références est « une mélodie simple, peu de volume sous la vidéo ».
Mélodie simple (xylophone doux, pentatonique de ré majeur), nappe douce, basse discrète, pulsation légère ; 129 BPM pour
rester sur la grille du montage (temps 0,4651 s, premier temps à 0,193 s) ; plus pleine au temps fort (28,1 s), allégée à 56 s.
Écrit assets/music/melodie-riemann.wav."""
from pathlib import Path
import numpy as np

ICI = Path(__file__).resolve().parent.parent
SR = 48000
DUREE = 122.6
T0, BEAT = 0.0, 60 / 84
N = int(SR * (DUREE + 3))
L = np.zeros(N)
R = np.zeros(N)
rng = np.random.default_rng(7)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def ajoute(sig, t, gain, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    L[i:i + len(sig)] += sig * gain * (1 - pan) ** 0.5
    R[i:i + len(sig)] += sig * gain * (1 + pan) ** 0.5


def xylo(m, d=1.2):
    """Note de xylophone doux (fondamentale + partiels inharmoniques, attaque rapide, déclin exponentiel)."""
    t = np.arange(int(SR * d)) / SR
    f = hz(m)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 4.0)
         + 0.35 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t * 12)
         + 0.12 * np.sin(2 * np.pi * f * 9.1 * t) * np.exp(-t * 25))
    att = np.minimum(1, t / 0.004)
    return s * att


def nappe(notes, d):
    """Accord tenu : triangles légèrement désaccordées, attaque et relâche lentes, passe-bas doux."""
    t = np.arange(int(SR * d)) / SR
    s = np.zeros_like(t)
    for m in notes:
        for det in (-0.06, 0.06):
            f = hz(m) * 2 ** (det / 12)
            ph = (f * t) % 1.0
            s += (4 * np.abs(ph - 0.5) - 1)
    env = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.5)
    s *= env / (2 * len(notes))
    # passe-bas un pôle (~1,1 kHz)
    a = np.exp(-2 * np.pi * 1100 / SR)
    y = np.zeros_like(s)
    acc = 0.0
    for k in range(len(s)):
        acc = (1 - a) * s[k] + a * acc
        y[k] = acc
    return y


def basse(m, d):
    t = np.arange(int(SR * d)) / SR
    return np.sin(2 * np.pi * hz(m) * t) * np.minimum(1, t / 0.02) * np.exp(-t * 1.6)


def shaker(d=0.09):
    t = np.arange(int(SR * d)) / SR
    n = rng.standard_normal(len(t))
    n = np.diff(np.concatenate([[0], n]))  # passe-haut grossier
    return n * np.exp(-t * 45)


def kick():
    t = np.arange(int(SR * 0.35)) / SR
    f = 50 + 70 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


# progression de 4 mesures (1 accord par mesure de 4 temps) : Si m – Sol – Ré – La
ACCORDS = [(59, [59, 62, 66]), (55, [55, 59, 62]), (50, [57, 62, 66]), (57, [57, 61, 64])]
# motif de mélodie (8 croches par mesure), en degrés de la pentatonique de ré : ré mi fa# la si
PENTA = [74, 76, 78, 81, 83, 86, 88]
MOTIFS = [[3, None, 2, 3, 4, None, 3, None], [2, None, 1, 2, 3, None, 1, None],
          [0, None, 1, 3, 2, None, 0, None], [1, None, 2, 4, 3, None, None, None]]
mesure = 4 * BEAT
n_mes = int((DUREE - T0) / mesure) + 1
for k in range(n_mes):
    t = T0 + k * mesure
    if t > DUREE:
        break
    racine, acc = ACCORDS[k % 4]
    fort = 83.4 <= t < 101.5
    fin = t >= 109.6 and t < 114.6 or t >= 119.5
    ajoute(nappe([n - 12 for n in acc], mesure + 0.4), t, 0.22 if not fort else 0.26)
    if t >= 15.0 and not fin:
        ajoute(basse(racine - 24, mesure), t, 0.26)
    motif = MOTIFS[k % 4]
    for c, deg in enumerate(motif):
        if deg is None:
            continue
        if (t < 15.0 or fin) and c % 2:  # intro et respirations plus clairsemées
            continue
        m = PENTA[deg] + (12 if fort and k % 8 >= 4 else 0) - 12
        pan = -0.25 if c % 2 == 0 else 0.25
        ajoute(xylo(m), t + c * BEAT / 2, 0.22, pan)
        if fort and c in (0, 4):  # doublure à l'octave au temps fort
            ajoute(xylo(m + 12, 0.8), t + c * BEAT / 2, 0.07, -pan)
    if fort:
        for b in range(4):
            ajoute(shaker(), t + b * BEAT + BEAT / 2, 0.035, 0.3)

# réverbération : convolution avec une queue de bruit décroissante (2,2 s), un peu différente à gauche et à droite
def ir(seed):
    g = np.random.default_rng(seed)
    t = np.arange(int(SR * 2.2)) / SR
    return g.standard_normal(len(t)) * np.exp(-t * 3.2) * 0.02


def conv(x, h):
    n = len(x) + len(h)
    nf = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(h, nf), nf)[: len(x)]


Lw = L + 0.35 * conv(L, ir(1))
Rw = R + 0.35 * conv(R, ir(2))
out = np.stack([Lw, Rw], axis=1)[: int(SR * DUREE)]
# fondu de fin et normalisation crête
fe = int(SR * 3.0)
out[-fe:] *= np.linspace(1, 0, fe)[:, None] ** 2
out *= 0.89 / np.max(np.abs(out))
pcm = (out * 32767).astype(np.int16)

import wave
f = ICI / "assets/music/musique-calme.wav"
with wave.open(str(f), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f, round(len(pcm) / SR, 2), "s")
