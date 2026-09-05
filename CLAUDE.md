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
3. `docs/SPEC.md` — **spécification v1** (livrable phase 2, validée J2) :
   fichiers JSON et budgets, pipeline, stack et routes du site, règles
   d'affichage. Elle prime sur `FONCTIONS.md` (amendements listés en §8).
   Annexes : `docs/DECOUPAGE.md` (mesures du découpage et des planchers,
   sortie de `pipeline/explo/decoupage_json.py`), `docs/PHASE2.md` (journal
   et décisions de la phase 2), `docs/maquette/courbes.html` (maquette
   jetable, données inventées, ne pas réutiliser).
   `docs/SOURCES.md` (provenance, sha256, écarts mesurés, livrable phase 3)
   et `docs/PHASE3.md` (journal, décisions et rapport de poids de la phase 3).
   `docs/PHASE4.md` (journal de la phase 4, recette), `docs/PHASE5.md`
   (plan de publication, répartition Claude/Max), `docs/MISE_A_JOUR.md`
   (procédure de changement de millésime).
4. `docs/FONCTIONS.md` — périmètre fonctionnel v1 et définition de l'indice
   (livrable phase 1). `docs/INDICE.md` — banc d'essai chiffré des
   définitions de l'indice, sortie de `pipeline/explo/indice_candidats.py`.
5. `docs/old/Prénoms/` — l'ancien outil (notebook `prenoms_explorer.ipynb` +
   `scripts/`). Sert de **spécification fonctionnelle**, pas de code à
   réutiliser : il ciblait l'édition 2022 du fichier, dont le format a changé.

## État du projet

- **Phase 0 (cadrage) close le 04/09/2026**, `docs/PLAN.md` validé par Max.
- **Phase 1 close le 04/09/2026**, `docs/FONCTIONS.md` validé par Max
  (jalon J1) : périmètre v1, indice, série état civil.
- **Phase 2 close le 04/09/2026**, `docs/SPEC.md` validée par Max (jalon
  J2) : JSON, budgets, stack, règles d'affichage.
- **Phase 3 close le 04/09/2026 (jalon J3)** : `pipeline/` produit
  `site/static/data/2025/` (16 357 fichiers, 56 Mo gz, 37 s), 52 tests
  verts, budgets respectés. Journal et rapport de poids : `docs/PHASE3.md` ;
  provenance et écarts mesurés : `docs/SOURCES.md`.
- **Phase 4 construite le 04/09/2026 (J4 en local)** : `site/` SvelteKit +
  D3, cinq vues (courbes, top, tendances, globale, méthode), build statique
  vérifié en preview. **Première recette de Max sur téléphone le
  05/09/2026** : sept retours traités (exemples par sexe, Entrée dans le
  champ, onglets visibles, mémoire des vues, zoom horizontal, courbes en
  trait continu seul ; « prénoms similaires » noté pour la v2), 55 tests, 16 395
  fichiers. Journal, décisions et écarts avec la spec : `docs/PHASE4.md`.
  **Jalon J5 validé par Max le 05/09/2026** (« tout est validé »).
- **Phase 5 (publier) engagée le 05/09/2026**, plan et journal
  `docs/PHASE5.md`. Décisions de Max : dépôt **public `m4xim1nus/prenoms`**,
  site **`prenoms.technoperchoir.fr`** (Cloudflare Pages, projet `prenoms`),
  nom public « Prénoms », **`noindex`**, déploiement **à chaque push sur
  `main`** par l'**intégration Git de Cloudflare Pages**, qui exécute
  `build.sh` à la racine (uv → pipeline → `npm run build`, sortie
  `site/build`) ; aucun secret. `.github/workflows/tests.yml` ne fait que
  les tests. (Révisé le 05/09/2026 : la version « Actions + wrangler » a
  été abandonnée, le tableau de bord ne permettant plus de créer un projet
  Pages vide.)
  Faits : LICENSE MIT, README, CHANGELOG 1.0.0, `_headers`, `robots.txt`,
  page 404, `docs/MISE_A_JOUR.md` (procédure annuelle), test de cohérence du
  millésime. **En attente de Max** : projet Pages connecté au dépôt et
  domaine (`docs/PHASE5.md` §3), puis premier déploiement et clôture J6.
- `pipeline/explo/` contient les scripts exploratoires des phases 1-2 (lisent
  les CSV) ; ce ne sont pas le pipeline.

## Commandes

```
cd pipeline
make data            # download (sha256 vérifié) → build → check ; ≈ 1 min
make download        # sources vers pipeline/data/raw/ (gitignoré)
make build           # Parquet → ../site/static/data/2025/ (gitignoré, ≈ 40 s)
make check           # rapport de poids gz et de nombre de fichiers, échoue si budget dépassé
make test            # pytest : unitaires + tests `donnees` sur la sortie (sautés si absente) ; -m "not lent" pour sauter le rejeu

cd site
npm install          # Node 22 ; versions épinglées dans package.json
npm run dev          # serveur de dev (les JSON de static/data/ doivent exister)
npm run check        # svelte-kit sync + svelte-check
npm test             # vitest : fonctions pures de src/lib/*.test.ts
npm run build        # → site/build/ (statique, JSON inclus), puis npm run preview
npm run format       # prettier (format:check est exigé par la CI)
```

CI : `.github/workflows/tests.yml` (tests sur push et PR ; `gh run watch`).
CD : Cloudflare Pages exécute `bash build.sh` à chaque push (suivi dans le
tableau de bord Cloudflare). `bash build.sh` rejoue la même chose en local.

Package `pipeline/prenoms_pipeline/` : `sources.py` (URL, sha256, dates
épinglés par millésime), `load.py` (Parquet niveaux FRANCE/DEP, T35 champ
FM), `indice.py`, `hashing.py` (crc32, seaux), `normalise.py`,
`departements.py` (101 noms), `build.py` (une fonction pure par famille de
fichiers, écriture département par département), `check.py` (budgets SPEC
§2), `cli.py`. Python 3.12 via uv, pandas 3, pyarrow 25.

Site `site/src/` : `lib/data/` (`millesime.ts` constantes du millésime,
`types.ts`, `index.ts` chargement avec cache, `meta.svelte.ts`) ; fonctions
pures testées `lib/{hash,normalise,casse,format,url,segments,tendances,traces}.ts` ;
`lib/navigation.ts` (garde `browser` : `url.searchParams` est interdit au
prerender) ; `lib/memoire.svelte.ts` (derniers paramètres de chaque vue,
`sessionStorage`, lus par les onglets) ; `lib/components/` (`Courbes`, `Legende`, `Phrase`, `InfoBulle`,
`ChampPrenom`, `Segment`, `SelecteurZone`, `SelecteurAnnee`, `Selecteurs`,
`EnTetePopularite`, `PanneauGlobal`, `Onglets`, `Bandeau`) ; `routes/`
(`/`, `/top`, `/tendances`, `/global`, `/methode`, toutes prérendues, état
dans l'URL). Svelte 5 runes partout, D3 déclaratif (pas de `d3-selection`).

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
- **Phase 2 (04/09/2026, détail `docs/SPEC.md`)** : séries par hash crc32
  (256 seaux national, 32 par département), encodage dense 126 cases avec
  `null` pour « absent », indice embarqué ; fichiers « année » par (zone,
  année), tendances jointes dans le navigateur avec plancher aux deux années
  (20 puis 50 en France, 10 puis 20 en département) ; index par première
  lettre construit depuis le fichier national ; mesure affichée
  « Popularité » avec une phrase en clair ; « absent » remplace « < 3 » ;
  casse capitalisée ; 8 prénoms max ; listes 20/50/200 (10/20/100 en
  département) ; identifiants métier en français, techniques en anglais ;
  JSON non versionnés, police auto-hébergée, aucune requête tierce.
- **Recette du 05/09/2026 (détail `docs/PHASE4.md` §4-5)** : les onglets
  ramènent chaque vue telle qu'on l'a quittée (mémoire de session, hors URL
  partagée) ; zoom horizontal du graphe en état local, jamais dans l'URL ;
  **courbe = un seul trait continu par série, aucun codage sous 20
  naissances** (la mention « effectif faible » ne vit que dans l'info-bulle),
  absences = barre pleine sur la ligne « absent », aucun pointillé sauf la
  série de l'autre sexe ; propositions du champ classées par l'effectif du
  sexe choisi ; Entrée ajoute la première. Recette automatisée avec le Chromium de
  `~/.cache/ms-playwright` et `playwright-core` installé hors projet
  (Playwright n'est pas une dépendance du site).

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
- Le prénom `NA` existe : `keep_default_na=False` dans tout `read_csv`.
- La liste Insee (`prenoms-2025-liste`) contient 172 k prénoms dont 135 k
  couples sans aucune série annuelle : inutilisable comme index.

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
Identifiants métier en français (`prenom`, `sexe`, `annee`, `valeur`,
`rang`, `indice`, `dpt`), code technique en anglais (tranché en spec).
