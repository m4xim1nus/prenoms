# Roadmap

Site perso, pas de calendrier engageant. Ce document est le **plan
opérationnel** : le cycle en cours en détail, les prochains cycles en une
ligne, les cycles livrés en résumé. La vérité release est dans
`CHANGELOG.md`, les idées non planifiées dans `BACKLOG.md`. Process décrit
dans `CLAUDE.md` (section *Workflow & docs*).

## Cycle en cours

### Graphies

Traiter les **orthographes d'un même prénom** comme une famille :
regrouper (MATHÉO, MATTÉO, MATÉO… sur une seule courbe), comparer les
graphies entre elles (part de chacune dans le temps), classer le top et
les tendances par famille si on le souhaite. Demandé par Max le 30/11/2026,
après le « Jerome méga présent puis absent » de la recette du 07/09. Le
problème est double : les variantes réelles choisies par les parents
(KYLIAN/KILLIAN), et un **artefact de la source** sur les accents (la
part des naissances sous une graphie accentuée tombe à 8,9 % en 2010 et
remonte à 16,9 % en 2012). Items `[→Graphies]` dans `BACKLOG.md`. Ouvert
le 30/11/2026.

1. **Cadrage : définir « même prénom »** — banc d'essai chiffré sur
   données réelles (`docs/GRAPHIES.md`, sortie de
   `pipeline/explo/graphies_candidats.py`) : artefact des accents année
   par année ; clés de regroupement candidates (accents seuls, ponctuation,
   graphie légère, sonorité) avec couverture, familles des prénoms tests,
   faux amis ; effet sur le top 2025 ; popularité d'une famille ; effet sur
   les mesures qui en dépendent (demi-vie) ; coût en fichiers et en poids.
   Questions à trancher par Max sur ces sorties, livrable validé avant
   tout code.
   **Livré le 30/11/2026, tranché par Max** (`docs/GRAPHIES.md` §4) : K2
   (accents et ponctuation) fusionné partout, K3 derrière un interrupteur
   « regrouper les graphies », nom = graphie dominante depuis 2012,
   popularité **F2 partout** (`N` compté en familles, ce qui corrige une
   surestimation de 11 à 15 % de toutes les popularités après 2010), K3 en
   national seulement.
2. **Pipeline** — popularité recalculée sur les familles K2 depuis les
   effectifs (jamais depuis des popularités arrondies), en France et par
   département ; séries de familles K3 précalculées en national (+256
   fichiers) ; étiquette de famille dans l'index ; voisins Similaires
   recalculés sur les familles K2 ; `N_K2` (et `N_K3` en national) dans
   les fichiers `global`. Tests : contrôles C1-C6 de `GRAPHIES.md` §I
   (prénom moyen = 1, clés emboîtées), aucune graphie orpheline, une
   graphie dans une seule famille, nouveaux points de contrôle (GABRIEL
   2025 = 92,83), budgets ; SPEC §2 amendée.
   **Fait le 30/11/2026** : `prenoms_pipeline/graphies.py`, 42 977
   familles K2, 7 039 familles K3 dans `graphies/nat` (14 ko gz au pire),
   16 869 fichiers ; 89 tests pytest (dont 10 nouveaux), build
   déterministe. Côté site, compatibilité seulement : les anciens liens
   (`?p=jerome`) sont réécrits vers le libellé de la famille (`jérôme`).
3. **Vue** — regroupement sur les courbes (et top, tendances, similaires
   si retenu), panneau « graphies de ce prénom », phrase en clair,
   maquette avant le code si un nouvel écran apparaît.
   Maquette `docs/maquette/graphies.html` (30/11/2026, données réelles) :
   interrupteur sous le graphe, légende « 5 graphies › », trois formes de
   panneau. **Tranché le 30/11/2026** (Max : « réponds avec tes recos ») :
   mot d'écran « orthographes » ; réglage « Orthographes : Séparées /
   Regroupées » dans l'URL (`g=1`) ; panneau A + C (parts empilées puis
   tableau), ouvrable même interrupteur éteint ; top et tendances par
   famille renvoyés au backlog ; en département, réglage et boutons
   masqués. **Fait le 30/11/2026** : `PanneauGraphies.svelte`,
   `lib/graphies.ts` (résolution, remise à l'échelle F2, parts), section
   « Les orthographes » de la page méthode ; 78 tests vitest, recette
   automatisée sur téléphone simulé.
4. **Recette téléphone, page méthode, `CHANGELOG.md`** — entrée au tag.
   **Fait le 30/11/2026** : recette automatisée par Claude à la demande de
   Max (« fais le test toi-même ») : `build.sh` complet, 89 tests pytest
   dont le rejeu déterministe, 78 tests vitest, 30 contrôles Chromium sur
   téléphone simulé et grand écran sombre (cinq vues, menu, mémoire des
   vues, anciens liens, département) ; tag `v1.2.0`.
5. **Règles K3 affinées, Top/Tendances et Globale regroupées** (Max,
   30/11/2026, après la v1.2.0). **Fait le 30/11/2026, en local** :
   - règles K3 « se prononce pareil » (h initial, ph → f, c dur → k, au → o,
     e final muet, « ch » chuintant protégé ; 32 448 → 29 317 familles,
     `docs/GRAPHIES.md` §6) ;
   - réglage « Orthographes » dans Top et Tendances, avec 126 fichiers
     `graphies/annees/{annee}.json` (16 995 fichiers en tout) ;
   - Globale : réglage sur *Prénoms diffusés* et *Le prénom moyen*, et
     deux panneaux, *Orthographes en plus* et *Une autre orthographe que la
     principale* (`docs/GRAPHIES.md`, « Vue globale ») ;
   - 113 tests pytest, 87 tests vitest, recettes Chromium vertes.

   Tag `v1.3.0`.
6. **Retours de Max sur la v1.3.0** (30/11/2026) :
   - données mises en cache un jour sans version, donc anciennes données
     avec le nouveau code (« le toggle ne change rien ») : `?v=` + version
     du build sur chaque JSON ;
   - Aurèle et Orel tracés deux fois en « Regroupées » : une courbe par
     famille ;
   - Top et Tendances : bouton « N orthographes » qui déplie le panneau des
     orthographes, dans les deux modes (5ᵉ élément de `annees/nat`, compte
     par sexe) ;
   - année 2025 coupée sur l'axe du panneau.

   Fait en local, à pousser sur le go de Max. Reste la rotation du cycle
   quand il le fermera.

**Hors scope assumé** : la sonorité comme notion de « similaire »
(troisième liste de la vue Similaires, `[creuser]`) ; la carte d'identité
d'un prénom (demi-vie, pic), qui attend ce cycle pour ne pas mesurer des
artefacts.

## Prochains cycles

Aucun cycle nommé. Candidats en `[creuser]` dans `BACKLOG.md` : aide au
choix (entrée multiple, filtres de profil), carte d'identité d'un prénom,
carte animée par département, régions, export PNG, fenêtre de zoom dans
l'URL partagée.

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
