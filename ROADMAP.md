# Roadmap

Site perso, pas de calendrier engageant. Ce document est le **plan
opérationnel** : le cycle en cours en détail, les prochains cycles en une
ligne, les cycles livrés en résumé. La vérité release est dans
`CHANGELOG.md`, les idées non planifiées dans `BACKLOG.md`. Process décrit
dans `CLAUDE.md` (section *Workflow & docs*).

## Cycle en cours

Aucun cycle ouvert depuis le tag `v1.1.0` (07/09/2026). Le prochain cycle
se nomme au tri en lot du `BACKLOG.md` (items `[ ]` et `[creuser]`).

## Prochains cycles

Aucun cycle nommé. Candidats en `[creuser]` dans `BACKLOG.md` : régions,
carte par département d'un prénom, export PNG, variantes orthographiques
comparées, fenêtre de zoom dans l'URL partagée.

## Cycles livrés

### Jumeaux — `1.1.0` (2026-09-07)

Cinquième vue **Similaires** : pour un prénom, deux listes de huit voisins
du même sexe, « même courbe » et « même rythme », France entière, définies
sur banc d'essai chiffré (`docs/JUMEAUX.md`) et précalculées par le
pipeline (`jumeaux/nat/{seau}.json`, 16 613 JSON). Menu en haut sur
téléphone, barre d'onglets inversée, zoom qui garde 2025, Global en
linéaire avec bulle d'année, sélecteur de zone remis dans l'ordre. Hors
scope, renvoyé au backlog `[creuser]` : entrée multiple, voisins
départementaux. Détails dans `CHANGELOG.md` `[1.1.0]`.

### v1 — `1.0.0` (2026-09-05)

Première mise en ligne sur <https://prenoms.technoperchoir.fr>. Quatre vues
(courbes, top, tendances, globale) plus la page méthode, France entière ou
département, fichier des prénoms Insee édition 2025. Pipeline Python
reproductible (sources épinglées par sha256, 16 357 JSON budgétés en poids),
site SvelteKit + D3 statique, déploiement par l'intégration Git de
Cloudflare Pages à chaque push sur `main`, tests seuls en GitHub Actions.
Détails dans `CHANGELOG.md` `[1.0.0]`.

## Historique pré-1.0

Archive figée des phases qui ont mené à la v1 (04/09 → 05/09/2026). Les
journaux détaillés sont dans `docs/archive/PHASE2.md` à `PHASE5.md`, le
cadrage dans `docs/PLAN.md`.

- **Phase 0 — Cadrage** (04/09/2026, J0) : `docs/PLAN.md`, inventaire de
  l'ancien notebook, fiche des données Insee 2025, décisions figées
  (statique + JS, SvelteKit + D3, pipeline Python sur le Parquet, Cloudflare
  Pages, France + département).
- **Phase 1 — Définir** (04/09/2026, J1) : `docs/FONCTIONS.md`, indice de
  popularité « moyenne par prénom » choisi sur banc d'essai chiffré
  (`docs/INDICE.md`), série T35 en information de couverture seulement.
- **Phase 2 — Concevoir** (04/09/2026, J2) : `docs/SPEC.md`, découpage des
  JSON par hash mesuré (`docs/DECOUPAGE.md`), maquette jetable, « absent »
  à la place de « < 3 », 8 prénoms max.
- **Phase 3 — Récolter** (04/09/2026, J3) : `pipeline/` (uv, pandas,
  pyarrow), `make data` en une minute, 52 tests, budgets tenus,
  `docs/SOURCES.md`.
- **Phase 4 — Construire** (04-05/09/2026, J4-J5) : `site/` en Svelte 5 +
  D3 déclaratif, cinq routes prérendues, recette de Max sur téléphone :
  mémoire des vues, zoom horizontal, courbes en trait continu seul,
  propositions classées par sexe, Entrée ajoute la première ; « prénoms
  similaires » noté pour la suite.
- **Phase 5 — Publier** (05/09/2026, J6) : dépôt public
  `m4xim1nus/prenoms`, LICENSE MIT, README, `noindex`, `_headers`, page
  404, `build.sh` exécuté par Cloudflare Pages, `docs/MISE_A_JOUR.md`
  (procédure annuelle) et test de cohérence du millésime.
