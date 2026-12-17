# Format 5 : Sagesse noir et or (modèle ReCode Mind)

10 reels de @recode_mind_ analysés le 2026-12-06 (fiche : `references/viral-library/recode-mind.md`). Histoire ou vérité de vie racontée en images fixes animées, une voix off calme, une morale à la fin. Pas de dialogue entre persos : tout passe par la voix off et les images.

## Les 3 sous-types (même visuel)

| Sous-type | Durée | Exemple | Mécanique |
|---|---|---|---|
| **Conte moral** | 58-80 s | les 99 pièces d'or, la moto du riche, les deux graines, 100 $ du père | personnage + situation + piège ou expérience + retournement + morale |
| **Liste miroir** | 30-37 s | « celui qui est marié veut être seul… » | une phrase à deux moitiés qui s'opposent, 8 fois, puis « personne n'a tout » |
| **Loi / métaphore** | 30-45 s | loi de la perspective (insecte / lion), parfum vs poisson | une image qui prouve une règle, puis « arrête de… fais plutôt… » |

Pour la chaîne Learn English : conte moral en priorité (> 60 s), la liste miroir en version courte, doublée d'un 2e passage ou du quiz de fin pour dépasser 60 s.

## Le visuel (à garder tel quel)

- 9:16, fond noir.
- Décor en traits blancs fins comme à la craie (arcades, colonnes, ferme, grille au sol). Les objets importants sont en couleur et en volume : or, tapis rouge, terre brune, eau bleue lumineuse.
- Des scènes de nuit ou à lumière chaude (lampe, lanterne, lune), très contrastées. Variante : tout en noir et blanc avec le héros seul en jaune.
- Héros = stickman émoji : tête ronde lisse jaune, sans nez, yeux et sourcils très expressifs, mains et pieds jaunes. Les autres personnages ont la tête blanche ou sont des silhouettes grises.
- Détail de rôle par le vêtement : pauvre = bandeau et tunique rapiécée ; fermier = chapeau de paille et salopette ; roi = couronne et hermine ; sage = barbe, chapeau vert, rubis.
- Bulles de pensée avec la chose rêvée dedans (mariage, scène, horloge, portefeuille).
- Symboles de réaction : « ? », notes de musique, traits de surprise.
- Sous-titres mot à mot, 1 à 2 mots au centre, petits, blancs.
- Rythme : un changement d'image toutes les 2 à 4 s dans les contes. Les plans sont des images fixes avec léger zoom ou mouvement de caméra.
- Un détail visuel qui prouve la phrase (fleuve d'eau sur la graine 1, racines visibles sous la graine 2, 99 pièces en piles de 10 avec une pile incomplète).

## La façon de raconter

- Voix off posée, mots simples, phrases de 6 à 12 mots, au passé. Idéal pour l'anglais appris : vocabulaire A2-B1.
- Hook (0-3 s) : un fait concret ou une observation qui crée la question. Exemples : « The king noticed that one of his servants was always happy. » / « A father gave his son $100. » / « If you spend a day in a fish market… ». Jamais « today I will tell you ».
- Un enjeu simple en 10 s : un contraste (pauvre heureux, roi triste) ou une expérience (pari, test).
- Le mécanisme se joue en images, pas en explication (pièces comptées deux fois, boys qui jettent l'argent).
- Chute en une phrase citable : « He's just joined the 99 club. » / « There's always another hundredth coin. »
- Le tournant vers le spectateur : « And we make the exact same mistake in our own lives. » puis 2 à 3 exemples du quotidien.
- Dernière phrase = conseil direct, adressé : « remember one thing » / « stop looking at other people's lives ». Pas de CTA lourd.

## Structure type du conte moral (65-80 s)

| Temps | Partie |
|---|---|
| 0-10 s | Hook : un personnage, un contraste ou une règle |
| 10-25 s | Mise en place : qui, quoi, l'expérience ou le piège |
| 25-50 s | Développement : le personnage réagit, ça dérape |
| 50-60 s | Retournement : le résultat opposé à ce qu'on attendait |
| 60-72 s | Morale généralisée (« nous aussi ») |
| 72-80 s | Phrase finale + abonne-toi |

## Production

1. Le script (anglais simple) est validé par l'utilisateur avant toute génération.
2. Une fiche personnage verrouillée (tête jaune lisse, vêtements) est rejointe à chaque prompt d'image. Décrire les persos visuellement, jamais par prénom.
3. Un prompt image par plan (voir bloc ci-dessous), à copier dans son Flow. Pas d'API payante.
4. Voix off ElevenLabs (voix Liam ou autre voix posée), sous-titres mot à mot, montage HyperFrames. Caméra qui suit le sens du texte : zoom doux sur place par défaut, zoom rapide vers la chose dite sur le mot clé, tremblement lent rare et seulement avec un zoom rapide, certaines images laissées normales (détail : étape 7 de `/anglais_format_sombre`).

### Bloc de style à coller dans chaque prompt image

```
Vertical 9:16 illustration, pure black background. Architecture and set drawn only as thin white chalk-like line art, key props fully colored and shaded in rich gold, deep red and warm brown. Characters are simple emoji-style stickmen: smooth round yellow head, no nose, expressive eyes and eyebrows, thick clean outlines, soft cartoon shading, yellow hands and feet. Dark cinematic mood, warm glow from a single light source (lantern, moon, gold), high contrast. Scene: [SCÈNE]. Character: [FICHE PERSO].
```

Variante noir et blanc : même bloc, mais décor et figurants en niveaux de gris, héros seul en jaune.

## Idées d'histoires dans le même moule (anglais simple)

- Le seau percé, la tasse de thé pleine (apprendre), le roi qui cache un diamant, deux loups, le marchand de ballons…
- Toujours : un personnage, un objet, une règle cachée, un retournement, une morale d'une phrase.
