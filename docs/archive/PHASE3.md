# Phase 3 — Récolter : plan de travail et journal

> **Archivé le 06/09/2026** : journal de phase figé à la clôture de la v1.
> Le suivi vivant est dans `ROADMAP.md`, `BACKLOG.md` et `CHANGELOG.md` à la
> racine.

> Plan de la phase 3 (adopté par Max le 04/09/2026) **et journal
> d'avancement**. Même rôle que `docs/archive/PHASE2.md` : Max fait `/clear` entre
> les étapes, ce fichier est la mémoire de la phase.

## 1. Contexte

- Rattachement : `docs/PLAN.md` §5 « Phase 3 — Récolter », jalon **J3** ;
  commande de travail : `docs/SPEC.md` §2 (fichiers, budgets), §3
  (pipeline, tests), §6 (squelette).
- Critère de sortie : `make data` produit `site/static/data/2025/`, tests
  verts, budgets de poids et de nombre de fichiers respectés.
- Le projet Bouclage n'avait encore aucun pipeline : rien à copier, les
  conventions sont celles de la spec et des scripts `pipeline/explo/`.

## 2. Décisions de la phase (Max, 04/09/2026)

| Sujet | Décision |
|---|---|
| Série de l'état civil (T35) | **Champ `FM` seul** (métropole, continu 1901-2024, cohérent avec `INDICE.md`) ; la surestimation ≈ 4 % de la couverture après 1994 est documentée (`SOURCES.md`, page méthode) |
| Sommes nat ≈ dpt (PLAN §4.4) | L'écart n'est pas « aux arrondis près » (seuil de 3 par département) : test sur le **ratio dpt/nat par (sexe, année) dans [0,70 ; 1,00]**, mesuré 0,73-0,98 |

Prises en planification (simplicité) : téléchargement en stdlib ; noms des
départements codés en dur (`departements.py`) ; sortie déterministe (aucune
date d'exécution dans les JSON, test de rejeu) ; poids mesuré en gzip 6 ;
séries départementales : les 32 seaux de chaque département existent, même
vides (`{}`), pour éviter tout 404 côté site.

## 3. Étapes

| # | Étape | État |
|---|---|---|
| 1 | Squelette : `pyproject.toml` (uv, Python 3.12), `Makefile`, `cli.py` | ✅ 04/09/2026 |
| 2 | `sources.py` (Parquet + T35 épinglés, sha256), `make download`, `docs/SOURCES.md` | ✅ 04/09/2026 |
| 3 | Briques pures + tests unitaires : `hashing`, `normalise`, `indice`, `load`, `departements` | ✅ 04/09/2026 |
| 4 | `build.py` : séries nat/dpt, années, index, global, meta | ✅ 04/09/2026 |
| 5 | `check.py`, `make data` complet, rapport de poids (§5) | ✅ 04/09/2026 |
| 6 | `tests/test_sortie.py` sur la sortie réelle, `make test` vert | ✅ 04/09/2026 |
| 7 | Clôture : `SOURCES.md`, `CLAUDE.md`, `PLAN.md` (J3), commit | ✅ 04/09/2026 (commit sur demande de Max) |

## 4. Journal

### 04/09/2026 — phase menée d'un trait
Planification en lecture seule : Parquet téléchargé et inspecté (trois
niveaux `FRANCE`/`REG`/`DEP`, `periode` en chaîne, identique au CSV
national), écart nat/dpt mesuré (0,73 chez les filles récentes), deux champs
dans T35. Deux questions posées à Max (§2), puis exécution des sept étapes.

Résultat : **16 357 fichiers** (spec : 16 358 ; la lettre `_` de l'index
n'est jamais produite), 56 Mo gz, 350 Mo bruts, **build en 37 s**, `check`
en 14 s, **52 tests** (33 unitaires, 19 sur la sortie dont le rejeu
déterministe) en 58 s.

Écarts avec la spec, tous mineurs : le point de contrôle GABRIEL 2025 Paris
vaut 17,82 (la spec disait 17,8, arrondi) ; `meta.json` porte en plus
`arrondi`, `etat_civil.champ` et `planchers.annees_nat` ; les fichiers
« année » départementaux n'existent que pour les (dpt, année) présentes
(Mayotte 2012-2025).

**Jalon J3 atteint.** Prochaine action : phase 4, v0 « une courbe qui
marche » (`docs/PLAN.md` §5, `docs/SPEC.md` §4) : `site/` SvelteKit
adapter-static + D3, `loadSerie` sur `series/nat/{seau}.json`, `hash.ts` et
`normalise.ts` testés sur les vecteurs de la spec.

## 5. Rapport de poids (`make check`, 04/09/2026)

| famille | fichiers | médiane ko | max ko | budget ko | total ko | pire fichier | état |
|---|---|---|---|---|---|---|---|
| meta.json | 1 | 1.3 | 1.3 | 10 | 1.3 | meta.json | ok |
| series/nat | 256 | 16.7 | 24.2 | 35 | 4281.4 | series/nat/7c.json | ok |
| series/dpt | 3232 | 5.5 | 27.2 | 40 | 20682.0 | series/dpt/75/1f.json | ok |
| annees/nat | 126 | 10.3 | 28.2 | 35 | 1624.8 | annees/nat/2014.json | ok |
| annees/dpt | 12614 | 1.8 | 14.4 | 20 | 29095.2 | annees/dpt/75/2011.json | ok |
| index | 26 | 7.1 | 26.5 | 35 | 222.6 | index/m.json | ok |
| global/nat | 1 | 3.3 | 3.3 | 5 | 3.3 | global/nat.json | ok |
| global/dpt | 101 | 1.4 | 1.6 | 5 | 138.7 | global/dpt/59.json | ok |
| TOTAL | 16357 |  |  | ≤ 18000 fichiers | 56049.3 |  | ok |
| requête : courbe de 3 prénoms (3 seaux nat) |  |  | 72.6 | 105 |  |  | ok |
| requête : courbe de 3 prénoms en département |  |  | 81.5 | 120 |  |  | ok |
| requête : top (1 fichier année) |  |  | 28.2 | 35 |  |  | ok |
| requête : tendances (2 fichiers année nat) |  |  | 56.4 | 70 |  |  | ok |
| requête : tendances en département |  |  | 28.8 | 40 |  |  | ok |
| requête : première frappe (1 fichier index) |  |  | 26.5 | 35 |  |  | ok |
| requête : vue globale |  |  | 3.3 | 5 |  |  | ok |
