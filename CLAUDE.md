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

## Workflow & docs

Trois fichiers à la racine se partagent le suivi du projet, sans
recouvrement (même format que CanoPaname) :

| Fichier | Rôle | Quand l'éditer |
|---|---|---|
| `ROADMAP.md` | Plan opérationnel vivant : *Cycle en cours* (détaillé, item par item), *Prochains cycles* (noms, scope dégradé), *Cycles livrés* (3-5 lignes chacun), *Historique pré-1.0* (figé). | À chaque rotation de cycle, et quand le détail d'un prochain cycle se précise. |
| `BACKLOG.md` | File d'attente non ordonnée des retours, idées et bugs. 1 ligne = 1 item, format `- [TAG] description (origine, date)`. | Append-only en cours de session. Tri en lot au début d'un cycle. |
| `CHANGELOG.md` | Vérité release immuable (Keep a Changelog, SemVer, tags `v*`). | À chaque tag, et là **seulement**. |

**Naming** : les cycles portent un codename court (*Jumeaux*), jamais un
numéro SemVer ; la version se choisit au tag, d'après ce qui a réellement
shippé. **Tags BACKLOG** : `[ ]` à trier, `[→Codename]` rangé dans un
cycle, `[creuser]` mérite réflexion avant arbitrage, `[refusé]` tranché
négatif (on garde la trace pour ne pas re-débattre). Origines : `user:moi`,
`user:F&F`, `claude`, `gh#N`.

**Rotation d'un cycle** (quand Max dit « ferme le cycle X ») :
1. Compresser le bloc *Cycle en cours* de `ROADMAP.md` en 3-5 lignes et le
   pousser en tête de *Cycles livrés* avec date et version.
2. Vérifier que `CHANGELOG.md` a l'entrée `[X.Y.Z]` détaillée, poser le tag.
3. Promouvoir le cycle suivant en *Cycle en cours* et le détailler depuis les
   items `[→Codename]` du `BACKLOG.md` ; retirer du backlog les items livrés.

Tout retour capté en session va d'abord dans `BACKLOG.md` (tag `[ ]`), pas
dans `ROADMAP.md` : c'est la rotation qui promeut. Un cycle qui touche à
une formule (indice, similarité) commence par un **banc d'essai chiffré sur
données réelles** et un livrable court validé par Max avant tout code
(modèle : `docs/INDICE.md` → `docs/FONCTIONS.md`).

## Documents de référence (ordre d'autorité)

1. Les réponses de Max en session — toujours prioritaires.
2. `ROADMAP.md` (cycle en cours), `BACKLOG.md`, `CHANGELOG.md` — voir
   ci-dessus.
3. `docs/PLAN.md` — cadrage figé à la v1 : vision, décisions, règles dures,
   inventaire de l'ancien outil (annexe A), fiche des données Insee 2025
   (annexe B). Ses sections phases, jalons et questions ouvertes sont
   closes ; l'historique vit dans `ROADMAP.md`.
4. `docs/SPEC.md` — **spécification v1** (validée J2) : fichiers JSON et
   budgets, pipeline, stack et routes du site, règles d'affichage. Elle
   prime sur `FONCTIONS.md` (amendements listés en §8). Les écarts entre la
   spec et ce qui a été construit sont listés dans `docs/archive/PHASE4.md`
   §5. Annexes : `docs/DECOUPAGE.md` (mesures du découpage et des
   planchers, sortie de `pipeline/explo/decoupage_json.py`),
   `docs/maquette/courbes.html` (maquette jetable, données inventées, ne
   pas réutiliser). `docs/SOURCES.md` (provenance, sha256, écarts
   mesurés), `docs/MISE_A_JOUR.md` (procédure de changement de millésime).
5. `docs/FONCTIONS.md` — périmètre fonctionnel v1 et définition de
   l'indice. `docs/INDICE.md` — banc d'essai chiffré des définitions de
   l'indice, sortie de `pipeline/explo/indice_candidats.py`.
   `docs/JUMEAUX.md` — banc d'essai chiffré des définitions de « prénoms
   jumeaux » (cycle Jumeaux), sortie de
   `pipeline/explo/jumeaux_candidats.py`, décisions de Max en §4.
   `docs/GRAPHIES.md` — banc d'essai chiffré des clés de regroupement des
   graphies d'un même prénom (cycle Graphies), sortie de
   `pipeline/explo/graphies_candidats.py`, questions à Max en §4.
   `docs/CHOIX.md` — banc d'essai et définitions de la vue Idées (cycle
   Aide au choix), sortie de `pipeline/explo/choix_candidats.py`.
   `docs/CARTE.md` — banc d'essai et définitions de la carte d'identité
   (cycle Carte d'identité), sortie de `pipeline/explo/carte_candidats.py` ;
   §3 : pourquoi ni origine des porteurs, ni classe sociale, ni filtre par
   origine du mot (citation du Wiktionnaire seulement).
6. `docs/archive/PHASE2.md` à `PHASE5.md` — journaux des phases de la v1,
   figés (décisions datées, recettes, rapports de poids). À consulter pour
   le « pourquoi » d'une décision, pas pour l'état du projet.
7. `docs/old/Prénoms/` — l'ancien outil (notebook `prenoms_explorer.ipynb`
   + `scripts/`). Sert de **spécification fonctionnelle**, pas de code à
   réutiliser : il ciblait l'édition 2022 du fichier, dont le format a changé.

## État du projet

- **v1.4.0 poussée le 30/11/2026** (cycle Aide au choix ; cycle Graphies : v1.2.0, v1.3.0,
  v1.3.1) ; v1.1.0 le 07/09/2026, v1 `1.0.0` le 05/09/2026, sur
  <https://prenoms.technoperchoir.fr> : dépôt public `m4xim1nus/prenoms`,
  Cloudflare Pages exécute `build.sh` (uv → pipeline → `npm run build`) à
  chaque push sur `main`, GitHub Actions ne fait que les tests. 16 997 JSON
  (62 Mo gz) ; 121 tests pytest, 108 tests vitest. Le détail des
  phases 0-5 (04-05/09/2026) est dans `ROADMAP.md` *Historique pré-1.0*,
  celui des cycles Jumeaux (06-07/09/2026), Graphies et Aide au choix
  (30/11/2026) dans *Cycles livrés*.
- **Cycle en cours : Carte d'identité** (ouvert le 01/12/2026, `ROADMAP.md`,
  cadrage `docs/CARTE.md`) : panneau « Carte d'identité » dans Courbes
  (`c=`), `carte/{sexe}.json`, profil « en décollage » dans Idées, part du
  top 10 et prénoms nouveaux dans Globale ; étapes 1 à 4 faites et
  poussées sur `main` le 01/12/2026, **sans** CHANGELOG ni tag : reste la
  recette de Max. Cycle Aide au choix fermé le 01/12/2026 (`1.4.0`).
- `pipeline/explo/` contient les scripts exploratoires : phases 1-2 (lisent
  les CSV), cycles Jumeaux, Graphies, Aide au choix et Carte d'identité
  (`jumeaux_candidats.py`, `graphies_candidats.py`, `choix_candidats.py`,
  `carte_candidats.py`, lisent le Parquet ; `origines_wiktionnaire.py`
  télécharge l'instantané du Wiktionnaire) ; ce ne sont pas le pipeline.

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
`departements.py` (101 noms), `graphies.py` (clés K2/K3, libellés,
noms par sexe, fusion des familles, `docs/GRAPHIES.md`), `choix.py` (catalogue
de la vue Idées, `docs/CHOIX.md`), `carte.py` (cartes d'identité,
`docs/CARTE.md`), `origines.py` (citations du Wiktionnaire, lues dans
`pipeline/sources/origines.csv`, versionné, CC BY-SA 4.0), `jumeaux.py` (voisins « même courbe » et
« même rythme », toutes paires numpy, `docs/JUMEAUX.md` §5), `build.py` (une
fonction pure par famille de fichiers, écriture département par
département), `check.py` (budgets SPEC §2), `cli.py`. Python 3.12 via uv,
numpy, pandas 3, pyarrow 25.

Site `site/src/` : `lib/data/` (`millesime.ts` constantes du millésime,
`types.ts`, `index.ts` chargement avec cache, `meta.svelte.ts`) ; fonctions
pures testées `lib/{hash,normalise,casse,format,url,segments,tendances,traces,jumeaux,departements,graphies,idees,carte}.ts` ;
`lib/navigation.ts` (garde `browser` : `url.searchParams` est interdit au
prerender) ; `lib/memoire.svelte.ts` (derniers paramètres de chaque vue,
`sessionStorage`, lus par les onglets) ; `lib/components/` (`Courbes`, `Legende`, `Phrase`, `InfoBulle`,
`PanneauGraphies`, `PanneauCarte`, `ChampPrenom`, `Segment`, `SelecteurZone`, `SelecteurAnnee`, `Selecteurs`,
`EnTetePopularite`, `PanneauGlobal`, `GrapheVoisins`, `ListeVoisins`, `MiniCourbe`,
`Onglets` (barre en ligne sur grand écran, bouton de menu sur téléphone),
`Bandeau`) ; `lib/jumeaux.ts` (sexe dominant, voisins à dessiner) ;
`routes/` (`/`, `/top`, `/tendances`, `/global`, `/similaires`, `/idees`, `/methode`,
toutes prérendues, état dans l'URL). Svelte 5 runes partout, D3 déclaratif (pas de `d3-selection`).

## Décisions figées (détail et justifications dans docs/PLAN.md §3)

- Site **statique + JS**, JSON précalculés et budgétés en poids, pas de
  backend, pas de tracking, rien de lourd côté navigateur (pas de DuckDB-WASM).
- Front **SvelteKit (adapter-static) + D3**, aligné sur le projet Bouclage
  (`/home/max/dev/civique/bouclage`, même structure `docs/` + `pipeline/` + `site/`).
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
- **Graphies (Max, 30/11/2026, détail `docs/GRAPHIES.md`)** : les graphies
  qui ne diffèrent que par les accents ou la ponctuation (K2) sont
  fusionnées partout dès la lecture (artefact de la source en 2010-2012) ;
  un « prénom » des JSON est une famille K2, nommée par sa graphie la plus
  donnée depuis 2012 ; la popularité se calcule sur les familles (`N`
  compté en familles, « F2 partout »). Regroupement plus large K3 (« se
  prononce pareil » : h, y → i, lettres doublées, ph → f, c dur → k, au →
  o, e final muet ; règles affinées par Max, `docs/GRAPHIES.md` §6) au choix, national seulement
  (`graphies/nat/{seau}.json`).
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
- **Recette du 05/09/2026 (détail `docs/archive/PHASE4.md` §4-5)** : les onglets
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

- **Ne pas trancher à la place de Max** les questions ouvertes d'un cycle
  (listées dans `ROADMAP.md`) ; les lui poser par petits lots, avec formule,
  lecture et effets chiffrés sur données réelles.
- Chaque cycle a un livrable court validé par Max avant le code ; Max
  recette sur son téléphone avant le tag.
- Toujours choisir la simplicité quand un arbitrage simplicité ↔ scale se
  présente.
- `docs/old/Prénoms/data/` (79 Mo de CSV 2022) n'est pas versionné.

## Langue

Tout en français (docs, UI, commentaires, commits), diacritiques compris.
Identifiants métier en français (`prenom`, `sexe`, `annee`, `valeur`,
`rang`, `indice`, `dpt`), code technique en anglais (tranché en spec).
