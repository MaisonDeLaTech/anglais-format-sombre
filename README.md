# anglais_format_sombre : skill Claude Code

Fabrique des vidéos courtes 9:16 pour apprendre l'anglais, au style « conte moral » de ReCode Mind :
un héros stickman à tête jaune, des images fixes animées par une caméra (zooms fluides, avancées, reculs, petit tremblement),
une voix off en anglais simple, des sous-titres mot à mot et une morale à la fin.

## Ce qu'il y a dedans
| Dossier | Contenu |
|---|---|
| `.claude/skills/anglais_format_sombre/` | le skill (`SKILL.md`) et la fiche de style (`STYLE.md`) |
| `references/` | les analyses des vidéos de référence, dont la caméra mesurée image par image (`recode-painter-hole.md`) |
| `tools/herk_motion/` | voix ElevenLabs avec les temps mot à mot, transcription Whisper, contrôle du rendu, studio d'aperçu local |
| `exemples/coca-cola-millionaires/` | un exemple complet : script, voix, prompts image, `build.py` (montage et caméra) |
| `modele-projet/` | la base d'un projet HyperFrames : GSAP, police Inter, `hyperframes.json`, `meta.json` en 60 i/s |

## Installation
1. Copie le dossier `.claude/skills/anglais_format_sombre` dans le `.claude/skills/` de ton projet Claude Code, et le reste à la racine.
2. `pip install -r requirements.txt`. Il faut aussi Node.js (pour `npx hyperframes`) et ffmpeg.
3. Copie `.env.example` en `.env` et mets **ta propre** clé ElevenLabs. Le `.env` n'est jamais versionné.
4. Images : un générateur d'images à toi (Higgsfield, Google Flow…). Les prompts sont dans `exemples/*/prompts.md`.

## Utilisation
Dans Claude Code : `/anglais_format_sombre` suivi d'une histoire ou d'une morale. Le skill écrit le script, le fait valider,
puis prépare les prompts image, la voix, le montage et l'aperçu.

Nouveau projet : copie `modele-projet/` en `projets/<slug>/`, mets les images dans `projets/<slug>/assets/img/NN.png`,
génère la voix avec `tools/herk_motion/tts_elevenlabs.py`, adapte `exemples/coca-cola-millionaires/build.py`, puis :
```
npx hyperframes render -o renders/<slug>.mp4 --fps 60
```

Les mentions « l'utilisateur » du skill te désignent. La livraison (Drive, réseaux) n'est pas fournie : branche ton propre stockage.
