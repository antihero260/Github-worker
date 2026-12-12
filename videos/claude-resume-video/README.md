# Claude au bureau — « 2 h de cours en 30 s » (astuce tech n° 1)

Format des sketchs 3D (même monde que `videos/claude-gpt63`, GPT caché) : Léa, Marc et Claude au bureau de nuit.
Astuce : Gemini Notebook (l'ancien NotebookLM) résume une vidéo YouTube de cours ; le piège : il ne lit que la transcription
(vidéo publique avec sous-titres, même automatiques ; ce qui est écrit au tableau sans être dit n'est pas vu).
Sources des faits : `tech/script-01-resume-video.md`.

- Dialogue : `tools/script.json` (26 répliques). Voix ElevenLabs eleven_v4, une génération par personnage (Léa, Marc, Claude),
  temps des mots dans `assets/voix/brut/*.json` (fournis par ElevenLabs), découpe `python3 tools/decouper.py`.
- Montage : `python3 tools/construire.py` → `index.html` (hook : rafale plein cadre de vraies vidéos, une par mot, qui se referme
  en fenêtre de lecteur ; écrans vidéo dans la scène ; cartes étapes, conditions, « À RETENIR » ; 106 bruitages).
- `lib/monde.js` : GPT caché, geste « dort » pour Marc.
