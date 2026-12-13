# Devoir d'anglais — Evaluation 1 (13 déc. 2026)

Vidéo de l'utilisateur (4 prises filmées au téléphone, verticales) répondant aux 3 questions du devoir.
Montage vertical 1080×1920 : silences, reprises et faux départs retirés, image éclaircie et débruitée, son débruité
(highpass, afftdn, anlmdn, loudnorm −16 LUFS), sous-titres sur fond sombre avec le mot en cours surligné,
écran de titre à chaque question et bandeau de la question en haut.

- `tools/decouper.py` : choix des passages par prise + retrait des silences > 0,35 s → `work/montage.mp4`
  (puis deux hésitations retirées à la main → `assets/montage.mp4`).
- `tools/transcrire.py` : transcription faster-whisper (small) avec temps des mots.
- `tools/construire.py` : composition HyperFrames (corrections de transcription dans `CORR`).
- Les médias (vidéo de l'utilisateur) ne sont pas commités (`.gitignore`).
