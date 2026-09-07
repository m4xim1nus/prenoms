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
   *Fait le 06/09/2026*. Décisions de Max sur chiffres puis sur la maquette
   `docs/maquette/jumeaux.html` (données réelles de Louise et Gabriel,
   Artifact
   <https://claude.ai/code/artifact/fdd31564-02a0-40f8-8f7c-2d49a4acb209>) :
   **deux graphes**, un par liste, référence en encre et les **8 premiers
   voisins** en couleur (budget de la vue 320 ko gz, mesuré 275-303 ko) ;
   **vue toujours nationale** (pas de zone, `d` ni reçu ni effacé) ;
   navigation par **menu en haut** sur téléphone (bouton portant le nom de
   la vue courante, plus de barre fixe en bas) ; sur téléphone **un bloc à
   la fois** avec bascule Courbe / Rythme ; nom = surligner, bouton
   « + Courbes » = ajouter ; le champ remplace le prénom, le sexe suit le
   prénom. Code : `lib/jumeaux.ts`, `loadJumeaux`, `lireJumeaux`,
   `GrapheVoisins`, `ListeVoisins`, `routes/jumeaux`, `Onglets` refait,
   section `#jumeaux` de la page méthode ; 62 tests vitest ; recette
   Chromium rejouée (390 px tactile et 1 100 px, clair et sombre). Reste à
   trancher par Max : les voisins 9 et 10 n'affichent pas leur popularité
   2025 tant que leur série n'est pas chargée (4 fichiers de plus, ≈ 70 ko).
4. **Recette téléphone, page méthode, `CHANGELOG.md`** — entrée `1.1.0`
   au tag.
   *Premiers retours de Max, 07/09/2026, appliqués le jour même* : mot
   d'écran **« Similaires »** (onglet, titres, route `/similaires`, ancre
   `/methode#similaires` ; « jumeaux » reste le nom de code et le nom de la
   famille `jumeaux/nat/`) ; bouton de menu sur téléphone en **bleu
   d'accent** (`--s1`, texte blanc ; d'abord passé en blanc, Max l'a voulu
   en couleur : il est à la fois le titre de la vue et le sélecteur
   général), vue courante du menu dans le même bleu ; en-tête « Prénoms · 125 ans de prénoms
   en France », l'édition Insee ne vit plus qu'au pied de page ; le bouton
   « + Courbes » devient **« Courbes › »** avec l'icône de la vue (le « + »
   laissait croire qu'on ajoutait une courbe sur place) ; dans **Global**,
   survol ou toucher d'une année pose curseur, points et bulle des valeurs
   dans les quatre panneaux à la fois. Recette Chromium rejouée (390 px
   tactile clair, 1 100 px sombre). *Deuxième salve du 07/09* : menu en
   bleu d'accent ; invites de Courbes centrées sur le graphe avec flèches
   vers le sélecteur et le champ ; **Global tout en linéaire** (le prénom
   moyen quittait le log) ; sélecteur de zone trié 01 … 19, 2A, 2B, 21 …
   95, 971 … 976 (`lib/departements.ts` : `Object.entries` passait les clés
   entières devant 01-09 et la Corse). Vérifié pour Max : dans « même rythme »
   de Frédéric, `JEROME` est la graphie **sans accents** du fichier (13 050
   naissances en 1974, absente en 2025), distincte de `JÉRÔME` (1 500 en
   1974, 5 en 2025) ; Wilfrid est absent en 2025 (5 naissances en 2023
   seulement). **Reste à trancher** : Emmanuel (9ᵉ, même courbe) et Rodolphe
   (9ᵉ, même rythme) ne sont pas dessinés ni touchables parce que seuls les
   8 premiers voisins ont une couleur ; mesure du 07/09/2026 sur 12 prénoms
   : dessiner les 10 coûte +19 à +68 ko gz par prénom (moyenne 262 → 317
   ko, Louise 360, Gabriel 367, budget SPEC 320). **Tranché par Max le
   07/09/2026 : 8 voisins affichés par liste**, tous dessinés et touchables ;
   le pipeline continue d'en stocker 10 (`aTracer`, `NB_VOISINS`).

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
