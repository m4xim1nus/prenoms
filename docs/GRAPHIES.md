# Graphies — banc d'essai des clés de regroupement d'un même prénom

> Annexe de cadrage du cycle *Graphies* (`ROADMAP.md`, étape 1). Mesures
> faites le 30/11/2026 par Claude Code sur le Parquet de l'édition 2025 du
> fichier des prénoms Insee (`pipeline/data/raw/prenoms-2025.parquet`),
> niveau France entière (et département pour le contrôle C6). Les tableaux
> des sections A à I sont la sortie brute de
> `pipeline/explo/graphies_candidats.py`.
> **Décisions de Max du 30/11/2026 : section 4.** Retenu : K2 (accents et
> ponctuation) fusionné partout, K3 derrière un interrupteur « regrouper
> les graphies », nom = graphie dominante depuis 2012, popularité **F2
> partout** (`N` compté en familles), courbes + panneau graphies, K3 en
> national seulement.

## 1. Le problème : deux phénomènes sous le même mot

Le fichier compte 52 340 couples (prénom, sexe), un par graphie exacte. Le
site les traite tous séparément : JÉRÔME et JEROME sont deux prénoms, tout
comme MATHÉO et MATTÉO. Les graphies d'un même prénom recouvrent en fait
deux choses qu'il faut distinguer :

- **Un artefact de la source, les accents** (section A). La part des
  naissances sous une graphie accentuée glisse de 13 % en 2000 à 8,9 % en
  2010, puis remonte à 16,9 % en 2012 et 18,6 % aujourd'hui. Les couples
  témoins sont nets : CLEMENT passe de 0 en 2008 à 1 210 en 2010 et 535 en
  2012, pendant que CLÉMENT perd ce que CLEMENT gagne. On observe la même
  marche, au même moment, sur LEA, THEO et CHLOE. JEROME (13 050 en 1974)
  écrase JÉRÔME (1 500) avant 2000, puis s'efface. Aucun choix de parents
  ne produit ces sauts synchrones : c'est la saisie des registres, et donc
  du bruit pour toute lecture du site.
- **Des variantes réelles, choisies par les parents** : MATHÉO, MATTÉO,
  MATÉO, MATTEO (13 graphies) ; KYLIAN, KILLIAN, KILIAN, KYLLIAN (23) ;
  ALYA, ALIYA, ALIYAH, AALIYAH (42). Ici, regrouper est un **choix de
  lecture** : « le prénom » ou « l'orthographe ».

## 2. Les clés candidates

Une famille réunit les couples **du même sexe** qui ont la même clé. Chaque
clé contient la précédente.

| | Clé | Règle | Familles ≥ 2 graphies | Naissances hors graphie dominante | Ce que ça réunit en plus |
|---|---|---|---|---|---|
| K0 | aucune | graphie Insee exacte (état actuel) | 0 | 0 | — |
| **K1** | **accents** | `normaliser()` de l'index : sans diacritiques, minuscules | 4 904 | 1,41 M (1,6 %) | L'artefact des accents : JÉRÔME/JEROME, CLÉMENT/CLEMENT, MAËL/MAEL |
| K2 | ponctuation | K1 sans tiret, espace ni apostrophe | 5 260 | 1,45 M (1,7 %) | LÉO-PAUL/LÉOPAUL, ROSE-LINE/ROSELINE ; +356 familles, presque rien en naissances |
| **K3** | **graphie** | K2, puis h non initial supprimé, y → i, lettres doublées réduites | 9 084 | 4,77 M (5,4 %) | Les variantes : MATHÉO/MATTÉO, KYLIAN/KILLIAN, LIAM/LYAM, NOAH/NOA, CHLOÉ/CLOE. **Mais aussi** des paires que l'usage tient pour distinctes : MICHÈLE/MICHELLE, SIMONE/SIMONNE, RÉMI/RÉMY, MATHIEU/MATTHIEU, JEAN/JEHAN, YANN/IAN, YVAN/IVAN (section D, 93 familles dont la 2ᵉ sous-famille dépasse 5 000 naissances) |
| K4 | sonorité | K3 précédé de ph → f, qu/ck → k, c dur → k | 9 144 | 5,20 M (5,9 %) | RAPHAËL/RAFAEL, ISAAC/ISHAK, KARINE/CARINE, SOFIA/SOPHIA, MICKAEL/MICHAEL, STÉPHANE/STEFANE ; 104 familles de ce type |

Les deux dernières clés sont des règles maison, sans référence externe :
c'est déjà ce qui avait écarté la « même sonorité » au cycle Jumeaux. Elles
font des erreurs repérables (CHARLES/CARLES fusionnent parce que « ch »
perd son h ; CARLES pèse 115 naissances).

**Effets mesurés :**

- **Top 2025** (section E). K1 bouge à peine : LÉO passe 2ᵉ devant NOAH,
  MAËL gagne une place, ELIO passe de 17ᵉ à 12ᵉ. En K3, les familles fragmentées
  remontent : chez les filles, ALYA (21 graphies présentes en 2025) passe
  de 32ᵉ à **2ᵉ**, MIA de 21ᵉ à 5ᵉ, LINA de 17ᵉ à 6ᵉ ; chez les garçons,
  LIAM passe de 14ᵉ à 3ᵉ, ELIO de 17ᵉ à 5ᵉ et MATHÉO de 88ᵉ à 20ᵉ. Le
  classement par famille raconte une autre histoire que le classement par
  orthographe, sans que l'un soit plus vrai que l'autre.
- **Mesures dérivées** (section G). Sur les demi-vies (vidéo Fouloscopie,
  `BACKLOG.md` `[creuser]`), K0 compte 10 demi-vies d'un an ou moins, dont
  5 sont des artefacts de 2011 : CLEMENT, CELIA, CLEMENCE, LEONIE,
  RAPHAEL. Avec K1, il n'en reste que 5, toutes de vrais feux de paille
  (PAMELA, ALISON, JORDY, OPHÉLIE, MAËVA). **Toute mesure de forme d'une
  courbe demande au moins K1.**

## 3. Popularité d'une famille et coût

- **Popularité.** F1 = somme des popularités des graphies. Comme toutes
  partagent le même `N` (nombre de graphies diffusées du sexe, de l'année
  et de la zone), c'est la part de la famille × `N`, la formule actuelle
  appliquée à la famille. Elle reste comparable aux graphies seules
  (GABRIEL 2025 : 102,98 seul, 104,54 en famille K4) et se calcule par
  addition. F2 recompte `N` en familles : la popularité de **tous** les
  prénoms est multipliée par `N_fam / N`, qui ne dépend que du sexe, de
  l'année et de la clé (LOUISE 2025 passe de 80 à 48 en K4).
- **F1 mélange deux unités** (objection de Max, 30/11/2026) : le numérateur
  est une famille, mais le dénominateur « prénom moyen » compte des
  graphies. Et ce `N` est faussé par l'artefact lui-même. `N_fam / N` en
  K2 (garçons / filles), mesuré le 30/11 :

  | | 1900 | 1950 | 1990 | 2005 | 2009 | 2010 | 2011 | 2015 | 2025 |
  |---|---|---|---|---|---|---|---|---|---|
  | K2 | 1,00 / 1,00 | 0,99 / 0,97 | 0,97 / 0,94 | 0,99 / 0,98 | 0,99 / 0,98 | 0,94 / 0,90 | 0,91 / 0,86 | 0,90 / 0,87 | 0,90 / 0,88 |
  | K3 | 0,94 / 0,92 | 0,92 / 0,84 | 0,84 / 0,79 | 0,78 / 0,72 | 0,76 / 0,70 | 0,72 / 0,63 | 0,69 / 0,60 | 0,68 / 0,60 | 0,67 / 0,61 |

  À partir de 2010, les doublons sans accents gonflent `N` de 11 % chez
  les garçons et de 15 % chez les filles. **La popularité affichée
  aujourd'hui** (K0) **est donc surestimée d'autant pour tous les prénoms
  après 2010**, ce qui fait une marche sur chaque courbe en mode
  popularité. Le panneau « Prénoms diffusés » de la vue Globale porte la
  même marche. En K3, les variantes gonflent `N` de 6 % en 1900 et de 49 à
  64 % en 2025 : une partie de la « diversification » des prénoms
  (Fouloscopie) est une multiplication des orthographes. F2 sur la clé de
  base corrige un biais du site actuel ; F1 le garde.
- **F2, les maths vérifiées** (section I). Pour une clé K, par sexe, année
  (et département) : `indice_f = V_f × N_K / T`, avec `V_f` = somme des
  effectifs des graphies, `T` inchangé, `N_K` = nombre de familles dont au
  moins une graphie est diffusée. Contrôles sur tout le fichier, tous à
  l'erreur flottante près (≤ 6·10⁻¹⁴) : le prénom moyen vaut 1 pour chaque
  clé, en France comme dans les 101 départements (C1, C6) ; `T` ne bouge pas
  (C2) ; F2 = (somme des popularités actuelles) × `N_K / N_K0` (C3) ; K3
  calculé depuis les familles K2 = K3 calculé depuis les graphies, les clés
  s'emboîtent (C4) ; un prénom sans variante n'est que remis à l'échelle
  de l'année (C5, 649 882 cas). **Piège** (C7) : additionner des
  popularités déjà arrondies au centième décale jusqu'à 0,06. Le pipeline
  part toujours des effectifs.
- **Ce que F2 change ailleurs**, à reprendre à l'étape 2 :
  - toute la popularité est recalculée sur les familles K2 ; les points
    de contrôle de la SPEC §2 deviennent GABRIEL 2025 = 92,83 (102,98
    aujourd'hui), LOUISE 2025 = 70,59, MARIE 1950 = 102,89, GABRIEL Paris
    2025 = 17,01 ;
  - la marche de 2010 disparaît des courbes : un prénom sans variante,
    comme ARTHUR, voit sa popularité multipliée par 0,986 en 2009 et par
    0,905 en 2011 (filles : 0,984 puis 0,860) ;
  - tendances : le rapport de deux popularités porte le rapport des
    `N_K / T` des deux années, comme aujourd'hui, et les planchers
    s'appliquent à `V_f` ;
  - vue Globale : « Prénoms diffusés » devient `N_K2`, « le prénom moyen »
    devient `T / N_K2` ; `N_K3` peut s'y ajouter (« en regroupant les
    graphies ») ;
  - Similaires : la distance « même courbe » ne bouge pas avec un
    facteur commun à tous les prénoms d'une année (il s'annule dans
    `M_p − M_q`), mais la corrélation « même rythme » change un peu.
    Surtout, les couples deviennent des familles K2 : les voisins se
    recalculent sur les familles, avec le même code et une autre entrée.
    Le seuil fictif des absents devient `2 / (T / N_K2)` ;
  - limites à dire sur la page méthode : `V_f` additionne des effectifs
    arrondis à 5 (± 2 par graphie) et ignore les graphies sous le seuil
    de 3, ce qui en fait un plancher ; le rang d'une famille est calculé,
    pas celui de l'Insee.
- **Séries de familles précalculées en national** (section H) : 256
  fichiers, 6 ko gz au pire en K3 ou K4, 0,9 Mo au total, soit 16 869
  fichiers pour 18 000 tolérés. C'est peu. Les **calculer dans le
  navigateur** demanderait un seau par graphie : 7 seaux au 95ᵉ centile et
  jusqu'à 40 en K3 (671 ko gz pour ALYA), hors budget.
- **Index des familles d'un seul tenant** : 31 ko gz en K1, 80 ko en K3,
  trop lourd pour une première frappe. Il vaut mieux mettre l'étiquette de
  famille dans chaque ligne de `index/{lettre}.json` et la liste des
  graphies dans le fichier de séries de la famille (poids à mesurer à
  l'étape 2).
- **Top national par famille** : `annees/nat` ne garde que les graphies
  d'effectif ≥ 20. Un top par famille calculé sur ces fichiers perd
  jusqu'à 17 % d'une famille K3, et 5 à 7 familles du top 20 changent de
  rang. Il faudrait 126 fichiers « année par famille » en plus, ou des
  fichiers année sans plancher.
- **Département** : 3 232 fichiers de séries de familles dépasseraient la
  limite de Cloudflare (20 000). En département, la famille se calcule
  donc dans le navigateur (les fichiers année y sont complets, les séries
  tiennent dans au plus 32 seaux), ou bien on se limite au national.
- **Règle dure 4** (« tops cohérents avec `rang` ») : une famille n'a pas
  de rang Insee. Un top par famille aurait un rang calculé, ce que la page
  méthode devra dire.

Lecture de Claude, avant arbitrage : **K1 (ou K2, même coût) corrige une
erreur de la source**, ce qui en fait un candidat au regroupement par
défaut. **K3 est le bon niveau pour « le prénom »**, mais comme choix de
lecture affiché, pas imposé, à cause de MICHÈLE/MICHELLE et JEAN/JEHAN.
K4 ajoute peu (60 familles) pour des erreurs plus visibles.

## 4. Les questions tranchées (Max, 30/11/2026)

| # | Question | Ce que disent les chiffres | Décision |
|---|---|---|---|
| 1 | Quelle clé pour « même prénom » ? | K1/K2 : artefact seul, 1,6 % des naissances. K3 : variantes, 5,4 %, mais MICHÈLE/MICHELLE, RÉMI/RÉMY, JEAN/JEHAN. K4 : +RAPHAËL/RAFAEL, ISAAC/ISHAK, KARINE/CARINE | **K2 + K3** (Max, 30/11/2026, lecture de Claude acceptée) ; règles K3 affinées le même jour, §6 |
| 2 | Deux niveaux ? | Un regroupement **toujours actif** contre l'artefact (K1 ou K2), et un regroupement **au choix** (K3 ou K4) derrière un interrupteur « regrouper les graphies » ; ou un seul niveau | **Deux niveaux** : K2 toujours actif, K3 derrière l'interrupteur « regrouper les graphies » |
| 3 | Que montre l'écran par défaut ? | Graphies séparées (état actuel, fidèle au fichier) ; ou K1 fusionné partout (JEROME disparaît comme prénom à part, un top fusionné n'a plus le rang Insee) | **K2 fusionné** partout ; la page méthode dit que le rang d'une famille est calculé |
| 4 | Nom d'une famille | Graphie dominante sur le siècle (donne **JEROME** sans accent), dominante de l'année affichée (le nom change avec l'année), ou dominante depuis 2012, après l'artefact (JÉRÔME, CLÉMENT, MATHÉO) | **Dominante depuis 2012** |
| 5 | Popularité d'une famille | F1 somme (échelle inchangée, additive) ou F2 en familles (`N` compté en familles). Objection de Max : fusionner change le nombre de prénoms, donc le prénom moyen. Mesuré : l'artefact gonfle `N` de 11 à 15 % après 2010 (§3) | **F2 partout** (Max, 30/11/2026) : `N` compté en familles K2 par défaut, en familles K3 quand l'interrupteur est actif ; maths vérifiées en section I |
| 6 | Quelles vues ? | Courbes + panneau « graphies de ce prénom » (part de chaque graphie dans le temps) : séries précalculées, +256 fichiers. Top et tendances par famille : +126 fichiers en national, rang calculé. Similaires : il faudrait recalculer les jumeaux sur les familles, un autre banc | **Courbes + panneau graphies** ; top et tendances par famille K3 en option ; Similaires sans K3 dans ce cycle (mais recalculés sur les familles K2, conséquence de la question 3) |
| 7 | Département ? | National précalculé ; en département, calcul dans le navigateur (≤ 32 seaux) ou national seulement dans ce cycle, comme au cycle Jumeaux | **K3 en national seul** dans ce cycle ; K2, qui corrige l'artefact, s'applique aussi en département (`N_K2` par département) |

## 5. Reproduire

```
cd pipeline && uv run python explo/graphies_candidats.py data/raw/prenoms-2025.parquet --json ../site/static/data/2025
```

Le Parquet vient de `make download` (sha256 vérifié, `docs/SOURCES.md`) ;
`--json` (facultatif) pointe sur la sortie de `make build` pour les poids
réels des seaux. ≈ 4 min. Le script n'écrit rien : il imprime le Markdown
sur la sortie standard. Les prénoms tests sont dans la constante `TESTS` en
tête de script, et les clés dans `CLES`.

L'affinage du §6 se rejoue avec
`uv run python explo/graphies_regles.py data/raw/prenoms-2025.parquet`
(≈ 30 s), qui compare la clé K3 de la v1.2.0 à `cle_k3`.

## 6. Affinage des règles K3 (Max, 30/11/2026, après la v1.2.0)

Max, à la lecture des paires écartées : « EDDY/HÉDI, HARRY/ARI,
AHMED/HAMED, ADRIEN/HADRIEN, ÉDWIGE/HEDWIGE […] ce sont vraiment des
graphies du même prénom. Pareil, Aurèle/Orel/Aurel : même prénom. » Le
critère de K3 devient donc **« se prononce pareil »**, sans égard pour
l'étymologie. La lecture « l'usage les distingue » (§3, MICHÈLE/MICHELLE,
JEAN/JEHAN) est abandonnée. Max a délégué le réglage fin des règles.

Règles de `graphie()` (`pipeline/prenoms_pipeline/graphies.py`),
appliquées dans l'ordre à la clé K2 :

| # | Règle | Réunit | Garde-fou, mesuré |
|---|---|---|---|
| 1 | ph → f | RAPHAËL/RAFAEL, SOFIA/SOPHIA, PHILIPPE/FILIPE | — |
| 2 | « ch » dur → k : devant « ae », en fin de mot, devant une consonne | MICHAEL/MICKAEL, ERIC/ERICH, CHLOÉ/KLOÉ, CHRISTEL/KRISTEL | — |
| 3 | sch, sh → ch ; le « ch » restant (chuintant) est gardé | SACHA/SASHA, AICHA/AÏSHA, NATACHA/NATASHA | Sans cette règle, « sh » perd son h : SHANA/SANA, ALYSSA/ALISHA, ELISA/ELISHA, CHANEL/CANNELLE se mélangent |
| 4 | tous les autres h tombent, **initial compris** | ANNA/HANNA, HUGO/UGO, ÉLOÏSE/HÉLOÏSE, EDDY/HÉDI | Avant : h initial gardé |
| 5 | qu, ck, c dur → k | KARINE/CARINE, FRANCK/FRANK, LUCAS/LUKAS, MARC/MARK | — |
| 6 | y → i ; au → o, sauf dans « eau » | KYLIAN/KILIAN, LAURA/LORA, PAUL/POL, ORIANE/AURIANE | « eau » → o réunirait MARCEAU et MARCO |
| 7 | lettres doublées réduites | MATTÉO/MATÉO | — |
| 8 | e final muet après l, n, m, r | AURÈLE/AUREL/OREL, CYRIL/CYRILLE, RAYAN/RAYANE, MAXIME/MAXIM | Après n'importe quelle consonne, la règle réunit AHMED et AMÉDÉE (d), JOSÉ et JOSS (s) : la clé K2 a perdu l'accent |

Effet, sortie de `pipeline/explo/graphies_regles.py` (fin du document) :
32 448 familles K3 en v1.2.0, **29 317** désormais. 2 976 familles de la
v1.2.0 sont réunies (1,15 M naissances dans la deuxième sous-famille).
350 sont séparées (48 000 naissances), presque toutes des « sh » qui
avaient perdu leur h. Les vraies pertes sont petites : NICOLAS/NICHOLAS
(805 naissances), CHIARA/CIARA, ISHAK/ISAAK, JOSHUA/JOSUA.

Ce qui change à l'écran, en « Regroupées » : ANNA (16 orthographes dont
HANNA et HANNAH) passe 1ʳᵉ chez les filles en 2025. La popularité de
Louise passe de 49 à 46, parce qu'il y a moins de familles, donc un
prénom moyen plus gros. La clé K2 (toujours active) ne change pas.

Limites connues : la règle reste mécanique. Le « c » doux n'est pas
réuni au « s » (CÉLINE/SÉLINE), ni « z » à « s » (INÈS/INEZ). Un « ch »
dur devant une voyelle reste chuintant (NICHOLAS, ZACHARY). Le e final
après d, s ou t est gardé (MAUD/MAUDE séparés).

---

# Sortie du script (30/11/2026)

52 340 couples (prénom, sexe) France entière, 87 644 320 naissances 1900-2025.

## A. L'artefact des accents, année par année (France entière)

Part des naissances du fichier portant une graphie accentuée (au moins un diacritique), et quelques couples témoins. Une variation brutale d'une année sur l'autre ne peut pas venir des parents.

| année | % accentué |
|---|---|
| 1900 | 12.9 |
| 1920 | 14.6 |
| 1940 | 13.5 |
| 1950 | 14.1 |
| 1960 | 12.7 |
| 1970 | 16.5 |
| 1980 | 17 |
| 1990 | 13.4 |
| 2000 | 13.2 |
| 2004 | 12.2 |
| 2005 | 11.8 |
| 2006 | 11.3 |
| 2007 | 10.7 |
| 2008 | 10.4 |
| 2009 | 10.3 |
| 2010 | 8.9 |
| 2011 | 13 |
| 2012 | 16.9 |
| 2013 | 18.4 |
| 2014 | 16.8 |
| 2015 | 16.7 |
| 2018 | 18.5 |
| 2020 | 18.6 |
| 2022 | 18.7 |
| 2025 | 18.6 |

| graphie | 1974 | 1990 | 2000 | 2005 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2015 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLÉMENT (g) | 155 | 4 900 | 5 680 | 4 405 | 3 970 | 3 595 | 2 395 | 2 135 | 2 615 | 2 925 | 2 190 | 525 |
| CLEMENT (g) | 0 | 0 | 5 | 5 | 0 | 10 | 1 210 | 1 300 | 535 | 235 | 340 | 0 |
| LÉA (f) | 65 | 2 195 | 10 640 | 6 625 | 5 750 | 5 290 | 3 410 | 3 125 | 3 735 | 3 970 | 3 105 | 1 110 |
| LEA (f) | 0 | 0 | 0 | 5 | 5 | 10 | 1 900 | 1 800 | 755 | 390 | 555 | 55 |
| JÉRÔME (g) | 1 500 | 215 | 0 | 0 | 0 | 0 | 15 | 25 | 25 | 40 | 25 | 5 |
| JEROME (g) | 13 050 | 2 320 | 450 | 150 | 80 | 85 | 50 | 15 | 5 | 5 | 5 | 0 |
| THÉO (g) | 10 | 700 | 7 960 | 5 565 | 4 095 | 4 110 | 2 605 | 2 350 | 3 170 | 3 185 | 2 820 | 1 150 |
| THEO (g) | 0 | 0 | 5 | 5 | 5 | 10 | 1 430 | 1 320 | 635 | 305 | 410 | 50 |
| CHLOÉ (f) | 125 | 2 520 | 7 180 | 5 255 | 5 065 | 5 025 | 3 305 | 3 135 | 4 160 | 4 320 | 3 605 | 1 275 |
| CHLOE (f) | 0 | 0 | 0 | 5 | 5 | 5 | 1 850 | 1 725 | 725 | 330 | 535 | 30 |
| HÉLÈNE (f) | 2 950 | 2 455 | 530 | 285 | 210 | 165 | 110 | 95 | 130 | 120 | 90 | 175 |
| HELENE (f) | 0 | 0 | 0 | 0 | 0 | 0 | 65 | 55 | 25 | 10 | 25 | 5 |

## B. Couverture des clés (couples France entière, 1900-2025)

« Hors dominante » : naissances cumulées des graphies qui ne sont pas la plus donnée de leur famille, c'est-à-dire ce qui change sur une courbe quand on regroupe.

| clé | familles | familles ≥ 2 graphies | couples dans ces familles | graphies max | naissances hors dominante | % du fichier |
|---|---|---|---|---|---|---|
| K0 aucune | 52 340 | 0 | 0 | 1 | 0 | 0 |
| K1 accents | 46 474 | 4 904 | 10 770 | 6 | 1 413 825 | 1.61 |
| K2 ponctuation | 45 996 | 5 260 | 11 604 | 6 | 1 445 300 | 1.65 |
| K3 graphie | 32 448 | 9 084 | 28 976 | 42 | 4 771 185 | 5.44 |
| K4 sonorité | 31 498 | 9 144 | 29 986 | 42 | 5 204 375 | 5.94 |

Familles les plus nombreuses en K4, avec leurs cinq graphies les plus données :

| famille | sexe | graphies | cumul | premières graphies |
|---|---|---|---|---|
| alia | filles | 42 | 42 870 | ALYA, ALIYA, ALIYAH, ALIA, AALIYAH |
| nelia | filles | 31 | 16 415 | NELYA, NÉLIA, NÉLYA, NELIA, NELLYA |
| kelia | filles | 30 | 13 275 | KELYA, KÉLYA, KELIA, KÉLIA, KELLYA |
| melia | filles | 29 | 9 900 | MÉLIA, MELIA, MÉLYA, MELYA, MELIHA |
| inaia | filles | 28 | 32 120 | INAYA, INAYAH, INAÏA, INNAYA, YNAÏA |
| maelis | filles | 27 | 55 165 | MAELYS, MAËLYS, MAELIS, MAELISS, MAELLYS |
| kataleia | filles | 27 | 6 860 | CATALEYA, KATALEYA, CATALÉYA, KATALÉYA, KATHALEYA |
| liana | filles | 27 | 22 365 | LYANA, LIANA, LYANNA, LIYANA, LYHANA |
| isak | garçons | 26 | 34 885 | ISAAC, ISHAK, ISAAK, ISAC, ISAK |
| leia | filles | 25 | 11 690 | LEYA, LEÏA, LEIA, LÉYA, LÉÏA |
| timote | garçons | 25 | 45 310 | TIMOTHÉE, TIMOTHE, TIMOTHÉ, TIMOTÉ, TIMOTE |
| leina | filles | 25 | 10 890 | LEYNA, LEÏNA, LEINA, LÉYNA, LÉÏNA |

## C. Familles des prénoms tests

Toutes les graphies de la famille K4 (sonorité) du prénom test, avec la plus petite clé qui les rattache au test (K1 = déjà avec les accents seuls). Limité aux 10 plus données.

### JÉRÔME (garçons) — 5 graphies en K4, dominante sur le siècle : JEROME, en 2025 : JÉRÔME

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| JEROME | 181 925 | 0 | 1974 | 87.3 | K1 |
| JÉRÔME | 23 085 | 5 | 1974 | 11.1 | K0 |
| JÉROME | 2 120 | 0 | 1973 | 1 | K1 |
| JERÔME | 1 120 | 0 | 1973 | 0.5 | K1 |
| JÉRÖME | 25 | 0 | 1974 | 0 | K1 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 5 · K2 : 5 · K3 : 5 · K4 : 5.

### CLÉMENT (garçons) — 4 graphies en K4, dominante sur le siècle : CLÉMENT, en 2025 : CLÉMENT

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| CLÉMENT | 176 060 | 525 | 1998 | 97.5 | K0 |
| CLEMENT | 4 440 | 0 | 2011 | 2.5 | K1 |
| KLEMENT | 40 | 0 | 2002 | 0 | K4 |
| KLÉMENT | 20 | 0 | 2011 | 0 | K4 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 2 · K2 : 2 · K3 : 2 · K4 : 4.

### LÉA (filles) — 13 graphies en K4, dominante sur le siècle : LÉA, en 2025 : LÉA

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| LÉA | 209 780 | 1 110 | 2001 | 95.9 | K0 |
| LEA | 7 135 | 55 | 2010 | 3.3 | K1 |
| LEAH | 1 175 | 25 | 2000 | 0.5 | K3 |
| LÉAH | 450 | 15 | 2017 | 0.2 | K3 |
| LHEA | 65 | 0 | 2004 | 0 | K3 |
| LEHA | 55 | 0 | 1993 | 0 | K3 |
| LÉHA | 30 | 0 | 2014 | 0 | K3 |
| LÈA | 20 | 0 | 2012 | 0 | K1 |
| LEEAH | 15 | 0 | 2018 | 0 | K3 |
| LHÉA | 15 | 0 | 2010 | 0 | K3 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 4 · K2 : 4 · K3 : 13 · K4 : 13.

### MATHÉO (garçons) — 13 graphies en K4, dominante sur le siècle : MATHÉO, en 2025 : MATHÉO

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| MATHÉO | 55 830 | 695 | 2007 | 42.6 | K0 |
| MATTÉO | 37 375 | 500 | 2004 | 28.5 | K3 |
| MATÉO | 19 745 | 310 | 2004 | 15.1 | K3 |
| MATTEO | 6 840 | 325 | 2011 | 5.2 | K3 |
| MATHEO | 4 540 | 40 | 2010 | 3.5 | K1 |
| MATTHÉO | 3 460 | 20 | 2005 | 2.6 | K3 |
| MATEO | 2 960 | 135 | 2010 | 2.3 | K3 |
| MATTHEO | 295 | 5 | 2010 | 0.2 | K3 |
| MATHËO | 60 | 0 | 2019 | 0 | K1 |
| MATËO | 20 | 5 | 2015 | 0 | K3 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 4 · K2 : 4 · K3 : 13 · K4 : 13.

### KYLIAN (garçons) — 23 graphies en K4, dominante sur le siècle : KYLIAN, en 2025 : KYLIAN

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| KYLIAN | 31 080 | 175 | 2007 | 39 | K0 |
| KILLIAN | 21 955 | 5 | 2002 | 27.5 | K3 |
| KILIAN | 10 745 | 10 | 2005 | 13.5 | K3 |
| KYLLIAN | 9 105 | 5 | 2006 | 11.4 | K3 |
| KILYAN | 2 575 | 10 | 2009 | 3.2 | K3 |
| KYLIANN | 1 610 | 5 | 2007 | 2 | K3 |
| KILLYAN | 1 140 | 5 | 2005 | 1.4 | K3 |
| KILYANN | 400 | 0 | 2007 | 0.5 | K3 |
| KILIANN | 315 | 0 | 2004 | 0.4 | K3 |
| KYLLIANN | 140 | 0 | 2006 | 0.2 | K3 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 1 · K2 : 1 · K3 : 22 · K4 : 23.

### CHLOÉ (filles) — 23 graphies en K4, dominante sur le siècle : CHLOÉ, en 2025 : CHLOÉ

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| CHLOÉ | 160 140 | 1 275 | 2000 | 85.1 | K0 |
| CLOE | 12 490 | 0 | 2000 | 6.6 | K3 |
| CHLOE | 6 700 | 30 | 2010 | 3.6 | K1 |
| CLOÉ | 5 515 | 60 | 2012 | 2.9 | K3 |
| KLOE | 650 | 0 | 2009 | 0.3 | K4 |
| KLOÉ | 625 | 10 | 2013 | 0.3 | K4 |
| CHLOEE | 500 | 0 | 2001 | 0.3 | K3 |
| KHLOÉ | 445 | 15 | 2016 | 0.2 | K4 |
| CHLOË | 440 | 10 | 2013 | 0.2 | K1 |
| CHLOÉE | 165 | 0 | 1998 | 0.1 | K3 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 5 · K2 : 5 · K3 : 15 · K4 : 23.

### MAËL (garçons) — 7 graphies en K4, dominante sur le siècle : MAËL, en 2025 : MAËL

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| MAËL | 47 320 | 2 700 | 2022 | 58.2 | K0 |
| MAEL | 33 075 | 155 | 2009 | 40.7 | K1 |
| MAHEL | 650 | 15 | 2010 | 0.8 | K3 |
| MAHËL | 155 | 15 | 2022 | 0.2 | K3 |
| MAÉL | 30 | 5 | 2016 | 0 | K1 |
| MAËLL | 10 | 5 | 2024 | 0 | K3 |
| MAÊL | 5 | 0 | 2013 | 0 | K1 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 4 · K2 : 4 · K3 : 7 · K4 : 7.

### NOAH (garçons) — 8 graphies en K4, dominante sur le siècle : NOAH, en 2025 : NOAH

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| NOAH | 75 340 | 3 465 | 2008 | 66.5 | K0 |
| NOA | 34 845 | 715 | 2008 | 30.8 | K3 |
| NOHA | 2 960 | 60 | 2008 | 2.6 | K3 |
| NHOA | 100 | 0 | 2006 | 0.1 | K3 |
| NOÄ | 25 | 5 | 2011 | 0 | K3 |
| NÔA | 25 | 0 | 2011 | 0 | K3 |
| NÖA | 15 | 0 | 2012 | 0 | K3 |
| NOOA | 5 | 0 | 2015 | 0 | K3 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 1 · K2 : 1 · K3 : 8 · K4 : 8.

### RAPHAËL (garçons) — 12 graphies en K4, dominante sur le siècle : RAPHAËL, en 2025 : RAPHAËL

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| RAPHAËL | 161 475 | 3 285 | 2018 | 81.8 | K0 |
| RAFAEL | 18 410 | 540 | 2009 | 9.3 | K4 |
| RAPHAEL | 8 830 | 115 | 2011 | 4.5 | K1 |
| RAFAËL | 8 060 | 325 | 2017 | 4.1 | K4 |
| RAFFAEL | 345 | 10 | 2007 | 0.2 | K4 |
| RAFFAËL | 145 | 5 | 2020 | 0.1 | K4 |
| RAFAÈL | 30 | 0 | 2011 | 0 | K4 |
| RAPHÄEL | 15 | 0 | 2015 | 0 | K1 |
| RAFAÉL | 10 | 0 | 2013 | 0 | K4 |
| RAPHAÈL | 5 | 0 | 2023 | 0 | K1 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 6 · K2 : 6 · K3 : 6 · K4 : 12.

### ISAAC (garçons) — 26 graphies en K4, dominante sur le siècle : ISAAC, en 2025 : ISAAC

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| ISAAC | 29 400 | 2 660 | 2025 | 84.3 | K0 |
| ISHAK | 2 055 | 105 | 2018 | 5.9 | K4 |
| ISAAK | 950 | 60 | 2022 | 2.7 | K4 |
| ISAC | 725 | 60 | 2025 | 2.1 | K3 |
| ISAK | 425 | 40 | 2025 | 1.2 | K4 |
| ISHAC | 205 | 10 | 2012 | 0.6 | K3 |
| ISSAC | 195 | 20 | 2025 | 0.6 | K3 |
| ISSHAK | 160 | 5 | 2015 | 0.5 | K4 |
| YSAAC | 150 | 15 | 2023 | 0.4 | K3 |
| ISACK | 115 | 30 | 2025 | 0.3 | K4 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 5 · K2 : 5 · K3 : 13 · K4 : 26.

### ALYA (filles) — 42 graphies en K4, dominante sur le siècle : ALYA, en 2025 : ALYA

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| ALYA | 12 845 | 1 315 | 2025 | 30 | K0 |
| ALIYA | 7 425 | 340 | 2017 | 17.3 | K3 |
| ALIYAH | 7 040 | 420 | 2023 | 16.4 | K3 |
| ALIA | 5 225 | 245 | 2016 | 12.2 | K3 |
| AALIYAH | 4 205 | 305 | 2024 | 9.8 | K3 |
| ALYAH | 2 430 | 200 | 2022 | 5.7 | K3 |
| ALLYA | 625 | 20 | 2007 | 1.5 | K3 |
| ALLYAH | 395 | 10 | 2008 | 0.9 | K3 |
| AALYAH | 355 | 20 | 2023 | 0.8 | K3 |
| AALIYA | 320 | 25 | 2022 | 0.7 | K3 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 1 · K2 : 1 · K3 : 42 · K4 : 42.

### JEAN-CLAUDE (garçons) — 1 graphies en K4, dominante sur le siècle : JEAN-CLAUDE, en 2025 : JEAN-CLAUDE

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| JEAN-CLAUDE | 174 235 | 0 | 1947 | 100 | K0 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 1 · K2 : 1 · K3 : 1 · K4 : 1.

### ANAÏS (filles) — 9 graphies en K4, dominante sur le siècle : ANAÏS, en 2025 : ANAÏS

| graphie | cumul | 2025 | pic | part du cumul % | rattachée dès |
|---|---|---|---|---|---|
| ANAÏS | 133 680 | 345 | 1993 | 96.7 | K0 |
| ANAIS | 4 030 | 30 | 2010 | 2.9 | K1 |
| ANAYS | 235 | 5 | 2008 | 0.2 | K3 |
| ANNAIS | 210 | 0 | 2004 | 0.2 | K3 |
| ANNAÏS | 20 | 0 | 2011 | 0 | K3 |
| ANAÏSS | 15 | 0 | 2012 | 0 | K3 |
| ANAŸS | 10 | 0 | 2017 | 0 | K3 |
| ANAÎS | 5 | 0 | 2011 | 0 | K1 |
| ANNAYS | 5 | 0 | 2018 | 0 | K3 |

Graphies dans la famille selon la clé : K0 : 1 · K1 : 3 · K2 : 3 · K3 : 9 · K4 : 9.

## D. Faux amis possibles

Ce qu'une clé large réunit **au-delà des accents** : dans chaque famille K3 ou K4, on regroupe les graphies par clé K1 (accents seuls) et on garde les familles dont la **deuxième** sous-famille pèse ≥ 5 000 naissances. Ce sont les fusions qui se voient sur une courbe : variantes d'un même prénom, ou deux prénoms distincts confondus. Triées par le poids de la deuxième sous-famille.

### K3 graphie — 93 familles

| sexe | sous-familles K1 (cumul, pic de la graphie dominante) |
|---|---|
| filles | MICHÈLE 180 090 (1947) · MICHELLE 122 290 (1946) |
| filles | SIMONE 220 170 (1924) · SIMONNE 105 235 (1920) · SYMONE 10 (1908) |
| filles | DANIELLE 158 090 (1947) · DANIELE 84 595 (1947) · DANYELE 35 (1921) · DANNIELLE 10 (1943) |
| garçons | MATHIEU 152 675 (1986) · MATTHIEU 82 415 (1987) · MATTIEU 420 (2002) · MATIEU 30 (1979) |
| garçons | RÉMI 91 030 (1987) · RÉMY 74 490 (1990) |
| filles | JEANNINE 218 695 (1930) · JEANINE 49 520 (1932) · JEANINNE 305 (1927) · JEANNYNE 10 (1926) |
| garçons | MATHÉO 60 445 (2007) · MATTÉO 44 230 (2004) · MATÉO 22 725 (2004) · MATTHÉO 3 755 (2005) |
| garçons | NOAH 75 340 (2008) · NOA 34 910 (2008) · NOHA 2 960 (2008) · NHOA 100 (2006) |
| garçons | MATHIS 90 765 (2006) · MATHYS 29 350 (2010) · MATIS 6 680 (2006) · MATYS 3 915 (2007) |
| filles | SARAH 174 675 (2000) · SARA 28 775 (2008) · SAHRA 2 510 (1997) · SARRA 1 780 (1994) |
| garçons | YOANN 42 735 (1986) · YOHAN 24 950 (1988) · YOHANN 23 020 (1982) · YOAN 16 445 (1988) |
| garçons | KYLIAN 31 080 (2007) · KILLIAN 21 955 (2002) · KILIAN 10 745 (2005) · KYLLIAN 9 105 (2006) |
| garçons | JOHAN 35 465 (1988) · JOHANN 19 415 (1981) · JOAN 7 235 (2008) · JOANN 635 (2009) |
| filles | ROSELYNE 23 965 (1953) · ROSELINE 18 580 (1950) · ROSE-LINE 350 (1960) · ROSE-LYNE 55 (1950) |
| filles | CHLOÉ 167 290 (2000) · CLOE 18 070 (2000) · CHLOEE 665 (2001) · CLOEE 140 (2006) |
| filles | LINA 74 840 (2012) · LYNA 17 830 (2019) · LYNNA 780 (2014) · LYNAH 295 (2019) |
| filles | EVELYNE 128 375 (1953) · EVELINE 17 800 (1952) · EVE-LINE 15 (1961) |
| garçons | ALAN 21 105 (2000) · ALLAN 17 765 (1998) · ALANN 735 (2001) · ALHAN 180 (1998) |
| garçons | ANTHONY 173 785 (1988) · ANTONY 17 575 (1988) · ANTONI 1 800 (2001) · ANTHONNY 200 (1990) |
| garçons | LIAM 49 705 (2016) · LYAM 17 570 (2022) · LIHAM 1 695 (2015) · LYHAM 1 410 (2015) |
| filles | CORINNE 162 795 (1963) · CORINE 17 155 (1963) · CORRINE 660 (1963) · CORYNE 95 (1960) |
| garçons | TIMOTHÉE 24 995 (2013) · TIMOTHE 15 940 (2009) · TIMOTÉ 2 385 (2012) · THIMOTE 640 (2007) |
| garçons | MATHIAS 40 655 (2006) · MATTHIAS 15 780 (2001) · MATIAS 2 650 (2007) · MATTIAS 895 (2005) |
| filles | EMY 20 330 (2021) · EMMY 15 445 (2012) · EMI 860 (2012) · EMMI 165 (2008) |
| garçons | SAMY 18 800 (2002) · SAMI 15 270 (2008) · SAMMY 1 485 (1990) · SAMIH 355 (1997) |
| garçons | YANIS 66 460 (2007) · YANNIS 14 595 (2000) · YANISS 2 320 (2009) · IANIS 1 405 (2007) |
| garçons | SOAN 15 150 (2020) · SOHAN 14 580 (2019) · SOANN 1 805 (2020) · SOHANN 1 495 (2022) |
| filles | MIA 29 695 (2019) · MYA 14 360 (2020) · MIYA 3 175 (2019) · MYAH 485 (2020) |
| filles | ANNA 128 110 (2018) · ANA 13 300 (2016) · ANNAH 585 (2018) · ANAH 90 (2004) |
| filles | CHRISTELLE 155 720 (1972) · CHRISTÈLE 13 110 (1970) · CHRYSTELLE 9 980 (1972) · CHRYSTELE 4 690 (1971) |

### K4 sonorité — 104 familles

| sexe | sous-familles K1 (cumul, pic de la graphie dominante) |
|---|---|
| filles | MICHÈLE 180 090 (1947) · MICHELLE 122 290 (1946) |
| filles | SIMONE 220 170 (1924) · SIMONNE 105 235 (1920) · SYMONE 10 (1908) |
| garçons | MICKAEL 123 220 (1987) · MICHAEL 90 580 (1973) · MIKAEL 20 035 (1978) · MICAEL 850 (1979) |
| filles | DANIELLE 158 090 (1947) · DANIELE 84 595 (1947) · DANYELE 35 (1921) · DANNIELLE 10 (1943) |
| garçons | MATHIEU 152 675 (1986) · MATTHIEU 82 415 (1987) · MATTIEU 420 (2002) · MATIEU 30 (1979) |
| garçons | RÉMI 91 030 (1987) · RÉMY 74 490 (1990) |
| filles | JEANNINE 218 695 (1930) · JEANINE 49 520 (1932) · JEANINNE 305 (1927) · JEANNYNE 10 (1926) |
| filles | KARINE 121 120 (1972) · CARINE 46 070 (1973) · CARINNE 1 265 (1973) · KARINNE 910 (1969) |
| garçons | MATHÉO 60 445 (2007) · MATTÉO 44 230 (2004) · MATÉO 22 725 (2004) · MATTHÉO 3 755 (2005) |
| garçons | NOAH 75 340 (2008) · NOA 34 910 (2008) · NOHA 2 960 (2008) · NHOA 100 (2006) |
| garçons | MATHIS 90 765 (2006) · MATHYS 29 350 (2010) · MATIS 6 680 (2006) · MATYS 3 915 (2007) |
| filles | SARAH 174 675 (2000) · SARA 28 775 (2008) · SAHRA 2 510 (1997) · SARRA 1 780 (1994) |
| garçons | RAPHAËL 170 335 (2018) · RAFAEL 26 510 (2009) · RAFFAEL 490 (2007) |
| garçons | YOANN 42 735 (1986) · YOHAN 24 950 (1988) · YOHANN 23 020 (1982) · YOAN 16 445 (1988) |
| garçons | KYLIAN 31 080 (2007) · KILLIAN 21 955 (2002) · KILIAN 10 745 (2005) · KYLLIAN 9 105 (2006) |
| garçons | JOHAN 35 465 (1988) · JOHANN 19 415 (1981) · JOAN 7 235 (2008) · JOANN 635 (2009) |
| filles | ROSELYNE 23 965 (1953) · ROSELINE 18 580 (1950) · ROSE-LINE 350 (1960) · ROSE-LYNE 55 (1950) |
| filles | CHLOÉ 167 290 (2000) · CLOE 18 070 (2000) · KLOE 1 300 (2009) · CHLOEE 665 (2001) |
| filles | LINA 74 840 (2012) · LYNA 17 830 (2019) · LYNNA 780 (2014) · LYNAH 295 (2019) |
| filles | SOFIA 34 055 (2016) · SOPHIA 17 830 (2025) · SOFYA 680 (2017) · SOFIYA 200 (2023) |
| filles | EVELYNE 128 375 (1953) · EVELINE 17 800 (1952) · EVE-LINE 15 (1961) |
| garçons | ALAN 21 105 (2000) · ALLAN 17 765 (1998) · ALANN 735 (2001) · ALHAN 180 (1998) |
| garçons | ANTHONY 173 785 (1988) · ANTONY 17 575 (1988) · ANTONI 1 800 (2001) · ANTHONNY 200 (1990) |
| garçons | LIAM 49 705 (2016) · LYAM 17 570 (2022) · LIHAM 1 695 (2015) · LYHAM 1 410 (2015) |
| filles | CORINNE 162 795 (1963) · CORINE 17 155 (1963) · CORRINE 660 (1963) · CORYNE 95 (1960) |
| garçons | TIMOTHÉE 24 995 (2013) · TIMOTHE 15 940 (2009) · TIMOTÉ 2 385 (2012) · THIMOTE 640 (2007) |
| garçons | MATHIAS 40 655 (2006) · MATTHIAS 15 780 (2001) · MATIAS 2 650 (2007) · MATTIAS 895 (2005) |
| filles | EMY 20 330 (2021) · EMMY 15 445 (2012) · EMI 860 (2012) · EMMI 165 (2008) |
| garçons | SAMY 18 800 (2002) · SAMI 15 270 (2008) · SAMMY 1 485 (1990) · SAMIH 355 (1997) |
| garçons | YANIS 66 460 (2007) · YANNIS 14 595 (2000) · YANISS 2 320 (2009) · IANIS 1 405 (2007) |

## E. Le top 2025 par graphie et par famille (France entière)

Chaque famille est nommée par sa graphie la plus donnée en 2025 ; entre parenthèses, le nombre de graphies présentes en 2025 et le rang de la graphie dominante seule (K0).

### Garçons

| rang | K0 aucune | K1 accents | K3 graphie | K4 sonorité |
|---|---|---|---|---|
| 1 | GABRIEL 4 625 | GABRIEL 4 650 (2, K0 1ᵉ) | GABRIEL 4 695 (4, K0 1ᵉ) | GABRIEL 4 695 (4, K0 1ᵉ) |
| 2 | NOAH 3 465 | LÉO 3 590 (2, K0 3ᵉ) | NOAH 4 245 (4, K0 2ᵉ) | RAPHAËL 4 280 (6, K0 4ᵉ) |
| 3 | LÉO 3 420 | NOAH 3 465 (1, K0 2ᵉ) | LIAM 3 640 (9, K0 14ᵉ) | NOAH 4 245 (4, K0 2ᵉ) |
| 4 | RAPHAËL 3 285 | RAPHAËL 3 400 (2, K0 4ᵉ) | LÉO 3 595 (3, K0 3ᵉ) | LIAM 3 640 (9, K0 14ᵉ) |
| 5 | LOUIS 3 260 | LOUIS 3 265 (2, K0 5ᵉ) | ELIO 3 420 (10, K0 17ᵉ) | LÉO 3 595 (3, K0 3ᵉ) |
| 6 | JULES 3 040 | JULES 3 040 (1, K0 6ᵉ) | RAPHAËL 3 400 (2, K0 4ᵉ) | ELIO 3 420 (10, K0 17ᵉ) |
| 7 | ARTHUR 2 875 | LÉON 2 890 (2, K0 8ᵉ) | LOUIS 3 270 (3, K0 5ᵉ) | LOUIS 3 270 (3, K0 5ᵉ) |
| 8 | LÉON 2 835 | ARTHUR 2 875 (1, K0 7ᵉ) | JULES 3 040 (1, K0 6ᵉ) | ISAAC 3 090 (17, K0 11ᵉ) |
| 9 | ADAM 2 810 | MAËL 2 860 (3, K0 10ᵉ) | ARTHUR 2 905 (2, K0 7ᵉ) | JULES 3 040 (1, K0 6ᵉ) |
| 10 | MAËL 2 700 | ADAM 2 815 (2, K0 9ᵉ) | LÉON 2 900 (4, K0 8ᵉ) | ARTHUR 2 905 (2, K0 7ᵉ) |
| 11 | ISAAC 2 660 | ISAAC 2 715 (3, K0 11ᵉ) | MAËL 2 895 (6, K0 10ᵉ) | LÉON 2 900 (4, K0 8ᵉ) |
| 12 | SACHA 2 415 | ELIO 2 565 (4, K0 17ᵉ) | ISAAC 2 830 (9, K0 11ᵉ) | MAËL 2 895 (6, K0 10ᵉ) |
| 13 | MARCEAU 2 405 | EDEN 2 555 (4, K0 15ᵉ) | ADAM 2 825 (4, K0 9ᵉ) | ADAM 2 825 (4, K0 9ᵉ) |
| 14 | LIAM 2 340 | SACHA 2 415 (1, K0 12ᵉ) | EDEN 2 590 (7, K0 15ᵉ) | EDEN 2 590 (7, K0 15ᵉ) |
| 15 | EDEN 2 315 | MARCEAU 2 405 (1, K0 13ᵉ) | SACHA 2 415 (1, K0 12ᵉ) | SACHA 2 415 (1, K0 12ᵉ) |
| 16 | NOÉ 2 035 | LIAM 2 365 (2, K0 14ᵉ) | MARCEAU 2 405 (1, K0 13ᵉ) | MARCEAU 2 405 (1, K0 13ᵉ) |
| 17 | ELIO 2 005 | NOÉ 2 080 (3, K0 16ᵉ) | NOÉ 2 125 (7, K0 16ᵉ) | NOÉ 2 125 (7, K0 16ᵉ) |
| 18 | GABIN 1 925 | IMRAN 1 990 (3, K0 31ᵉ) | ELIOTT 2 095 (9, K0 29ᵉ) | ELIOTT 2 095 (9, K0 29ᵉ) |
| 19 | LUCAS 1 875 | GABIN 1 925 (1, K0 18ᵉ) | MOHAMED 2 080 (2, K0 21ᵉ) | MOHAMED 2 080 (2, K0 21ᵉ) |
| 20 | AARON 1 850 | LUCAS 1 875 (1, K0 19ᵉ) | MATHÉO 2 035 (9, K0 88ᵉ) | IMRAN 2 035 (7, K0 31ᵉ) |

### Filles

| rang | K0 aucune | K1 accents | K3 graphie | K4 sonorité |
|---|---|---|---|---|
| 1 | LOUISE 3 070 | LOUISE 3 075 (2, K0 1ᵉ) | LOUISE 3 075 (2, K0 1ᵉ) | LOUISE 3 075 (2, K0 1ᵉ) |
| 2 | JADE 2 925 | JADE 2 925 (1, K0 2ᵉ) | ALYA 2 970 (21, K0 32ᵉ) | ALYA 2 970 (21, K0 32ᵉ) |
| 3 | AMBRE 2 805 | AMBRE 2 805 (1, K0 3ᵉ) | JADE 2 925 (1, K0 2ᵉ) | JADE 2 925 (1, K0 2ᵉ) |
| 4 | ALMA 2 500 | ALMA 2 500 (1, K0 4ᵉ) | AMBRE 2 805 (1, K0 3ᵉ) | AMBRE 2 805 (1, K0 3ᵉ) |
| 5 | ALBA 2 360 | ALBA 2 360 (1, K0 5ᵉ) | MIA 2 690 (10, K0 21ᵉ) | MIA 2 690 (10, K0 21ᵉ) |
| 6 | ROSE 2 320 | EMMA 2 320 (2, K0 7ᵉ) | LINA 2 595 (10, K0 17ᵉ) | LINA 2 595 (10, K0 17ᵉ) |
| 7 | EMMA 2 310 | ROSE 2 320 (1, K0 6ᵉ) | ALMA 2 510 (2, K0 4ᵉ) | ALMA 2 510 (2, K0 4ᵉ) |
| 8 | ROMY 2 245 | ADÈLE 2 255 (3, K0 9ᵉ) | EMMA 2 400 (4, K0 7ᵉ) | EMMA 2 400 (4, K0 7ᵉ) |
| 9 | ADÈLE 2 225 | ROMY 2 245 (1, K0 8ᵉ) | ALBA 2 360 (1, K0 5ᵉ) | ALBA 2 360 (1, K0 5ᵉ) |
| 10 | ALICE 2 130 | ALICE 2 130 (1, K0 10ᵉ) | ANNA 2 320 (5, K0 15ᵉ) | ROSE 2 320 (1, K0 6ᵉ) |
| 11 | IRIS 2 105 | IRIS 2 110 (2, K0 11ᵉ) | ROSE 2 320 (1, K0 6ᵉ) | ANNA 2 320 (5, K0 15ᵉ) |
| 12 | LOU 2 040 | LOU 2 040 (1, K0 12ᵉ) | INAYA 2 290 (14, K0 14ᵉ) | INAYA 2 290 (14, K0 14ᵉ) |
| 13 | AGATHE 2 000 | INAYA 2 010 (3, K0 14ᵉ) | ROMY 2 275 (3, K0 8ᵉ) | ROMY 2 275 (3, K0 8ᵉ) |
| 14 | INAYA 1 990 | AGATHE 2 000 (1, K0 13ᵉ) | ADÈLE 2 260 (4, K0 9ᵉ) | ADÈLE 2 260 (4, K0 9ᵉ) |
| 15 | ANNA 1 925 | ANNA 1 925 (1, K0 15ᵉ) | IRIS 2 210 (5, K0 11ᵉ) | IRIS 2 210 (5, K0 11ᵉ) |
| 16 | NOUR 1 750 | NOUR 1 905 (3, K0 16ᵉ) | ALICE 2 140 (2, K0 10ᵉ) | ALICE 2 140 (2, K0 10ᵉ) |
| 17 | LINA 1 740 | MIA 1 835 (2, K0 21ᵉ) | LOU 2 040 (1, K0 12ᵉ) | SOFIA 2 135 (6, K0 29ᵉ) |
| 18 | CHARLIE 1 715 | ELENA 1 780 (6, K0 42ᵉ) | AGATHE 2 005 (2, K0 13ᵉ) | LOU 2 040 (1, K0 12ᵉ) |
| 19 | JULIA 1 685 | LINA 1 755 (3, K0 17ᵉ) | NOUR 1 905 (3, K0 16ᵉ) | AGATHE 2 005 (2, K0 13ᵉ) |
| 20 | OLIVIA 1 685 | EVA 1 740 (3, K0 26ᵉ) | ELENA 1 795 (8, K0 42ᵉ) | NOUR 1 905 (3, K0 16ᵉ) |

## F. Popularité d'une famille

Deux formules candidates, pour le sexe et l'année :

- **F1 somme** : `indice_famille = Σ indice_graphie` = `(Σ valeur / T) × N`, avec `N` = nombre de **graphies** diffusées. Additive, calculable dans le navigateur depuis les séries existantes. Lecture : « 100 = cent fois la graphie moyenne ».
- **F2 recalculée** : `(Σ valeur / T) × N_fam`, avec `N_fam` = nombre de **familles** diffusées. Lecture : « cent fois la famille moyenne » ; demande un `N_fam` par (sexe, année, zone) et par clé, et ne se compare plus aux popularités des graphies seules.

| clé | année | sexe | N graphies | N familles | N_fam / N |
|---|---|---|---|---|---|
| K1 | 1974 | garçons | 2 427 | 2 345 | 0.966 |
| K1 | 1974 | filles | 2 817 | 2 680 | 0.951 |
| K1 | 2000 | garçons | 4 437 | 4 406 | 0.993 |
| K1 | 2000 | filles | 5 103 | 5 055 | 0.991 |
| K1 | 2025 | garçons | 6 740 | 6 069 | 0.900 |
| K1 | 2025 | filles | 7 482 | 6 603 | 0.883 |
| K3 | 1974 | garçons | 2 427 | 2 065 | 0.851 |
| K3 | 1974 | filles | 2 817 | 2 260 | 0.802 |
| K3 | 2000 | garçons | 4 437 | 3 578 | 0.806 |
| K3 | 2000 | filles | 5 103 | 3 893 | 0.763 |
| K3 | 2025 | garçons | 6 740 | 4 518 | 0.670 |
| K3 | 2025 | filles | 7 482 | 4 554 | 0.609 |
| K4 | 1974 | garçons | 2 427 | 2 006 | 0.827 |
| K4 | 1974 | filles | 2 817 | 2 205 | 0.783 |
| K4 | 2000 | garçons | 4 437 | 3 439 | 0.775 |
| K4 | 2000 | filles | 5 103 | 3 788 | 0.742 |
| K4 | 2025 | garçons | 6 740 | 4 409 | 0.654 |
| K4 | 2025 | filles | 7 482 | 4 486 | 0.600 |

F2 = F1 × `N_fam / N` : le rapport ne dépend que du sexe, de l'année et de la clé, pas du prénom. Exemples (K4) :

| prénom | année | indice graphie seule | F1 somme | F2 recalculée | graphies présentes |
|---|---|---|---|---|---|
| MATHÉO | 2000 | 6.38 | 26.46 | 20.51 | 5 |
| MATHÉO | 2025 | 15.48 | 45.32 | 29.65 | 9 |
| KYLIAN | 2000 | 7.10 | 38 | 29.45 | 12 |
| KYLIAN | 2025 | 3.90 | 4.78 | 3.13 | 7 |
| ALYA | 2000 | 0.27 | 1.43 | 1.06 | 8 |
| ALYA | 2025 | 34.31 | 77.48 | 46.45 | 21 |
| LÉA | 2000 | 143.86 | 144.81 | 107.49 | 4 |
| LÉA | 2025 | 28.96 | 31.43 | 18.84 | 4 |
| GABRIEL | 2000 | 17.20 | 17.26 | 13.38 | 2 |
| GABRIEL | 2025 | 102.98 | 104.54 | 68.39 | 4 |
| LOUISE | 2000 | 35.09 | 35.09 | 26.05 | 1 |
| LOUISE | 2025 | 80.09 | 80.22 | 48.10 | 2 |

## G. Effet sur une mesure qui en dépend : la demi-vie

Demi-vie = années entre le pic et la première année à la moitié du pic ou moins, pour les séries de pic ≥ 500 naissances culminant au plus tard en 2015. Mesure de la vidéo Fouloscopie (carte d'identité d'un prénom, `BACKLOG.md` `[creuser]`).

| clé | séries | médiane (ans) | demi-vie ≤ 1 an | dont pic 2009-2011 |
|---|---|---|---|---|
| K0 aucune | 756 | 9 | 10 | 5 |
| K1 accents | 710 | 10 | 5 | 0 |
| K2 ponctuation | 711 | 10 | 5 | 0 |
| K3 graphie | 687 | 10 | 5 | 0 |
| K4 sonorité | 686 | 10 | 5 | 0 |

Les demi-vies ≤ 1 an en K0, et ce qu'elles deviennent en K1 :

| graphie | pic | demi-vie K0 | pic K1 | demi-vie K1 |
|---|---|---|---|---|
| PAMELA (f) | 1982 | 1 | 1982 | 1 |
| ALISON (f) | 1993 | 1 | 1993 | 1 |
| JORDY (g) | 1993 | 1 | 1993 | 1 |
| OPHÉLIE (f) | 1996 | 1 | 1996 | 1 |
| MAËVA (f) | 1998 | 1 | 2001 | 8 |
| CELIA (f) | 2011 | 1 | 2006 | 9 |
| CLEMENCE (f) | 2011 | 1 | 2006 | 13 |
| CLEMENT (g) | 2011 | 1 | 1998 | 16 |
| LEONIE (f) | 2011 | 1 | après 2015 | — |
| RAPHAEL (g) | 2011 | 1 | après 2015 | — |

## H. Coût

**Index des familles** (familles ≥ 2 graphies seulement, `{sexe: [[graphie, …], …]}`, graphies triées par cumul) — un seul fichier national :

| clé | familles | brut ko | gz ko |
|---|---|---|---|
| K1 | 4 904 | 110 | 31.4 |
| K3 | 9 084 | 285.1 | 79.9 |
| K4 | 9 144 | 294.6 | 82.4 |

**Courbe d'une famille calculée dans le navigateur** : il faut charger le seau `series/nat` de chaque graphie (crc32 mod 256). Seaux distincts par famille ≥ 2 graphies :

| clé | médiane | p95 | max | gz p95 ko | gz max ko |
|---|---|---|---|---|---|
| K1 | 2 | 3 | 6 | 54 | 105 |
| K3 | 2 | 7 | 40 | 123 | 671 |
| K4 | 2 | 8 | 40 | 131 | 671 |

(Seau `series/nat` : 17 ko gz en médiane ; budget SPEC §2 pour l'ajout d'un prénom : 35 ko.)

**Top par famille avec les fichiers existants** : `annees/nat/{annee}.json` ne garde que les graphies d'effectif ≥ 20. Ce qu'un top par famille y perd en 2025 (les fichiers département gardent tout) :

| clé | sexe | perte max % (top 200) | familles du top 200 qui changent de rang | dont dans le top 20 |
|---|---|---|---|---|
| K1 | garçons | 5.2 | 98 | 0 |
| K1 | filles | 7.1 | 114 | 4 |
| K3 | garçons | 12.3 | 132 | 6 |
| K3 | filles | 16.8 | 163 | 7 |
| K4 | garçons | 12.5 | 146 | 5 |
| K4 | filles | 16.8 | 154 | 5 |

**Séries de familles précalculées** (national, familles ≥ 2 graphies, même forme que `series/nat` : `[[valeur, indice] | null] × 126` par sexe, seau = crc32(graphie dominante) mod 256) :

| clé | fichiers | gz médiane ko | gz max ko | gz total Mo |
|---|---|---|---|---|
| K1 | 256 | 1.7 | 3.4 | 0.4 |
| K3 | 256 | 3.4 | 5.9 | 0.8 |
| K4 | 256 | 3.5 | 5.8 | 0.9 |

**Nombre de fichiers** (SPEC §2 : 16 613 aujourd'hui, test à 18 000, limite Cloudflare 20 000) : séries de familles précalculées en national = +256 ; fichiers année par famille en national = +126 ; séries de familles par département = +3 232, **au-delà de la limite**. En département, la famille se calcule donc dans le navigateur (fichiers année complets, séries dans au plus 32 seaux).

## I. Contrôles de la popularité F2 (décision de Max, 30/11/2026)

`indice_f = V_f × N_K / T`, avec `V_f` = somme des effectifs des graphies de la famille, `T` = somme de tous les effectifs (inchangé), `N_K` = nombre de familles diffusées pour la clé K, par sexe, année (et département). K0 = formule actuelle du site. Calcul en float64 depuis les effectifs.

| contrôle | écart max |
|---|---|
| C1 K0 : Σ indice = N_K (le prénom moyen vaut 1) | 0 |
| C1 K2 : Σ indice = N_K (le prénom moyen vaut 1) | 0 |
| C1 K3 : Σ indice = N_K (le prénom moyen vaut 1) | 0 |
| C2 K2 : T identique à K0 | 0 |
| C2 K3 : T identique à K0 | 0 |
| C3 K2 : F2 = (Σ popularités K0) × N_K / N_K0, écart relatif | 3.88e-16 |
| C3 K3 : F2 = (Σ popularités K0) × N_K / N_K0, écart relatif | 3.69e-16 |
| C4 K3 depuis K2 = K3 depuis les graphies (k3 = graphie(k2)) | 0 |
| C5 K2, famille d'une seule graphie : indice K0 × N_K2 / N_K0 (649 882 cas) | 2.84e-14 |
| C6 K2 par département (101 dont Mayotte) : Σ indice = N_K | 5.68e-14 |
| C7 K3 : Σ popularités arrondies − Σ exactes (à éviter : partir des effectifs) | 6.37e-02 |

**Points de contrôle du site** (SPEC §2) et leur valeur en F2 :

| prénom | sexe | année | zone | K0 (actuel) | K2 (défaut) | K3 (regroupé) |
|---|---|---|---|---|---|---|
| GABRIEL | garçons | 2025 | France | 102.98 | 92.83 | 70.08 |
| LOUISE | filles | 2025 | France | 80.09 | 70.59 | 48.83 |
| MARIE | filles | 1950 | France | 105.68 | 102.89 | 88.93 |
| GABRIEL | garçons | 2025 | 75 | 17.82 | 17.01 | 15.58 |
| JÉRÔME | garçons | 1974 | France | 8.69 | 82.33 | 72.78 |
| MATHÉO | garçons | 2025 | France | 15.48 | 14.67 | 30.37 |

JÉRÔME 1974 en K0 ne compte que la graphie accentuée (1 500 naissances) ; en K2 la famille réunit JEROME (13 050) et les autres.

**La marche de 2010 sur une courbe** : rapport K2 / K0 de la popularité, pour des prénoms sans variante d'accent ni de ponctuation :

| prénom | 2005 | 2008 | 2009 | 2010 | 2011 | 2012 | 2015 | 2025 |
|---|---|---|---|---|---|---|---|---|
| ARTHUR | 0.988 | 0.986 | 0.986 | 0.937 | 0.905 | 0.900 | 0.904 | 0.897 |
| JULES | 0.988 | 0.986 | 0.986 | 0.937 | 0.905 | 0.900 | 0.904 | 0.897 |
| ALICE | 0.984 | 0.985 | 0.984 | 0.902 | 0.860 | 0.867 | 0.872 | 0.880 |
| JADE | 0.984 | 0.985 | 0.984 | 0.902 | 0.860 | 0.867 | 0.872 | 0.880 |

---

# Sortie de explo/graphies_regles.py

Familles K3 v1.2.0 : 32 448 ; K3 actuelle : 29 317

### Réunies par la clé actuelle, séparées en v1.2.0 : 2976 familles, 1 153 040 naissances (2ᵉ sous-famille)

| 2ᵉ sous-famille | sexe | familles réunies (cumul 1900-2025) |
|---:|---|---|
| 91 430 | garçons | MICKAEL 123 325 / MICHAEL 91 430 / MIKAEL 20 460 |
| 47 355 | filles | KARINE 122 305 / CARINE 47 355 / KARIN 2 245 / CARIN 20 |
| 38 960 | filles | MURIEL 70 855 / MURIELLE 38 960 |
| 37 025 | garçons | CYRIL 88 990 / CYRILLE 37 025 |
| 29 615 | filles | ELOISE 36 790 / HÉLOÏSE 29 615 |
| 27 000 | garçons | RAPHAËL 170 335 / RAFAEL 27 000 / RAFFAELE 505 |
| 26 380 | filles | CHRISTELLE 186 205 / CHRISTEL 26 380 / KRISTELL 3 605 / KRISTELLE 875 |
| 23 615 | filles | ANNA 142 165 / HANNA 23 615 |
| 21 100 | filles | ELENA 41 660 / HELENA 21 100 |
| 17 905 | filles | SOFIA 34 970 / SOPHIA 17 905 |
| 13 850 | garçons | STÉPHANE 308 920 / STEPHAN 13 850 / STEFAN 3 120 / STEFANE 170 |
| 13 565 | garçons | RAYAN 48 490 / RAYANE 13 565 |
| 12 095 | filles | CATHY 28 245 / KATY 12 095 |
| 12 050 | garçons | SACHA 66 140 / SASHA 12 050 / SASCHA 410 |
| 11 640 | garçons | LUCA 18 250 / LUKA 11 640 / LUCKA 420 |
| 11 605 | garçons | FRANCK 177 730 / FRANK 11 605 / FRANC 1 570 |
| 11 255 | garçons | HUGO 156 470 / UGO 11 255 |
| 10 070 | filles | LOUANE 38 280 / LOU-ANN 10 070 |
| 9 625 | garçons | LUCAS 188 035 / LUKAS 9 625 / LUCKAS 415 |
| 9 240 | garçons | YASSINE 22 805 / YASSIN 9 240 |
| 9 050 | filles | LAUREEN 9 295 / LAURENE 9 050 / LORENE 3 840 / LOREN 1 305 |
| 8 625 | filles | ANAÉ 12 395 / HANAÉ 8 625 |
| 7 530 | filles | SOLÈNE 38 040 / SOLENN 7 530 |
| 7 145 | garçons | ADRIEN 139 540 / HADRIEN 7 145 |
| 6 920 | garçons | ERIC 321 890 / ERICK 6 920 / ERIK 3 155 / HERIC 100 |
| 6 760 | garçons | SOFIANE 25 065 / SOFIAN 6 760 / SOPHIAN 1 050 / SOPHIANE 950 |
| 6 705 | filles | MARYLINE 50 025 / MARILYN 6 705 |
| 6 565 | filles | ORIANE 13 360 / AURIANE 6 565 |
| 6 385 | filles | RACHEL 51 460 / RACHELLE 6 385 / RASHEL 20 |
| 6 280 | garçons | IMRAN 20 880 / IMRANE 6 280 / HIMRAN 10 |
| 6 140 | garçons | CAMILLE 83 095 / KAMIL 6 140 / CAMIL 2 795 / KAMILLE 120 |
| 5 750 | garçons | AYDEN 20 725 / HAYDEN 5 750 / AYDENE 20 |
| 5 615 | garçons | KARL 10 675 / CARL 5 615 / CARLE 70 |
| 5 530 | garçons | EDDY 25 540 / HEDI 5 530 |
| 4 860 | filles | YAELLE 5 335 / YAEL 4 860 |
| 4 855 | garçons | FRÉDÉRIC 328 070 / FREDERICK 4 855 / FREDERIK 1 185 |
| 4 790 | filles | CASSANDRA 24 805 / KASSANDRA 4 790 |
| 4 635 | garçons | MUSTAPHA 9 470 / MUSTAFA 4 635 |
| 4 565 | garçons | SOULEYMANE 6 345 / SOULEYMAN 4 565 |
| 4 445 | filles | CAMÉLIA 12 635 / KAMELIA 4 445 |
| 4 255 | filles | HAWA 7 025 / AWA 4 255 |
| 4 245 | filles | CHAIMA 11 575 / SHAIMA 4 245 / SCHAIMA 70 |
| 4 230 | filles | ABIGAËLLE 6 515 / ABIGAEL 4 230 / HABIGAELLE 5 |
| 4 170 | filles | CHANTAL 232 125 / CHANTALE 4 170 |
| 4 150 | filles | LAURINE 29 850 / LORINE 4 150 / LAURYN 2 215 / LORIN 270 |
| 4 120 | filles | MALLAURY 5 095 / MALLORY 4 120 |
| 4 095 | filles | ISABELLE 378 440 / ISABEL 4 095 |
| 4 025 | filles | IMENE 5 075 / IMEN 4 025 / HIMEN 30 / HIMENE 10 |
| 3 960 | filles | SASHA 8 690 / SACHA 3 960 / SASCHA 135 |
| 3 885 | garçons | HAKIM 10 285 / AKIM 3 885 / HAKIME 195 / AKIME 20 |
| 3 880 | garçons | AMINE 26 365 / AMIN 3 880 / HAMINE 60 / HAMIN 25 |
| 3 850 | filles | CAMILA 4 250 / KAMILA 3 850 |
| 3 690 | filles | ERINE 4 610 / ERIN 3 690 / HERINE 60 |
| 3 660 | filles | LAURIANE 19 335 / LORIANE 3 660 / LAURY-ANN 50 |
| 3 620 | filles | MARYAM 24 190 / MARIAME 3 620 |
| 3 615 | garçons | LOUKA 14 740 / LOUCA 3 615 / LOUCKA 280 |
| 3 555 | filles | AYLINE 4 325 / AYLIN 3 555 / HAYLINE 45 |
| 3 430 | garçons | MARWAN 8 260 / MARWANE 3 430 |
| 3 325 | garçons | AYMAN 4 770 / AYMANE 3 325 |
| 3 295 | garçons | MAXIME 224 690 / MAXIM 3 295 |

### Réunies en v1.2.0, séparées par la clé actuelle : 350 familles, 48 320 naissances (2ᵉ sous-famille)

| 2ᵉ sous-famille | sexe | familles réunies (cumul 1900-2025) |
|---:|---|---|
| 14 295 | filles | SHANA 14 780 / SANA 14 295 |
| 1 700 | filles | SHERINE 4 120 / SERINE 1 700 |
| 1 600 | filles | CHIARA 10 915 / CIARA 1 600 |
| 1 440 | garçons | ISHAK 2 120 / ISAAK 1 440 / ISSHAK 160 |
| 1 300 | filles | SHAINA 8 970 / SAÏNA 1 300 |
| 1 295 | filles | CYRINE 1 530 / CHIRINE 1 295 |
| 1 090 | garçons | JOSHUA 12 130 / JOSUA 1 090 |
| 1 035 | filles | CANNELLE 2 065 / CHANELLE 1 035 |
| 1 000 | garçons | SAYAN 1 820 / SHAYAN 1 000 |
| 885 | filles | AÏSHA 3 065 / AÏSSA 885 |
| 865 | filles | SIRINE 15 080 / SHIRINE 865 |
| 805 | garçons | NICOLAS 406 315 / NICHOLAS 805 |
| 795 | filles | CHARLINE 37 555 / CARLINE 795 |
| 730 | filles | SANIA 1 720 / SHANIA 730 |
| 650 | filles | ALYSSA 14 275 / ALISHA 650 |
| 625 | filles | CHERINE 2 530 / CERINE 625 |
| 625 | filles | SHEIMA 1 010 / SEYMA 625 |
| 605 | filles | SAYANA 675 / SHAYANA 605 |
| 540 | garçons | ISHAQ 3 075 / ISAAQ 540 / ISSHAQ 190 |
| 520 | garçons | SADI 870 / SHADY 520 |
| 490 | garçons | JOSH 605 / JOSS 490 |
| 445 | filles | ELISA 62 995 / ELISHA 445 |
| 375 | garçons | IHSAN 1 260 / ISHAN 375 |
| 360 | garçons | SAID 13 175 / SHAHID 360 |
| 310 | garçons | SHAHIN 1 210 / SAHIN 310 |
| 300 | garçons | SASHA 12 050 / SASA 300 |
| 280 | garçons | ISAAC 30 655 / ISHAC 280 / ISSHAC 20 |
| 270 | garçons | ASTON 280 / ASHTON 270 |
| 270 | filles | GHISLAINE 73 595 / GISHLAINE 270 |
| 260 | filles | CHARLY 815 / CARLY 260 |

---

# Vue globale : les orthographes dans les agrégats (30/11/2026)

> Question de Max (30/11/2026) : que mettre en toggle des panneaux de la
> vue Globale, et quelle analyse nouvelle tirer du cycle Graphies (dispersion
> des orthographes d'un même prénom ; part de la hausse du nombre de prénoms
> qui relève de la graphie) ? Mesures de
> `pipeline/explo/global_graphies.py`, qui passe par `graphies.py` (`cle_k2`,
> `cle_k3`, `libelles`, `fusionner`) : si les clés changent (la clé K3 est
> retouchée), rejouer le script. Les chiffres de cette section sont ceux de la
> clé K3 affinée (§6), rejoués après la fusion.

```
cd pipeline && uv run python explo/global_graphies.py data/raw/prenoms-2025.parquet
```

## Ce qui est retenu

- **Toggle « Orthographes : Séparées / Regroupées »** (`g=1`, France entière
  seulement, même segment que Courbes) sur les panneaux qui dépendent du
  nombre de prénoms : *Prénoms diffusés* (`N`) et *Le prénom moyen* (`T / N`).
  `T` (naissances) est identique aux deux niveaux (les effectifs s'additionnent
  sans perte) et la couverture de l'état civil ne dépend pas des prénoms : pas
  de toggle. Aucune donnée nouvelle : `graphies_regroupees` portait déjà `T` et
  `N_K3`. En K3 le nombre de prénoms diffusés passe de 6 043 à 4 170 chez les
  garçons en 2025 (6 584 à 4 248 chez les filles), le prénom moyen de 50 à 73
  naissances (garçons).
- **Panneau « Orthographes en plus »** : `100 × (N_K2 − N_K3) / N_K3`, soit
  pour 100 prénoms le nombre d'orthographes diffusées qui s'y ajoutent. De 10
  (garçons) et 11 (filles) en 1900 à 45 et 55 en 2025. Il se lit sans toggle :
  c'est la différence entre les deux niveaux de *Prénoms diffusés*. Aucune
  donnée nouvelle.
- **Panneau « Une autre orthographe que la principale »** : `100 × H / T`, `H`
  = naissances n'ayant pas l'orthographe la plus donnée (l'année même) de leur
  famille K3. Garçons 0,5 % en 1900, 7,5 % en 2000, 12,9 % en 2025 ; filles
  0,7 %, 7,1 %, 16,0 %. **Seule donnée ajoutée** : un entier `H` par sexe et par
  année dans `graphies_regroupees` (4ᵉ élément), `global/nat.json` passe de
  4,7 à 5,4 ko gz (budget de 8 ko inchangé).
- **Phrase sur la décomposition** de la hausse du nombre d'orthographes (section
  B) : de 1900 à 2025, 37 % vient d'orthographes nouvelles de prénoms déjà
  présents (34 % chez les garçons, 40 % chez les filles), le reste de prénoms
  nouveaux ; 44 % et 53 % sur 2000-2012. Calculée dans le
  navigateur depuis `N_K2` et `N_K3`, sans donnée de plus.

## Ce qui est écarté, et pourquoi

- **Le nombre effectif d'orthographes** (`1 / Σp²`, pondéré par les naissances,
  section D) : il dit la même chose que la part hors dominante (1,38 contre
  12,9 % chez les garçons en 2025) avec une unité que personne ne lit
  spontanément. On garde la part hors dominante.
- **Un panneau de décomposition empilée** (nouveaux prénoms / nouvelles
  orthographes) : le composant des panneaux ne trace que des courbes ; la
  décomposition est de toute façon la différence entre les deux niveaux du
  panneau *Prénoms diffusés*, et la phrase en donne le résumé. Après 2012 la
  hausse s'inverse (N baisse), la « part venue des orthographes » n'a plus de
  sens et la phrase ne parle que de la période entière.
- **Les familles les plus dispersées** (section F : MILAN 69 %, TÉLIO 61 %,
  MATHÉO 60 % ; TALIA 68 %, ELIANA 59 %, ALYA 56 %…) : parlant, mais c'est le rôle du panneau des graphies de la vue
  Courbes (« 5 orthographes »). Idée possible pour une vue « Orthographes » :
  hors périmètre de ce cycle.
- **La même mesure en département** : K3 est national seulement.

## Réserves de lecture

- **Seuil et arrondi.** Une orthographe donnée moins de 3 fois est absente, et
  les effectifs sont arrondis à 5 : `N_K2 − N_K3` et `H` sont des minimums.
  Section E : si l'on ignore les orthographes sous 20 naissances, la hausse
  reste, un peu plus faible (orthographes en plus : 30 pour 100 prénoms chez
  les garçons en 2025 contre 45 ; part hors dominante 10,6 % contre 12,9 %).
  Elle ne vient donc pas surtout d'orthographes de 3 à 15 naissances.
- **L'artefact des accents (2010-2012)** est neutralisé en amont : `N_K2` et
  `N_K3` sont déjà calculés après la fusion K2, et la part hors dominante est
  stable de 2007 à 2014 (12,7 % à 13,0 %, section G) alors que le `N` brut de
  l'Insee saute de 5 963 à 6 823 (garçons, 2009-2012).
- **K3 est une règle mécanique** : une partie des « autres orthographes » de
  1950 est faite de variantes qui existaient (MICHÈLE/MICHELLE,
  DANIELLE/DANIÈLE, EVELYNE/EVELINE : 4,0 % des filles). C'est de la dispersion
  réelle, mais pas un phénomène de mode des années 2000 ; les deux phrases du
  site ne l'attribuent pas.
- **Depuis 2012** : `N` baisse (6 144 à 6 043 chez les
  garçons, 6 955 à 6 584 chez les filles) mais la part hors dominante des filles
  continue de monter (14,6 % à 16,0 %) : la dispersion des orthographes
  progresse quand le nombre de prénoms recule.

## Autres idées non faites

- Part de la hausse due aux orthographes **par décennie** (section B) plutôt que
  sur la période entière.
- Nombre moyen d'orthographes par famille **pondéré par les naissances** (type
  « le prénom d'un bébé a en moyenne n orthographes en circulation »).
- Liste des familles les plus dispersées d'une année dans la vue Globale ou
  dans Top (« prénoms qui s'écrivent de dix façons »).
- Dispersion **par département** (K3 en navigateur, ≤ 32 seaux) : coûteux, pas
  de besoin exprimé.

## Sortie du script

724645 lignes nationales ; 42977 orthographes K2, 26575 familles K3.

### A. Nombre de prénoms, trois niveaux — garçons

`N0` = graphies brutes de l'Insee, `N2` = orthographes (accents et ponctuation réunis), `N3` = familles K3. `N2 − N3` = orthographes « en plus » dans les familles.

| annee | N0 | N2 | N3 | N2−N3 | N2/N3 |
|---|---|---|---|---|---|
| 1900 | 734 | 734 | 666 | 68 | 1,10 |
| 1925 | 1 091 | 1 082 | 993 | 89 | 1,09 |
| 1950 | 1 230 | 1 214 | 1 080 | 134 | 1,12 |
| 1975 | 2 481 | 2 403 | 1 979 | 424 | 1,21 |
| 2000 | 4 437 | 4 377 | 3 254 | 1 123 | 1,35 |
| 2010 | 6 377 | 5 973 | 4 157 | 1 816 | 1,44 |
| 2012 | 6 823 | 6 144 | 4 241 | 1 903 | 1,45 |
| 2025 | 6 740 | 6 043 | 4 170 | 1 873 | 1,45 |

### A. Nombre de prénoms, trois niveaux — filles

`N0` = graphies brutes de l'Insee, `N2` = orthographes (accents et ponctuation réunis), `N3` = familles K3. `N2 − N3` = orthographes « en plus » dans les familles.

| annee | N0 | N2 | N3 | N2−N3 | N2/N3 |
|---|---|---|---|---|---|
| 1900 | 999 | 999 | 903 | 96 | 1,11 |
| 1925 | 1 468 | 1 448 | 1 249 | 199 | 1,16 |
| 1950 | 1 628 | 1 585 | 1 305 | 280 | 1,21 |
| 1975 | 2 809 | 2 669 | 2 117 | 552 | 1,26 |
| 2000 | 5 103 | 5 031 | 3 516 | 1 515 | 1,43 |
| 2010 | 7 455 | 6 728 | 4 306 | 2 422 | 1,56 |
| 2012 | 8 019 | 6 955 | 4 415 | 2 540 | 1,58 |
| 2025 | 7 482 | 6 584 | 4 248 | 2 336 | 1,55 |

### B. Décomposition de la hausse de N (orthographes = N2)

`ΔN2 = ΔN3 + Δ(N2−N3)` : la hausse du nombre d'orthographes, partagée entre nouvelles familles (`ΔN3`) et nouvelles orthographes de familles qui existent déjà (`Δextra`).

### garçons

| période | ΔN2 | ΔN3 (familles) | Δextra (orthographes) | part orthographes (%) |
|---|---|---|---|---|
| 1950-1975 | 1 189 | 899 | 290 | 24,4 |
| 1975-2000 | 1 974 | 1 275 | 699 | 35,4 |
| 2000-2012 | 1 767 | 987 | 780 | 44,1 |
| 2012-2025 | -101 | -71 | -30 | 29,7 |

### filles

| période | ΔN2 | ΔN3 (familles) | Δextra (orthographes) | part orthographes (%) |
|---|---|---|---|---|
| 1950-1975 | 1 084 | 812 | 272 | 25,1 |
| 1975-2000 | 2 362 | 1 399 | 963 | 40,8 |
| 2000-2012 | 1 924 | 899 | 1 025 | 53,3 |
| 2012-2025 | -371 | -167 | -204 | 55,0 |

### C. Part des naissances hors de l'orthographe dominante de sa famille (%)

Orthographe dominante = la plus donnée l'année même dans la famille K3 ; naissances arrondies.

| annee | garçons | filles |
|---|---|---|
| 1900 | 0,5 | 0,7 |
| 1925 | 0,5 | 2,3 |
| 1950 | 0,6 | 4,0 |
| 1975 | 4,1 | 4,4 |
| 2000 | 7,5 | 7,1 |
| 2010 | 13,0 | 13,6 |
| 2012 | 13,0 | 14,6 |
| 2025 | 12,9 | 16,0 |

### D. Nombre effectif d'orthographes (1 / Σp², pondéré par les naissances)

« Pour un bébé tiré au hasard, combien d'orthographes comptait le prénom (famille K3) ? » 1 = une seule orthographe pratiquée.

| annee | garçons | filles |
|---|---|---|
| 1900 | 1,011 | 1,016 |
| 1925 | 1,012 | 1,052 |
| 1950 | 1,013 | 1,095 |
| 1975 | 1,104 | 1,115 |
| 2000 | 1,209 | 1,199 |
| 2010 | 1,384 | 1,410 |
| 2012 | 1,376 | 1,437 |
| 2025 | 1,376 | 1,490 |

### E. Sensibilité au seuil : on ignore les orthographes sous 20 naissances

Si la hausse venait surtout d'orthographes de 3 à 15 naissances, elle disparaîtrait ici.

### garçons

| annee | N2 | N3 | N2−N3 | hors dominante (%) | neff pondéré |
|---|---|---|---|---|---|
| 1900 | 294 | 283 | 11 | 0,31 | 1,01 |
| 1925 | 360 | 344 | 16 | 0,37 | 1,01 |
| 1950 | 380 | 354 | 26 | 0,43 | 1,01 |
| 1975 | 674 | 607 | 67 | 3,62 | 1,09 |
| 2000 | 1 222 | 1 002 | 220 | 6,32 | 1,17 |
| 2010 | 1 631 | 1 248 | 383 | 11,46 | 1,33 |
| 2012 | 1 695 | 1 300 | 395 | 11,24 | 1,31 |
| 2025 | 1 667 | 1 284 | 383 | 10,64 | 1,29 |

### filles

| annee | N2 | N3 | N2−N3 | hors dominante (%) | neff pondéré |
|---|---|---|---|---|---|
| 1900 | 373 | 361 | 12 | 0,47 | 1,01 |
| 1925 | 471 | 434 | 37 | 1,98 | 1,05 |
| 1950 | 535 | 469 | 66 | 3,70 | 1,09 |
| 1975 | 813 | 709 | 104 | 3,76 | 1,10 |
| 2000 | 1 368 | 1 089 | 279 | 5,25 | 1,14 |
| 2010 | 1 906 | 1 373 | 533 | 11,24 | 1,32 |
| 2012 | 1 928 | 1 379 | 549 | 12,06 | 1,34 |
| 2025 | 1 737 | 1 298 | 439 | 12,94 | 1,37 |

### F. Concentration : où se joue la dispersion en 2025 ?

### garçons

4170 familles, 1049 à plusieurs orthographes ; 12.9 % des naissances hors dominante ; les 20 familles les plus dispersées (en naissances hors dominante) en portent 35 % ; les 100 plus : 64 %.

| famille | naissances | orthogr. | hors dominante (%) | n effectif | orthographes |
|---|---|---|---|---|---|
| MILAN | 2 055 | 12 | 68,9 | 4,7 | MILAN, MYLAN, MILANN, MYLANN |
| TÉLIO | 590 | 5 | 61,0 | 3,5 | THÉLIO, TÉLIO, THÉLYO, TÉLYO |
| MATHÉO | 2 035 | 4 | 59,5 | 2,9 | MATTÉO, MATHÉO, MATÉO, MATTHÉO |
| NAHIL | 1 025 | 5 | 55,1 | 3,0 | NAHIL, NAHYL, NAÏL, NAYL |
| SOHAN | 1 870 | 7 | 52,9 | 2,5 | SOHAN, SOAN, SOANN, SOHANN |
| AYAN | 655 | 12 | 51,9 | 3,1 | AYAN, AYAAN, AYANE, AYANN |
| SOULEYMANE | 815 | 4 | 48,5 | 2,0 | SOULEYMANE, SOULEYMAN, SOULEIMANE, SOULEIMAN |
| MAYLONE | 530 | 7 | 47,2 | 2,7 | MAYLONE, MAYLON, MAYLONN, MAYLONNE |
| MAÉ | 1 625 | 2 | 45,5 | 2,0 | MAHÉ, MAÉ |
| ZAKARIA | 825 | 10 | 43,6 | 2,6 | ZAKARIA, ZAKARIYA, ZAKARYA, ZACKARIA |
| LUCA | 555 | 4 | 38,7 | 2,1 | LUCA, LUKA, LUCCA, LUCKA |
| LOAN | 860 | 4 | 37,8 | 2,2 | LOAN, LOANN, LOHAN, LOHANN |

### filles

4248 familles, 1239 à plusieurs orthographes ; 16.0 % des naissances hors dominante ; les 20 familles les plus dispersées (en naissances hors dominante) en portent 30 % ; les 100 plus : 61 %.

| famille | naissances | orthogr. | hors dominante (%) | n effectif | orthographes |
|---|---|---|---|---|---|
| TALIA | 940 | 11 | 67,6 | 4,0 | TALIA, THALIA, TALYA, THALYA |
| ELIANA | 790 | 13 | 58,9 | 3,0 | ELYANA, ELIANA, ELYANNA, ELIANNA |
| ALYA | 2 990 | 22 | 56,0 | 4,0 | ALYA, ALIYAH, ALIYA, AALIYAH |
| MALIA | 670 | 12 | 56,0 | 2,7 | MALYA, MALIA, MALIYA, MALYAH |
| MARYAM | 1 345 | 5 | 55,0 | 2,5 | MARYAM, MARIAM, MARIAME, MARIYAM |
| NAYA | 635 | 8 | 53,5 | 3,0 | NAYA, NAÏA, NAYAH, NAHIA |
| LILIA | 655 | 5 | 53,4 | 2,6 | LILIA, LILYA, LYLIA, LILYAH |
| ASSIA | 1 000 | 10 | 53,0 | 3,4 | ASSIA, ASSYA, ASSIYA, ASYA |
| NAÏLA | 665 | 8 | 51,1 | 2,3 | NAYLA, NAÏLA, NAÏLAH, NAYLAH |
| ARIA | 1 515 | 8 | 50,8 | 2,1 | ARIA, ARYA, AARYA, ARYAH |
| ANAYA | 585 | 9 | 50,4 | 3,1 | ANAYA, ANAYAH, ANAÏA, ANAÏAH |
| ELOÏSE | 1 105 | 3 | 48,4 | 2,0 | HÉLOÏSE, ELOÏSE, ELOYSE |

### G. Accents 2010-2012 : N0, N2, N3 et dispersion autour de l'artefact (garçons)

| annee | N0 | N2 | N3 | hors_dom |
|---|---|---|---|---|
| 2007 | 5 760 | 5 698 | 3 986 | 12,72 |
| 2008 | 5 925 | 5 844 | 4 072 | 12,96 |
| 2009 | 5 963 | 5 881 | 4 077 | 12,93 |
| 2010 | 6 377 | 5 973 | 4 157 | 13,01 |
| 2011 | 6 601 | 5 974 | 4 155 | 12,90 |
| 2012 | 6 823 | 6 144 | 4 241 | 12,98 |
| 2013 | 6 867 | 6 186 | 4 253 | 13,00 |
| 2014 | 6 957 | 6 276 | 4 318 | 12,98 |
