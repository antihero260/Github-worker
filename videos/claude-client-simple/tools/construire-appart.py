#!/usr/bin/env python3
"""Construit index.html du sketch « Claude au bureau — Mais faire un site, c'est simple ! ».
Lit tools/script.json, tools/mots.json (temps des mots ElevenLabs) et les voix assets/voix/lNN.wav.
Calcule la bouche image par image (énergie de la voix + visèmes d'après les lettres de chaque mot),
puis les plans caméra, expressions, regards, poses, accessoires, cartes, sous-titres, bruitages et musique.
Le monde 3D est dans lib/monde.js (Three.js, rendu en fonction du temps)."""
import json, subprocess, html, re
from pathlib import Path
import numpy as np

ICI = Path(__file__).resolve().parent.parent
S = json.loads((ICI / "tools/script.json").read_text())
REP = S["repliques"]
JEU = S["jeu"]
MOTS = {int(k): v for k, v in json.loads((ICI / "tools/mots.json").read_text()).items()}
FPS = 30
ECART = 0.26
DEBUT = 0.3
SR = 48000


def lire(f):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768


def r(x):
    return round(float(x), 2)


# ---------------------------------------------------------------- timeline
AUDIO_X = {}
T = []
t = DEBUT
# petites pauses dramatiques supplémentaires avant certaines répliques
PAUSE = {1: -0.05, 6: 0.15, 14: 0.05, 18: 0.2, 21: 0.35, 22: 0.1, 27: 0.35, 32: 0.25, 33: 0.5}
for i in range(len(REP)):
    x = lire(ICI / f"assets/voix/l{i:02d}.wav")
    AUDIO_X[i] = x
    t += PAUSE.get(i, 0)
    d = len(x) / SR
    T.append((round(t, 3), round(t + d, 3)))
    t += d + ECART
FIN_DIALOGUE = T[-1][1]
DUREE = round(FIN_DIALOGUE + 1.6, 2)


def mot(i, frag, k=0):
    """Instant (absolu) du k-ième mot de la réplique i qui contient `frag` (temps ElevenLabs)."""
    n = 0
    for txt, a, b in MOTS[i]:
        if frag.lower() in txt.lower():
            if n == k:
                return round(T[i][0] + a, 2)
            n += 1
    raise KeyError((i, frag))


def fin_mot(i, frag):
    for txt, a, b in MOTS[i]:
        if frag.lower() in txt.lower():
            return round(T[i][0] + b, 2)
    raise KeyError((i, frag))


# ---------------------------------------------------------------- bouche : visèmes + énergie, 30 images/s
def unites(m):
    m = m.lower().replace("’", "'")
    m = re.sub(r"^[a-z]'", lambda q: q.group(0)[0], m)
    toks = re.findall(r"eau|au|ou|oi|on|om|an|am|en|em|in|ain|ai|ei|é|è|ê|ë|[aàâ]|[eiîïy]|[oô]|[uùû]|[mbp]|[fv]|[a-zç]", m)
    out = []
    for tk in toks:
        if tk in ("eau", "au", "o", "ô", "on", "om"):
            out.append(("O", 2))
        elif tk in ("ou", "u", "ù", "û"):
            out.append(("U", 2))
        elif tk in ("oi",):
            out.append(("U", 1)); out.append(("A", 1))
        elif tk in ("a", "à", "â", "an", "am", "en", "em"):
            out.append(("A", 2))
        elif tk in ("é", "è", "ê", "ë", "e", "i", "î", "ï", "y", "ai", "ei", "in", "ain"):
            out.append(("E", 2))
        elif tk in ("m", "b", "p"):
            out.append(("M", 1))
        elif tk in ("f", "v"):
            out.append(("F", 1))
        else:
            out.append(("N", 1))
    return out or [("N", 1)]


LEVRES = {}
for i in range(len(REP)):
    x = AUDIO_X[i]
    n = int(len(x) / SR * FPS) + 2
    hop = SR // FPS
    env = np.array([np.sqrt(np.mean(x[k * hop: k * hop + int(SR * 0.045)] ** 2) + 1e-9) if k * hop < len(x) else 0.0 for k in range(n)])
    ref = np.percentile(env[env > 0.003], 92) if np.any(env > 0.003) else 1
    env = np.nan_to_num(np.clip(env / ref, 0, 1.15))
    # visème de chaque image d'après les mots horodatés
    vis = ["S"] * n
    for txt, a, b in MOTS[i]:
        us = unites(txt)
        tot = sum(w for _, w in us)
        acc = 0
        for v, w in us:
            ta = a + (b - a) * acc / tot
            tb = a + (b - a) * (acc + w) / tot
            for f in range(int(ta * FPS), min(n, int(np.ceil(tb * FPS)))):
                vis[f] = v
            acc += w
    # ouverture : énergie (attaque rapide, relâche douce), fermée sur M/B/P
    o, prev = [], 0.0
    for f in range(n):
        cible = float(env[f])
        if vis[f] == "S" and cible < 0.25:
            cible *= 0.5
        prev = prev + (cible - prev) * (0.75 if cible > prev else 0.45)
        val = 0 if vis[f] == "M" else prev
        if vis[f] == "S" and val > 0.2:
            vis[f] = "N"
        o.append(int(round(min(1, val) * 9)))
    LEVRES[i] = "".join(f"{v}{d}" for v, d in zip(vis, o))

# ---------------------------------------------------------------- jeu des personnages (images clés)
QUI = [q for q, _ in REP]
TAG = {"whispering": "whisper", "deadpan": "deadpan"}
EXPR = {k: [] for k in ("VICTOR", "LEA", "MARC", "CLAUDE")}
REGARD = {k: [] for k in ("VICTOR", "LEA", "MARC", "CLAUDE")}
POSE = {k: [] for k in ("VICTOR", "LEA", "MARC")}
CHAISE, PORTABLE, PORTRAIT, CARNET, ECRAN, SAUTS = [], [], [], [], [], []
SECOUE = {"VICTOR": []}
VERS_VICTOR, VERS_BUREAU, VERS_MI = -1.45, -3.5, -2.1


def ex(qui, t, nom):
    EXPR[qui].append([r(t), nom])


def rg(qui, t, cible):
    REGARD[qui].append([r(t), cible])


def po(qui, t, nom):
    POSE[qui].append([r(t), nom])


def ecr(t, etat):
    ECRAN.append([r(t), etat])


# état initial
for q, n in (("VICTOR", "smug"), ("LEA", "neutre"), ("MARC", "amused"), ("CLAUDE", "neutre")):
    ex(q, 0, n)
rg("VICTOR", 0, "LEA"); rg("LEA", 0, "VICTOR"); rg("MARC", 0, "VICTOR"); rg("CLAUDE", 0, "VICTOR")
po("VICTOR", 0, "assis"); po("LEA", 0, "assis"); po("MARC", 0, "tasse")
CHAISE.append([0, VERS_VICTOR]); PORTABLE.append([0, "bureau"]); PORTRAIT.append([0, "cache"]); CARNET.append([0, "bureau"]); ecr(0, "site")

# regards par défaut : on regarde celui qui parle ; le parleur regarde son interlocuteur
INTERLOC = {"VICTOR": "LEA", "LEA": "VICTOR", "MARC": "CAMERA", "CLAUDE": "LEA"}
for i, q in enumerate(QUI):
    a = T[i][0]
    for autre in ("VICTOR", "LEA", "MARC", "CLAUDE"):
        if autre == q:
            continue
        if autre == "MARC" and q != "MARC":
            rg("MARC", a - 0.1, q if q != "MARC" else "VICTOR")
        elif q == "MARC":
            pass  # Marc parle à la caméra : les autres continuent leur scène
        else:
            rg(autre, a - 0.1, q)
    rg(q, a - 0.05, INTERLOC[q])
    nom = TAG.get(JEU[i], JEU[i])
    if q == "CLAUDE":
        nom = {"deadpan": "deadpan", "calm": "calm"}.get(JEU[i], "neutre")
    ex(q, a - 0.08, nom)

# ---- réplique par réplique : réactions, gestes, accessoires
po("VICTOR", 0.25, "detendu")                                   # 0 il s'installe
ex("LEA", mot(0, "payer"), "surprised"); ex("LEA", T[0][1] - 0.2, "agacee")
ex("CLAUDE", mot(0, "Claude"), "content"); SAUTS.append(mot(0, "Claude"))
ex("MARC", mot(0, "payer"), "bouchebee")
po("MARC", T[1][0] - 0.35, "gorgee"); po("MARC", T[1][0] + 0.25, "tasse")   # 1
ex("MARC", T[1][1], "rire")
ex("CLAUDE", T[1][0], "neutre")
ex("VICTOR", T[2][0], "casual")                                 # 2
po("VICTOR", mot(3, "Finalement") - 0.1, "pointe"); rg("VICTOR", mot(3, "bleu") - 0.2, "ECRAN")   # 3
po("VICTOR", T[3][1], "detendu"); rg("VICTOR", T[3][1] - 0.1, "LEA")
ex("LEA", mot(3, "aime"), "bouchebee"); ex("LEA", T[3][1] + 0.05, "confused")
CHAISE.append([r(T[4][0] - 0.2), VERS_MI]); rg("LEA", T[4][0] - 0.15, "ECRAN"); ecr(T[4][0] - 0.2, "conv")   # 4
rg("LEA", mot(4, "hier") - 0.1, "VICTOR")
CHAISE.append([r(T[5][0]), VERS_VICTOR])
po("VICTOR", T[5][0], "epaules"); po("VICTOR", T[5][1] + 0.2, "detendu")      # 5
ex("LEA", T[5][1] - 0.1, "agacee")
ex("CLAUDE", T[6][0] - 0.1, "rec"); ex("CLAUDE", T[6][1] + 0.2, "deadpan")    # 6
ex("VICTOR", T[6][0] + 0.3, "unbothered")
ecr(mot(7, "rouge"), "rouge")                                    # 7
po("VICTOR", mot(7, "photo") - 0.35, "portrait"); PORTRAIT.append([r(mot(7, "photo") - 0.3), "montre"])
ex("LEA", mot(7, "photo"), "skeptical")
ex("MARC", mot(7, "photo"), "bouchebee")
rg("LEA", T[8][0], "ECRAN"); rg("LEA", T[8][0] + 0.45, "VICTOR")              # 8 elle tourne lentement la tête
po("VICTOR", T[9][0], "admire"); PORTRAIT.append([r(T[9][0]), "admire"]); rg("VICTOR", T[9][0] + 0.1, "PORTRAIT")   # 9
ex("VICTOR", mot(9, "humaniser"), "fier")
po("MARC", T[10][0] - 0.2, "bouche"); po("MARC", T[10][1] + 0.1, "tasse")    # 10
rg("MARC", mot(10, "devenu"), "VICTOR"); rg("MARC", mot(10, "famille") - 0.1, "CAMERA")
ex("MARC", T[10][1], "rire")
PORTRAIT.append([r(T[10][1] + 0.3), "mains"]); po("VICTOR", T[10][1] + 0.3, "portrait")
CHAISE.append([r(T[11][0] - 0.2), VERS_BUREAU]); po("LEA", T[11][0] + 0.25, "tape"); ecr(T[11][0] + 0.2, "code")   # 11
rg("LEA", T[11][0] - 0.2, "CLAUDE"); rg("LEA", mot(11, "formulaire"), "ECRAN")
rg("CLAUDE", T[11][0], "LEA"); ex("CLAUDE", T[11][0] + 0.2, "concentre"); rg("CLAUDE", mot(11, "formulaire"), "ECRAN")
ex("CLAUDE", mot(12, "oublié") - 0.1, "triste"); ex("CLAUDE", T[12][1] + 0.4, "neutre")   # 12
rg("CLAUDE", T[12][0], "LEA")
po("LEA", T[12][1], "assis"); CHAISE.append([r(T[12][1] + 0.05), VERS_VICTOR]); rg("LEA", T[12][1] + 0.1, "VICTOR")
PORTRAIT.append([r(T[13][0] - 0.2), "accoudoir"])
po("VICTOR", T[13][0], "balaye"); po("VICTOR", T[13][1] + 0.1, "detendu")     # 13
ex("LEA", T[13][0] + 0.3, "agacee")
po("MARC", T[14][0] - 0.15, "doigt1"); po("MARC", T[14][1] + 0.5, "tasse"); rg("MARC", T[14][0] - 0.2, "CAMERA")   # 14
po("VICTOR", T[15][0] - 0.1, "redresse")                                       # 15
ex("LEA", T[15][1], "firm")
CARNET.append([r(T[16][0] - 0.3), "main"]); po("LEA", T[16][0] - 0.3, "carnet")   # 16
CARNET.append([r(mot(16, "travail")), "bureau"]); po("LEA", mot(16, "travail") + 0.1, "assis")
po("VICTOR", mot(17, "utilisé"), "pointe"); rg("VICTOR", mot(17, "utilisé"), "CLAUDE")   # 17
ex("CLAUDE", mot(17, "utilisé") + 0.1, "surpris"); rg("CLAUDE", mot(17, "utilisé"), "VICTOR")
po("VICTOR", T[17][1] + 0.1, "assis"); rg("VICTOR", T[17][1], "LEA")
ex("LEA", T[17][1] - 0.2, "calm")
# 18 : elle lui tend l'ordinateur
CHAISE.append([r(T[18][0] - 0.6), VERS_BUREAU + 0.6]); po("LEA", T[18][0] - 0.5, "tend")
PORTABLE.append([r(T[18][0] - 0.45), "tendu"]); PORTABLE.append([r(T[18][1] + 0.15), "genoux"])
CHAISE.append([r(T[18][0] + 0.15), VERS_VICTOR]); po("LEA", T[18][1] + 0.25, "assis")
po("VICTOR", T[18][1] + 0.2, "tape"); ex("CLAUDE", T[18][0], "neutre")
ecr(T[19][0] + 0.4, "prompt"); rg("VICTOR", T[19][0] + 0.2, "ECRAN")           # 19
rg("VICTOR", T[19][0] - 0.05, "LEA"); rg("VICTOR", mot(19, "Fais") - 0.1, "ECRAN")
po("MARC", T[20][0] - 0.15, "doigt2"); po("MARC", T[20][1] + 0.5, "tasse")    # 20
ecr(T[20][1] + 0.05, "victore"); rg("VICTOR", T[20][1], "ECRAN"); ex("VICTOR", T[20][1] + 0.1, "bouchebee")   # 21
ex("LEA", T[21][0], "amused"); ex("MARC", T[21][0], "bouchebee")
ecr(T[22][0] - 0.1, "chiens")                                                 # 22
ex("VICTOR", T[22][0] + 0.2, "bouchebee")
po("VICTOR", T[23][0], "clique"); ex("MARC", T[23][0], "rire")                 # 23
po("VICTOR", T[23][1] + 0.05, "panique")
po("LEA", T[24][0] - 0.2, "croises")                                           # 24
po("VICTOR", T[24][1], "clique"); ecr(T[24][1] + 0.1, "photo")                 # 25
po("VICTOR", T[25][0] + 0.35, "recule"); rg("VICTOR", T[25][0], "ECRAN")
ex("LEA", T[25][1], "amused")
po("MARC", T[26][0] - 0.2, "tasse"); ex("MARC", T[26][1], "rire")              # 26
po("VICTOR", T[26][1], "assis")
# 27 : il rend l'ordinateur
po("VICTOR", T[27][0] + 0.4, "rend"); PORTABLE.append([r(T[27][0] + 0.5), "tendu"]); PORTABLE.append([r(T[27][1] + 0.6), "bureau"])
po("VICTOR", T[27][1] + 0.5, "assis"); rg("VICTOR", T[27][0] - 0.1, "LEA"); ecr(T[27][1] + 0.6, "site")
ex("LEA", T[27][1], "patient"); po("LEA", T[27][0], "assis")
CARNET.append([r(T[28][0] - 0.3), "main"]); po("LEA", T[28][0] - 0.3, "pose_carnet"); CARNET.append([r(mot(28, "acompte")), "table"])   # 28
po("LEA", mot(28, "validation"), "assis"); ex("VICTOR", T[28][0] + 0.3, "embarrassed")
PORTRAIT.append([r(T[29][0] - 0.2), "montre"]); po("VICTOR", T[29][0] - 0.2, "portrait")   # 29
ex("LEA", T[29][1], "patient")
PORTRAIT.append([r(T[30][1] + 0.2), "accoudoir"]); po("VICTOR", T[30][1] + 0.2, "assis")   # 30
ex("VICTOR", T[30][1], "embarrassed")
CHAISE.append([r(T[31][0] + 0.2), VERS_BUREAU]); po("LEA", T[31][0] + 0.5, "tape"); ecr(T[31][0] + 0.4, "correction")   # 31
rg("LEA", T[31][0] + 0.3, "ECRAN"); ex("CLAUDE", T[31][0] + 0.6, "content"); rg("CLAUDE", T[31][0], "LEA")
ex("VICTOR", T[32][0] + 0.2, "panicking"); SECOUE["VICTOR"].append([r(mot(32, "devis")), r(T[32][1] + 0.9)])   # 32
rg("CLAUDE", T[32][0] - 0.1, "VICTOR"); ex("CLAUDE", T[32][0] - 0.1, "deadpan")
ex("LEA", T[32][1], "amused"); rg("LEA", T[32][0], "VICTOR"); po("LEA", T[32][0] - 0.1, "assis"); CHAISE.append([r(T[32][0] - 0.2), VERS_VICTOR])
rg("VICTOR", T[32][0], "CLAUDE")
rg("MARC", T[33][0] - 0.1, "CAMERA"); rg("CLAUDE", T[33][0], "VICTOR")         # 33
ex("VICTOR", T[33][1] + 0.05, "embarrassed"); rg("VICTOR", T[33][1], "CAMERA")

# ---------------------------------------------------------------- plans caméra
# o = [distance, azimut (° autour de la cible, 0 = face à son visage), élévation (°)]
def plan(t0, t1, cible, o0, o1=None, f0=30, f1=None, **kw):
    o1 = o1 or o0
    if cible in ("VICTOR", "LEA", "MARC"):   # cadrages humains : un peu plus larges (on voit les épaules et les mains)
        o0 = [o0[0] * 1.6] + o0[1:]; o1 = [o1[0] * 1.6] + o1[1:]
    elif cible == "ECRAN":
        o0 = [o0[0] * 1.4] + o0[1:]; o1 = [o1[0] * 1.4] + o1[1:]
    elif cible == "CLAUDE":
        o0 = [o0[0] * 3.0] + o0[1:]; o1 = [o1[0] * 3.0] + o1[1:]
    p = dict(t0=r(t0), t1=r(t1), cible=cible, o0=o0, o1=o1, f0=f0, f1=f1 or f0)
    p.update(kw)
    return p


PLANS = []
COUPES = []


def ajoute(t0, t1, *a, **kw):
    if PLANS:
        COUPES.append(r(t0))
    PLANS.append(plan(t0, t1, *a, **kw))


fin = lambda i: (T[i + 1][0] if i + 1 < len(T) else DUREE)
deb = lambda i: (T[i][0] - 0.12 if i else 0)
mil = lambda i, k: T[i][0] + (T[i][1] - T[i][0]) * k

# 0 hook : plan large qui fonce sur Victor, puis gros plan
ajoute(0, mot(0, "Claude") - 0.15, "MILIEU", [7.4, 24, 17], [5.8, 18, 12], 38, 36, abs=True, v0=[0.2, -0.15, 0])
ajoute(mot(0, "Claude") - 0.15, fin(0) - 0.12, "VICTOR", [1.5, 28, 4], [1.2, 18, 3], 30, 28, shake=0.2)
ajoute(deb(1), fin(1) - 0.12, "MARC", [1.15, 4, 3], [0.95, -2, 2], 30, 29)
ajoute(deb(2), fin(2) - 0.12, "LEA", [2.3, -14, 7], [2.0, -8, 5], 28, 27, v0=[0, -0.05, 0])
ajoute(deb(3), mot(3, "bleu") - 0.1, "VICTOR", [1.5, 22, 3], [1.35, 34, 4], 30)
ajoute(mot(3, "bleu") - 0.1, fin(3) - 0.12, "ECRAN", [0.85, 10, 34], [0.76, 14, 31], 30, cacher=["LEA"])
ajoute(deb(4), mil(4, 0.45), "LEA", [1.05, -26, 3], [0.92, -20, 2], 30)
ajoute(mil(4, 0.45), fin(4) - 0.12, "ECRAN", [0.82, -4, 33], [0.74, 2, 30], 30, cacher=["LEA"])
ajoute(deb(5), fin(5) - 0.12, "VICTOR", [1.0, 10, 2], [0.85, 4, 1], 30, roll=2)
ajoute(deb(6), fin(6) - 0.12, "CLAUDE", [0.9, 12, 9], [0.72, 4, 7], 30)
ajoute(deb(7), mot(7, "photo") - 0.2, "VICTOR", [1.6, 30, 4], [1.45, 24, 4], 30)
ajoute(mot(7, "photo") - 0.2, fin(7) - 0.12, "VICTOR", [1.5, 4, -12], [1.25, 0, -10], 34, 32, v0=[0, -0.12, 0], shake=0.15)
ajoute(deb(8), fin(8) - 0.12, "LEA", [1.0, -32, 2], [0.95, -22, 2], 30)
ajoute(deb(9), fin(9) - 0.12, "VICTOR", [1.3, 38, 6], [1.1, 30, 5], 30, v0=[0, -0.08, 0])
ajoute(deb(10), fin(10) - 0.12, "MARC", [1.45, -12, 4], [1.1, -4, 3], 30)
ajoute(deb(11), mil(11, 0.45), "LEA", [1.35, -50, 5], [1.25, -40, 5], 30)
ajoute(mil(11, 0.45), fin(11) - 0.12, "ECRAN", [0.84, 6, 33], [0.75, 0, 30], 30, cacher=["LEA"])
ajoute(deb(12), fin(12) - 0.12, "CLAUDE", [0.85, -12, 14], [0.75, -6, 12], 30)
ajoute(deb(13), fin(13) - 0.12, "VICTOR", [1.05, 16, 2], [0.86, 10, 1], 30)
ajoute(deb(14), fin(14) - 0.12, "MARC", [1.3, 0, 3], [0.8, 0, 2], 32, 28, shake=0.35, ease="lin")
ajoute(deb(15), fin(15) - 0.12, "VICTOR", [1.35, -18, -7], [1.2, -12, -6], 30)
ajoute(deb(16), mot(16, "travail") - 0.05, "LEA", [1.0, -10, 1], [0.92, -8, 1], 30)
ajoute(mot(16, "travail") - 0.05, fin(16) - 0.12, "LEA", [0.78, -6, 1], [0.74, -4, 1], 30, shake=0.25)
ajoute(deb(17), mil(17, 0.55), "VICTOR", [1.45, 32, 4], [1.3, 26, 4], 30)
ajoute(mil(17, 0.55), fin(17) - 0.12, "CLAUDE", [0.8, 4, 8], [0.68, 0, 7], 30)
ajoute(deb(18), fin(18) - 0.12, "MILIEU", [5.4, 18, 14], [4.6, 12, 11], 32, 31, abs=True, v0=[0.1, -0.2, -0.1])
ajoute(deb(19), mot(19, "Fais") - 0.1, "VICTOR", [1.05, 26, 3], [0.95, 20, 3], 30)
ajoute(mot(19, "Fais") - 0.1, fin(19) - 0.12, "ECRAN", [1.16, 0, 24], [0.96, 0, 22], 30, cacher=["VICTOR"])
ajoute(deb(20), fin(20) - 0.12, "MARC", [1.25, 6, 2], [0.82, 3, 2], 32, 28, shake=0.35, roll=-3, ease="lin")
ajoute(deb(21) - 0.2, mil(21, 0.45), "ECRAN", [1.09, 0, 22], [0.90, 0, 22], 30, cacher=["VICTOR"], shake=0.5)
ajoute(mil(21, 0.45), fin(21) - 0.12, "VICTOR", [0.92, 10, 2], [0.82, 6, 2], 30)
ajoute(deb(22), mil(22, 0.5), "CLAUDE", [0.78, 0, 6], [0.7, 0, 6], 30)
ajoute(mil(22, 0.5), fin(22) - 0.12, "ECRAN", [1.04, 0, 22], [0.93, 0, 22], 30, cacher=["VICTOR"])
ajoute(deb(23), fin(23) - 0.12, "VICTOR", [0.95, -14, 3], [0.8, -8, 2], 30, shake=0.7)
ajoute(deb(24), fin(24) - 0.12, "LEA", [1.35, -24, 4], [1.15, -18, 3], 30)
ajoute(deb(25), mil(25, 0.45), "ECRAN", [1.04, 0, 22], [0.87, 0, 22], 30, cacher=["VICTOR"])
ajoute(mil(25, 0.45), fin(25) - 0.12, "VICTOR", [0.88, 6, 2], [0.8, 2, 2], 30, shake=0.4)
ajoute(deb(26), fin(26) - 0.12, "MARC", [1.3, 6, 3], [1.12, 2, 3], 30)
ajoute(deb(27), fin(27) - 0.12, "VICTOR", [1.25, 20, 20], [1.1, 16, 18], 30)
ajoute(deb(28), mot(28, "acompte") + 0.15, "LEA", [1.4, -22, 4], [1.25, -16, 4], 30)
ajoute(mot(28, "acompte") + 0.15, fin(28) - 0.12, [-0.35, 0.45, 0.75], [1.3, 25, 58], [1.15, 15, 62], 30, abs=True)
ajoute(deb(29), fin(29) - 0.12, "VICTOR", [1.1, 16, 1], [0.98, 10, 1], 30, v0=[0, -0.06, 0])
ajoute(deb(30), fin(30) - 0.12, "LEA", [0.98, -16, 2], [0.9, -12, 2], 30)
ajoute(deb(31), mil(31, 0.42), "MILIEU", [5.6, -24, 13], [5.0, 8, 11], 32, abs=True, v0=[0.3, -0.1, -0.3])
ajoute(mil(31, 0.42), fin(31) - 0.12, "LEA", [1.1, -150, 6], [1.0, -138, 5], 30)
ajoute(deb(32), mil(32, 0.62), "CLAUDE", [0.8, 10, 8], [0.7, 4, 7], 30)
ajoute(mil(32, 0.62), fin(32) - 0.12, "VICTOR", [0.95, 8, 2], [0.85, 4, 2], 30)
ajoute(deb(33), FIN_DIALOGUE + 0.25, "MARC", [1.2, 2, 3], [0.95, 0, 2], 30)
ajoute(FIN_DIALOGUE + 0.25, DUREE + 0.5, "VICTOR", [0.82, 0, 1], [0.78, 0, 1], 30)

# ---------------------------------------------------------------- sous-titres, cartes, bruitages
H, J, SONS = [], [], []


def son(t, nom, vol=0.3):
    SONS.append((round(max(0, t), 2), nom, vol))


TXT = [txt for _, txt in REP]
for i, txt in enumerate(TXT):
    a, b = T[i]
    H.append(f'<div class="st" id="st{i}"><span>{html.escape(txt)}</span></div>')
    J.append(f'tl.fromTo("#st{i}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.16, ease: "power2.out" }}, {r(a)});')
    J.append(f'tl.to("#st{i}", {{ opacity: 0, duration: 0.1 }}, {r(min(b + 0.15, fin(i) - 0.02))});')

for c in COUPES:
    son(c - 0.04, "souffle-air", 0.13)


def carte(cid, contenu, t_in, t_out, y=1180, cls="", snd="pop-bulle"):
    H.append(f'<div class="carte {cls}" id="{cid}" style="top: {y}px">{contenu}</div>')
    J.append(f'tl.fromTo("#{cid}", {{ opacity: 0, y: 40, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(1.6)" }}, {r(t_in)});')
    J.append(f'tl.to("#{cid}", {{ opacity: 0, y: -20, scale: 0.97, duration: 0.25, ease: "power2.in" }}, {r(t_out)});')
    if snd:
        son(t_in, snd, 0.26)


def montre(sel, t, nom="coche", vol=0.3):
    J.append(f'tl.fromTo("{sel}", {{ opacity: 0, x: -18 }}, {{ opacity: 1, x: 0, duration: 0.25, ease: "power3.out" }}, {r(t)});')
    if nom:
        son(t, nom, vol)


# titre du hook
H.append('<div class="titre-haut" id="titre">« Faire un site, <span>c\'est simple</span> ! »</div>')
J.append('tl.fromTo("#titre", { opacity: 0, scale: 1.3 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }, 0.05);')
J.append(f'tl.to("#titre", {{ opacity: 0, y: -20, duration: 0.3 }}, {r(T[2][0])});')
son(0.0, "whoosh-cine", 0.38); son(0.05, "impact-basse", 0.35)
son(mot(0, "payer"), "glitch-mini", 0.22)
son(mot(0, "Claude"), "pop-sec", 0.28)
# 3 : écran bleu → 7 rouge
son(mot(3, "bleu") - 0.1, "zoom-in", 0.22)
son(mot(4, "validé"), "notif-positive", 0.26)
# 6 : archives
carte("c-arch", '<div class="titre">🗂️ Archives de Claude</div><div class="ligne">« Hier, j\'aimais bien. »</div>'
      '<div class="ligne petit">Victor · validé hier 18:42</div>', mot(6, "conserve"), fin(6) + 0.6, cls="orange", snd="bouton-tech")
son(mot(7, "rouge"), "interrupteur", 0.3)
son(mot(7, "photo") - 0.25, "scintille", 0.3)
son(mot(9, "humaniser"), "swell-court", 0.18)
# compteur « c'est simple »
H.append('<div class="compteur" id="cpt">« c\'est simple »<b id="cpt1">×1</b><b id="cpt2">×2</b></div>')
J.append(f'tl.fromTo("#cpt", {{ opacity: 0, x: 60 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "back.out(1.8)" }}, {mot(14, "un")});')
J.append(f'tl.fromTo("#cpt1", {{ opacity: 0, scale: 2.2 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, {mot(14, "un")});')
J.append(f'tl.set("#cpt1", {{ opacity: 0 }}, {mot(20, "deux")});')
J.append(f'tl.fromTo("#cpt2", {{ opacity: 0, scale: 2.4 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, {mot(20, "deux")});')
J.append(f'tl.to("#cpt", {{ opacity: 0, x: 60, duration: 0.3 }}, {r(T[23][0])});')
son(mot(14, "un"), "compteur", 0.3); son(mot(20, "deux"), "compteur", 0.3)
son(T[11][0] + 0.3, "clavier-doux", 0.2); son(mot(12, "connecter"), "coche", 0.3)
son(mot(13, "simple"), "tic", 0.25)
son(T[15][0], "swoosh-court", 0.2)
son(mot(16, "travail"), "papier-glisse", 0.32)
son(mot(17, "utilisé"), "glitch-mini", 0.2)
son(T[18][0] - 0.4, "swoosh-vol", 0.26)
son(mot(19, "Fais") + 0.05, "clavier-ordi", 0.2)
son(T[20][1] + 0.05, "trailer-impact", 0.38); son(T[20][1] + 0.08, "glitch-mini", 0.32)
son(T[22][0] - 0.1, "notif-magique", 0.22)
for k in range(9):
    son(T[23][0] + k * 0.13, "clic-souris", 0.22)
son(T[24][1] + 0.1, "clic", 0.3); son(T[24][1] + 0.15, "impact-basse", 0.3)
son(T[27][0] + 0.45, "swoosh-court", 0.22)
# 28 : le devis
carte("c-devis", '<div class="titre">📄 Devis</div><div class="ligne" id="dv1">✍️ Devis signé <i>✓</i></div>'
      '<div class="ligne" id="dv2">💶 Acompte versé <i>✓</i></div><div class="ligne" id="dv3">🔒 Validation définitive <i>✓</i></div>',
      T[28][0] - 0.1, fin(28) + 0.2, snd="papier-glisse")
montre("#dv1", mot(28, "signé"), "coche"); montre("#dv2", mot(28, "versé"), "coche"); montre("#dv3", mot(28, "définitive"), "coche")
# 31 : la morale
carte("c-morale", '<div class="morale"><span>L\'outil aide.</span><br>Savoir l\'utiliser et vérifier,<br><b>c\'est le métier.</b></div>',
      mot(31, "Savoir") - 0.1, T[32][0] + 0.2, y=1130, cls="sans-cadre", snd="revelation")
for k, tt in enumerate((0.6, 1.2, 1.8, 2.4)):
    son(T[31][0] + 0.4 + tt, "coche", 0.2)
son(mot(32, "devis"), "glitch-mini", 0.18)
for k in range(5):
    son(mot(32, "devis") + 0.2 + k * 0.17, "swoosh-court", 0.12)
# 33 : question
carte("c-q", '<div class="titre gros" style="text-align:center;margin:0">Et toi, ton pire « c\'est simple » ? 💬</div>',
      mot(33, "pire") - 0.2, DUREE + 1, y=1240, cls="sans-cadre", snd="notif-magique")
son(FIN_DIALOGUE + 0.25, "impact-basse", 0.3)

# ---------------------------------------------------------------- audio
def duree(f):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                    capture_output=True, text=True).stdout)
    except ValueError:
        return None


AUDIO = [f'<audio id="musique" src="assets/music/digital-clouds.mp3" data-start="0" data-duration="{DUREE}" data-volume="0.16" data-track-index="2"></audio>']
for i in range(len(REP)):
    a, b = T[i]
    AUDIO.append(f'<audio id="v{i:02d}" src="assets/voix/l{i:02d}.wav" data-start="{r(a)}" data-duration="{r(b - a)}" data-volume="1" data-track-index="{3 + i % 2}"></audio>')
for k, (t0, nom, vol) in enumerate(sorted(SONS)):
    d = duree(ICI / f"assets/sfx/{nom}.mp3") or 1.0
    AUDIO.append(f'<audio id="s{k:03d}" src="assets/sfx/{nom}.mp3" data-start="{t0}" data-duration="{r(min(d, 2.5))}" data-volume="{vol}" data-track-index="{10 + k % 12}"></audio>')

for L in (EXPR, REGARD, POSE):
    for k in L:
        L[k].sort(key=lambda e: e[0])
for L in (CHAISE, PORTABLE, PORTRAIT, CARNET, ECRAN):
    L.sort(key=lambda e: e[0])
DATA = dict(T=T, qui=QUI, levres={i: LEVRES[i] for i in LEVRES}, expr=EXPR, regards=REGARD, poses=POSE, chaise=CHAISE,
            portable=PORTABLE, portrait=PORTRAIT, carnet=CARNET, ecran=ECRAN, sauts=SAUTS, secoue=SECOUE)
DATA["levres"] = [LEVRES[i] for i in range(len(REP))]

CSS = (ICI / "tools/styles.css").read_text()
page = f'''<!doctype html>
<html lang="fr" data-resolution="portrait">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUREE}" data-width="1080" data-height="1920">
<canvas id="c3d" width="1080" height="1920"></canvas>
<div id="calques">{"".join(H)}</div>
{"".join(AUDIO)}
</div>
<script type="module">
import {{ creerMonde }} from "./lib/monde.js";
const DATA = {json.dumps(DATA, ensure_ascii=False)};
const PLANS = {json.dumps(PLANS)};
const m = creerMonde(document.getElementById("c3d"), DATA);
function renderAt(t) {{ const p = PLANS.find((q) => t >= q.t0 && t < q.t1) || PLANS[PLANS.length - 1]; m.rendu(t, p); }}
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
window.__renderAt = renderAt;
renderAt(0);
</script>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(J)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
</body></html>
'''
(ICI / "index.html").write_text(page)
(ICI / "tools/timeline.json").write_text(json.dumps({"T": T, "duree": DUREE}, indent=0))
print(DUREE, "s,", len(PLANS), "plans,", len(SONS), "bruitages")
