# Style « Motion bleu » (interface animée, rien n'est filmé)

Relevé le 5 déc. 2026, image par image, sur 5 vidéos de référence envoyées par l'utilisateur. Ce sont des pubs d'un studio de
motion design : 4 en 16:9 de 39 à 124 s, 1 en vertical (576×1024).
- Les références ne sont pas versionnées. Les transcriptions et l'analyse sont dans `hyperframes-style/references-motion-bleu.md`.
- **On copie le style, pas la marque** : ni leur logo, ni leur nom, ni leurs phrases, ni leurs images de rendu 3D.
- Notre livrable reste une **vidéo verticale 1080×1920** (voir `CLAUDE.md`). La vidéo verticale de référence sert de modèle de mise en page.

## L'idée en une phrase
Une **voix off posée** et, à l'écran, **une seule chose à la fois** :
- des mots qui arrivent un par un ;
- des cartes d'interface en verre ;
- des puces et des interrupteurs.

Le tout est animé avec quatre règles que la référence énonce elle-même :
1. vitesse lent → rapide → lent ;
2. flou de mouvement ;
3. raccords (un élément survit et devient le plan suivant) ;
4. son pile sur l'image.

Pas de vidéo filmée en plein écran, pas de personnage.

## Palette (mesurée sur les images)
| Rôle | Couleur | Où |
|---|---|---|
| Bleu roi (fond « bleu ») | dégradé `#1C3AAA` → `#2947B9`, coins `#183396` | scènes d'énoncé, fonds des raccords |
| Bleu nuit / noir bleuté (fond « sombre ») | `#080B1A` → `#131628`, halo bleu `#1B2A6B` au centre | ouvertures, scènes « problème » |
| Clair (fond « blanc ») | `#EEF1F7` → `#F3F4F8`, halos lavande `#DDE3F5` | explications, interfaces |
| Gris neutre (rare) | `#E3E5EA` | scène « diaporama / sans effet » |
| Texte sur clair | bleu marine `#0F1A4F` à `#1C318C` | titres sur fond clair |
| Texte sur bleu ou sombre | blanc `#FFFFFF` | |
| Accent (soulignement, boutons, pastilles, mots clés sur clair) | `#1B37A5` à `#2D4BE0` | |
| Cartes sombres en verre | `#0B0F24`, bord 1 px `rgba(255,255,255,0.12)`, ombre douce | |
| Cartes claires | blanc `#FFFFFF`, rayon 20–28 px, ombre `0 20px 50px rgba(20,40,120,0.15)` | |

Il y a **trois ambiances qui alternent** : sombre → bleu → clair. On change d'ambiance tous les 2 à 4 plans, toujours par un raccord, jamais par une coupe sèche.

## Typographie
- **Une seule famille** : une linéale grotesque très grasse et serrée, du genre Inter Display / Satoshi Bold. Chez nous : **Inter Tight 800** (Google Fonts, à télécharger en woff2 dans `assets/fonts/`), avec un interlettrage de −0,035 em sur les gros titres.
- Les titres sont en **minuscules avec une majuscule de phrase**, et le **point final est gardé** (« réflexe. », « la filmer. », « en désordre. »). Le point apparaît en dernier, avec un petit pop.
- Tailles en 1080×1920 :
  - mot clé : 120–150 px ;
  - ligne d'appui : 60–70 px ;
  - lignes précédentes réduites : 40–46 px ;
  - texte des interfaces : 30–36 px ;
  - puces : 30 px.
- **Mot clé souligné** : un trait de 6–8 px, couleur accent (ou blanc sur fond bleu). Il se dessine de gauche à droite en 0,35 s, après l'arrivée du mot.
- Sur fond clair, le mot clé peut passer en bleu accent (« Vos **clients** », « moment **exact** »).
- Les chiffres et l'heure des interfaces (« PRISE 09 », « 00:00:10 ») sont en **police à chasse fixe** (JetBrains Mono).

## Mise en page verticale (d'après la référence verticale)
- La **pile de texte est centrée** horizontalement, entre y = 450 et y = 900.
  - Quand une nouvelle ligne arrive, les lignes du dessus **rétrécissent** (vers 45 px), montent et pâlissent un peu.
  - Le mot clé, lui, reste gros.
- L'**objet d'interface** (carte, formulaire, lecteur audio, puces) est centré entre y = 1050 et y = 1450, sur 80–85 % de la largeur.
- Marges latérales de 70 px, beaucoup d'air, jamais plus de 2 éléments qui bougent en même temps.

## Le catalogue des éléments
1. **Mot qui arrive** :
   - chaque mot entre seul, calé sur la voix : opacité 0 → 1, flou vertical 14 px → 0 et y +40 → 0 en 0,32 s, ease `power3.out` ;
   - les mots déjà arrivés restent ;
   - sur une phrase forte, une traînée floue horizontale traverse l'écran (le mot glisse de 300 px avec un flou de 20 px).
2. **Carte d'interface en verre**, sombre ou claire. Exemples :
   - lecteur d'enregistrement « ■ REC 00:00:10 » ;
   - formulaire « Votre idée » avec texte tapé lettre par lettre et curseur ;
   - réglages « Matériel » avec interrupteurs qui se coupent un par un ;
   - fiche produit (photo, nom, prix, bouton) ;
   - champ de message avec bouton d'envoi rond.
3. **Puces (chips)** :
   - pilule claire ou sombre avec un point devant (« • Caméra », « Une promo », « Brochure ») ;
   - elles apparaissent en cascade (0,08 s d'écart) et se **barrent** (trait qui traverse) quand on les élimine ;
   - la puce gardée grossit et devient le bouton principal.
4. **Pastilles numérotées** (1, 2, 3) : rondes, bleu accent, chiffre blanc. Elles s'accrochent aux éléments dans l'ordre de lecture et sont reliées par un fil fin qui se trace.
5. **Onde sonore** :
   - barres blanches fines dans une carte sombre, avec une tête de lecture qui avance ;
   - ou une ligne d'onde sur fond clair avec des marqueurs 1, 2, 3 au « moment exact ».
6. **Compteurs et jauges** : chiffre qui défile (0 → 100, « 0:06 → 0:50 »), cercle de progression, barre « 1 % → 100 % ».
7. **Mur de vignettes** : grille de petites images en noir et blanc teintées bleu, dont une seule est éclairée et se déplace (« l'œil suit ce qui bouge »).
8. **Images** :
   - toujours des **rendus noir et blanc**, objets isolés (main, chaise, vase, œil), en cartes à coins arrondis ;
   - teinte bleue sur fond bleu ou sombre ;
   - jamais de photo en couleur plein écran.
9. **Fond sombre « soie »** : grandes vagues grises et floues (rubans) qui dérivent lentement sur du noir bleuté. Il est utilisé à l'ouverture.
10. **Fond bleu « lignes »** : fines lignes horizontales claires qui filent vite en flou, pendant les raccords.
11. **Coins de cadrage** : 4 équerres fines autour d'un objet (« viseur »). Elles annoncent une révélation.
12. **Carte de fin** : sur fond bleu, une phrase de signature en blanc avec un mot souligné, puis une pilule « @compte ». Pas de bandeau TikTok : c'est la plateforme qui l'ajoute.

## Les mouvements (ce qui fait « pro »)
- **Easing** : tout part et s'arrête en douceur (`power3.inOut` pour les déplacements, `power3.out` pour les arrivées, `back.out(1.4)` seulement pour les petits pops). Rien ne démarre ni ne s'arrête net.
- **Flou de mouvement** sur tout ce qui va vite : filtre `blur()` proportionnel à la vitesse, plus fort au milieu du geste, 0 au départ et à l'arrivée. Les cartes qui s'envolent laissent une traînée.
- **Raccords à la place des coupes** : l'élément central du plan devient le plan suivant :
  - une carte grandit et remplit l'écran, et sa couleur devient le nouveau fond ;
  - un bouton devient un champ ;
  - une puce devient un titre ;
  - le mot clé glisse et laisse la place au suivant.
  Dans la référence, **aucune coupe franche n'est détectée** par l'analyse de changement de plan.
- **Rotation 3D** : les cartes tournent légèrement en Y (±12°) en entrant et en sortant, avec une perspective de 1200 px.
- **Caméra** : poussée lente permanente (échelle 1 → 1,04 sur 3 à 4 s), et zoom avant rapide flouté au moment d'un raccord.
- **Rien n'est jamais immobile** (règle de l'utilisateur, 5 déc. 2026) :
  - les vagues du fond sombre ondulent (période de 13 à 16 s) ;
  - des taches de lumière dérivent sur les fonds bleu et clair ;
  - la caméra fait un zoom de 6 à 8 % et un panoramique de 60 à 80 px par plan, avec une légère rotation ;
  - la caméra glisse vers chaque carte qui arrive.
  Tout cela à vitesse moyenne : ni trop rapide ni trop lent.
- **Rythme** : un nouvel élément environ chaque seconde, calé sur le mot de la voix (« il se passe quelque chose à chaque seconde »). Un plan dure 2 à 5 s.

## Le son
- Voix off masculine, calme, articulée, phrases courtes avec des silences.
- Musique électronique discrète, avec des nappes et une pulsation légère. Sur la référence, elle est mixée assez haut dans les silences (le mix complet est vers −18 LUFS sur TikTok).
- **Bruitages minimalistes, pile sur l'image** : souffle doux à chaque raccord, clic d'interface sur chaque interrupteur ou bouton, tic de clavier, petit « tink » sur l'arrivée du point final, impact grave léger sur les mots clés. Moins nombreux que dans notre style habituel, mais toujours synchronisés.
- Chez nous, on garde la règle de mixage habituelle (musique 5–6 dB sous la voix, master −14 LUFS).

## La structure type d'une vidéo (identique dans les 5 références)
1. **Accroche** : une phrase qui interpelle le spectateur sur ce qu'il est en train de faire (« Vous venez de vous arrêter sur… », « Regardez ici »).
2. **Problème** en 2–3 phrases courtes, montré par une interface (puces barrées, message sans réponse).
3. **Démonstration** : la vidéo fait ce qu'elle dit (elle guide le regard, elle range le désordre, elle coupe les effets pour montrer la différence).
4. **Méthode en 3–4 points** numérotés, un point par plan.
5. **Pour qui / à quoi ça sert** : liste qui s'empile (« Lancement / Offre / Appli / Service »).
6. **Fin** : « Vous avez regardé jusqu'au bout. Vos clients aussi. » + appel à écrire en message + signature soulignée.

## Pour une vidéo HyperFrames dans ce style
- Trois fonds en calques plein cadre (`#fond-sombre`, `#fond-bleu`, `#fond-clair`), avec un fondu enchaîné pendant les raccords.
- Une fonction `mot(i)` pour chaque mot de la voix (blur + y), `souligne(sel, t)` et `point(sel, t)`.
- Des fabriques de cartes : `carte_rec`, `carte_formulaire`, `carte_reglages`, `carte_produit`, `carte_onde`, `puces`.
- Un raccord type, `raccord(carte, couleur)`, qui fait grandir la carte jusqu'au plein cadre.
- Le flou des déplacements s'anime avec GSAP (`filter: blur()` dans un `keyframes` : 0 → max → 0).
- Démo de validation : `videos/demo-motion-bleu/` (8 s, 1080×1920).
