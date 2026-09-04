# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Le projet

**Prénoms** — petit site web statique qui met en ligne l'explorateur de
prénoms que Max avait construit en local (notebook + pandas, 2024) sur le
fichier des prénoms de l'Insee : courbes d'évolution d'une liste de prénoms
(naissances ou indice de popularité, échelle log), top d'une année, prénoms en
tendance entre deux années, vue globale — France entière ou par département.
Audience : Max, famille et amis. Projet solo, sans deadline serrée, MIT.

Ce que le site n'est pas : un générateur ou un dictionnaire de prénoms, un
service avec comptes. Il **montre des séries Insee, joliment et vite**.

## Documents de référence (ordre d'autorité)

1. Les réponses de Max en session — toujours prioritaires.
2. `docs/PLAN.md` — cadrage, décisions proposées, phases, questions ouvertes,
   inventaire de l'ancien outil (annexe A), fiche des données Insee 2025
   (annexe B). **Lire en premier.**
3. `docs/FONCTIONS.md` — périmètre fonctionnel v1 et définition de l'indice
   (livrable phase 1). `docs/INDICE.md` — banc d'essai chiffré des
   définitions de l'indice, sortie de `pipeline/explo/indice_candidats.py`.
4. `docs/old/Prénoms/` — l'ancien outil (notebook `prenoms_explorer.ipynb` +
   `scripts/`). Sert de **spécification fonctionnelle**, pas de code à
   réutiliser : il ciblait l'édition 2022 du fichier, dont le format a changé.

## État du projet

- **Phase 0 (cadrage) close le 04/09/2026**, `docs/PLAN.md` validé par Max.
- **Phase 1 close le 04/09/2026**, `docs/FONCTIONS.md` validé par Max
  (jalon J1) : périmètre v1, indice, série état civil.
- **Phase courante : Phase 2 — concevoir** (`docs/PLAN.md` §5) : modèle de
  données et découpage des JSON, squelette SvelteKit, maquette, comportement
  sous le seuil. Livrable : `docs/SPEC.md` courte, validée par Max avant tout
  code applicatif.
- Aucun code applicatif encore. `pipeline/explo/` contient seulement le
  script exploratoire de l'indice (pandas, lit les CSV Insee passés en
  argument). `pipeline/` (Python) et `site/` (SvelteKit + D3) se remplissent
  en phases 3-4, **après** validation de `docs/SPEC.md`. Pipeline d'abord,
  UI ensuite.
- Commandes de build/test : à documenter ici dès qu'elles existeront.

## Décisions figées (détail et justifications dans docs/PLAN.md §3)

- Site **statique + JS**, JSON précalculés et budgétés en poids, pas de
  backend, pas de tracking, rien de lourd côté navigateur (pas de DuckDB-WASM).
- Front **SvelteKit (adapter-static) + D3**, aligné sur le projet Bouclage
  (`/home/max/dev/bouclage`, même structure `docs/` + `pipeline/` + `site/`).
- Pipeline **Python** lisant le **Parquet Insee** comme source unique,
  paramétré par millésime (édition 2025 = naissances 1900-2025).
- **Mobile-first honnête** : l'usage typique est sur téléphone.
- Périmètre géographique v1 : **France entière + département**, pas de région.
- Sous le seuil de diffusion (piste Max, à concrétiser en phase 2) : point à 0
  sur la courbe, légende « < 3 » à la place du 0.
- **Indice de popularité = « moyenne par prénom »** (Max, 04/09/2026) :
  `indice = part × N`, `part` = effectif du prénom ÷ somme des effectifs du
  fichier, `N` = nombre de prénoms distincts diffusés, les deux pour le sexe,
  l'année **et la zone**. Lecture « 100 = cent fois le prénom moyen de
  l'année » (du département, si département). Par sexe des deux côtés,
  aucune estimation des prénoms rares ; un indice départemental ne se compare
  pas au national. Détail `docs/FONCTIONS.md` §3.
- **Série de l'état civil (Insee T35)** : information de couverture
  seulement, jamais en dénominateur (le fichier couvre 49 % des naissances de
  1901, ≈ 100 % après 1946).
- Déploiement **Cloudflare Pages** (limite : 20 000 fichiers par déploiement,
  donc les JSON sont shardés, jamais un fichier par prénom).

## Faits sur les données à ne pas oublier (détail PLAN annexe B)

- Édition 2025 : colonnes `sexe;prenom;periode;[dpt];valeur;rang`. Les
  effectifs sont **arrondis au multiple de 5** (minimum 5), seuil de diffusion
  3 ; `rang` est calculé sur les effectifs non arrondis.
- Plus de `_PRENOMS_RARES`, plus d'année `XXXX`, plus de département `XX` :
  le nettoyage de l'ancien `data_cleaning.py` est obsolète, et l'ancien
  dénominateur de l'indice de popularité (qui estimait les prénoms rares)
  doit être redéfini (PLAN §7).
- Codes département en **chaînes** (`01`, `2A`, `2B`, `971`…), jamais en
  entiers. Géographie actuelle appliquée rétroactivement, Mayotte dès 2012.
- Une absence dans le fichier signifie « moins de 3 », pas zéro.

## Règles dures (PLAN §4)

1. Aucune valeur affichée sans millésime et sans mention de l'arrondi.
2. Pas de fausse précision : variations et indices grisés ou masqués sous un
   plancher d'effectif documenté.
3. Pipeline reproductible de l'URL Insee aux JSON, millésime épinglé,
   `docs/SOURCES.md` à jour.
4. Tests pipeline : tops cohérents avec `rang`, sommes nat ≈ dpt (écart
   documenté), index d'autocomplétion sans orphelin, budgets de poids.
5. Attribution Insee + Licence Ouverte 2.0 visibles.

## Méthode de travail

- **Ne pas trancher à la place de Max** les questions ouvertes de
  `docs/PLAN.md` §7 ; les lui poser par petits lots.
- Chaque phase a un livrable court validé par Max avant la suivante.
- Toujours choisir la simplicité quand un arbitrage simplicité ↔ scale se
  présente.
- `docs/old/Prénoms/data/` (79 Mo de CSV 2022) n'est pas versionné.

## Langue

Tout en français (docs, UI, commentaires, commits), diacritiques compris.
Identifiants métier en français (`prenom`, `naissances`, `indice`), code
technique en anglais — à confirmer en spec.
