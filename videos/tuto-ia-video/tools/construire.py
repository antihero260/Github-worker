#!/usr/bin/env python3
"""Tuto « Créer des vidéos pro avec l'IA (Claude Code + HyperFrames) » : vidéo horizontale 1920×1080 avec la voix off de l'utilisateur
(ElevenLabs « Adrien »), style « Motion bleu » (hyperframes-style/style-motion-bleu.md). Assemble _tete.py (briques),
scenes.py (le montage, calé mot à mot sur assets/mots.json) et _queue.py (audio + page). Écrit index.html (voix + bruitages,
sans musique) ; la version avec musique calme est mixée ensuite par tools/finaliser.sh."""
from pathlib import Path
ICI_T = Path(__file__).resolve().parent
NS = {"__file__": str(ICI_T / "construire.py")}
for f in ("_tete.py", "aides.py", "scenes.py", "_queue.py"):
    exec(compile((ICI_T / f).read_text(), str(ICI_T / f), "exec"), NS)
