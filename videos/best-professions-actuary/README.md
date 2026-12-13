# THE BEST PROFESSIONS — version actuaire

Edit dans le style de la tendance TikTok « The Best Professions » (7 vidéos de référence envoyées par l'utilisateur),
avec la même musique (extraite de la référence, 0–17,4 s, avant le jingle TikTok). Format carré 1080×1080, 18,3 s, pour WhatsApp.

- Partie 1 (0–4,3 s) : pictogrammes SVG dessinés (médecin, policier, cuisinier, ouvrier, pilote) rejetés en rouge sur les temps,
  puis l'actuaire (lunettes, cravate, courbe en cloche) ressort en or, titre doré, « ACTUARY ».
- Partie 2 (5,4–7,6 s) : trois hommes en costume détourés (`hyperframes remove-background`) sur fond gris, emblème Σ doré qui fonce vers la caméra.
- Partie 3 (7,6–16,4 s) : 15 plans Mixkit coupés sur les temps (≈109 BPM), un mot doré par plan pour le métier :
  PROBABILITY, DATA, RISK, CATASTROPHES, CLAIMS, MODELS, INSURANCE, LIFE, PENSIONS, PRICING, SIMULATION, INVESTMENTS, FORECASTS, TRUST.
  Les actuaires de 3 plans sont détourés en vidéo (`assets/cut/*.webm`) avec un contour doré sur fond assombri.
- Fin : Σ + ACTUARY + « They calculate the future. »

Générateur : `python3 tools/construire.py` → `index.html`. Vidéos : Mixkit (licence Mixkit), identifiants dans les noms `mNNNN.mp4`.

## Version 2 « avec moi » (12 déc. 2026)

Demande : refaire l'edit avec l'utilisateur parmi les actuaires, beaucoup plus rythmé (surtout le début), meilleurs dessins,
meilleurs détourages, rotations et mouvements de caméra, vidéos Higgsfield. Générateur : `python3 tools/construire-moi.py`
(styles `tools/styles-moi.css`) → `index.html` ; `tools/construire.py` refait la version 1.

- Dessins du début : 8 illustrations noir et blanc générées (ElevenLabs, gpt-image-2.5, 2 planches 2×2), découpées
  en PNG transparents avec variantes rouge et or (`assets/picto/`).
- Début : un métier par temps de la musique (temps n = 0,03 + 0,5445 n), rejet rouge sur le demi-temps, entrées/sorties
  fouettées avec rotation, coup de caméra (zoom + rotation) sur chaque temps et demi-temps, puis tous les rejetés + croix,
  l'actuaire en or sur le gros coup (4,39 s) avec rayons dorés.
- L'utilisateur détouré avec contour doré au centre du groupe, gros plans visage et montre (« PRECISION »), Σ qui fonce.
- Partie vidéo : 20 plans sur les temps et demi-temps ; 2 plans Higgsfield « cameo » (générations gratuites) où
  l'utilisateur remplace l'acteur : devant le tableau d'équations et en retirant ses lunettes (détouré, contour doré).
- Bruitages discrets (fouets, impacts, buzz de rejet) ; fin avec l'utilisateur, « ACTUARY », « They calculate the future. ».
- Les médias avec le visage de l'utilisateur (`assets/img/moi*`, `assets/video/mx*`, `assets/cut/cx*`) ne sont pas commités.

### Version 3 (retour du 12 déc. 2026 : « pas le centre de l'attention, ne montre pas ma montre »)

- Au centre du groupe et de la fin : un autre actuaire (`homme-or.png`, contour doré). L'utilisateur est à gauche,
  sans contour, recadré au-dessus des mains (`moi-buste.png`) : la montre n'apparaît plus.
- Supprimés : gros plans visage et montre (« PRECISION »), plan de l'utilisateur sur la ville, plan Higgsfield des lunettes
  (on voyait la montre). Remplacés par des mouvements de caméra sur le groupe et un plan Mixkit (DECISIONS).
- Les deux plans au tableau sont recadrés serrés (visage et épaules) pour ne pas montrer les poignets.
