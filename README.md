# Yo-kai Watch 4++ — traduction française complète

Traduction française à 100 % de **Yo-kai Watch 4++** (version japonaise, mise à jour v917504, ID `010086C00AF7C800`).

- Base : le **Patch Fr de Yo-net Watch** (Comy-mfc), qui traduisait l'interface, les noms et une partie des dialogues.
- Complétée à 100 % par **@ray.kld** : histoire, scènes annexes, quêtes, dialogues de carte, Encyclo-kai,
  application des âmes, Blasters, Tournois Sumo, etc. (34 537 lignes, 0 ligne japonaise restante).

## Télécharger et installer

Les fichiers prêts à l'emploi sont dans les **Releases** :

| Version | Fichier | Où l'installer |
|---|---|---|
| Portage natif (YW4 Recomp) | `YW4-FR-natif.zip` | extraire `romfs` dans `<jeu>\mods\contents\` |
| Émulateur (Ryujinx et dérivés) | `YW4-FR-emulateur.zip` | copier `YW4-FR` dans le dossier des mods du jeu : `<émulateur>\mods\contents\010086C00AF7C800\` |
| Switch (Atmosphère) | `YW4-FR-switch.zip` | copier `atmosphere` à la racine de la carte SD |

Il faut votre propre copie du jeu japonais. Aucun fichier du jeu n'est fourni ici.

## Contenu du dépôt

- `traduction_manuelle/*.json` : toutes nos traductions (phrase japonaise → français).
- `travail/brouillons/*.txt` : les brouillons de saisie, scène par scène.
- `corpus_fr.py` : construit les fichiers texte du jeu à partir de vos propres fichiers extraits.
- `travail/*.py` : outils (afficher une scène, chercher un terme, statistiques, audit de l'anglais restant,
  `g4tx_bc7.py` pour modifier les textures BC7 de la Switch).
- `ETAT_REPRISE.txt` : journal détaillé du projet et glossaire des noms.

## Reconstruire soi-même

1. Extraire `text_jp.cpk`, `text_all.cpk` et `text.cpk` de votre jeu dans `travail/corpus/` (outil : YACpkTool).
2. `python -X utf8 corpus_fr.py index` puis `python -X utf8 corpus_fr.py build`.

Les chemins de certains scripts pointent vers l'installation de l'auteur : à adapter.

## Limites connues

- Les paroles de la chanson du générique ne sont pas traduites (droits d'auteur).
- Le menu de sauvegarde en anglais (« Diary ») appartient au portage YW4 Recomp, pas au jeu.
- Certains textes français plus longs que l'original peuvent déborder : signalez-les dans les Issues.

## Crédits

- Patch Fr de base : **Yo-net Watch** / **Comy-mfc**.
- Traduction complète : **@ray.kld**.
- Yo-kai Watch est une marque de LEVEL-5. Projet de fans non officiel, sans but commercial.

## Note technique importante

Le jeu ne lit un fichier modifié que si `data/cpk_list.cfg.bin` le marque comme « hors archive ».
La liste du patch de l'équipe ne libère que ses propres fichiers : `travail/cpk_liste.py --corriger` libère aussi
les nôtres (sinon les chapitres 5 à 11 restent en japonais en jeu). Les zips de la Release v1.1 sont corrigés.

## Version 1.2 : textes adaptés à l'écran

Une analyse complète du texte affiché par le jeu a été faite avec la police du jeu elle-même
(largeur de chaque lettre en pixels) :

- **Dialogues** : chaque réplique tient dans la bulle (2 lignes) — 757 répliques réécrites plus courtes,
  1 351 recoupées.
- **Menus** : profils de l'appli des âmes, objets, compétences, aide, quêtes, surnoms, titres… raccourcis
  pour tenir dans leur cadre.
- **Typographie** : « … » remplacé par « ... » (le jeu dessinait les points au milieu de la ligne),
  ponctuation japonaise restante retirée, lettres absentes de la police (ō, ū) remplacées par ô, û.
- **Correctif** : chaque texte figurait deux fois dans `cpk_list.cfg.bin` (archives `text_jp` et `text_all`) ;
  les deux entrées sont maintenant libérées, sinon le jeu affichait encore du japonais.

Outils : `travail/analyse_mod.py` (analyse générale), `travail/largeur_outils.py` (largeur et recoupage),
`travail/verifier_largeurs.py` (contrôle final), `travail/construire_versions.py` (zips).
Menu de sauvegarde « Journal » du portage natif : `travail/traduire_diary.py` (à appliquer au code de YW4 Recomp,
puis recompiler).
