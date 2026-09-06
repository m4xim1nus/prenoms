# Prénoms — Cadrage et plan de projet

> **Cadrage figé le 06/09/2026, à la clôture de la v1.** Les sections 1-4 et
> les annexes restent la référence (vision, décisions, règles dures,
> données). Les §5-7 (phases, jalons, questions ouvertes) sont **closes** :
> le suivi vivant est dans `ROADMAP.md`, `BACKLOG.md` et `CHANGELOG.md` à la
> racine.

> **Statut.** Proposition rédigée le 04/09/2026 par Claude Code à partir de
> l'ancien outil perso (`docs/old/Prénoms/`, notebook + scripts pandas de
> nov.-déc. 2024) et de l'état actuel du fichier des prénoms Insee (édition
> 2025, publiée le 16/07/2026). **Validé par Max le 04/09/2026** : les
> décisions du §3 sont adoptées ; les points encore ouverts sont listés au §7
> avec la phase où ils se tranchent.
> En cas de contradiction : décisions de Max > ce document > l'ancien code.

---

## 1. Vision

Un **petit site web statique** qui reprend ce que faisait le notebook
`prenoms_explorer.ipynb` (ipywidgets + plotly, utilisable uniquement en local
par Max) et le met à disposition dans un navigateur, pour Max, sa famille et
ses amis — typiquement au moment de choisir un prénom, ou pour satisfaire une
curiosité (« Suzanne, ça revient ? », « Gabriel c'est numéro 1 depuis quand ? »).

Les quatre fonctions de l'outil d'origine, à conserver :

| Fonction | Ce que faisait le notebook | Paramètres |
|---|---|---|
| **Courbes de prénoms** | Évolution 1900→N d'une liste de prénoms, en nombre de naissances ou en indice de popularité, échelle log | prénoms (liste libre), sexe, département ou France entière, métrique |
| **Top** | Les N prénoms les plus donnés une année | année, sexe, département, N |
| **Tendances** | Prénoms dont la popularité a le plus progressé entre deux années, avec un plancher d'effectif | année début/fin, sexe, département, N, plancher |
| **Vue globale** | Naissances totales, nombre de prénoms distincts, naissances moyennes par prénom, par année | département |

Ce que le site n'est pas : un générateur de prénoms, un site « signification
des prénoms », un service avec comptes utilisateurs. Il **montre des séries
Insee, joliment et vite**, rien de plus.

## 2. Ce qui a changé côté données (et pourquoi le vieux code ne se recopie pas)

L'ancien code travaillait sur `dpt2022.csv` (édition 2022). L'Insee a
refondu le fichier avec l'édition 2025 ; les différences sont structurantes
pour le pipeline (détail mesuré en annexe B) :

| Sujet | Édition 2022 (ancien code) | Édition 2025 (aujourd'hui) | Conséquence |
|---|---|---|---|
| Colonnes | `sexe;preusuel;annais;dpt;nombre` | `sexe;prenom;periode;[dpt];valeur;rang` | Renommage trivial ; **`rang` est nouveau** (calculé sur effectifs non arrondis) → les tops sont donnés, pas à recalculer |
| Effectifs | Exacts, seuil 3 | **Arrondis au multiple de 5**, minimum affiché 5 (3-4 → 5), seuil 3 | Bruit relatif énorme sur les petits effectifs (surtout par département) : l'indice de popularité et les « tendances » doivent le prendre en compte (plancher, lissage, ou affichage prudent) |
| Prénoms rares | Ligne `_PRENOMS_RARES` agrégée par année/dpt | **Disparue** | L'estimation « 1,5 prénom rare par naissance » (facteur 2/3) de `data_cleaning.py` n'a plus d'objet. Le total des naissances du fichier n'est plus qu'une borne basse → choix du dénominateur de l'indice à refaire (§7) |
| Année inconnue | `XXXX` | Absente | Plus de nettoyage |
| Département inconnu | `XX` (→ 404 dans l'ancien code) | Absent | Plus de nettoyage |
| Corse | `20` | **`2A` / `2B`** | Codes département = chaînes, pas des entiers (l'ancien code castait en `int`) |
| Géographie | Départements de l'époque | Découpage **actuel**, appliqué rétroactivement ; Mayotte absente avant 2012 ; Saint-Barth/Saint-Martin hors 971 depuis 2007 | Une note de méthode suffit |
| Formats | CSV seul | CSV + **Parquet** (18 Mo, trois niveaux) + **liste des prénoms** (187 k lignes) | Parquet = source unique confortable ; la liste sert d'index d'autocomplétion |
| Couverture | 1900-2022 | **1900-2025** | — |
| Volumes | 3,84 M lignes dpt, 37 k prénoms | 3,97 M lignes dpt, **17,7 k prénoms au niveau dpt / 49,2 k au niveau national** (725 k lignes) | Le national tient facilement en JSON précalculés ; le départemental demande du découpage |

Ce qui reste valable de l'ancien code : la **logique métier** (les quatre
fonctions, la définition de l'indice normalisé, le filtre par département,
l'échelle log pour comparer des prénoms d'ampleurs différentes). Le code
lui-même (pandas + ipywidgets) n'est pas réutilisé tel quel : il est repris
comme spécification.

## 3. Décisions de cadrage (validées le 04/09/2026)

| Sujet | Proposition | Pourquoi |
|---|---|---|
| **Nom** | « Prénoms » en nom de travail ; nom public et domaine en phase 5 | Pas bloquant |
| **Audience** | Perso + famille & amis, comme CanoPaname. Pas grand public : pas de SEO poussé, pas d'analytics, pas de compte | Simplicité d'abord à chaque arbitrage |
| **Architecture** | **Site statique, sans backend** : le pipeline précalcule des JSON versionnés, le navigateur fait le reste | Données immuables une fois par an ; hébergement gratuit ; rien à maintenir |
| **Stack front** | **SvelteKit (adapter-static) + D3**, comme Bouclage | Mutualiser l'apprentissage avec Bouclage (même stack, même structure de repo) ; D3 pour les courbes log multi-séries. Alternative si Max préfère plus léger : Vite + TS vanilla + Observable Plot (façon CanoPaname-pwa) |
| **Pipeline** | **Python** (pandas ou polars, pytest), lit le **Parquet** Insee comme source unique, épinglé par millésime | 4 M de lignes passent en mémoire sans effort ; le Parquet évite les zips CSV et les problèmes d'encodage |
| **Millésime** | Édition **2025** (1900-2025) ; le pipeline est paramétré par millésime pour rejouer l'édition 2026 en un ordre | Publication Insee annuelle (juillet) |
| **Données en prod** | JSON précalculés, **budgétés en poids** (cf. §4) ; pas de DuckDB-WASM ni de Parquet côté navigateur | Un « ptit site » ne charge pas 18 Mo pour tracer une courbe |
| **Mobile** | **Mobile-first honnête** : l'usage typique est « on montre le graphe sur le téléphone à table » ; courbes lisibles en portrait, tableaux (top/tendances) natifs sur mobile | Diffère de Bouclage (desktop d'abord) parce que l'usage diffère |
| **Textes** | Une page « méthode et limites » courte (arrondi, seuil, géographie, indice) ; Claude rédige, Max valide | Honnêteté sur les données sans alourdir |
| **Licence** | Code **MIT** ; données Insee sous **Licence Ouverte 2.0** (Etalab), attribution visible « Source : Insee, fichier des prénoms, édition 2025 » | Obligation de la licence + réflexe du wiki |
| **Déploiement** | **Cloudflare Pages** (statique, gratuit, déjà utilisé pour CanoPaname), sous-domaine de `technoperchoir.fr` ou domaine dédié. Recette locale via `npm run preview` ; le NAS n'est pas nécessaire pour du statique | Zéro infra ; attention à la limite de 20 000 fichiers par déploiement, qui contraint le découpage des JSON |
| **Rythme** | Projet court, par jalons ; la v0 « une courbe qui marche de bout en bout » vise à être servie vite, les fonctions arrivent ensuite une par une | Petit périmètre, il faut voir le site tôt |

## 4. Règles dures

1. **Aucune valeur affichée sans son contexte** : millésime Insee visible sur
   chaque page, mention de l'arrondi au multiple de 5 partout où un effectif
   apparaît, mention du seuil (« absent ≠ zéro : moins de 3 naissances »).
2. **Pas de fausse précision** : l'indice de popularité et les variations
   (tendances) sont calculés sur des effectifs arrondis ; sous un plancher
   d'effectif documenté, on n'affiche pas de variation, ou on la grise.
3. **Reproductibilité** : `pipeline/` va de l'URL Insee aux JSON publiés sans
   étape manuelle ; millésime épinglé ; `docs/SOURCES.md` donne URL, date de
   récupération, somme de contrôle, licence.
4. **Tests du pipeline** : cohérence des tops avec la colonne `rang` Insee,
   sommes nationales ≈ sommes départementales (aux arrondis près, écart
   documenté), aucun prénom orphelin entre l'index d'autocomplétion et les
   séries, budget de poids des JSON respecté (le test casse si un shard
   dépasse).
5. **Pas de backend, pas de tracking, pas de dépendance à un service tiers**
   au runtime autre que l'hébergeur statique.
6. **Tout en français** (UI, docs, commentaires), diacritiques compris ; les
   prénoms sont affichés avec leurs accents tels que dans le fichier Insee
   (`LÉO`, `RAPHAËL`), avec une casse d'affichage (« Léo ») à définir en spec.

## 5. Phases du projet

### Phase 0 — Cadrage ✅ (04/09/2026, ce document)
Inventaire de l'ancien outil (annexe A), fiche données Insee 2025 (annexe B),
décisions du §3 validées par Max, structure du repo, git initialisé.
Tranché au passage : **périmètre géographique v1 = France + département**
(pas de région) ; l'indice de popularité se définit en phase 1 ; le
comportement sous le seuil se règle en phase 2 (voir §7).

### Phase 1 — Définir : périmètre fonctionnel v1 ✅ (04/09/2026)
Transformer les quatre fonctions du notebook en parcours utilisateur, en
décidant ce qui entre en v1 et ce qui attend.

- Pour chaque fonction : entrées, sorties, réglages exposés vs figés (ex. le
  plancher des tendances : curseur ou valeur fixe ?), comportement mobile.
- Choisir la **définition de l'indice de popularité** (cf. §7) et son nom
  affiché.
- Lister les petites choses qui font l'usage : autocomplétion des prénoms,
  partage d'une vue par URL (`?p=louise,alma&s=2&d=75`), comparaison
  garçon/fille d'un même prénom (CAMILLE), lien vers la page Insee.
- **Livrable** : `docs/FONCTIONS.md` (court), **validé par Max le
  04/09/2026**. Annexe chiffrée : `docs/INDICE.md`, produite par
  `pipeline/explo/indice_candidats.py`.
- Tranché le 04/09/2026 (Max) : indice « moyenne par prénom » avec le `N` de
  la zone (§7), série de l'état civil en information de couverture seulement,
  les quatre fonctions et les petits plus en v1.

### Phase 2 — Concevoir : données, spec technique, maquette ✅ (04/09/2026)
Livrables : `docs/SPEC.md` (validée par Max, J2), `docs/DECOUPAGE.md`
(mesures, sortie de `pipeline/explo/decoupage_json.py`), `docs/archive/PHASE2.md`
(journal et décisions), `docs/maquette/courbes.html` (maquette jetable).
Plan initial :
- **Modèle de données et découpage des JSON** : séries nationales par prénom
  (shardées par préfixe ou hash, quelques centaines de fichiers, pas 49 000),
  séries départementales (par département, chargées à la demande), tops et
  tendances précalculés par (année, sexe, géographie), index d'autocomplétion
  compact, agrégats globaux. **Budget de poids** par type de fichier (ordre de
  grandeur visé : < 100 ko gzip par requête utilisateur typique).
- **Squelette SvelteKit** : routes, état dans l'URL, chargement lazy, D3 pour
  les courbes.
- **Maquette** : direction visuelle sobre, palette accessible pour 5-10 séries
  superposées, échelle log par défaut avec bascule linéaire.
- **Sous le seuil de diffusion** : piste de Max, un point à 0 sur la courbe
  mais l'infobulle/légende affiche « < 3 » à la place du 0. À concrétiser ici
  (l'échelle log ne trace pas 0 : point posé sur le plancher de l'axe, style
  distinct — creux, grisé).
- **Livrable** : `docs/SPEC.md` courte, validée par Max avant tout code
  applicatif.

### Phase 3 — Récolter : le pipeline ✅ (04/09/2026)
Livrables : `pipeline/` (uv, pandas, pyarrow, pytest ; `make data`),
`docs/SOURCES.md`, `docs/archive/PHASE3.md` (journal, décisions, rapport de poids).
Plan initial :
- `pipeline/` Python : téléchargement du Parquet Insee (épinglé par millésime
  + somme de contrôle), contrôles (annexe B rejouée en tests), transformation
  vers les JSON de la spec, rapport de poids.
- Tests pytest des règles dures §4.4 ; `docs/SOURCES.md`.
- **Critère de sortie** : `make data` (ou équivalent) produit tous les JSON,
  tests verts, budgets respectés.

### Phase 4 — Construire ✅ (04/09/2026, recette J5 validée le 05/09/2026)
Livrables : `site/` (SvelteKit + D3, cinq vues, 50 tests, build statique),
`docs/archive/PHASE4.md` (journal, décisions, écarts). Déploiement différé en
phase 5 (Max). Plan initial :
1. **v0 « une courbe qui marche »** : un champ prénom, une courbe nationale,
   toute la chaîne pipeline → JSON → SvelteKit → D3 → build statique →
   preview. Déployée sur Cloudflare Pages dès qu'elle tient.
2. Puis, une fonction à la fois : courbes multi-prénoms + sexe + métrique ;
   filtre département ; top ; tendances ; vue globale ; page méthode.
3. Recette sur téléphone à chaque fonction (Max, family & friends).

### Phase 5 — Publier ✅ (05/09/2026, J6)
Livrables : dépôt public `m4xim1nus/prenoms`, `build.sh` exécuté par
l'intégration Git de Cloudflare Pages, LICENSE, README, `CHANGELOG.md`
1.0.0, `docs/MISE_A_JOUR.md`, journal `docs/archive/PHASE5.md`. Plan initial :
Nom et domaine, déploiement Cloudflare Pages branché sur le repo, page
méthode et limites, mentions Insee/licence, README, changelog. Puis
procédure de mise à jour annuelle documentée (« l'Insee a publié l'édition
2026 : changer un paramètre, relancer, vérifier, déployer »).

### Post-v1
Idées d'origine (04/09/2026), désormais suivies dans `BACKLOG.md` et
`ROADMAP.md` (cycle *Jumeaux* ouvert le 06/09/2026 sur les « prénoms
jumeaux ») :
Régions ; carte par département d'un prénom donné (le fichier s'y prête) ;
**« prénoms jumeaux »** (courbes les plus proches, ou autre similarité —
**demandé par un testeur lors de la recette du 05/09/2026**, premier
candidat pour une v2 ; à précalculer dans le pipeline, jamais dans le
navigateur) ; export PNG d'un graphe ; comparaison d'un prénom avec ses
variantes orthographiques (LÉA/LEA) ; fenêtre de zoom dans l'URL partagée.

## 6. Jalons

- **J0** — Cadrage validé par Max (ce document amendé).
- **J1** — `FONCTIONS.md` validé → périmètre v1 figé. ✅ 04/09/2026
- **J2** — `SPEC.md` validée → modèle de données et stack figés. ✅ 04/09/2026
- **J3** — Pipeline vert : JSON produits, tests et budgets OK. ✅ 04/09/2026
- **J4** — v0 en ligne sur Cloudflare Pages. ✅ 04/09/2026 en preview local (mise en ligne différée en phase 5, décision de Max)
- **J5** — Fonctions v1 complètes, recettées sur mobile. ✅ 05/09/2026 (recette de Max sur téléphone, « tout est validé »)
- **J6** — Publication : domaine, page méthode, procédure de mise à jour. ✅ 05/09/2026 (site en ligne sur `prenoms.technoperchoir.fr`, dépôt public, `docs/MISE_A_JOUR.md` ; journal `docs/archive/PHASE5.md`).

## 7. Questions ouvertes (ne pas trancher sans Max)

Tranché le 04/09/2026 : périmètre géographique v1 = **France + département** ;
stack front, pipeline, hébergement et licence du §3 confirmés ; `docs/old/`
gardé comme trace, CSV 2022 non versionné.

Tranché le 04/09/2026 en phase 1 (détail `docs/FONCTIONS.md` §3, mesures
`docs/INDICE.md`) :

- **Indice de popularité = « moyenne par prénom »** :
  `indice = part × N`, avec `part = effectif du prénom ÷ somme des effectifs
  du fichier` et `N = nombre de prénoms distincts diffusés`, les deux calculés
  pour le sexe, l'année **et la zone** (France ou département). Lecture :
  « donné 100 fois plus que le prénom moyen de l'année » (« que le prénom
  parisien moyen » pour Paris). C'est l'ancien indice sans l'estimation des
  rares, par sexe des deux côtés. Un indice départemental ne se compare pas
  à l'indice national. Écartés : « pour 10 000 » (ne corrige pas
  l'étalement, gardé en info-bulle), « nombre effectif de prénoms »
  (Simpson), et le `N` national appliqué aux départements.
- **Série longue des naissances de l'état civil (Insee T35)** : usage
  informatif seulement (courbe de couverture dans la vue globale et la page
  méthode), jamais en dénominateur, car le fichier ne couvre que 49 % des
  naissances de 1901.
- **Périmètre v1** : les quatre fonctions et les petits plus.

Tranché le 04/09/2026 en phase 2 (détail `docs/SPEC.md`, chiffres
`docs/DECOUPAGE.md`, décisions `docs/archive/PHASE2.md` §5-6) :

- **Sous le seuil** : `null` dans les JSON (jamais 0) ; à l'écran, une
  ligne plancher « absent » sous l'axe avec un point creux par année
  absente, relié en pointillé aux segments réels ; info-bulle « absent :
  moins de 3 naissances ». Le mot « absent » remplace « < 3 », qui mélangeait
  les unités sous un axe de popularité.
- **Casse d'affichage** : capitalisé (« Léo », « Jean-Pierre », « D'Arcy »).
- **Langue des identifiants** : métier en français, technique en anglais.
- **Découpage des JSON** : séries nationales par hash 256, départementales
  par (dpt, hash 32), fichiers « année » par (zone, année), index par
  première lettre, agrégats par zone ; encodage dense 126 cases ; indice
  embarqué ; 16 358 fichiers, budgets gz par fichier et par requête.
- **Tendances** : jointure de deux fichiers « année » dans le navigateur ;
  plancher aux deux années (20 puis 50 en France, 10 puis 20 en département).
- **Interface** : mesure affichée « Popularité » avec une phrase en clair,
  8 prénoms max, listes 20/50/200 (10/20/100 en département), réglages
  visibles, onglets en bas, direction visuelle de la maquette.

| Question | Options / recommandation | Se tranche en |
|---|---|---|
| **Domaine** | Tranché le 05/09/2026 : **`prenoms.technoperchoir.fr`** (zone déjà chez Cloudflare), projet Pages `prenoms`, `noindex` | Phase 5 ✅ |
| **Déploiement automatique** | Tranché le 05/09/2026 : **intégration Git de Cloudflare Pages**, qui exécute `build.sh` (pipeline + site) à chaque push sur `main` (dépôt public `m4xim1nus/prenoms`) ; GitHub Actions ne fait que les tests ; détail `docs/archive/PHASE5.md` | Phase 5 ✅ |

---

## Annexe A — Inventaire de l'existant (`docs/old/Prénoms/`)

| Fichier | Rôle | Réutilisable ? |
|---|---|---|
| `prenoms_explorer.ipynb` | L'UI : widgets (liste de prénoms, sexe, département, métrique, année, top, plancher) + 4 boutons → plotly | **Oui comme spec** des entrées/sorties de chaque fonction (cellules 4-7). Valeurs par défaut révélatrices : sexe féminin, département 75, top 10, plancher 15, tendances 2015→2022 |
| `scripts/data_cleaning.py` | Nettoyage : `annais`→`annee` int, `XX`→404, renommage, extraction de `_PRENOMS_RARES` avec estimation ×2/3 | **Obsolète** : tout ce qu'il corrige a disparu de l'édition 2025 |
| `scripts/data_analysis.py` | `calcul_total` (naissances, prénoms distincts, moyenne par année), `popularite_prenoms` (indice = naissances/moyenne), `filtered_prenoms`, `top_prenoms`, `trending_prenoms` (pivot deux années, ratio d'indices, plancher sur l'indice de fin, top N) | **Oui comme logique** ; à réécrire (dpt en chaîne, plus de rares, `rang` fourni). Notes (mesuré le 04/09/2026) : le nombre de prénoms au dénominateur mêlait un décompte réel et l'estimation `rares × 2/3`, qui en faisait 66 % en 1900 et **89 % en 2022** ; le dénominateur ignorait le sexe alors que le numérateur était par sexe ; le plancher des tendances s'appliquait à l'indice de fin, pas à l'effectif. Les trois points sont corrigés dans `docs/FONCTIONS.md`. Trois formules successives coexistent dans `docs/old/` ; `out/prenoms_analysis 2.ipynb` utilise une version buggée (`count` au lieu de `nunique`), ne pas s'y référer |
| `scripts/data_visualisation.py` | Deux graphes plotly : évolution globale (3 séries) et courbes de prénoms (échelle log) | Oui comme intention visuelle (log par défaut) |
| `scripts/workflow_manager.py` | Orchestration, écrit trois CSV dans `data/output/` | Non (remplacé par le pipeline) |
| `out/prenoms_analysis*.ipynb` | Notebooks exploratoires antérieurs (matplotlib) | Trace seulement |
| `data/input/dpt2022.csv` | Édition 2022 du fichier Insee (79 Mo) | Non versionné ; peut servir de comparaison ponctuelle |
| `data/output/*.csv` | Sorties d'exemple (Aurel, top filles 75 en 2022…) | Trace seulement |

## Annexe B — Fiche données : fichier des prénoms Insee, édition 2025

Mesuré le 04/09/2026 sur les fichiers téléchargés (à rejouer en tests de
pipeline).

- **Page** : https://www.insee.fr/fr/statistiques/8595130 (publiée le
  16/07/2026, naissances 1900-2025). Licence Ouverte 2.0.
- **Fichiers** (préfixe `https://www.insee.fr/fr/statistiques/fichier/8595130/`) :
  `prenoms-2025.parquet` (18 Mo, national + régional + départemental),
  `prenoms-2025-nat_csv.zip` (4 Mo → 16,5 Mo), `prenoms-2025-reg_csv.zip`
  (10 Mo), `prenoms-2025-dpt_csv.zip` (18 Mo → 97 Mo),
  `prenoms-2025-dpt-allege_csv.zip` (depuis 2000, 7 Mo),
  `prenoms-2025-liste_csv.zip` (liste des prénoms, 187 141 lignes `sexe;prenom`).
- **National** : colonnes `sexe;prenom;periode;valeur;rang` ; 724 645 lignes ;
  49 163 prénoms distincts ; périodes 1900-2025 (126) ; toutes les valeurs
  sont des multiples de 5, minimum 5 ; aucun `_PRENOMS_RARES`, aucun `XXXX`.
  Sommes annuelles du fichier (borne basse des naissances) : 1900 ≈ 412 710 ;
  1950 ≈ 881 650 ; 2000 ≈ 777 295 ; 2022 ≈ 668 600 ; 2025 ≈ 589 485.
- **Départemental** : colonnes `sexe;prenom;periode;dpt;valeur;rang` ;
  3 969 540 lignes ; 17 671 prénoms distincts ; 101 codes département
  (`01`…`95` avec `2A`/`2B`, `971`, `972`, `973`, `974`, `976`) ; aucun code
  inconnu.
- **Règles Insee** : diffusion si ≥ 3 naissances par sexe × année × zone ;
  effectif arrondi au multiple de 5 le plus proche ; `rang` calculé sur les
  effectifs non arrondis ; une absence ne signifie pas zéro ; les sommes par
  département ne coïncident pas exactement avec le national ; géographie
  actuelle appliquée rétroactivement (Mayotte à partir de 2012).
- **Liste des prénoms** (`prenoms-2025-liste`) : prénoms par sexe donnés au
  moins 3 fois depuis 1900, sans effectif ni année (187 141 lignes) ; ne
  renseigne pas la queue de distribution d'une année donnée.
- **Couverture** (mesurée le 04/09/2026 contre le tableau T35 de l'état
  civil, `docs/INDICE.md` §F) : la somme des effectifs du fichier vaut 49 %
  des naissances vivantes en 1901, 77 % en 1920, 91 % en 1940, ≈ 100 % de
  1946 à 1993, 96 % en 2000, 92 % en 2022 et 2024. Documentation Insee de
  l'édition 2022 : « avant 1946, l'exhaustivité n'est pas garantie, écarts
  importants en début de période ».
- **Série externe, en information seulement** : Insee, « Naissances vivantes
  et enfants sans vie selon le sexe » (T35, séries longues, métropole depuis
  1901, France entière ensuite), page
  https://www.insee.fr/fr/statistiques/8582138, fichier
  `https://www.insee.fr/fr/statistiques/fichier/8582138/T35.csv`
  (sha256 `7f235f19011d1a506553d7a9344c1f1de65d85832957e70438139bfa4523a22a`,
  04/09/2026). À épingler dans `docs/SOURCES.md` en phase 3.
- **Miroir** : data.gouv.fr publie une « Base prénoms 2024 » en Parquet
  (icem7), potentiellement utile en repli, mais la source primaire est l'Insee.
