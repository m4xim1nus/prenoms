# Roadmap

Site perso, pas de calendrier engageant. Ce document est le **plan
opérationnel** : le cycle en cours en détail, les prochains cycles en une
ligne, les cycles livrés en résumé. La vérité release est dans
`CHANGELOG.md`, les idées non planifiées dans `BACKLOG.md`. Process décrit
dans `CLAUDE.md` (section *Workflow & docs*).

## Cycle en cours

### Jumeaux

À partir d'un prénom, ou de plusieurs, proposer **d'autres prénoms « du
même genre »** : même sexe, même courbe d'évolution, et d'autres « même » à
définir (même époque de pic, même rareté, même famille orthographique…).
Demandé par un testeur à la recette du 05/09/2026, promu cycle par Max le
06/09/2026. Déjà tranché au cadrage v1 : les voisins sont **précalculés
dans le pipeline, jamais dans le navigateur** (`docs/PLAN.md` post-v1).
Items `[→Jumeaux]` dans `BACKLOG.md`.

0. **Retouches de la recette du 06/09** — indépendantes du module, à
   passer d'abord : le zoom à deux doigts **garde l'année de fin** (2025,
   dernier millésime) et ne déplace que l'année de début ; les quatre vues
   sont peu visibles, **changer la couleur** de la barre d'onglets.
   *Fait le 06/09/2026* : pincement et ctrl + molette gardent l'année de
   fin, la sélection à la souris garde ses deux bornes ; barre d'onglets en
   couleurs inversées (encre sur fond clair, l'inverse en sombre), chrome
   toujours neutre. Recette Chromium rejouée (pincement CDP, clair et
   sombre) ; à recetter sur téléphone par Max.
1. **Cadrage : définir « même »** — banc d'essai chiffré sur données
   réelles, au format de `docs/INDICE.md` : pour chaque candidat (distance
   entre courbes de popularité en log, normalisées par leur maximum ;
   corrélation ; décalage temporel toléré ou non ; même décennie de pic ;
   même ordre de grandeur d'effectif ; forme normalisée du prénom pour les
   variantes), les dix voisins de cinq ou six prénoms tests (un classique,
   un prénom d'aujourd'hui, un revenant, une vague, un rare). Questions à
   trancher par Max sur ces sorties : même sexe imposé ou non ; France
   entière seulement en v1 ou aussi département ; nombre de voisins
   affichés ; plancher d'effectif pour écarter le bruit des prénoms rares ;
   sens de l'entrée multiple (voisins du « centre » des prénoms choisis, ou
   voisins communs). Livrable : `docs/JUMEAUX.md` court, validé avant tout
   code.
   *Fait le 06/09/2026* : `pipeline/explo/jumeaux_candidats.py` et
   `docs/JUMEAUX.md` (sept candidats, six prénoms tests, Paris et Ariège,
   coût du précalcul). Décisions de Max : **deux listes par prénom**,
   « même courbe » (distance brute entre popularités en log) et « même
   rythme » (corrélation) ; **même sexe** ; **tous les couples** ont une
   liste ; **France seule** en v1 ; **10 voisins** stockés et affichés ;
   l'**entrée multiple sort du cycle** (backlog `[creuser]`).
2. **Pipeline** — deux listes de 10 voisins (distance brute, corrélation ;
   `docs/JUMEAUX.md` §1 pour les conventions : log10 de l'indice, absent =
   effectif 2) par couple (prénom, sexe) national. Cadrage initial : dans
   les fichiers de séries existants (hash 256) plutôt qu'une nouvelle
   famille, le déploiement comptant 16 400 fichiers pour 20 000. Tests
   (aucun voisin orphelin, même sexe, asymétrie documentée),
   `docs/SOURCES.md` inchangé.
   *Fait le 06/09/2026* : `prenoms_pipeline/jumeaux.py`, famille
   **séparée** `jumeaux/nat/{seau}.json` (Max, sur mesure : embarquées, les
   séries passaient de 24 à 45 ko gz, budget 35 dépassé ; séparées, 256
   fichiers de 19 ko max, budget 25 ko, 16 613 fichiers au total), **noms
   seuls** (le score aurait coûté 30 % de poids sans usage en v1). ≈ 30 s
   de calcul ; `meta.json` porte `jumeaux` ; `docs/SPEC.md` §2 et
   `docs/JUMEAUX.md` §4-5 à jour.
3. **Vue** — cinquième module, **un prénom en entrée**, deux listes avec
   phrase en clair (« Prénoms qui ont suivi la même courbe que Louise »,
   « … au même rythme que Louise »), chaque voisin ajoutable aux courbes en
   un toucher ; en département, voisins nationaux (à préciser en maquette). Avec une cinquième vue, la barre d'onglets ne tient plus sur
   téléphone : **menu hamburger** (ou équivalent) à concevoir en maquette
   avant le code.
4. **Recette téléphone, page méthode, `CHANGELOG.md`** — entrée `1.1.0`
   au tag.

**Hors scope assumé** : similarité calculée dans le navigateur ; « même
sonorité » phonétique (pas de source fiable, la forme normalisée de l'index
suffit) ; comparaison inter-zones (un indice départemental ne se compare
pas au national) ; entrée multiple (plusieurs prénoms → voisins communs) et
voisins départementaux, renvoyés au backlog le 06/09/2026.

## Prochains cycles

Aucun cycle nommé. Candidats en `[creuser]` dans `BACKLOG.md` : régions,
carte par département d'un prénom, export PNG, variantes orthographiques
comparées, fenêtre de zoom dans l'URL partagée.

## Cycles livrés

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
