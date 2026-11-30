# Roadmap

Site perso, pas de calendrier engageant. Ce document est le **plan
opérationnel** : le cycle en cours en détail, les prochains cycles en une
ligne, les cycles livrés en résumé. La vérité release est dans
`CHANGELOG.md`, les idées non planifiées dans `BACKLOG.md`. Process décrit
dans `CLAUDE.md` (section *Workflow & docs*).

## Cycle en cours

### Aide au choix (ouvert le 2026-11-30)

Une sixième vue, **Idées** (`/idees`) : des prénoms proposés à partir de
prénoms aimés et de filtres de profil, sur un catalogue par sexe précalculé
(`choix/{sexe}.json`). Cadrage et banc d'essai chiffré : `docs/CHOIX.md` ;
décisions = recommandations de Claude adoptées par délégation de Max
(« pars du principe que tes recos sont bonnes », 30/11/2026), amendables à
la recette.

- [x] **Étape 1 — banc d'essai** (`pipeline/explo/choix_candidats.py`,
  `docs/CHOIX.md`) : familles K3 nommées par sexe, catalogue (présent en
  2025 ou max ≥ 20), six tranches de naissances, tendance 2018-2020 →
  2023-2025, profils intemporel / revenu / nouveau, top 100 des
  décennies, ressemblance « même histoire » (B', noyau σ = 0,25),
  département typique (`q ≥ 3`), sonorité par initiale, terminaison,
  longueur.
- [x] **Étape 2 — pipeline** : `prenoms_pipeline/choix.py`, deux fichiers
  `choix/{sexe}.json` (budget 100 ko gz), tests ; correction du nom des
  familles par sexe dans `graphies/annees` (GABRIEL affiché pour
  Gabrielle dans le top regroupé des filles).
- [x] **Étape 3 — site** : vue Idées, onglet, lien depuis Similaires,
  section de la page méthode, fonctions pures testées (`lib/idees.ts`).
- [x] **Étape 4 — recette** automatisée (Chromium, 30 contrôles sur les cas
  du banc, Top et Tendances regroupés compris), push.
- [ ] Recette de Max sur téléphone, retours, puis CHANGELOG et tag `1.4.0`.

## Cycles livrés

### Graphies — `1.2.0`, `1.3.0`, `1.3.1` (2026-11-30)

Les **orthographes d'un même prénom** traitées comme une famille, sur banc
d'essai chiffré (`docs/GRAPHIES.md`). L'artefact des accents de la source
est corrigé partout (JEROME/JÉRÔME fusionnés), et la popularité est
recalculée sur les familles (« F2 partout », −11 à −15 % après 2010).
Réglage « Orthographes : Regroupées » (« se prononce pareil » : Mathéo/
Mattéo, Anna/Hanna, Aurèle/Orel) dans Courbes, Top, Tendances et Globale,
panneau « Les orthographes de… », deux panneaux de dispersion dans
Globale. Données versionnées par build (`?v=`) depuis la 1.3.1. Hors scope,
au backlog : orthographes regroupées en département, similaires par
sonorité. Détails dans `CHANGELOG.md` `[1.2.0]` à `[1.3.1]`.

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
