---
name: anglais_format_sombre
description: Fabrique une vidéo de la chaîne Learn English de l'utilisateur au style « sombre » inspiré de ReCode Mind - fond noir à traits de craie blancs, héros stickman à tête jaune, voix off posée en anglais simple, conte moral avec retournement et morale « nous aussi » (ou liste miroir, ou loi/métaphore). Écrit le script, fait valider, sort un prompt image par plan à coller dans son Flow, puis monte en HyperFrames (sous-titres mot à mot) et livre sur le Drive. Use when l'utilisateur dit "anglais_format_sombre", "format sombre", "style ReCode", "fais-moi une histoire noir et or", "conte moral en anglais", "une vidéo comme les 99 pièces", ou donne un sujet ou une morale à mettre dans ce format.
---

# anglais_format_sombre

Format 5 de la chaîne Learn English, en skill à part. Le détail complet du style (visuel, façon de raconter, bloc de prompt image) est dans `.claude/skills/anglais_format_sombre/STYLE.md` : **le lire en entier avant de commencer**. La fiche d'analyse des 10 reels est `references/recode-mind.md (et references/recode-painter-hole.md pour la caméra mesurée image par image)`.

Règles communes : anglais simple A2-B1, aucune traduction, plus de 60 s, chiffres en toutes lettres dans tout texte lu, aperçu avant tout rendu, rendu final seulement après validation.

## Entrée

l'utilisateur donne un sujet, une morale, une histoire existante ou rien. Rien → je choisis un sujet dans le même moule (un personnage, un objet, une règle cachée, un retournement, une morale d'une phrase). Une seule question, seulement s'il manque une info que je ne peux pas déduire.

## Étapes

1. **Choisir le sous-type** : conte moral (60-80 s, par défaut), liste miroir (30 s, à allonger), loi/métaphore (30-45 s, à allonger).
2. **Écrire le script en anglais simple** : hook = fait concret en première phrase, enjeu en 10 s, mécanisme en actions visibles, retournement, morale « nous aussi », conseil direct. Phrases de 6 à 12 mots. Pas de redite entre les parties.
3. **Montrer le script, une fois**, avec le découpage en plans (une image toutes les 2 à 4 s, la phrase lue pour chacun). Un seul point d'arrêt : l'OK de l'utilisateur. Le script se règle ici, pas après les images.
4. **Fiche personnage verrouillée** : tête ronde jaune lisse, sans nez, vêtements de rôle. Décrire les persos visuellement, jamais par prénom (le même bloc dans chaque prompt).
5. **Poses multiples** (référence ReCode, retour de l'utilisateur du 2026-12-07) : une scène de plus de 4 s se coupe en 2 ou 3 poses du même personnage (même décor, pose et expression qui changent avec les mots, ex. marche -> montre -> demande), générées avec la scène de base en `image_references`, chacune avec son zoom léger. Compter 1 image pour 2-4 s.
5b. **Prompts image** : un par plan (voir « Génération Higgsfield » en bas), avec le bloc de style de la fiche de format. Écrits dans `videos/<slug>/prompts.md`, prêts à copier. Pas d'API payante : L'utilisateur les colle dans son Flow, ou je pilote son Flow via Chrome s'il le demande.
6. **Voix off** : **voix par défaut = Jeff Wells** (ElevenLabs, ID `HWWrpkZp1tOF9N7Hko0Y`, modèle `eleven_v4`, stability 0,5, similarity 0,75, style 0, speed 1,0), choisie par l'utilisateur le 2026-12-07. Je la génère moi-même, sans demander : j'écris le texte propre (sans numéros, un paragraphe par partie) dans `videos/<slug>/voice.txt`, puis `python tools/herk_motion/tts_elevenlabs.py videos/<slug>/voice.txt projets/<slug> --voice HWWrpkZp1tOF9N7Hko0Y --model eleven_v4 --speed 1.0 --stability 0.5 --similarity 0.75 --style 0` (écrit `assets/vo.mp3` et `transcript.json` avec les temps mot à mot). Jamais de silence début ni fin. L'utilisateur peut aussi fournir lui-même un MP3 : dans ce cas, `transcribe_words.py … --lang en`.
7. **Montage HyperFrames** : une image par plan, rendu en 60 i/s (`--fps 60`). **La caméra suit le sens du texte, jamais une règle mécanique** (pas « un zoom par image », pas « un zoom par phrase », pas « un tremblement sur trois ») :
   - **Calme par défaut** : chaque image a un seul zoom doux et lent, sur place vers le sujet principal (+6 %, 1,8 s, `sine.inOut`), une image en avancée, la suivante en recul, plus une dérive très lente. Aucun glissement de côté dans une scène.
   - **Le zoom rapide sert à pointer** : il arrive sur le mot clé et va vers ce dont parle la voix (le prix, les gens, une autre personne, un panneau) : +10 à +12 %, 0,45 s, `power2.out`. Le spectateur regarde où il faut, au moment où il l'entend. Une scène à deux phrases peut avoir deux temps : zoom doux, puis zoom rapide vers un autre élément sur la 2e phrase.
   - **Le tremblement est un accent rare** : seulement avec un zoom rapide, sur un moment fort (le prix, la misère), lent et léger (2 Hz, 4 px, éteint en 1,4 s). Jamais seul, jamais partout.
   - **Parfois rien** : une image qui porte une émotion (peur, silence) reste normale, sans zoom ni dérive.
   - Le zoom doux finit avant le zoom rapide (jamais deux tweens en même temps sur la même image). Fondu de 0,1 s entre les images.
   - Dans `build.py` : `HITS` (image → instant du mot, point visé, zoom ajouté, tremblement oui/non), `STILL` (images laissées normales), fonction `toward` (modèle : `exemples/coca-cola-millionaires/build.py`).
   - Se régler avec le studio de review : L'utilisateur entoure la cible et écrit le mouvement voulu, on l'applique tel quel.

   Sous-titres mot à mot (1-2 mots, centre), fin = abonne-toi, pas de musique sans morceau fourni. Aperçu live (`review_studio.py --live`, lien à l'utilisateur dans son Chrome), rendu seulement après son OK.
8. **Livraison** : MP4 + fiche publication en anglais (chaque plateforme) + ressource gratuite (liste de mots en anglais simple). Le stockage (Drive, autre) est à brancher sur ton propre compte : aucun outil de livraison n'est fourni.

## Règles

- **Varier les personnages d'une histoire à l'autre** : pas de roi à chaque fois (roi, sage, ministre déjà vus) ; choisir un métier ou un lieu différent (professeur, pêcheur, boulanger, enfant, voyageur…).
- On copie la mécanique, jamais le texte ni les images de ReCode Mind.
- Garder la tête jaune, le décor à traits de craie, la palette noir / or / rouge profond / brun. Varier le sujet, le décor et l'action à chaque vidéo : un format repris à l'identique rapporte de moins en moins.
- Pas de vie perso de l'utilisateur dans le contenu.
- Une leçon apprise (Flow, voix, montage) = une ligne dans `## Génération Higgsfield (validée le 2026-12-06, The Rock in the Road)

- Modèle `gpt_image_2_6`, 9:16, `quality: high`, `resolution: 1k` : 1,25 crédit par image (24 images + 3 fiches + 1 reprise = environ 35 crédits).
- D'abord 1 fiche personnage seule par perso (fond noir, plein pied, pose neutre), puis chaque scène avec la fiche en `medias` (rôle `image_references`, valeur = job_id de la fiche) + la phrase « same character as the reference image ».
- `generate_image_batch` : 8 générations en parallèle au maximum, les suivantes sont refusées (« Rate limit ») : envoyer par lots de 8 et attendre `jobs_wait`.
- Écueil : « Scene: two soldiers… then stepping around it » donne parfois une bande de 3 cases. Écrire « Single full-frame … one scene only » et décrire un seul instant.
- Les images téléchargées vont dans `videos/<slug>/images/NN.png`, fiches dans `refs/`.

## Historique` et dans la fiche de format.

## Historique

- 2026-12-06 · création · skill dédié au format 5 « sagesse noir et or » (style ReCode Mind), fiche de style dans apprendre-anglais/formats/sagesse-noir-or.md · demande de l'utilisateur : un skill nommé anglais_format_sombre pour les vidéos anglais
- 2026-12-06 · ajout · section Génération Higgsfield (GPT Image 2.6, fiches perso en références, lots de 8, piège triptyque) · première vidéo The Rock in the Road, demande de l'utilisateur de générer avec GPT Image dans Higgsfield
- 2026-12-06 · modification · montage : caméra vive qui cadre le sujet cité (démarre large, fonce en expo sur le personnage, puis pousse lentement ; travelling entre deux personnages) à la place du zoom lent centré · retour de l'utilisateur sur The Rock in the Road : « il manque les mouvements vifs de la caméra pour fixer la personne dans le texte »
- 2026-12-06 · modification · caméra : zoom léger (3-6 %, 2 s max, puis fixe) + fondu enchaîné 0,3 s, remplace la caméra vive (zoom fort + travellings) qui ne ressemblait pas aux références · retour de l'utilisateur : « c'est pas un très fort zoom, c'est léger et ça dure pas longtemps »
- 2026-12-06 · modification · caméra : ajout du tremblement amorti pendant le petit zoom (impulsion de 0,7 s puis image fixe), mesuré par corrélation de phase sur les reels de référence (pics de 1 à 3 px sur 216 px, va-et-vient) · retour de l'utilisateur : « pendant le petit zoom l'image tremble, et elle s'arrête »
- 2026-12-06 · modification · caméra : image fixe par défaut, zoom doux visible (+9 à +18 %) avec tremblement amorti seulement quand le texte parle d'une personne (13 images sur 24), à la place du mini zoom sur chaque image · retour de l'utilisateur : « parfois un zoom doux quand ça parle d'une personne, avec l'image qui shake »
- 2026-12-06 · ajout · première vidéo livrée : The Rock in the Road (87 s), rendu `npx hyperframes render` depuis herk-edit-kit/video-projects/rock-in-the-road, contrôle `verify_render.py . renders/x.mp4 --lang en` (253/253 mots), miniature 9:16 Higgsfield avec titre, liste de mots en Google Doc via `--fichier`, classement Anglais/Apprendre · demande de l'utilisateur
- 2026-12-06 · modification · règle caméra corrigée : rendu en 60 i/s (`--fps 60`, comme les reels), un glissement de zoom de 1,3 s en power3.out, oscillation lente amortie (3 Hz, 3 px) au lieu de secousses au hasard ; toujours mesurer le mouvement de la référence avant de monter (ffprobe + corrélation de phase) · retour de l'utilisateur sur The Rock in the Road
- 2026-12-07 · modification · règle « varier les personnages » (pas de roi à chaque histoire) · retour de l'utilisateur sur la 2e histoire : « toujours des rois, change un peu »
- 2026-12-07 · modification · voix par défaut = Jeff Wells (ID HWWrpkZp1tOF9N7Hko0Y, eleven_v4, stability 0,5, similarity 0,75, style 0), générée par moi via tts_elevenlabs.py (options --stability, --similarity, --style ajoutées à l'outil) · demande de l'utilisateur : « génère l'audio, j'utilise Jeff Wells, mets-le par défaut dans le skill »
- 2026-12-07 · modification · poses multiples par scène longue (33 plans pour 18 scènes) et zoom léger + tremblement sur chaque plan, calés sur les mots (tools : SHOTS dans videos/franklin-effect-hello/build.py) · retours du studio de review sur The Man Who Never Said Hello : « 3 images de la personne jaune avec des mouvements différents selon les mots » et « il manquait les zooms »
- 2026-12-07 · ajout · aperçu de The Man Who Never Said Hello validé par l'utilisateur (poses multiples + zoom sur chaque plan) ; règles ci-dessus confirmées (« c'est bien »). Rendu final et livraison reportés au lendemain · demande de l'utilisateur
- 2026-12-18 · modification · étape 7 réécrite : la caméra suit le sens du texte (zoom doux sur place par défaut, zoom rapide vers la chose dite sur le mot clé, tremblement lent rare et seulement avec un zoom rapide, images d'émotion laissées normales, aucun glissement dans une scène), remplace les règles mécaniques (zoom sur chaque plan, tremblement sur chaque zoom) ; modèle exemples/coca-cola-millionaires/build.py (`HITS`, `STILL`, `toward`) ; fiche de style mise à jour · retours de l'utilisateur sur The $19 Shares : « abus de zooms », « tremblement violent », puis studio de review r1 (zoom rapide vers $19, vers les gens, vers une autre personne, pas de zoom sur la scène des gens apeurés)

