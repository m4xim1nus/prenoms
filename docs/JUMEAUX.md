# Prénoms jumeaux — banc d'essai des définitions de « même courbe »

> Annexe de cadrage du cycle *Jumeaux* (`ROADMAP.md`, étape 1). Mesures
> faites le 06/09/2026 par Claude Code sur le Parquet de l'édition 2025 du
> fichier des prénoms Insee (`pipeline/data/raw/prenoms-2025.parquet`),
> niveaux France entière et département. Les tableaux des sections A à H
> sont la sortie brute de `pipeline/explo/jumeaux_candidats.py`.
> **Décisions de Max du 06/09/2026 : section 4.** Retenu : deux listes
> par prénom, « même courbe » (distance brute A) et « même rythme »
> (corrélation C), même sexe, tous les couples, France entière seule en
> v1, 10 voisins ; l'entrée multiple sort du cycle. Étape 2 (même jour) :
> famille de fichiers séparée `jumeaux/nat/{seau}.json`, noms seuls.
> Recette du 07/09/2026 : **8 voisins affichés** par liste sur les 10
> stockés (question 4 amendée) ; mot d'écran « Similaires ».

## 1. Le problème : « même courbe » n'est pas une notion unique

Un prénom est une série de 126 popularités (indice « moyenne par prénom »,
`docs/FONCTIONS.md` §3), en échelle log dans le site. Quatre lectures de
« même courbe » se séparent dès qu'on les mesure :

- **le niveau** : JEAN (53 380 naissances au sommet) et GERVAIS (115) ont
  presque la même *forme* une fois ramenés à leur sommet, mais personne ne
  les dirait jumeaux ;
- **le rythme** : ROBERT, ROGER, RENÉ montent et descendent *en même temps*
  que JEAN (corrélation 0,96), sans avoir sa courbe ;
- **le décalage** : STÉPHANIE est NATHALIE « cinq ans plus tard » ;
- **le bruit** : effectifs arrondis au multiple de 5, années absentes
  (« moins de 3 ») — les prénoms rares se ressemblent tous près du plancher.

Notations, pour un sexe et une zone : `M` = `log10(indice)` par année,
une année absente reçoit l'effectif fictif 2 (borne haute de « moins de
3 ») ; `F = M − max(M)` = la courbe ramenée à son sommet ; `niveau =
max(M)` ; `pic` = centre de la fenêtre de 5 ans la plus haute (le pic
brut dépendrait d'un arrondi). Les listes sont restreintes au **même
sexe** sauf en section D.

## 2. Les candidats comparés

| | Candidat | Formule | Lecture | Ce que donne le banc | Verdict |
|---|---|---|---|---|---|
| **A** | **Distance brute** | `sqrt(mean((M_p − M_q)²))` | « donné à peu près autant, chaque année » (0 = mêmes popularités ; 0,3 = facteur 2 en moyenne) | Les listes qu'on attend : JEAN → PIERRE, FRANÇOIS, MICHEL, JOSEPH, ANDRÉ ; LOUISE → ALICE, JULIETTE, ANNA, GABRIELLE, JEANNE ; NATHALIE → FLORENCE, VALÉRIE, CAROLINE, VÉRONIQUE ; CAMILLE → MATHILDE, CHARLOTTE, PAULINE, LÉA. **Insensible au plancher** pour les gros prénoms (section B : mêmes 10 voisins de « tous » à « cumul ≥ 1 000 »). Un prénom rare n'a que des voisins rares (AALYAH → ELLYA, ELISHA…), ce qui est honnête | **Retenu** : liste « même courbe » |
| B | Distance de forme | `sqrt(mean((F_p − F_q)²))` | « même courbe une fois ramenée au sommet », quel que soit le niveau | Laisse entrer les prénoms minuscules : JEAN → GERVAIS (115 au sommet), ROSAIRE (35), IRÈNE garçon (55) ; LOUISE → EULALIE, HERMANCE (85), ALEXINE (55). Le filtre F (même niveau à un facteur 3) ramène 6 à 7 des 10 voisins de A (section C) : A fait la même chose sans seuil | Écarté |
| C | Corrélation | Pearson entre `M_p` et `M_q` | « monte et descend en même temps » | Une autre notion, cohérente : JEAN → ROBERT, GILBERT, ANDRÉ, ROGER, RENÉ ; GABRIEL → AUGUSTIN, LÉANDRE, OSCAR ; CAMILLE → ANAÏS, JUSTINE, CLÉMENCE. Ignore le niveau : AALYAH (30) ↔ ALYA (1 315) à 0,99 | **Retenu** : seconde liste « même rythme » |
| D | Brute avec décalage toléré | `min` sur `k ∈ [−5, +5]` de A entre `M_p(t)` et `M_q(t + k)`, années communes | « même courbe, à quelques années près » | Le décalage retenu sature à ±5 pour 7 à 8 voisins sur 10 (il absorbe la différence, il ne mesure pas un retard) et les listes bougent peu : JEAN 10/10 identiques à A, LOUISE 10/10, CAMILLE 8/10. Un paramètre de plus, illisible à l'écran | Écarté |
| E | Même époque de pic | filtre `|pic_p − pic_q| ≤ 5` | « ont culminé à la même époque » | Sur B, produit des listes étranges (JEAN → HERBERT, LUCAY, GERMINAL, FLOREAL) : l'époque seule ne remplace pas le niveau. Sur A, redondant (les voisins de A partagent déjà l'époque, sauf les classiques revenus comme PAUL ou LOUIS pour JEAN, qui sont justement intéressants) | Écarté |
| F | Même ordre de grandeur | filtre `|niveau_p − niveau_q| ≤ 0,5` (facteur 3) | « aussi donnés l'un que l'autre au sommet » | B + F ≈ A (6 à 7 voisins communs sur 10) : contenu dans A | Écarté |
| G | Famille orthographique | `normaliser(p) == normaliser(q)` | variantes (LÉA/LEA) | 3 004 des 9 416 couples de cumul ≥ 200 ont une variante dans le fichier, mais **aucun doublon** dans les listes A des prénoms tests (section E) : la différence de niveau les écarte d'elle-même (GABRIËL 240 contre GABRIEL 5 875). Rien à faire dans ce cycle ; le `[creuser]` « variantes comparées » du backlog reste à part | Écarté (rien à faire) |

Lecture de Claude, avant arbitrage : **A** répond seule à « même
courbe » ; **C** est une seconde notion (« même rythme ») qui pourrait
faire une seconde liste, pas un remplaçant ; D, E, F, G n'apportent rien
que A ne fasse ou ne rende inutile.

## 3. Coût et faisabilité (sections G et H)

- **National** : 52 340 couples (prénom, sexe). Toutes paires en numpy :
  24 s pour tous, 0,7 s pour les 9 416 couples de cumul ≥ 200 ; poids brut
  de 10 voisins par couple : 6,3 Mo pour tous, 1,1 Mo pour cumul ≥ 200,
  0,4 Mo pour cumul ≥ 1 000 (avant gzip, à répartir dans les 256 fichiers
  de séries existants).
- **Département** : 258 164 couples sur 101 départements, 78 914 de cumul
  ≥ 100 (de 120 à 2 268 par département) ; calcul instantané par
  département ; ≈ 9,5 Mo bruts pour 10 voisins par couple de cumul ≥ 100,
  dans les 101 × 32 fichiers de séries. Paris donne des listes aussi
  lisibles que la France (LOUISE → JEANNE, ALICE, GABRIELLE, LUCIE,
  JULIETTE ; GABRIEL → VICTOR, JOSEPH, ANTOINE), mais un petit département
  ne compare que du bruit : dans l'Ariège, GABRIEL culmine à 10 naissances
  et ses voisins (JULES, BAPTISTE, NOAH…) ne disent rien de plus que « rare
  aussi ».
- **Entrée multiple** (section F) : dans le navigateur, seule la
  **fusion de listes précalculées** est possible (prénoms présents dans la
  liste de chacun des prénoms choisis, classés par somme des distances).
  Avec des listes de **20**, elle reproduit **10 sur 10** des « voisins
  communs » exacts pour LOUISE + ALICE et pour JEAN + PIERRE ; avec des
  listes de 10, 8 et 9 sur 10. Le « centre » (courbe moyenne) donne les
  mêmes 10 voisins que les « communs » : la question centre ou communs ne
  se pose pas.

## 4. Les questions tranchées (Max, 06/09/2026)

| # | Question | Ce que disent les chiffres | Décision |
|---|---|---|---|
| 1 | Définition de « même » | A seule ; ou A + une seconde liste « même rythme » (C) | **A + C** : deux listes, « même courbe » et « même rythme » |
| 2 | Même sexe imposé ? | Sur les deux sexes (section D), A donne 8 filles sur 10 à GABRIEL (ANNA, JULIETTE, ALICE, GABRIELLE…), 8 garçons sur 10 à NATHALIE (STÉPHANE, CHRISTOPHE, FRANCK, OLIVIER…), 3 sur 10 à JEAN (MARIE, ANNE, HÉLÈNE), 0 à AALYAH. Une liste de l'autre sexe est lisible et amusante (« les garçons de la vague NATHALIE »), mais double le poids | **Même sexe seulement** |
| 3 | France seule en v1, ou aussi département ? | Paris lisible, Ariège bruit ; ≈ 9,5 Mo bruts contre 1,1 Mo pour la France ; il faudrait un plancher par département et une mention « effectif faible » dans la liste | **France seule en v1** ; en département la vue montre les voisins nationaux (à préciser à l'étape 3) |
| 4 | Nombre de voisins | 10 affichés lisent bien ; 20 stockés rendent la fusion exacte (section F) | **10 stockés, 10 affichés** ; amendé le 07/09/2026 à la recette : **8 affichés** (tous dessinés et touchables, dessiner les 10 coûtait +19 à +68 ko gz par prénom pour un budget de vue de 320 ko), 10 toujours stockés |
| 5 | Plancher | A ne change pas avec le plancher pour les gros prénoms ; le plancher décide **qui a une liste** et le poids : tous (52 340, 6,3 Mo), max annuel ≥ 20 (8 995, 1,1 Mo, cohérent avec le plancher « indicatif » du site), cumul ≥ 200 (9 416, 1,1 Mo). Un rare sous le plancher n'aurait pas de liste plutôt qu'une liste de rares | **Tous les couples** (52 340 ; deux listes de 10 ≈ 12,6 Mo bruts, budget gz à mesurer à l'étape 2) |
| 6 | Sens de l'entrée multiple | Fusion des listes stockées (exacte avec 20), ou simplement une liste par prénom choisi | **Hors cycle** : l'entrée multiple est gardée pour un autre cycle ou module (`BACKLOG.md` `[creuser]`) ; la vue Jumeaux prend un prénom |
| 7 | Emplacement des listes (étape 2) | Mesuré en gz sur la sortie réelle : embarquées dans `series/nat`, le pire fichier passe de 24,2 à 44,7 ko (budget 35 ko dépassé, et chaque courbe affichée chargerait des voisins inutiles) ; en famille séparée, 256 fichiers de 18,2 ko max, 16 613 fichiers au total pour 18 000 tolérés | **Famille séparée `jumeaux/nat/{seau}.json`**, même hash que les séries, budget 25 ko ; amende le « dans les fichiers de séries » du cadrage |
| 8 | Score stocké avec chaque voisin ? | +5,7 ko gz par fichier (25,0 ko max au lieu de 18,6), +1,4 Mo au total ; jamais affiché en v1, utile seulement à une fusion (entrée multiple, `[creuser]`) | **Noms seuls**, liste ordonnée ; si l'entrée multiple arrive, les JSON se régénèrent (non versionnés) |

## 5. Le pipeline (étape 2, 06/09/2026)

`pipeline/prenoms_pipeline/jumeaux.py` reprend A et C tels quels : par sexe,
matrice `M` = log10(indice) sur les 126 années, absent = effectif 2 ; toutes
paires par blocs en float32 (`d² = |a|² + |b|² − 2ab`, produit des lignes
centrées-normées pour la corrélation), 15 candidats par `argpartition`, puis
**rescore exact en float64** et tri par (score, prénom) pour que la sortie
ne dépende pas de la bibliothèque BLAS (le test de déterminisme rejoue le
build). ≈ 30 s sur les 52 340 couples. Tests : jeu synthétique (jumeau
identique à distance 0, facteur 3 à log10(3), miroir à corrélation −1),
sortie réelle (aucun orphelin, même sexe, 10 par liste, têtes de liste de la
section A, asymétrie : un voisin ne rend la pareille que dans 29 % des cas
pour « courbe » et 26 % pour « rythme », les gros prénoms étant voisins de
beaucoup de petits). Poids mesuré : 256 fichiers, 15,5 ko gz en médiane,
18,2 ko max (budget 25), 3,9 Mo au total ; 30 s de calcul.

## 6. Reproduire

```
cd pipeline && uv run python explo/jumeaux_candidats.py data/raw/prenoms-2025.parquet --dpt 75 --dpt 09
```

Le Parquet vient de `make download` (sha256 vérifié, `docs/SOURCES.md`).
Prénoms tests : constante `TESTS` en tête de script ; le prénom rare est
choisi automatiquement (premier par ordre alphabétique des couples dont le
max annuel est entre 20 et 60 et la présence entre 25 et 40 années).
Contrôles intégrés : chaque prénom test est son propre voisin à distance 0
(corrélation 1) et le décalage ne peut qu'améliorer la distance brute.

---

# Sortie du script (06/09/2026)


Prénoms tests : JEAN (garçons), GABRIEL (garçons), LOUISE (filles), NATHALIE (filles), CAMILLE (filles) et, pour le rare, AALYAH (filles), premier par ordre alphabétique des 1676 couples dont le max annuel est entre 20 et 60 et la présence entre 25 et 40 années.

## A. Les dix voisins de chaque prénom test selon A, B, C et D (même sexe, sans plancher)

### JEAN (garçons)

Pic 1944, max annuel 53380, cumul 1910275, 126 années présentes, popularité 2025 = 12.9.

**A — distance brute** (0 = mêmes popularités toutes les années)

| rang | voisin | score | pic | max annuel | années présentes |
|---|---|---|---|---|---|
| 1 | PIERRE | 0.38 | 1927 | 16475 | 126 |
| 2 | FRANÇOIS | 0.65 | 1981 | 5825 | 126 |
| 3 | MICHEL | 0.71 | 1948 | 32585 | 126 |
| 4 | JOSEPH | 0.71 | 1902 | 8635 | 126 |
| 5 | ANDRÉ | 0.72 | 1927 | 18290 | 126 |
| 6 | PAUL | 0.75 | 2016 | 8775 | 126 |
| 7 | JACQUES | 0.76 | 1932 | 15405 | 126 |
| 8 | HENRI | 0.78 | 1910 | 11255 | 126 |
| 9 | LOUIS | 0.82 | 2014 | 11590 | 126 |
| 10 | DANIEL | 0.82 | 1948 | 21345 | 126 |

**B — distance de forme** (0 = superposables une fois ramenées au sommet) et **C — corrélation** (1 = même rythme)

| rang | B forme (score) | pic | max annuel | C corrélation (score) | pic  | max annuel  |
|---|---|---|---|---|---|---|
| 1 | GERVAIS (0.23) | 1960 | 115 | ROBERT (0.97) | 1927 | 11580 |
| 2 | NOËL (0.24) | 1951 | 1270 | ROLLAND (0.97) | 1930 | 235 |
| 3 | HUBERT (0.26) | 1958 | 1420 | GILBERT (0.96) | 1931 | 5280 |
| 4 | ROSAIRE (0.28) | 1953 | 35 | ANDRÉ (0.96) | 1927 | 18290 |
| 5 | IRÈNE (0.30) | 1925 | 55 | ROGER (0.96) | 1926 | 13540 |
| 6 | JACQUES (0.30) | 1932 | 15405 | RENÉ (0.96) | 1926 | 15030 |
| 7 | SAUVEUR (0.30) | 1961 | 70 | RAYMOND (0.95) | 1926 | 7600 |
| 8 | BERTIN (0.31) | 1912 | 55 | MAURICE (0.94) | 1926 | 10040 |
| 9 | RIGOBERT (0.32) | 1928 | 30 | JACQUES (0.94) | 1932 | 15405 |
| 10 | TOUSSAINT (0.32) | 1902 | 110 | ROLAND (0.93) | 1931 | 3725 |

**D — brute avec décalage toléré** (décalage > 0 : le voisin est venu plus tard)

| rang | voisin | score | décalage | pic | max annuel | années présentes |
|---|---|---|---|---|---|---|
| 1 | PIERRE | 0.37 | -3 | 1927 | 16475 | 126 |
| 2 | FRANÇOIS | 0.64 | -5 | 1981 | 5825 | 126 |
| 3 | MICHEL | 0.69 | 5 | 1948 | 32585 | 126 |
| 4 | ANDRÉ | 0.69 | -5 | 1927 | 18290 | 126 |
| 5 | JOSEPH | 0.69 | -5 | 1902 | 8635 | 126 |
| 6 | PAUL | 0.73 | -5 | 2016 | 8775 | 126 |
| 7 | JACQUES | 0.75 | -5 | 1932 | 15405 | 126 |
| 8 | HENRI | 0.76 | -5 | 1910 | 11255 | 126 |
| 9 | LOUIS | 0.78 | -5 | 2014 | 11590 | 126 |
| 10 | DANIEL | 0.78 | 5 | 1948 | 21345 | 126 |

### GABRIEL (garçons)

Pic 2017, max annuel 5875, cumul 211845, 126 années présentes, popularité 2025 = 103.0.

**A — distance brute** (0 = mêmes popularités toutes les années)

| rang | voisin | score | pic | max annuel | années présentes |
|---|---|---|---|---|---|
| 1 | VICTOR | 0.30 | 2017 | 2765 | 126 |
| 2 | ANTOINE | 0.42 | 1998 | 6745 | 126 |
| 3 | CHARLES | 0.44 | 2023 | 5265 | 126 |
| 4 | PAUL | 0.45 | 2016 | 8775 | 126 |
| 5 | CAMILLE | 0.47 | 2020 | 1595 | 126 |
| 6 | LOUIS | 0.48 | 2014 | 11590 | 126 |
| 7 | JULES | 0.50 | 2015 | 5155 | 126 |
| 8 | EDOUARD | 0.55 | 1991 | 1480 | 126 |
| 9 | CLÉMENT | 0.55 | 2000 | 5995 | 126 |
| 10 | ADRIEN | 0.57 | 1999 | 4355 | 126 |

**B — distance de forme** (0 = superposables une fois ramenées au sommet) et **C — corrélation** (1 = même rythme)

| rang | B forme (score) | pic | max annuel | C corrélation (score) | pic  | max annuel  |
|---|---|---|---|---|---|---|
| 1 | AMBROISE (0.20) | 2023 | 310 | AUGUSTIN (0.97) | 2019 | 1550 |
| 2 | CALIXTE (0.22) | 2023 | 70 | LÉANDRE (0.97) | 2023 | 1210 |
| 3 | CLOVIS (0.22) | 2008 | 350 | OSCAR (0.97) | 2023 | 1080 |
| 4 | FAUSTIN (0.24) | 2010 | 75 | AMBROISE (0.97) | 2023 | 310 |
| 5 | ANDI (0.24) | 2013 | 15 | ANATOLE (0.97) | 2021 | 340 |
| 6 | ABEL (0.24) | 2023 | 675 | HECTOR (0.96) | 2023 | 425 |
| 7 | CANDIDE (0.24) | 2016 | 15 | ULYSSE (0.96) | 2023 | 535 |
| 8 | ANTHIME (0.24) | 2016 | 40 | BASILE (0.96) | 2023 | 1150 |
| 9 | ALBIN (0.24) | 2019 | 145 | ADONIS (0.95) | 2023 | 175 |
| 10 | MOUNIB (0.24) | 2023 | 15 | ANGE (0.95) | 2023 | 340 |

**D — brute avec décalage toléré** (décalage > 0 : le voisin est venu plus tard)

| rang | voisin | score | décalage | pic | max annuel | années présentes |
|---|---|---|---|---|---|---|
| 1 | VICTOR | 0.28 | -4 | 2017 | 2765 | 126 |
| 2 | ANTOINE | 0.35 | -5 | 1998 | 6745 | 126 |
| 3 | CHARLES | 0.41 | 5 | 2023 | 5265 | 126 |
| 4 | CAMILLE | 0.42 | 5 | 2020 | 1595 | 126 |
| 5 | PAUL | 0.45 | -1 | 2016 | 8775 | 126 |
| 6 | LOUIS | 0.47 | 3 | 2014 | 11590 | 126 |
| 7 | CLÉMENT | 0.49 | -5 | 2000 | 5995 | 126 |
| 8 | JULES | 0.50 | 2 | 2015 | 5155 | 126 |
| 9 | ARMAND | 0.50 | 5 | 2023 | 1410 | 126 |
| 10 | LUCIEN | 0.50 | 5 | 1925 | 6220 | 126 |

### LOUISE (filles)

Pic 2014, max annuel 7190, cumul 287820, 126 années présentes, popularité 2025 = 80.1.

**A — distance brute** (0 = mêmes popularités toutes les années)

| rang | voisin | score | pic | max annuel | années présentes |
|---|---|---|---|---|---|
| 1 | ALICE | 0.33 | 2017 | 3745 | 126 |
| 2 | JULIETTE | 0.34 | 2013 | 3015 | 126 |
| 3 | ANNA | 0.39 | 2020 | 2610 | 126 |
| 4 | GABRIELLE | 0.41 | 2023 | 2230 | 126 |
| 5 | JEANNE | 0.41 | 1912 | 16725 | 126 |
| 6 | LUCIE | 0.45 | 2004 | 4255 | 126 |
| 7 | ROSE | 0.51 | 2020 | 2720 | 126 |
| 8 | ELISE | 0.51 | 2010 | 1905 | 126 |
| 9 | CHARLOTTE | 0.59 | 1989 | 4595 | 126 |
| 10 | LÉA | 0.59 | 2001 | 10690 | 126 |

**B — distance de forme** (0 = superposables une fois ramenées au sommet) et **C — corrélation** (1 = même rythme)

| rang | B forme (score) | pic | max annuel | C corrélation (score) | pic  | max annuel  |
|---|---|---|---|---|---|---|
| 1 | ANDRÉA (0.31) | 2000 | 1370 | GABRIELLE (0.98) | 2023 | 2230 |
| 2 | EULALIE (0.34) | 2007 | 140 | LÉONIE (0.97) | 2020 | 1740 |
| 3 | ANNA (0.34) | 2020 | 2610 | BLANCHE (0.93) | 1902 | 1640 |
| 4 | OCTAVIE (0.35) | 2023 | 220 | ADÈLE (0.93) | 2023 | 2225 |
| 5 | HERMANCE (0.35) | 2008 | 85 | OCTAVIE (0.93) | 2023 | 220 |
| 6 | ALICE (0.36) | 2017 | 3745 | ROSALIE (0.92) | 2023 | 740 |
| 7 | ALEXINE (0.36) | 1999 | 55 | LEONA (0.92) | 2009 | 265 |
| 8 | OLIVE (0.37) | 2023 | 65 | ANGÈLE (0.91) | 2006 | 2060 |
| 9 | VICTORINE (0.38) | 1902 | 800 | HERMANCE (0.91) | 2008 | 85 |
| 10 | JULIETTE (0.40) | 2013 | 3015 | ANDRÉA (0.91) | 2000 | 1370 |

**D — brute avec décalage toléré** (décalage > 0 : le voisin est venu plus tard)

| rang | voisin | score | décalage | pic | max annuel | années présentes |
|---|---|---|---|---|---|---|
| 1 | ALICE | 0.25 | -5 | 2017 | 3745 | 126 |
| 2 | JULIETTE | 0.25 | -5 | 2013 | 3015 | 126 |
| 3 | LUCIE | 0.30 | -5 | 2004 | 4255 | 126 |
| 4 | JEANNE | 0.35 | 5 | 1912 | 16725 | 126 |
| 5 | ANNA | 0.38 | -1 | 2020 | 2610 | 126 |
| 6 | ELISE | 0.40 | -5 | 2010 | 1905 | 126 |
| 7 | GABRIELLE | 0.40 | 4 | 2023 | 2230 | 126 |
| 8 | ROSE | 0.41 | 5 | 2020 | 2720 | 126 |
| 9 | CHARLOTTE | 0.45 | -5 | 1989 | 4595 | 126 |
| 10 | LÉA | 0.50 | -5 | 2001 | 10690 | 126 |

### NATHALIE (filles)

Pic 1967, max annuel 31410, cumul 382890, 126 années présentes, popularité 2025 = 0.3.

**A — distance brute** (0 = mêmes popularités toutes les années)

| rang | voisin | score | pic | max annuel | années présentes |
|---|---|---|---|---|---|
| 1 | FLORENCE | 0.30 | 1969 | 8265 | 126 |
| 2 | VALÉRIE | 0.34 | 1968 | 22550 | 126 |
| 3 | CAROLINE | 0.50 | 1980 | 6255 | 126 |
| 4 | VÉRONIQUE | 0.52 | 1964 | 16205 | 125 |
| 5 | VIRGINIE | 0.53 | 1979 | 10540 | 123 |
| 6 | SYLVIE | 0.54 | 1964 | 27550 | 126 |
| 7 | ISABELLE | 0.54 | 1966 | 23975 | 126 |
| 8 | LAURENCE | 0.54 | 1968 | 11780 | 123 |
| 9 | SABINE | 0.54 | 1971 | 3680 | 126 |
| 10 | BÉATRICE | 0.57 | 1963 | 6210 | 126 |

**B — distance de forme** (0 = superposables une fois ramenées au sommet) et **C — corrélation** (1 = même rythme)

| rang | B forme (score) | pic | max annuel | C corrélation (score) | pic  | max annuel  |
|---|---|---|---|---|---|---|
| 1 | VALÉRIE (0.27) | 1968 | 22550 | VALÉRIE (0.97) | 1968 | 22550 |
| 2 | CHRISTÈLE (0.34) | 1971 | 1390 | CHRISTÈLE (0.96) | 1971 | 1390 |
| 3 | CHRYSTEL (0.37) | 1971 | 410 | FLORENCE (0.96) | 1969 | 8265 |
| 4 | CHRYSTELLE (0.38) | 1972 | 985 | ISABELLE (0.95) | 1966 | 23975 |
| 5 | CHRISTEL (0.38) | 1971 | 2095 | CHRYSTEL (0.95) | 1971 | 410 |
| 6 | CHRYSTELE (0.41) | 1971 | 630 | SANDRINE (0.95) | 1973 | 20840 |
| 7 | CORINE (0.42) | 1965 | 1230 | CENDRINE (0.94) | 1973 | 300 |
| 8 | GÉRALDINE (0.45) | 1978 | 455 | CHRISTEL (0.94) | 1971 | 2095 |
| 9 | CENDRINE (0.46) | 1973 | 300 | FRÉDÉRIQUE (0.93) | 1969 | 2615 |
| 10 | MAGALI (0.46) | 1978 | 4005 | ANNE-CATHERINE (0.92) | 1974 | 115 |

**D — brute avec décalage toléré** (décalage > 0 : le voisin est venu plus tard)

| rang | voisin | score | décalage | pic | max annuel | années présentes |
|---|---|---|---|---|---|---|
| 1 | FLORENCE | 0.27 | -2 | 1969 | 8265 | 126 |
| 2 | SYLVIE | 0.31 | -5 | 1964 | 27550 | 126 |
| 3 | STÉPHANIE | 0.31 | 5 | 1976 | 23515 | 126 |
| 4 | VALÉRIE | 0.34 | 1 | 1968 | 22550 | 126 |
| 5 | VÉRONIQUE | 0.34 | -5 | 1964 | 16205 | 125 |
| 6 | DELPHINE | 0.38 | 5 | 1978 | 7495 | 126 |
| 7 | CHRISTINE | 0.39 | -5 | 1963 | 16115 | 126 |
| 8 | CAROLINE | 0.39 | 5 | 1980 | 6255 | 126 |
| 9 | VIRGINIE | 0.40 | 5 | 1979 | 10540 | 123 |
| 10 | BÉATRICE | 0.42 | -5 | 1963 | 6210 | 126 |

### CAMILLE (filles)

Pic 1999, max annuel 7455, cumul 209870, 126 années présentes, popularité 2025 = 16.7.

**A — distance brute** (0 = mêmes popularités toutes les années)

| rang | voisin | score | pic | max annuel | années présentes |
|---|---|---|---|---|---|
| 1 | MATHILDE | 0.19 | 1998 | 5120 | 126 |
| 2 | CHARLOTTE | 0.22 | 1989 | 4595 | 126 |
| 3 | PAULINE | 0.25 | 1996 | 6090 | 126 |
| 4 | LÉA | 0.28 | 2001 | 10690 | 126 |
| 5 | LUCIE | 0.37 | 2004 | 4255 | 126 |
| 6 | CLÉMENCE | 0.37 | 2007 | 2575 | 126 |
| 7 | ELISE | 0.39 | 2010 | 1905 | 126 |
| 8 | JULIE | 0.40 | 1987 | 9935 | 126 |
| 9 | EMILIE | 0.41 | 1983 | 11585 | 126 |
| 10 | EVA | 0.43 | 2009 | 3330 | 126 |

**B — distance de forme** (0 = superposables une fois ramenées au sommet) et **C — corrélation** (1 = même rythme)

| rang | B forme (score) | pic | max annuel | C corrélation (score) | pic  | max annuel  |
|---|---|---|---|---|---|---|
| 1 | CLÉMENCE (0.15) | 2007 | 2575 | ANAÏS (0.99) | 1995 | 6560 |
| 2 | PAULINE (0.20) | 1996 | 6090 | JUSTINE (0.99) | 1994 | 5395 |
| 3 | MATHILDE (0.23) | 1998 | 5120 | CLÉMENCE (0.99) | 2007 | 2575 |
| 4 | ELISA (0.26) | 2002 | 2285 | MATHILDE (0.98) | 1998 | 5120 |
| 5 | CONSTANCE (0.27) | 2019 | 710 | CHARLOTTE (0.97) | 1989 | 4595 |
| 6 | PHILIPPINE (0.29) | 2023 | 300 | PAULINE (0.97) | 1996 | 6090 |
| 7 | EVA (0.30) | 2009 | 3330 | LUCILLE (0.97) | 1998 | 420 |
| 8 | HILAL (0.30) | 1999 | 50 | LUCIE (0.97) | 2004 | 4255 |
| 9 | NAWELLE (0.30) | 2004 | 60 | SALOMÉ (0.96) | 2005 | 1125 |
| 10 | JUSTINE (0.30) | 1994 | 5395 | ELISE (0.96) | 2010 | 1905 |

**D — brute avec décalage toléré** (décalage > 0 : le voisin est venu plus tard)

| rang | voisin | score | décalage | pic | max annuel | années présentes |
|---|---|---|---|---|---|---|
| 1 | LÉA | 0.17 | 5 | 2001 | 10690 | 126 |
| 2 | MATHILDE | 0.17 | -2 | 1998 | 5120 | 126 |
| 3 | CHARLOTTE | 0.21 | -1 | 1989 | 4595 | 126 |
| 4 | PAULINE | 0.22 | -2 | 1996 | 6090 | 126 |
| 5 | JULIE | 0.23 | -5 | 1987 | 9935 | 126 |
| 6 | EMILIE | 0.30 | -5 | 1983 | 11585 | 126 |
| 7 | EMMA | 0.35 | 5 | 2008 | 7075 | 126 |
| 8 | CLÉMENCE | 0.36 | 2 | 2007 | 2575 | 126 |
| 9 | LUCIE | 0.37 | 1 | 2004 | 4255 | 126 |
| 10 | ELISE | 0.39 | 0 | 2010 | 1905 | 126 |

### AALYAH (filles)

Pic 2023, max annuel 30, cumul 355, 26 années présentes, popularité 2025 = 0.5.

**A — distance brute** (0 = mêmes popularités toutes les années)

| rang | voisin | score | pic | max annuel | années présentes |
|---|---|---|---|---|---|
| 1 | ELLYA | 0.10 | 2022 | 20 | 24 |
| 2 | ELISHA | 0.10 | 2022 | 25 | 26 |
| 3 | AALIYA | 0.11 | 2023 | 25 | 24 |
| 4 | MASSILYA | 0.11 | 2021 | 20 | 26 |
| 5 | HANYA | 0.11 | 2018 | 30 | 27 |
| 6 | NALIA | 0.11 | 2019 | 25 | 25 |
| 7 | LIZY | 0.11 | 2015 | 40 | 24 |
| 8 | KAISSY | 0.11 | 2021 | 25 | 27 |
| 9 | INSSAF | 0.11 | 2014 | 25 | 27 |
| 10 | ZOYA | 0.11 | 2023 | 40 | 26 |

**B — distance de forme** (0 = superposables une fois ramenées au sommet) et **C — corrélation** (1 = même rythme)

| rang | B forme (score) | pic | max annuel | C corrélation (score) | pic  | max annuel  |
|---|---|---|---|---|---|---|
| 1 | HANYA (0.12) | 2018 | 30 | JAYA (0.99) | 2023 | 40 |
| 2 | AALIYA (0.12) | 2023 | 25 | NAYAH (0.99) | 2021 | 95 |
| 3 | ELISHA (0.12) | 2022 | 25 | AALIYAH (0.99) | 2023 | 345 |
| 4 | JALIA (0.12) | 2023 | 30 | ISRA (0.99) | 2023 | 240 |
| 5 | KYANA (0.13) | 2023 | 30 | ALYA (0.99) | 2023 | 1315 |
| 6 | LILA-ROSE (0.13) | 2014 | 30 | EVANA (0.99) | 2022 | 70 |
| 7 | LIZY (0.13) | 2015 | 40 | MANOA (0.99) | 2011 | 45 |
| 8 | ASIYA (0.13) | 2023 | 30 | ZAYNEB (0.99) | 2023 | 145 |
| 9 | RAYNA (0.13) | 2022 | 30 | TALYA (0.99) | 2023 | 265 |
| 10 | ANDREEA (0.13) | 2020 | 30 | ISALYS (0.99) | 2022 | 30 |

**D — brute avec décalage toléré** (décalage > 0 : le voisin est venu plus tard)

| rang | voisin | score | décalage | pic | max annuel | années présentes |
|---|---|---|---|---|---|---|
| 1 | KAISSY | 0.09 | -1 | 2021 | 25 | 27 |
| 2 | AALIYA | 0.09 | 2 | 2023 | 25 | 24 |
| 3 | KYANA | 0.10 | 1 | 2023 | 30 | 23 |
| 4 | KEISSY | 0.10 | -2 | 2020 | 25 | 27 |
| 5 | DJULIA | 0.10 | 5 | 2019 | 20 | 22 |
| 6 | KIANA | 0.10 | -2 | 2023 | 45 | 28 |
| 7 | YOMNA | 0.10 | 4 | 2020 | 20 | 22 |
| 8 | TAYSSIR | 0.10 | 2 | 2016 | 25 | 24 |
| 9 | TAYMIYA | 0.10 | 4 | 2016 | 20 | 21 |
| 10 | HAILIE | 0.10 | 3 | 2023 | 25 | 22 |

## B. Effet du plancher sur les voisins A (distance brute)

Nombre de couples (prénom, sexe) au-dessus de chaque plancher, sur 52340 :

| plancher | couples candidats |
|---|---|
| cumul ≥ 0 | 52340 |
| cumul ≥ 200 | 9416 |
| cumul ≥ 1000 | 3496 |
| max annuel ≥ 20 | 8995 |
| max annuel ≥ 50 | 4325 |
| cumul ≥ 200 et max annuel ≥ 20 | 8009 |

### JEAN (garçons)

| rang | cumul ≥ 0 | cumul ≥ 200 | cumul ≥ 1000 | max ≥ 20 | max ≥ 50 |
|---|---|---|---|---|---|
| 1 | PIERRE | PIERRE | PIERRE | PIERRE | PIERRE |
| 2 | FRANÇOIS | FRANÇOIS | FRANÇOIS | FRANÇOIS | FRANÇOIS |
| 3 | MICHEL | MICHEL | MICHEL | MICHEL | MICHEL |
| 4 | JOSEPH | JOSEPH | JOSEPH | JOSEPH | JOSEPH |
| 5 | ANDRÉ | ANDRÉ | ANDRÉ | ANDRÉ | ANDRÉ |
| 6 | PAUL | PAUL | PAUL | PAUL | PAUL |
| 7 | JACQUES | JACQUES | JACQUES | JACQUES | JACQUES |
| 8 | HENRI | HENRI | HENRI | HENRI | HENRI |
| 9 | LOUIS | LOUIS | LOUIS | LOUIS | LOUIS |
| 10 | DANIEL | DANIEL | DANIEL | DANIEL | DANIEL |

### GABRIEL (garçons)

| rang | cumul ≥ 0 | cumul ≥ 200 | cumul ≥ 1000 | max ≥ 20 | max ≥ 50 |
|---|---|---|---|---|---|
| 1 | VICTOR | VICTOR | VICTOR | VICTOR | VICTOR |
| 2 | ANTOINE | ANTOINE | ANTOINE | ANTOINE | ANTOINE |
| 3 | CHARLES | CHARLES | CHARLES | CHARLES | CHARLES |
| 4 | PAUL | PAUL | PAUL | PAUL | PAUL |
| 5 | CAMILLE | CAMILLE | CAMILLE | CAMILLE | CAMILLE |
| 6 | LOUIS | LOUIS | LOUIS | LOUIS | LOUIS |
| 7 | JULES | JULES | JULES | JULES | JULES |
| 8 | EDOUARD | EDOUARD | EDOUARD | EDOUARD | EDOUARD |
| 9 | CLÉMENT | CLÉMENT | CLÉMENT | CLÉMENT | CLÉMENT |
| 10 | ADRIEN | ADRIEN | ADRIEN | ADRIEN | ADRIEN |

### LOUISE (filles)

| rang | cumul ≥ 0 | cumul ≥ 200 | cumul ≥ 1000 | max ≥ 20 | max ≥ 50 |
|---|---|---|---|---|---|
| 1 | ALICE | ALICE | ALICE | ALICE | ALICE |
| 2 | JULIETTE | JULIETTE | JULIETTE | JULIETTE | JULIETTE |
| 3 | ANNA | ANNA | ANNA | ANNA | ANNA |
| 4 | GABRIELLE | GABRIELLE | GABRIELLE | GABRIELLE | GABRIELLE |
| 5 | JEANNE | JEANNE | JEANNE | JEANNE | JEANNE |
| 6 | LUCIE | LUCIE | LUCIE | LUCIE | LUCIE |
| 7 | ROSE | ROSE | ROSE | ROSE | ROSE |
| 8 | ELISE | ELISE | ELISE | ELISE | ELISE |
| 9 | CHARLOTTE | CHARLOTTE | CHARLOTTE | CHARLOTTE | CHARLOTTE |
| 10 | LÉA | LÉA | LÉA | LÉA | LÉA |

### NATHALIE (filles)

| rang | cumul ≥ 0 | cumul ≥ 200 | cumul ≥ 1000 | max ≥ 20 | max ≥ 50 |
|---|---|---|---|---|---|
| 1 | FLORENCE | FLORENCE | FLORENCE | FLORENCE | FLORENCE |
| 2 | VALÉRIE | VALÉRIE | VALÉRIE | VALÉRIE | VALÉRIE |
| 3 | CAROLINE | CAROLINE | CAROLINE | CAROLINE | CAROLINE |
| 4 | VÉRONIQUE | VÉRONIQUE | VÉRONIQUE | VÉRONIQUE | VÉRONIQUE |
| 5 | VIRGINIE | VIRGINIE | VIRGINIE | VIRGINIE | VIRGINIE |
| 6 | SYLVIE | SYLVIE | SYLVIE | SYLVIE | SYLVIE |
| 7 | ISABELLE | ISABELLE | ISABELLE | ISABELLE | ISABELLE |
| 8 | LAURENCE | LAURENCE | LAURENCE | LAURENCE | LAURENCE |
| 9 | SABINE | SABINE | SABINE | SABINE | SABINE |
| 10 | BÉATRICE | BÉATRICE | BÉATRICE | BÉATRICE | BÉATRICE |

### CAMILLE (filles)

| rang | cumul ≥ 0 | cumul ≥ 200 | cumul ≥ 1000 | max ≥ 20 | max ≥ 50 |
|---|---|---|---|---|---|
| 1 | MATHILDE | MATHILDE | MATHILDE | MATHILDE | MATHILDE |
| 2 | CHARLOTTE | CHARLOTTE | CHARLOTTE | CHARLOTTE | CHARLOTTE |
| 3 | PAULINE | PAULINE | PAULINE | PAULINE | PAULINE |
| 4 | LÉA | LÉA | LÉA | LÉA | LÉA |
| 5 | LUCIE | LUCIE | LUCIE | LUCIE | LUCIE |
| 6 | CLÉMENCE | CLÉMENCE | CLÉMENCE | CLÉMENCE | CLÉMENCE |
| 7 | ELISE | ELISE | ELISE | ELISE | ELISE |
| 8 | JULIE | JULIE | JULIE | JULIE | JULIE |
| 9 | EMILIE | EMILIE | EMILIE | EMILIE | EMILIE |
| 10 | EVA | EVA | EVA | EVA | EVA |

### AALYAH (filles)

| rang | cumul ≥ 0 | cumul ≥ 200 | cumul ≥ 1000 | max ≥ 20 | max ≥ 50 |
|---|---|---|---|---|---|
| 1 | ELLYA | ELLYA | NAYAH | ELLYA | MAYNA |
| 2 | ELISHA | ELISHA | KYLIE | ELISHA | ALYNA |
| 3 | AALIYA | AALIYA | TYANA | AALIYA | ERVA |
| 4 | MASSILYA | MASSILYA | HINA | MASSILYA | MEYLIE |
| 5 | HANYA | HANYA | MARYA | HANYA | NEYSSA |
| 6 | NALIA | NALIA | RAYHANA | NALIA | ELIZ |
| 7 | LIZY | LIZY | ESLEM | LIZY | SIENA |
| 8 | KAISSY | KAISSY | YLIANA | KAISSY | IMANI |
| 9 | INSSAF | INSSAF | TESNIME | INSSAF | AYANNA |
| 10 | ZOYA | ZOYA | KEYLIA | ZOYA | KAYLINE |

## C. Filtres E (même époque de pic) et F (même ordre de grandeur) sur la forme B, comparés à la distance brute A (cumul ≥ 200)

### JEAN (garçons) — pic 1944, niveau 10^2.1

Voisins de « B forme » écartés par chaque filtre : B + E (pic ± 5 ans) : 10, B + F (niveau × 3) : 10, B + E + F : 10. Voisins communs avec « A brute » : B forme : 1, B + E (pic ± 5 ans) : 2, B + F (niveau × 3) : 6, B + E + F : 2.

| rang | A brute | B forme | B + E (pic ± 5 ans) | B + F (niveau × 3) | B + E + F |
|---|---|---|---|---|---|
| 1 | PIERRE | GERVAIS | HERBERT | PIERRE | DANIEL |
| 2 | FRANÇOIS | NOËL | LUCAY | ANDRÉ | MICHEL |
| 3 | MICHEL | HUBERT | GERMINAL | DANIEL |  |
| 4 | JOSEPH | ROSAIRE | ALLAIN | MICHEL |  |
| 5 | ANDRÉ | IRÈNE | DANIEL | ROBERT |  |
| 6 | PAUL | JACQUES | FLOREAL | PAUL |  |
| 7 | JACQUES | SAUVEUR | MICHEL | MARCEL |  |
| 8 | HENRI | BERTIN | JAKIE | CLAUDE |  |
| 9 | LOUIS | RIGOBERT | HELMUTH | LOUIS |  |
| 10 | DANIEL | TOUSSAINT | JEAN-ANDRÉ | ANTOINE |  |

### GABRIEL (garçons) — pic 2017, niveau 10^2.0

Voisins de « B forme » écartés par chaque filtre : B + E (pic ± 5 ans) : 6, B + F (niveau × 3) : 10, B + E + F : 10. Voisins communs avec « A brute » : B forme : 0, B + E (pic ± 5 ans) : 0, B + F (niveau × 3) : 6, B + E + F : 4.

| rang | A brute | B forme | B + E (pic ± 5 ans) | B + F (niveau × 3) | B + E + F |
|---|---|---|---|---|---|
| 1 | VICTOR | AMBROISE | ANDI | VICTOR | VICTOR |
| 2 | ANTOINE | CALIXTE | CANDIDE | MARIUS | MARIUS |
| 3 | CHARLES | CLOVIS | ANTHIME | MARTIN | MARTIN |
| 4 | PAUL | FAUSTIN | ALBIN | JULES | JULES |
| 5 | CAMILLE | ANDI | WILLAN | CLÉMENT | LOUIS |
| 6 | LOUIS | ABEL | WILLYAM | ADRIEN | ARTHUR |
| 7 | JULES | CANDIDE | BAZIL | LOUIS | RAPHAËL |
| 8 | EDOUARD | ANTHIME | JASSER | ANTOINE | PAUL |
| 9 | CLÉMENT | ALBIN | KEONI | ALEXIS | LÉO |
| 10 | ADRIEN | MOUNIB | CASSIEN | ARTHUR | AXEL |

### LOUISE (filles) — pic 2014, niveau 10^2.0

Voisins de « B forme » écartés par chaque filtre : B + E (pic ± 5 ans) : 8, B + F (niveau × 3) : 7, B + E + F : 8. Voisins communs avec « A brute » : B forme : 3, B + E (pic ± 5 ans) : 2, B + F (niveau × 3) : 7, B + E + F : 2.

| rang | A brute | B forme | B + E (pic ± 5 ans) | B + F (niveau × 3) | B + E + F |
|---|---|---|---|---|---|
| 1 | ALICE | ANDRÉA | ALICE | ANNA | ALICE |
| 2 | JULIETTE | EULALIE | JULIETTE | ALICE | JULIETTE |
| 3 | ANNA | ANNA | COLOMBE | JULIETTE | EVA |
| 4 | GABRIELLE | OCTAVIE | ARMANCE | LÉONIE | LINA |
| 5 | JEANNE | HERMANCE | APPOLINE | ROSE | ELSA |
| 6 | LUCIE | ALICE | AUGUSTINE | LUCIE | ZOÉ |
| 7 | ROSE | ALEXINE | PRUDENCE | JEANNE | ALICIA |
| 8 | ELISE | OLIVE | LUCINE | CHARLOTTE | LILY |
| 9 | CHARLOTTE | VICTORINE | AZELINE | ADÈLE | LÉNA |
| 10 | LÉA | JULIETTE | JEANE | CLÉMENCE | SOFIA |

### NATHALIE (filles) — pic 1967, niveau 10^2.2

Voisins de « B forme » écartés par chaque filtre : B + E (pic ± 5 ans) : 3, B + F (niveau × 3) : 9, B + E + F : 9. Voisins communs avec « A brute » : B forme : 1, B + E (pic ± 5 ans) : 2, B + F (niveau × 3) : 6, B + E + F : 5.

| rang | A brute | B forme | B + E (pic ± 5 ans) | B + F (niveau × 3) | B + E + F |
|---|---|---|---|---|---|
| 1 | FLORENCE | VALÉRIE | VALÉRIE | VALÉRIE | VALÉRIE |
| 2 | VALÉRIE | CHRISTÈLE | CHRISTÈLE | VÉRONIQUE | VÉRONIQUE |
| 3 | CAROLINE | CHRYSTEL | CHRYSTEL | VIRGINIE | SYLVIE |
| 4 | VÉRONIQUE | CHRYSTELLE | CHRYSTELLE | SYLVIE | ISABELLE |
| 5 | VIRGINIE | CHRISTEL | CHRISTEL | STÉPHANIE | LAURENCE |
| 6 | SYLVIE | CHRYSTELE | CHRYSTELE | DELPHINE | CHRISTINE |
| 7 | ISABELLE | CORINE | CORINE | ISABELLE | CORINNE |
| 8 | LAURENCE | GÉRALDINE | VÉRONIQUE | LAURENCE | PATRICIA |
| 9 | SABINE | CENDRINE | MURIELLE | CHRISTINE | SOPHIE |
| 10 | BÉATRICE | MAGALI | FABIENNE | SEVERINE | CATHERINE |

### CAMILLE (filles) — pic 1999, niveau 10^2.0

Voisins de « B forme » écartés par chaque filtre : B + E (pic ± 5 ans) : 4, B + F (niveau × 3) : 4, B + E + F : 6. Voisins communs avec « A brute » : B forme : 4, B + E (pic ± 5 ans) : 2, B + F (niveau × 3) : 5, B + E + F : 4.

| rang | A brute | B forme | B + E (pic ± 5 ans) | B + F (niveau × 3) | B + E + F |
|---|---|---|---|---|---|
| 1 | MATHILDE | CLÉMENCE | PAULINE | CLÉMENCE | PAULINE |
| 2 | CHARLOTTE | PAULINE | MATHILDE | PAULINE | MATHILDE |
| 3 | PAULINE | MATHILDE | ELISA | MATHILDE | ELISA |
| 4 | LÉA | ELISA | HILAL | ELISA | JUSTINE |
| 5 | LUCIE | CONSTANCE | NAWELLE | EVA | AMÉLIE |
| 6 | CLÉMENCE | PHILIPPINE | JUSTINE | JUSTINE | LÉA |
| 7 | ELISE | EVA | FLORINE | JULIA | LUCIE |
| 8 | JULIE | HILAL | VALENTINE | VICTORIA | MÉLANIE |
| 9 | EMILIE | NAWELLE | MENDY | AMÉLIE | ANAÏS |
| 10 | EVA | JUSTINE | ALISSIA | JULIE | LISA |

### AALYAH (filles) — pic 2023, niveau 10^-0.1

Voisins de « B forme » écartés par chaque filtre : B + E (pic ± 5 ans) : 2, B + F (niveau × 3) : 0, B + E + F : 2. Voisins communs avec « A brute » : B forme : 4, B + E (pic ± 5 ans) : 3, B + F (niveau × 3) : 4, B + E + F : 3.

| rang | A brute | B forme | B + E (pic ± 5 ans) | B + F (niveau × 3) | B + E + F |
|---|---|---|---|---|---|
| 1 | ELLYA | HANYA | HANYA | HANYA | HANYA |
| 2 | ELISHA | AALIYA | AALIYA | AALIYA | AALIYA |
| 3 | AALIYA | ELISHA | ELISHA | ELISHA | ELISHA |
| 4 | MASSILYA | JALIA | JALIA | JALIA | JALIA |
| 5 | HANYA | KYANA | KYANA | KYANA | KYANA |
| 6 | NALIA | LILA-ROSE | ASIYA | LILA-ROSE | ASIYA |
| 7 | LIZY | LIZY | RAYNA | LIZY | RAYNA |
| 8 | KAISSY | ASIYA | ANDREEA | ASIYA | ANDREEA |
| 9 | INSSAF | RAYNA | ANFEL | RAYNA | ANFEL |
| 10 | ZOYA | ANDREEA | ISALYS | ANDREEA | ISALYS |

## D. Même sexe imposé ou non (A brute, cumul ≥ 200)

### JEAN (garçons)

Sur les deux sexes, 3 voisin(s) de l'autre sexe sur 10 : MARIE, ANNE, HÉLÈNE.

| rang | même sexe | deux sexes |
|---|---|---|
| 1 | PIERRE (g) | PIERRE (g) |
| 2 | FRANÇOIS (g) | MARIE (f) |
| 3 | MICHEL (g) | ANNE (f) |
| 4 | JOSEPH (g) | FRANÇOIS (g) |
| 5 | ANDRÉ (g) | HÉLÈNE (f) |
| 6 | PAUL (g) | MICHEL (g) |
| 7 | JACQUES (g) | JOSEPH (g) |
| 8 | HENRI (g) | ANDRÉ (g) |
| 9 | LOUIS (g) | PAUL (g) |
| 10 | DANIEL (g) | JACQUES (g) |

### GABRIEL (garçons)

Sur les deux sexes, 8 voisin(s) de l'autre sexe sur 10 : ANNA, JULIETTE, ALICE, GABRIELLE, ELISE, LUCIE, LOUISE, ROSE.

| rang | même sexe | deux sexes |
|---|---|---|
| 1 | VICTOR (g) | ANNA (f) |
| 2 | ANTOINE (g) | JULIETTE (f) |
| 3 | CHARLES (g) | ALICE (f) |
| 4 | PAUL (g) | VICTOR (g) |
| 5 | CAMILLE (g) | GABRIELLE (f) |
| 6 | LOUIS (g) | ELISE (f) |
| 7 | JULES (g) | LUCIE (f) |
| 8 | EDOUARD (g) | LOUISE (f) |
| 9 | CLÉMENT (g) | ROSE (f) |
| 10 | ADRIEN (g) | ANTOINE (g) |

### LOUISE (filles)

Sur les deux sexes, 4 voisin(s) de l'autre sexe sur 10 : LOUIS, GABRIEL, JULES, PAUL.

| rang | même sexe | deux sexes |
|---|---|---|
| 1 | ALICE (f) | ALICE (f) |
| 2 | JULIETTE (f) | JULIETTE (f) |
| 3 | ANNA (f) | LOUIS (g) |
| 4 | GABRIELLE (f) | GABRIEL (g) |
| 5 | JEANNE (f) | ANNA (f) |
| 6 | LUCIE (f) | GABRIELLE (f) |
| 7 | ROSE (f) | JEANNE (f) |
| 8 | ELISE (f) | JULES (g) |
| 9 | CHARLOTTE (f) | PAUL (g) |
| 10 | LÉA (f) | LUCIE (f) |

### NATHALIE (filles)

Sur les deux sexes, 8 voisin(s) de l'autre sexe sur 10 : STÉPHANE, CHRISTOPHE, FRANCK, OLIVIER, FRÉDÉRIC, LAURENT, SYLVAIN, ERIC.

| rang | même sexe | deux sexes |
|---|---|---|
| 1 | FLORENCE (f) | STÉPHANE (g) |
| 2 | VALÉRIE (f) | CHRISTOPHE (g) |
| 3 | CAROLINE (f) | FLORENCE (f) |
| 4 | VÉRONIQUE (f) | FRANCK (g) |
| 5 | VIRGINIE (f) | VALÉRIE (f) |
| 6 | SYLVIE (f) | OLIVIER (g) |
| 7 | ISABELLE (f) | FRÉDÉRIC (g) |
| 8 | LAURENCE (f) | LAURENT (g) |
| 9 | SABINE (f) | SYLVAIN (g) |
| 10 | BÉATRICE (f) | ERIC (g) |

### CAMILLE (filles)

Sur les deux sexes, 5 voisin(s) de l'autre sexe sur 10 : CLÉMENT, MAXIME, ADRIEN, ALEXIS, SIMON.

| rang | même sexe | deux sexes |
|---|---|---|
| 1 | MATHILDE (f) | CLÉMENT (g) |
| 2 | CHARLOTTE (f) | MATHILDE (f) |
| 3 | PAULINE (f) | MAXIME (g) |
| 4 | LÉA (f) | CHARLOTTE (f) |
| 5 | LUCIE (f) | PAULINE (f) |
| 6 | CLÉMENCE (f) | ADRIEN (g) |
| 7 | ELISE (f) | LÉA (f) |
| 8 | JULIE (f) | ALEXIS (g) |
| 9 | EMILIE (f) | SIMON (g) |
| 10 | EVA (f) | LUCIE (f) |

### AALYAH (filles)

Sur les deux sexes, 0 voisin(s) de l'autre sexe sur 10.

| rang | même sexe | deux sexes |
|---|---|---|
| 1 | ELLYA (f) | ELLYA (f) |
| 2 | ELISHA (f) | ELISHA (f) |
| 3 | AALIYA (f) | AALIYA (f) |
| 4 | MASSILYA (f) | MASSILYA (f) |
| 5 | HANYA (f) | HANYA (f) |
| 6 | NALIA (f) | NALIA (f) |
| 7 | LIZY (f) | LIZY (f) |
| 8 | KAISSY (f) | KAISSY (f) |
| 9 | INSSAF (f) | INSSAF (f) |
| 10 | ZOYA (f) | ZOYA (f) |

## E. Familles orthographiques (même forme normalisée, même sexe)

Dernière colonne : parmi les 10 voisins A (cumul ≥ 200), combien sont une variante orthographique d'un autre voisin de la même liste (doublons visuels).

Sur les 9416 couples de cumul ≥ 200, 3004 ont au moins une variante orthographique du même sexe dans le fichier (toutes tailles confondues).

| prénom | variantes (cumul) | variantes du prénom parmi ses 10 voisins A | voisins A variantes les uns des autres |
|---|---|---|---|
| JEAN (g) | — | 0 | 0 |
| GABRIEL (g) | GABRIËL (240), GABRÏEL (10), GABRIÈL (5) | 0 | 0 |
| LOUISE (f) | LOUÏSE (100) | 0 | 0 |
| NATHALIE (f) | — | 0 | 0 |
| CAMILLE (f) | — | 0 | 0 |
| AALYAH (f) | — | 0 | 0 |
| MARIE (f) | — | 0 | 0 |
| PIERRE (g) | — | 0 | 0 |
| MICHEL (g) | — | 0 | 0 |
| ANDRÉ (g) | ANDRE (210) | 0 | 0 |
| JEANNE (f) | — | 0 | 0 |
| LOUIS (g) | LOUÏS (110) | 0 | 0 |
| PHILIPPE (g) | — | 0 | 0 |
| RENÉ (g) | RENE (10) | 0 | 0 |
| ALAIN (g) | — | 0 | 0 |

## F. Entrée multiple (A brute, même sexe, cumul ≥ 200)

Trois lectures : voisins du **centre** (courbe moyenne des prénoms choisis), voisins **communs** (somme des distances à chacun), et ce que permettrait le navigateur avec des listes précalculées : la **fusion** des listes de chaque prénom (prénoms présents dans toutes les listes, classés par somme des distances), avec des listes de 10 ou de 20.

### LOUISE + ALICE (filles) — distance entre les deux : 0.331

Centre et communs ont 10 voisins en commun sur 10. Fusion de listes de 10 : 8 prénoms dans les deux listes, dont 8 parmi les 10 communs ; listes de 20 : 17 prénoms, dont 10 parmi les 10 communs.

| rang | centre | communs | fusion, listes de 10 | fusion, listes de 20 |
|---|---|---|---|---|
| 1 | JULIETTE | JULIETTE | JULIETTE | JULIETTE |
| 2 | ANNA | LUCIE | LUCIE | LUCIE |
| 3 | LUCIE | ANNA | ANNA | ANNA |
| 4 | GABRIELLE | ELISE | ELISE | ELISE |
| 5 | ELISE | GABRIELLE | GABRIELLE | GABRIELLE |
| 6 | JEANNE | JEANNE | JEANNE | JEANNE |
| 7 | CHARLOTTE | CHARLOTTE | CHARLOTTE | CHARLOTTE |
| 8 | ROSE | ROSE | LÉA | ROSE |
| 9 | MATHILDE | MATHILDE |  | MATHILDE |
| 10 | LÉA | LÉA |  | LÉA |

### JEAN + PIERRE (garçons) — distance entre les deux : 0.375

Centre et communs ont 10 voisins en commun sur 10. Fusion de listes de 10 : 9 prénoms dans les deux listes, dont 9 parmi les 10 communs ; listes de 20 : 16 prénoms, dont 10 parmi les 10 communs.

| rang | centre | communs | fusion, listes de 10 | fusion, listes de 20 |
|---|---|---|---|---|
| 1 | FRANÇOIS | FRANÇOIS | FRANÇOIS | FRANÇOIS |
| 2 | PAUL | PAUL | PAUL | PAUL |
| 3 | JOSEPH | JOSEPH | JOSEPH | JOSEPH |
| 4 | CHARLES | CHARLES | CHARLES | CHARLES |
| 5 | MICHEL | LOUIS | LOUIS | LOUIS |
| 6 | LOUIS | MICHEL | MICHEL | MICHEL |
| 7 | ANDRÉ | ANDRÉ | HENRI | ANDRÉ |
| 8 | HENRI | HENRI | JACQUES | HENRI |
| 9 | JACQUES | JACQUES | DANIEL | JACQUES |
| 10 | DANIEL | DANIEL |  | DANIEL |

## G. Département : les mêmes listes (A brute) calculées dans la zone

Sur les 101 départements : 258164 couples au total, 78914 de cumul ≥ 100 (de 120 à 2268 par département), 55796 de cumul ≥ 200. Poids brut de 10 voisins par couple de cumul ≥ 100 : ≈ 9470 ko avant gzip, répartis dans les 101 × 32 fichiers de séries.

### Département 75 — 7879 couples, matrices construites en 0.1 s

| plancher | couples candidats |
|---|---|
| tous | 7879 |
| cumul ≥ 50 | 3089 |
| cumul ≥ 100 | 2268 |
| cumul ≥ 200 | 1587 |
| max annuel ≥ 10 | 2667 |

**LOUISE (filles)** — dans le département : pic 2012, max annuel 625, 126 années présentes

| rang | 75, tous | 75, cumul ≥ 100 | France, cumul ≥ 200 |
|---|---|---|---|
| 1 | JEANNE | JEANNE | ALICE |
| 2 | ALICE | ALICE | JULIETTE |
| 3 | GABRIELLE | GABRIELLE | ANNA |
| 4 | LUCIE | LUCIE | GABRIELLE |
| 5 | JULIETTE | JULIETTE | JEANNE |
| 6 | SUZANNE | SUZANNE | LUCIE |
| 7 | ANNA | ANNA | ROSE |
| 8 | MADELEINE | MADELEINE | ELISE |
| 9 | MARGUERITE | MARGUERITE | CHARLOTTE |
| 10 | CHARLOTTE | CHARLOTTE | LÉA |

**GABRIEL (garçons)** — dans le département : pic 2012, max annuel 395, 126 années présentes

| rang | 75, tous | 75, cumul ≥ 100 | France, cumul ≥ 200 |
|---|---|---|---|
| 1 | VICTOR | VICTOR | VICTOR |
| 2 | JOSEPH | JOSEPH | ANTOINE |
| 3 | ANTOINE | ANTOINE | CHARLES |
| 4 | SIMON | SIMON | PAUL |
| 5 | EDOUARD | EDOUARD | CAMILLE |
| 6 | MAXIME | MAXIME | LOUIS |
| 7 | LOUIS | LOUIS | JULES |
| 8 | CHARLES | CHARLES | EDOUARD |
| 9 | PAUL | PAUL | CLÉMENT |
| 10 | ALEXANDRE | ALEXANDRE | ADRIEN |

### Département 09 — 985 couples, matrices construites en 0.0 s

| plancher | couples candidats |
|---|---|
| tous | 985 |
| cumul ≥ 50 | 459 |
| cumul ≥ 100 | 348 |
| cumul ≥ 200 | 221 |
| max annuel ≥ 10 | 405 |

**LOUISE (filles)** — dans le département : pic 1905, max annuel 25, 59 années présentes

| rang | 09, tous | 09, cumul ≥ 100 | France, cumul ≥ 200 |
|---|---|---|---|
| 1 | ANNA | ANNA | ALICE |
| 2 | BERTHE | BERTHE | JULIETTE |
| 3 | JOSEPHINE | JOSEPHINE | ANNA |
| 4 | NOELIE | NOELIE | GABRIELLE |
| 5 | ANGÈLE | ANGÈLE | JEANNE |
| 6 | LÉONTINE | LÉONTINE | LUCIE |
| 7 | MADELEINE | MADELEINE | ROSE |
| 8 | LÉONIE | LÉONIE | ELISE |
| 9 | PAULE | PAULE | CHARLOTTE |
| 10 | GERMAINE | GERMAINE | LÉA |

**GABRIEL (garçons)** — dans le département : pic 2023, max annuel 10, 71 années présentes

| rang | 09, tous | 09, cumul ≥ 100 | France, cumul ≥ 200 |
|---|---|---|---|
| 1 | JULES | JULES | VICTOR |
| 2 | BAPTISTE | BAPTISTE | ANTOINE |
| 3 | NOAH | NOAH | CHARLES |
| 4 | ARTHUR | ARTHUR | PAUL |
| 5 | ETHAN | ETHAN | CAMILLE |
| 6 | GABIN | LÉO | LOUIS |
| 7 | LÉO | NATHAN | JULES |
| 8 | NINO | MATHIS | EDOUARD |
| 9 | NATHAN | TOM | CLÉMENT |
| 10 | MATHIS | HUGO | ADRIEN |

## H. Coût du précalcul « toutes paires » (étape 2), national

Temps extrapolé d'un bloc de 500 lignes (numpy float32, un cœur) ; poids = 10 voisins × ≈ 12 octets par couple, avant gzip.

| plancher | couples | temps toutes paires (s) | poids brut des voisins (ko) |
|---|---|---|---|
| tous | 52340 | 24 | 6281 |
| cumul ≥ 200 | 9416 | 0.70 | 1130 |
| cumul ≥ 1000 | 3496 | 0.10 | 420 |

