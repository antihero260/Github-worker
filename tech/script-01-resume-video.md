# Astuce IA n° 1 — « Arrête de regarder des vidéos de 2 heures pour réviser »

Format : n° 1 de `FORMATS.md` (avis tranché « Arrête de… »), structure hybride :
galère (personnage) → tuto écran + vraies vidéos → retournement → « Retiens ça » + question.
Durée visée : 40 à 45 s (environ 130 mots). Hooks choisis avec le skill `viral-hooks` (`.claude/skills/viral-hooks`).

## 1. Hooks (skill viral-hooks)

HOOK 1 — Cat 02 Contrarian (#019 « If you're still doing X, stop ») · arrête le pouce : contredit une habitude de tous les élèves
« Arrête de regarder des vidéos de 2 heures pour réviser. »

HOOK 2 — Cat 09 Specificity (#081 « [nombre] : that's… ») · crédible, chiffres concrets
« 2 heures de cours. 30 secondes de résumé. Même vidéo. »

HOOK 3 — Cat 07 Story (#068 « POV ») · retient : on se reconnaît dans la scène
« POV : ton exam est dans 10 minutes et le cours dure 2 heures. »

Choix : on ouvre avec le HOOK 1 (avis tranché, celui que tu as choisi), et la phrase 2 enchaîne tout de suite
sur une histoire (Julie) : le skill conseille de mélanger un hook qui arrête le pouce et un hook qui retient.

## 2. Titre à l'écran (carte-sujet, dans les 3 premières secondes)
« 2 h de cours en 30 s »

## 3. Voix (une phrase par ligne) et ce qu'on voit

1. Arrête de regarder des vidéos de 2 heures pour réviser.
   (rafale de vraies vidéos, une par mot : élève qui s'endort sur son PC, horloge qui tourne, barre de lecture qui avance lentement ; carte-sujet « 2 h de cours en 30 s » — mots-clés : student falling asleep laptop, clock timelapse, tired student night)
2. Julie l'a fait : veille d'examen, une vidéo de 2 heures… elle dort à la quarantième minute.
   (Julie dans sa chambre, téléphone en main, la tête qui tombe ; à l'écran du téléphone : « 40:12 / 2:03:00 » ; ronflement — mots-clés : student asleep books, exam stress night)
3. Tom, lui, a eu le résumé en 30 secondes.
   (Tom claque des doigts, chrono « 0:30 » ; whoosh)
4. Son secret : Gemini Notebook, l'outil de Google qu'on appelait NotebookLM.
   (logo Gemini Notebook, l'ancien nom barré)
5. Tu crées un notebook.
   (téléphone : le doigt touche « nouveau notebook »)
6. Tu ajoutes une source, tu choisis YouTube, et tu colles le lien de la vidéo.
   (le doigt touche « YouTube », le lien se colle ; clic, pop)
7. Puis tu demandes : « Donne-moi les 10 points clés pour l'examen. »
   (la question se tape lettre par lettre ; clavier)
8. Le résumé tombe, et chaque point renvoie au passage exact de la vidéo.
   (les 10 points apparaissent un par un ; un point touché ouvre une citation de la transcription ; Julie, réveillée, ouvre grand les yeux)
9. Mais voilà ce que personne ne te dit.
   (coupure, musique qui s'arrête, zoom lent sur le téléphone ; riser)
10. Il ne regarde pas la vidéo : il lit seulement la transcription, ce qui est dit.
    (la vidéo se floute, il ne reste que le texte des sous-titres qui défile)
11. Pas de sous-titres, même automatiques ? Pas de résumé.
    (case des sous-titres vide, croix rouge ; buzzer)
12. Et ce que le prof écrit au tableau sans le dire, il ne le voit pas.
    (vraie vidéo d'un prof qui écrit au tableau, le tableau se floute — mots-clés : teacher writing blackboard, lecture hall, chalkboard formula)
13. Retiens ça : l'IA résume ce qui est dit, pas ce qui est montré.
    (carte « À RETENIR », écrite mot pour mot, tenue au moins 3 s)
14. Et toi, c'est quoi la vidéo la plus longue que tu as dû regarder pour réviser ?
    (Julie et Tom regardent la caméra ; carte question + abonne-toi)

Mots : environ 130, soit 40 à 45 s.

## 4. Fin
- Retiens ça : « L'IA résume ce qui est dit, pas ce qui est montré. » (10 mots)
- Question : « Et toi, c'est quoi la vidéo la plus longue que tu as dû regarder pour réviser ? »

## 5. Sources officielles (vérifiées le 12 déc. 2026)
- Aide Google, ajout de sources : https://support.google.com/notebooklm/answer/16215270
  « Only the text transcript of the video is imported as a source. »
  « Only public YouTube videos with captions, either user-uploaded or auto-generated, are supported. »
  « Videos without speech aren't supported. » / vidéos de moins de 72 h : peut-être pas encore importables.
- Changement de nom : https://blog.google/innovation-and-ai/products/gemini-notebook/notebooklm-gemini-notebook/ (16 juil. 2026)
- Citations liées à la transcription : https://blog.google/technology/ai/notebooklm-audio-video-sources/

## 6. À revérifier avant le montage
- Le nom exact des boutons en français dans l'appli (« Nouveau notebook », « Ajouter des sources ») : la voix
  reste générale exprès (« tu ajoutes une source, tu choisis YouTube »).
- Prononciation pour ElevenLabs : écrire « Djémini Notebouk » et « Notebouk L M » dans le champ `dit`.
- On ne parle pas de « coller le lien dans l'appli Gemini » : l'aide officielle de Gemini ne décrit pas ce geste
  (elle dit seulement : chercher une vidéo, puis « résume la première vidéo »).
