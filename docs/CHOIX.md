# Aide au choix — banc d'essai et définitions de la vue « Idées »

> Annexe de cadrage du cycle *Aide au choix* (`ROADMAP.md`). Mesures faites
> le 30/11/2026 par Claude Code sur le Parquet de l'édition 2025 du fichier
> des prénoms Insee (`pipeline/data/raw/prenoms-2025.parquet`), France
> entière et département. Les tableaux des sections A à J (après le `---`)
> sont la sortie brute de `pipeline/explo/choix_candidats.py`.
> **Décisions** : recommandations de Claude, adoptées par délégation de Max
> le 30/11/2026 (« ouvre le cycle, pars du principe que tes recos sont
> bonnes ») ; elles restent amendables à sa recette (§3).

## 1. Le besoin

Une sixième vue, **Idées** (`/idees`), pour des parents qui cherchent :

- « je donne des prénoms que j'aime, on m'en propose de **similaires** »
  (`BACKLOG.md`, entrée multiple, redemandée le 30/11/2026) ;
- des **filtres de profil** : « rare mais pas trop », « en hausse »,
  « intemporel », « pas celui de ma génération » ;
- une prise sur la **sonorité** (initiale, terminaison, longueur) et sur la
  **géographie** (NOLWENN dans le Finistère, GUILHEM dans les
  Pyrénées-Orientales).

Tout se joue dans le navigateur sur **un catalogue par sexe** précalculé par
le pipeline (`choix/{sexe}.json`, ≈ 80 ko gz) : filtrer 5 000 lignes et
calculer 5 000 distances sur 25 nombres est instantané, et c'est la seule
façon de croiser librement « comme Louise et Alice » avec « entre 50 et 199
naissances ». Écart assumé avec SPEC §1 (« le navigateur charge et trace »),
du même ordre que la jointure des tendances ; pas de DuckDB ni de calcul
lourd (`[refusé]` du backlog respecté).

## 2. Les définitions retenues

L'unité est la **famille K3** (« se prononce pareil », `docs/GRAPHIES.md`
§6), France entière, par sexe : un parent qui hésite sur MATTÉO veut savoir
combien d'enfants s'appellent [ma'teo], pas combien l'écrivent avec deux t.
`M` = log10(popularité F2 en familles K3), absent = effectif fictif 2
(`docs/JUMEAUX.md` §1) ; `W` = moyenne de `M` par fenêtre de 5 ans
(1901-1905 … 2021-2025, 25 fenêtres) ; `D` = moyenne de `M` par décennie.

| # | Question | Formule retenue | Lecture | Ce que disent les chiffres |
|---|---|---|---|---|
| 1 | **Nom d'une famille** | la graphie la plus donnée depuis 2012 **chez ce sexe** | JEAN chez les garçons, JEANNE chez les filles | Le libellé K3 des deux sexes confondus fait afficher en v1.3.1, dans le top regroupé, GABRIEL pour Gabrielle (890 filles), VALENTIN, MAËL, NOAH chez les filles, JEANNE, ALBANE chez les garçons : 11 familles du top 200 (section A). **Corrigé dans ce cycle**, Top et Tendances regroupés compris |
| 2 | **Catalogue** | familles présentes en 2025 ou d'au moins 20 naissances une année | « tout prénom donné aujourd'hui, et ceux qui l'ont été vraiment » | 4 823 familles de garçons, 5 223 de filles, 99,2 % des naissances du siècle (section B) ; un prénom aimé hors catalogue (jamais 20 naissances, absent en 2025) est « trop rare pour comparer » |
| 3 | **Naissances 2025** | six tranches : absent, 5-19 *très rare*, 20-49 *rare*, 50-199 *peu courant*, 200-999 *courant*, 1 000 et plus *très courant* | « rare mais pas trop » = rare + peu courant | Garçons : 653 / 2 755 / 662 / 473 / 210 / 70 familles ; les 70 « très courants » font 43 % des naissances (section C). Par défaut toutes sauf « absent » |
| 4 | **Tendance** | `t = moyenne(M[2023-2025]) − moyenne(M[2018-2020])`, en hausse si `10^t ≥ 1,5`, en baisse si `≤ 1/1,5`, au moins 20 naissances en 2025 | « donné une fois et demie plus (moins) souvent qu'il y a cinq ans, natalité mise à part » | Garçons : 394 en hausse (ELIO × 2,6, ISAAC × 1,7, MARCEAU), 817 stables (GABRIEL, RAPHAËL, LOUIS), 204 en baisse (LUCAS × 0,6, HUGO, ETHAN). En popularité, pas en effectifs : la natalité baisse pour tous (section D) |
| 5 | **Intemporel** | `min(D) ≥ −0,5` et `max(D) − min(D) ≤ 1,3`, au moins 20 naissances en 2025 | « donné à toutes les époques : jamais moins d'un tiers du prénom moyen d'une décennie, jamais plus de 20 fois d'écart entre deux décennies » | 17 garçons (PAUL, CHARLES, ANTOINE, JOSEPH, JEAN, FÉLIX, HENRI, PIERRE, ETIENNE…), 16 filles (MARIA, GABRIELLE, VIOLETTE, ELISABETH, HÉLÈNE, CLAIRE, IRÈNE, AGNÈS…) ; la version stricte (`min ≥ 0`, `écart ≤ 1`) n'en garde que 2 et 3 (section E) |
| 6 | **De retour** (code `r`) | au-dessus du prénom moyen dans une décennie d'avant 1950 et en 2021-2025, et au moins 10 fois moins donné au creux de 1960-1999 | « un prénom d'arrière-grand-parent revenu » | 23 garçons (LOUIS, JULES, LÉON, ARTHUR, MARCEAU, MARIUS, EMILE, AUGUSTE…), 31 filles (LOUISE, EMMA, ROSE, ADÈLE, ALICE, JEANNE, LÉONIE, JULIETTE…) ; un facteur 4 ajouterait GABRIEL, PAUL, VICTOR, JOSEPH (34 et 43) |
| 7 | **Nouveau** | jamais 20 naissances une année avant 1990, au moins 20 en 2025 | « apparu depuis une génération » | 791 garçons (NOAH, LIAM, EDEN, AYDEN…), 801 filles (MIA, INAYA, LYANA, ESMÉE…) |
| 8 | **Pas de ma génération** | écarter les familles du top 100 (naissances cumulées) d'une ou plusieurs décennies choisies, 1950 à 2010 | « pas un prénom de ma classe » | Années 1990 : écarte 23 des 100 premiers garçons de 2025 (GABRIEL, RAPHAËL, LÉO, LOUIS, ARTHUR…) et 21 filles (ANNA, LOUISE, EMMA, ALICE…) ; années 1980 : 8 et 6 (section F) |
| 9 | **« J'aime… »** | **B', même histoire** : `d_a = rms(Wc − Wc_a)`, `Wc = W − moyenne(W)` ; plusieurs prénoms aimés : **noyau** `score = Σ_a exp(−(d_a / 0,25)²)` ; classement par score décroissant | « les prénoms dont l'histoire a la même forme que celle de vos prénoms, à un facteur près ; un prénom proche de plusieurs des vôtres passe devant » | Voir le tableau ci-dessous et la section G |
| 10 | **Département** | `q = (naissances de la famille dans le dpt ÷ en France) ÷ (naissances du sexe dans le dpt ÷ en France)`, 1990-2025 ; un département par famille, celui de `q` max, si `q ≥ 3` et au moins 50 naissances dans le dpt | « trois fois plus donné dans ce département qu'en moyenne » | 1 184 familles de garçons, 1 117 de filles. Finistère : EWEN, ENORA, NOLWENN (× 7), MAÏWENN, GWENDAL ; Pyrénées-Atlantiques : IBAN, OIHAN, ENEKO (× 83) ; Corse-du-Sud : LISANDRU (× 331) ; GUILHEM → Pyrénées-Orientales × 15 ; ENZO, LOUISE, GABRIEL n'ont pas de département (section H) |
| 11 | **Sonorité** | « commence par », « finit par » (texte comparé sans accents ni casse) ; longueur : court (≤ 4 lettres), moyen (5-6), long (7 et plus) | | Familles ≥ 20 naissances : garçons 296 / 814 / 305, filles 268 / 811 / 379 ; terminaisons les plus données : -an, -el, -en, -io chez les garçons, -na, -ia, -ne, -ya chez les filles (section J) |

**Pourquoi B' et le noyau** (question 9). Les deux notions de la vue
Similaires ne conviennent pas ici :

- **A, même courbe** (distance brute) mêle forme et niveau : filtrée sur
  « peu courant », elle ne garde que les voisins les plus gros du filtre
  et rate le style (GABRIEL → ETIENNE, RÉMI, EMMANUEL) ;
- **C, même rythme** (corrélation) est piégée par le plancher des années
  absentes, qui monte avec le temps : un prénom minuscule apparu en 2010
  « monte » comme GABRIEL (GABRIEL + RAPHAËL → GASPARD, ELZÉAR, AMAYES,
  NESS, AMAZIGH…) ;
- **B'** compare la forme à un facteur près et laisse le niveau au filtre
  des naissances ; un prénom plat au plancher a une amplitude faible et ne
  ressemble pas à un prénom qui a chuté puis remonté.

Pour plusieurs prénoms, la **moyenne** des distances (les « voisins
communs ») échoue quand les prénoms aimés ont des histoires différentes —
cas courant : GABRIEL (déjà donné en 1900) + RAPHAËL (apparu vers 1970)
donnent CHOUAÏB, MAREK, MISHA, des prénoms plats « entre les deux ». Le
**min** (le plus proche de l'un) règle ce cas mais ignore les prénoms
proches de plusieurs. Le **noyau** fait les deux : il retrouve la moyenne
quand les prénoms aimés se ressemblent et le min sinon.

| Prénoms aimés | B' noyau (10 premiers) | Filtré sur 50-199 naissances en 2025 |
|---|---|---|
| LOUISE + ALICE | JULIETTE, CÉLESTINE, ANDRÉA, ALEXINE, NOÉLIE, HORTENSE, EULALIE, HERMANCE, ELISE, HONORINE | CÉLESTINE, NOÉLIE, THÉODORA, COLOMBE, FÉLICIA, LÉONA, ADÉLAÏDE, EUGÉNIE, ZÉLIA, MARTA |
| JULES + LÉON | GUSTAVE, OCTAVE, MARIUS, AUGUSTE, CÉLESTIN, HIPPOLYTE, ACHILLE, MARCEAU, SIMÉON, AUGUSTIN | HIPPOLYTE, SIMÉON, PAULIN, ERNEST, CLOVIS, LÉONCE, CALIXTE, THÉOPHILE, HONORÉ, JUSTIN |
| GABRIEL + RAPHAËL | SEBASTIAN, AMBROISE, NATHANIEL, ELOI, BAZIL, ADRIANO, LÉONARD, OLIVER, CÉLESTE, SVEN | SEBASTIAN, NATHANIEL, ADRIANO, OLIVER, SAAD, SIDY, LAMINE, OMER, YAMINE, DAOUD |
| CAMILLE + MANON | CLÉMENCE, JUSTINE, OCÉANE, MATHILDE, PAULINE, MAËVA, CHARLOTTE, CLÉMENTINE, AMÉLINE, ANAËLLE | JUSTINE, PAULINE, MAËVA, CLÉMENTINE, PHILIPPINE, FLAVIE, LAURINE, ADÉLIE, LUCY, AMANDA |
| MATTÉO (famille MATHÉO) | ENZO, LUCA, ESTEBAN, EVAN, RAYAN, LENNY, NOLAN, ILYES, LOAN, ELIOTT | RYAN, TITOUAN, KENZO, MARWAN, KELYAN, MELVIN, ELOUAN, LORIS, CÉLIAN, EWAN |

Réserve : la ressemblance porte sur l'histoire (125 ans de popularité),
pas sur le son ni sur l'origine du prénom ; elle rapproche des prénoms de
même époque et de même destin. C'est écrit dans la vue et sur la page
méthode.

## 3. La vue Idées

- **Réglages** : sexe (obligatoire), « Vos prénoms » (champ d'ajout, 8 au
  plus, les puces se retirent), **Filtres** : naissances en 2025 (six
  puces, plusieurs à la fois), tendance (en hausse, stable, en baisse),
  profil (intemporel, de retour, nouveau ; « ou » entre eux ; « revenu »
  se lisait « argent »), « pas à la mode
  dans les années » (1950 à 2010, plusieurs à la fois), commence par,
  finit par, longueur, typique d'un département (liste des départements
  qui ont au moins un prénom typique).
- **Phrase en clair** : « 212 prénoms de filles, 50 à 199 naissances en
  2025, classés par ressemblance avec Louise et Alice » ; sans prénom aimé,
  classés par naissances 2025.
- **Liste** : 30 lignes, « 30 de plus ». Chaque ligne : petite courbe de la
  popularité 1901-2025 (log, échelle propre à la ligne et d'au moins un
  facteur 10 : elle montre la forme, celle que compare la ressemblance ;
  une échelle commune aplatissait tout à la recette), le nom
  (ouvre ses courbes, orthographes regroupées), le nombre d'orthographes
  réunies, les naissances 2025 (« absent » sinon), la tendance (« ↗ × 2,6 »)
  si au moins 20 naissances, les profils, le département typique
  (« typique : Finistère »), et, avec plusieurs prénoms aimés, le plus proche
  (« comme Louise ») ; bouton « + » qui l'ajoute à vos prénoms.
- **Sous la liste** : « Voir vos prénoms en courbes › » (vue Courbes,
  orthographes regroupées).
- **Liens entrants** : la vue Similaires propose « D'autres idées comme
  Louise › ».
- **URL** : `s`, `p` (prénoms aimés, comme Courbes), `f` (tranches), `t`
  (tendances), `q` (profils), `ev` (décennies évitées), `deb`, `fin`, `l`
  (longueur), `dep` (département typique) ; `d` n'est pas lu (vue
  nationale, comme Similaires).

## 4. Le fichier `choix/{sexe}.json`

```
{"debut": 1901, "pas": 5, "lignes": [[clé, naissances 2025, tendance, profils, décennies, dpt, nb, [W × 25](, nom)], …]}
```

- `clé` : libellé K3 de la famille (clé de `graphies/nat`, ou le prénom K2
  s'il est seul) ; le site y arrive depuis un prénom tapé par le 4ᵉ
  élément de l'index ;
- `tendance` : `round(100 × t)`, `null` sous 20 naissances en 2025 ;
- `profils` : chaîne de lettres `i` (intemporel), `r` (revenu), `n`
  (nouveau), vide sinon ;
- `décennies` : masque de bits, bit `k` = top 100 de la décennie
  `1900 + 10k` ;
- `dpt` : code du département typique, `""` sinon ;
- `nb` : nombre d'orthographes de la famille chez ce sexe (1 si seule) ;
- `W` : `round(10 × W)` (pas de 0,1 en log10) ;
- `nom` : graphie affichée pour ce sexe, seulement si elle diffère de la
  clé (JEAN pour la clé JEANNE chez les garçons) ;
- lignes triées par naissances 2025 décroissantes, puis clé.

Poids mesuré (section I, puis `make check` avec `nb`) : 81 ko et 85 ko gz ;
budget **100 ko gz**. Deux fichiers de plus (16 997 au total).

## 5. Hors cycle

- Similarité **géographique** au sens « parts par département proches »
  (`BACKLOG.md`) : remplacée par le département typique, plus lisible ;
  la comparaison complète des profils départementaux reste `[creuser]`.
- Similarité **par le son** (phonétique) : seulement initiale, terminaison,
  longueur ; une vraie distance phonétique demanderait une source.
- Carte d'identité d'un prénom (pic, demi-vie), revenants à deux pics :
  le profil « revenu » en est une version simple ; la carte reste un cycle.

## 6. Reproduire

```
cd pipeline && uv run python explo/choix_candidats.py data/raw/prenoms-2025.parquet
```

Le Parquet vient de `make download` (sha256 vérifié, `docs/SOURCES.md`).
Prénoms aimés de test : constante `AIMES` en tête de script.

---

# Sortie du script (30/11/2026)

## A. Le nom d'une famille, par sexe

Le libellé K3 du cycle Graphies est choisi deux sexes confondus. Quand une famille réunit un prénom de garçon et son féminin muet (JEAN, JEANNE ; GABRIEL, GABRIELLE ; SIMON, SIMONE), l'un des deux sexes reçoit le nom de l'autre. Dans le top 2025 regroupé de la v1.3.1 :

| sexe | familles du top 200 dont le nom affiché n'est pas celui du sexe | exemples (affiché en v1.3.1 → nom du sexe) |
|---|---|---|
| garçons | 4 | MAÉ → MAHÉ, JEANNE → JEAN, SWANN → SWAN, ALBANE → ALBAN |
| filles | 7 | GABRIEL → GABRIELLE, ELIE → ELLIE, VALENTIN → VALENTINE, SACHA → SASHA, AÏNA → AYNA, MAËL → MAËLLE, NOAH → NOA |

## B. Le catalogue : combien de familles, selon le plancher

| sexe | plancher | familles | part des naissances 1900-2025 (%) | présentes en 2025 |
|---|---|---|---|---|
| garçons | toutes | 14326 | 100 | 4170 |
| garçons | max annuel ≥ 20 | 2977 | 98.87 | 2324 |
| garçons | **présent en 2025 ou max annuel ≥ 20** (retenu) | 4823 | 99.24 | 4170 |
| garçons | cumul ≥ 200 | 3232 | 99.12 | 2338 |
| filles | toutes | 14991 | 100 | 4248 |
| filles | max annuel ≥ 20 | 3455 | 98.82 | 2480 |
| filles | **présent en 2025 ou max annuel ≥ 20** (retenu) | 5223 | 99.16 | 4248 |
| filles | cumul ≥ 200 | 3606 | 99.03 | 2460 |

## C. Naissances 2025 par famille : tranches

Familles du catalogue. « 1 sur N » = un bébé du sexe sur N, en 2025, porte un prénom du bas de la tranche.

### Garçons — 302 690 naissances 2025 dans le fichier

| tranche | familles | part des naissances 2025 (%) | 1 sur N | exemples (plus fort cumul) |
|---|---|---|---|---|
| absent en 2025 | 653 | 0 | — | DIDIER, GILBERT, JEAN-CLAUDE, JEAN-MARC, JACKY, RÉGIS |
| 5 à 19 | 2755 | 6.5 | 60 538 | RENÉ, BERNARD, ROGER, GÉRARD, FRÉDÉRIC, LAURENT |
| 20 à 49 | 662 | 6.4 | 15 134 | ALAIN, ROBERT, CLAUDE, PATRICK, CHRISTOPHE, MAURICE |
| 50 à 99 | 294 | 6.5 | 6 053 | MICHEL, PHILIPPE, CHRISTIAN, FRANÇOIS, ERIC, STÉPHANE |
| 100 à 199 | 179 | 8.3 | 3 026 | ANDRÉ, JACQUES, JULIEN, MARC, ANTHONY, ROMAIN |
| 200 à 499 | 149 | 14.9 | 1 513 | PIERRE, DANIEL, HENRI, NICOLAS, GEORGES, DAVID |
| 500 à 999 | 61 | 14.1 | 605 | JEAN, MARCEL, JOSEPH, ALEXANDRE, ANTOINE, MAXIME |
| 1 000 et plus | 70 | 43.3 | 302 | LOUIS, PAUL, CHARLES, GABRIEL, LUCAS, RAPHAËL |

### Filles — 286 795 naissances 2025 dans le fichier

| tranche | familles | part des naissances 2025 (%) | 1 sur N | exemples (plus fort cumul) |
|---|---|---|---|---|
| absent en 2025 | 975 | 0 | — | GERMAINE, YVETTE, BRIGITTE, CORINNE, VIRGINIE, DOMINIQUE |
| 5 à 19 | 2790 | 7 | 57 359 | FRANÇOISE, MONIQUE, NATHALIE, JACQUELINE, SYLVIE, MARTINE |
| 20 à 49 | 691 | 7 | 14 339 | CATHERINE, MICHELLE, DENISE, MARCELLE, ANNIE, CÉCILE |
| 50 à 99 | 302 | 7 | 5 735 | ISABELLE, ANNE, SIMONE, NICOLE, EVELYNE, GISÈLE |
| 100 à 199 | 177 | 8.6 | 2 867 | MARGUERITE, JULIE, COLETTE, CLAIRE, PAULINE, LAURA |
| 200 à 499 | 164 | 18.6 | 1 433 | MADELEINE, HÉLÈNE, SOPHIE, CÉLINE, EMILIE, MANON |
| 500 à 999 | 67 | 16.8 | 573 | MARIE, SUZANNE, CAMILLE, MARIA, ELISE, INÈS |
| 1 000 et plus | 57 | 34.9 | 286 | JEANNE, LOUISE, LÉA, LUCIE, ALICE, SARAH |

## D. Tendance : popularité 2023-2025 contre 2018-2020

`t = mean(M[2023..2025]) − mean(M[2018..2020])`, affiché `10^t` (× 1,5 = hausse de moitié). Familles d'au moins 20 naissances en 2025 (plancher des tendances). Entre parenthèses : `10^t`.

### Garçons

| classe | familles | les plus donnés en 2025 |
|---|---|---|
| **en hausse** (× 1,5 et plus) | 394 | ELIO (2.6), ISAAC (1.7), MARCEAU (1.7), ANDRÉA (2.5), EZIO (2.2), MAHÉ (1.7), AYLAN (2.3), ZAYN (3.5), BASILE (1.5), CHARLIE (1.5) |
| **stable** | 817 | GABRIEL (1.0), RAPHAËL (0.9), NOAH (1.2), LIAM (0.9), LÉO (0.8), LOUIS (0.9), JULES (0.9), LÉON (1.4), ARTHUR (0.8), MAËL (1.0) |
| **en baisse** (÷ 1,5 et plus) | 204 | LUCAS (0.6), HUGO (0.6), ETHAN (0.7), MATHIS (0.6), NATHAN (0.6), TIAGO (0.5), TOM (0.6), TIMÉO (0.5), NOLAN (0.6), SAMUEL (0.7) |

### Filles

| classe | familles | les plus donnés en 2025 |
|---|---|---|
| **en hausse** (× 1,5 et plus) | 374 | ALMA (5.0), ALBA (7.1), GIULIA (1.6), ESMÉE (7.1), ARIA (1.7), AVA (2.1), LEÏA (2.1), ALBANE (2.2), CÉLESTE (1.5), LAYA (2.3) |
| **stable** | 871 | ANNA (1.0), LOUISE (0.9), ALYA (1.3), JADE (0.9), AMBRE (1.3), MIA (0.8), LINA (0.8), EMMA (0.7), ELENA (1.0), ROSE (1.0) |
| **en baisse** (÷ 1,5 et plus) | 213 | CHLOÉ (0.5), LÉA (0.6), MILA (0.4), SARAH (0.6), INÈS (0.4), LOLA (0.6), MARGAUX (0.6), LOUNA (0.6), LANA (0.6), CAMILLE (0.5) |

## E. Profils : « intemporel », « revenu », « nouveau »

Familles d'au moins 20 naissances en 2025. `D` = log10 de la popularité moyenne par décennie :

- **intemporel** : `min(D) ≥ −0,5` (jamais moins d'un tiers du prénom moyen de la décennie) et `max(D) − min(D) ≤ 1,3` (jamais plus d'un facteur 20 entre deux décennies) ;
- **revenu** : au-dessus du prénom moyen dans une décennie d'avant 1950 et en 2021-2025, et au moins 10 fois moins donné au creux de 1960-1999 (décennie la plus basse) que ces deux sommets ;
- **nouveau** : jamais 20 naissances une année avant 1990.

Variantes, en nombre de familles :

| sexe | intemporel `min ≥ 0`, `écart ≤ 1` | intemporel retenu | revenu, facteur 4 | revenu retenu (facteur 10) | nouveau depuis 1980 | nouveau retenu (1990) | nouveau depuis 2000 |
|---|---|---|---|---|---|---|---|
| garçons | 2 | 17 | 34 | 23 | 912 | 791 | 645 |
| filles | 3 | 16 | 43 | 31 | 946 | 801 | 632 |

### Garçons

| profil | familles | les plus donnés en 2025 |
|---|---|---|
| intemporel | 17 | PAUL, CHARLES, ANTOINE, JOSEPH, JEAN, FÉLIX, ARMAND, HENRI, ELIE, EDOUARD, PIERRE, MARC, ETIENNE, MAX, FRANÇOIS, DENIS, MARTIAL |
| revenu | 23 | LOUIS, JULES, LÉON, ARTHUR, MARCEAU, MARIUS, CAMILLE, EMILE, AUGUSTE, LUCIEN, ABEL, MARCEL, ADRIEN, GUSTAVE, GASTON, LÉOPOLD, ANTONIN, CÉLESTIN, AIMÉ, ERNEST, JUSTIN, ALPHONSE, EUGÈNE |
| nouveau | 791 | NOAH, LIAM, EDEN, AYDEN, IMRAN, SOHAN, EZIO, MAHÉ, AYLAN, ETHAN, ZAYN, MILO, TIAGO, KAYDEN, NAHIL, TIMÉO |

### Filles

| profil | familles | les plus donnés en 2025 |
|---|---|---|
| intemporel | 16 | MARIA, GABRIELLE, VIOLETTE, ELISABETH, ANGÈLE, HÉLÈNE, ALINE, RACHEL, CARMEN, CLAIRE, IRÈNE, AGNÈS, CLOTILDE, MARIANNE, SOLANGE, NELLY |
| revenu | 31 | LOUISE, EMMA, ROSE, ADÈLE, ALICE, JULIA, JEANNE, LÉONIE, JULIETTE, LÉA, CHARLOTTE, LUCIE, MARIA, SUZANNE, CLÉMENCE, ANDRÉA, VALENTINE, JOSÉPHINE, MADELEINE, EMILIE, ROSALIE, BLANCHE, AUGUSTINE, CÉLESTINE, PAULINE, AIMÉE, COLETTE, EUGÉNIE, JULIE, CLÉMENTINE, LÉONTINE |
| nouveau | 801 | MIA, INAYA, LYANA, ESMÉE, ARIA, LUNA, JANA, MILA, LEÏA, NELYA, THÉA, ELIANA, LAYA, AYLA, ELLIE, ANAÉ |

## F. « Pas celui de ma génération » : le top 100 d'une décennie

Parmi les 100 familles les plus données en 2025, celles qui étaient déjà dans le top 100 (naissances cumulées) d'une décennie :

### Garçons

| décennie | du top 100 2025 écartés | exemples |
|---|---|---|
| années 1950 | 8 | GABRIEL, LOUIS, PAUL, EMILE, CHARLES, ANTOINE, JOSEPH, LUCIEN |
| années 1960 | 8 | RAPHAËL, LOUIS, MOHAMED, PAUL, CHARLES, ANTOINE, JOSEPH, ALEXANDRE |
| années 1970 | 6 | RAPHAËL, MOHAMED, CHARLES, ANTOINE, SAMUEL, ALEXANDRE |
| années 1980 | 8 | RAPHAËL, MOHAMED, PAUL, SIMON, CHARLES, ANTOINE, SAMUEL, ALEXANDRE |
| années 1990 | 23 | GABRIEL, RAPHAËL, LÉO, LOUIS, ARTHUR, MOHAMED, LUCAS, PAUL, HUGO, VICTOR |
| années 2000 | 40 | GABRIEL, RAPHAËL, NOAH, LÉO, LOUIS, JULES, ARTHUR, MAËL, SACHA, ADAM |
| années 2010 | 68 | GABRIEL, RAPHAËL, NOAH, LIAM, LÉO, LOUIS, JULES, ISAAC, LÉON, ARTHUR |

### Filles

| décennie | du top 100 2025 écartés | exemples |
|---|---|---|
| années 1950 | 2 | JEANNE, SUZANNE |
| années 1960 | 1 | MARIA |
| années 1970 | 2 | SARAH, MARIA |
| années 1980 | 6 | ALICE, CHLOÉ, CHARLOTTE, SARAH, LUCIE, ELISE |
| années 1990 | 21 | ANNA, LOUISE, EMMA, ALICE, AGATHE, EVA, JULIA, JEANNE, JULIETTE, CHLOÉ |
| années 2000 | 39 | ANNA, LOUISE, JADE, AMBRE, LINA, EMMA, ELENA, ALICE, SOFIA, LOU |
| années 2010 | 67 | ANNA, LOUISE, ALYA, JADE, AMBRE, MIA, LINA, EMMA, ELENA, ROSE |

## G. « J'aime… » : ressemblance avec une liste de prénoms

Calculée dans le navigateur sur les 25 fenêtres `W` du catalogue (familles présentes en 2025 ou de max annuel ≥ 20, sauf les prénoms aimés). Pour chaque prénom aimé `a` :

- **A, même courbe** : `d_a = rms(W − W_a)` (distance brute de la vue Similaires) ;
- **C, même rythme** : corrélation entre `W` et `W_a` (vue Similaires) ;
- **B', même histoire** : `d_a = rms(Wc − Wc_a)` avec `Wc = W − moyenne(W)` : la même forme, à un facteur près (le niveau est laissé au filtre des naissances).

Et pour combiner plusieurs prénoms aimés : **moyenne** des `d_a` (les voisins communs), **min** (le plus proche de l'un d'eux), ou **noyau** `score = Σ_a exp(−(d_a / 0,25)²)` (proche d'un prénom aimé, et d'autant mieux classé qu'il est proche de plusieurs). Colonne « 50-199 » : B' noyau, filtré sur 50 à 199 naissances en 2025.

### LOUISE + ALICE (filles) — B' entre eux : LOUISE–ALICE 0.32

| rang | A moyenne | C moyenne | B' moyenne | B' min | **B' noyau** (retenu) | B' noyau, 50-199 |
|---|---|---|---|---|---|---|
| 1 | JULIETTE | LÉONIE | JULIETTE | JULIETTE | JULIETTE | CÉLESTINE (185) |
| 2 | LUCIE | NOÉLIE | ANDRÉA | CÉLESTINE | CÉLESTINE | NOÉLIE (145) |
| 3 | ANNA | ADÈLE | NOÉLIE | ELISE | ANDRÉA | THÉODORA (55) |
| 4 | ELISE | ANDRÉA | ALEXINE | HORTENSE | ALEXINE | COLOMBE (75) |
| 5 | GABRIELLE | GABRIELLE | EULALIE | HONORINE | NOÉLIE | FÉLICIA (50) |
| 6 | JEANNE | JULIETTE | HERMANCE | AZÉLINE | HORTENSE | LÉONA (105) |
| 7 | CHARLOTTE | HERMINE | CÉLESTINE | ALEXINE | EULALIE | ADÉLAÏDE (130) |
| 8 | JOSÉPHINE | CÉLESTINE | HORTENSE | LUCIE | HERMANCE | EUGÉNIE (145) |
| 9 | ROSE | EULALIE | OCTAVIE | EULALIE | ELISE | ZÉLIA (75) |
| 10 | MATHILDE | ALEXINE | ARMANCE | ANDRÉA | HONORINE | MARTA (100) |

### JULES + LÉON (garçons) — B' entre eux : JULES–LÉON 0.48

| rang | A moyenne | C moyenne | B' moyenne | B' min | **B' noyau** (retenu) | B' noyau, 50-199 |
|---|---|---|---|---|---|---|
| 1 | MARIUS | MARIUS | MARIUS | GUSTAVE | GUSTAVE | HIPPOLYTE (105) |
| 2 | EMILE | CÉLESTIN | OCTAVE | AUGUSTE | OCTAVE | SIMÉON (150) |
| 3 | CAMILLE | OCTAVE | CÉLESTIN | HIPPOLYTE | MARIUS | PAULIN (155) |
| 4 | AUGUSTE | ARMAND | GUSTAVE | OCTAVE | AUGUSTE | ERNEST (195) |
| 5 | ARMAND | LOUIS | MARCEAU | ACHILLE | CÉLESTIN | CLOVIS (85) |
| 6 | FÉLIX | MARCEAU | ACHILLE | SIMÉON | HIPPOLYTE | LÉONCE (50) |
| 7 | ELIE | ARSÈNE | HIPPOLYTE | CÉLESTIN | ACHILLE | CALIXTE (65) |
| 8 | AUGUSTIN | THÉODORE | THÉODORE | MARIUS | MARCEAU | THÉOPHILE (55) |
| 9 | VICTOR | ABEL | LÉOPOLD | AUGUSTIN | SIMÉON | HONORÉ (50) |
| 10 | LUCIEN | ACHILLE | SIMÉON | ANATOLE | AUGUSTIN | JUSTIN (145) |

### GABRIEL + RAPHAËL (garçons) — B' entre eux : GABRIEL–RAPHAËL 0.56

| rang | A moyenne | C moyenne | B' moyenne | B' min | **B' noyau** (retenu) | B' noyau, 50-199 |
|---|---|---|---|---|---|---|
| 1 | VICTOR | GASPARD | CHOUAÏB | SEBASTIAN | SEBASTIAN | SEBASTIAN (50) |
| 2 | SIMON | ELZÉAR | MAREK | AMBROISE | AMBROISE | NATHANIEL (60) |
| 3 | MAXIME | ISAAC | MISHA | NATHANIEL | NATHANIEL | ADRIANO (70) |
| 4 | CLÉMENT | AMAYES | ANWAR | ELOI | ELOI | OLIVER (105) |
| 5 | ALEXIS | NESS | CHRIST | BAZIL | BAZIL | SAAD (90) |
| 6 | ALEXANDRE | AMAZIGH | ADIB | ADRIANO | ADRIANO | SIDY (50) |
| 7 | ANTOINE | ADIN | MATTIN | OLIVER | LÉONARD | LAMINE (135) |
| 8 | CAMILLE | ELIMANE | SOUHIL | CÉLESTE | OLIVER | OMER (75) |
| 9 | MARTIN | OBED | LOKMAN | LÉONARD | CÉLESTE | YAMINE (125) |
| 10 | ADRIEN | MOUSSAB | ALIOUNE | SVEN | SVEN | DAOUD (55) |

### NOAH + LIAM + GABRIEL (garçons) — B' entre eux : NOAH–LIAM 0.24, NOAH–GABRIEL 1.08, LIAM–GABRIEL 0.98

| rang | A moyenne | C moyenne | B' moyenne | B' min | **B' noyau** (retenu) | B' noyau, 50-199 |
|---|---|---|---|---|---|---|
| 1 | ETHAN | TAO | ETHAN | AMBROISE | ETHAN | OMER (75) |
| 2 | AARON | KYAN | ILYAN | ELOI | NAËL | CALIXTE (65) |
| 3 | NAËL | ILYAN | LOUKA | BAZIL | AMBROISE | ANSELME (60) |
| 4 | NOLAN | DAYAN | NAËL | ETHAN | ELOI | CONSTANTIN (95) |
| 5 | MALO | SOREN | OWEN | CÉLESTE | BAZIL | PAULIN (155) |
| 6 | TIAGO | MANI | MAHÉ | LÉONARD | CÉLESTE | EDGAR (145) |
| 7 | NINO | LUBIN | MILO | ISAÏE | LÉONARD | CLOVIS (85) |
| 8 | LOAN | SHAYAN | IMRAN | FERRÉOL | ISAÏE | SIMÉON (150) |
| 9 | MILAN | LOUKA | KENZO | AUGUSTIN | FERRÉOL | LAZARE (185) |
| 10 | GABIN | JIBRIL | TAO | GÉDÉON | AUGUSTIN | JACOB (180) |

### CAMILLE + MANON (filles) — B' entre eux : CAMILLE–MANON 0.83

| rang | A moyenne | C moyenne | B' moyenne | B' min | **B' noyau** (retenu) | B' noyau, 50-199 |
|---|---|---|---|---|---|---|
| 1 | JUSTINE | AYSEGÜL | LINDSAY | CLÉMENCE | CLÉMENCE | JUSTINE (130) |
| 2 | INÈS | LORELEÏ | NAWEL | JUSTINE | JUSTINE | PAULINE (180) |
| 3 | LISA | SUSIE | COLINE | OCÉANE | OCÉANE | MAËVA (190) |
| 4 | CLARA | AMÉLINE | MÉLODY | MATHILDE | MATHILDE | CLÉMENTINE (130) |
| 5 | CLÉMENCE | LINDSAY | LAURINE | PAULINE | PAULINE | PHILIPPINE (155) |
| 6 | ELOÏSE | OCÉANE | CASSANDRE | MAËVA | MAËVA | FLAVIE (50) |
| 7 | EVA | HILAL | IMANE | CHARLOTTE | CHARLOTTE | LAURINE (55) |
| 8 | AGATHE | SEMA | IMENE | CLÉMENTINE | CLÉMENTINE | ADÉLIE (85) |
| 9 | NOÉMIE | LAURINE | ALEXANE | AMÉLINE | AMÉLINE | LUCY (175) |
| 10 | ANAÏS | NISRINE | NESRINE | ANAËLLE | ANAËLLE | AMANDA (55) |

### JADE + LOUISE (filles) — B' entre eux : JADE–LOUISE 1.33

| rang | A moyenne | C moyenne | B' moyenne | B' min | **B' noyau** (retenu) | B' noyau, 50-199 |
|---|---|---|---|---|---|---|
| 1 | EMMA | EMMA | ELÉA | CÉLESTINE | CÉLESTINE | CÉLESTINE (185) |
| 2 | ZOÉ | ZOÉ | THAÏS | LOU | LOU | NOÉLIE (145) |
| 3 | VICTORIA | VICTOIRE | CLÉA | AMBRE | AMBRE | LÉONA (105) |
| 4 | INÈS | ADÈLE | MÉLINE | LÉONIE | LÉONIE | PHILOMÈNE (60) |
| 5 | ADÈLE | ZÉLIE | APOLLINE | MAËLYS | MAËLYS | THÉODORA (55) |
| 6 | LÉA | APOLLINE | ADÈLE | OCTAVIE | OCTAVIE | COLOMBE (75) |
| 7 | LINA | ELYA | LISON | NOÉLIE | NOÉLIE | EUGÉNIE (145) |
| 8 | VALENTINE | COLOMBE | CAMÉLIA | BLANCHE | BLANCHE | ALYSSA (125) |
| 9 | EVA | LÉA | CAMILIA | LÉONA | LÉONA | CASSANDRE (170) |
| 10 | CLÉMENCE | VICTORIA | ZOÉ | HERMANCE | HERMANCE | CHAÏMA (70) |

### NOLWENN (filles)

| rang | A moyenne | C moyenne | **B' noyau** (retenu) | B' noyau, 50-199 |
|---|---|---|---|---|
| 1 | AMEL | SOLÈNE | AMEL | AMEL (90) |
| 2 | MÉLINDA | MORGANE | MÉLINDA | ALEXIA (55) |
| 3 | SAMANTHA | MALORIE | TIPHAINE | SOLÈNE (150) |
| 4 | TIPHAINE | TIPHAINE | MALORY | ANISSA (95) |
| 5 | GWENDOLINE | AMEL | SAMANTHA | JOHANNA (195) |
| 6 | SIHAM | MALORY | SIHAM | AXELLE (185) |
| 7 | MALORY | MÉLINDA | GWENDOLINE | ORIANE (110) |
| 8 | LAURÈNE | LÉNAÏG | ALEXIA | LAMIA (50) |
| 9 | ORIANE | SIHAM | SARAH | DOUNIA (60) |
| 10 | LESLIE | MOUNIA | LAURÈNE | OPHÉLIE (55) |

### MATHÉO (garçons)

| rang | A moyenne | C moyenne | **B' noyau** (retenu) | B' noyau, 50-199 |
|---|---|---|---|---|
| 1 | ENZO | FLAVIO | ENZO | RYAN (170) |
| 2 | ESTEBAN | CLARENCE | LUCA | TITOUAN (75) |
| 3 | LUCA | ESTEBAN | ESTEBAN | KENZO (190) |
| 4 | MATHIS | ENZO | EVAN | MARWAN (145) |
| 5 | LENNY | MANOLO | RAYAN | KELYAN (95) |
| 6 | NATHAN | LUCA | LENNY | MELVIN (85) |
| 7 | TOM | GASPAR | NOLAN | ELOUAN (90) |
| 8 | EVAN | SAM | ILYES | LORIS (160) |
| 9 | LORENZO | ANCELIN | LOAN | CÉLIAN (130) |
| 10 | GABIN | EYAL | ELIOTT | EWAN (50) |

## H. Prénoms « d'un département » : sur-représentation 1990-2025

`q = (naissances de la famille dans le département ÷ en France) ÷ (naissances du sexe dans le département ÷ en France)`, sur 1990-2025 ; retenu : le département de `q` maximal, si `q ≥ 3` et au moins 50 naissances de la famille dans le département sur la période.

| naissances dans le dpt ≥ | sexe | q ≥ 2 | q ≥ 3 | q ≥ 5 |
|---|---|---|---|---|
| 30 | garçons | 1788 | 1618 | 1282 |
| 30 | filles | 1777 | 1550 | 1195 |
| 50 | garçons | 1369 | 1184 | 873 |
| 50 | filles | 1374 | 1117 | 794 |
| 100 | garçons | 906 | 722 | 465 |
| 100 | filles | 882 | 645 | 410 |

Exemples (par naissances 1990-2025 dans le département ; entre parenthèses, `q`) :

| dpt | familles | en tête |
|---|---|---|
| 29 | 48 | EWEN (9), ENORA (7), NOLWENN (7), MAÏWENN (8), GWENDAL (13), YUNA (9), BLEUENN (28), GURVAN (27) |
| 22 | 12 | MALO (4), ELOUAN (8), YOUENN (22), RONAN (6), YOUNA (19), AZILIZ (26), GOULVEN (47), SOËN (8) |
| 56 | 25 | TITOUAN (4), MAËLINE (3), ALWENA (22), LILWENN (12), EWAN (3), MEWEN (20), NOHAN (4), LOUEN (20) |
| 35 | 21 | TYLIO (5), BRIAC (23), GERMAIN (5), ELIAZ (21), JOSSELIN (3), MAHO (5), KAËLIG (29), AÉLIA (15) |
| 2A | 31 | ANTHONY (3), LISANDRU (331), BAPTISTE (3), STELLA (15), JEAN-BAPTISTE (11), LIVIA (13), ANGE (25), JOSEPH (7) |
| 2B | 38 | ANDRIA (369), GHJULIA (296), LESIA (314), SERENA (23), FRANCESCA (140), SÉBASTIEN (3), CHIARA (11), LYA (4) |
| 64 | 78 | NAYA (12), IBAN (64), OIHAN (83), AMAYA (27), ELAÏA (50), ENEKO (83), OIHANA (79), PABLO (4) |
| 66 | 7 | JOHAN (4), GUILHEM (15), JORDY (16), ANTONIO (8), LUIS (3), GALDRIC (183), JUAN (9) |
| 67 | 50 | MUSTAFA (6), AHMET (8), SÉLÈNE (4), NISA (8), EDA (10), KAAN (10), MELIH (11), SEMIH (9) |
| 974 | 128 | MARIE (5), JEAN (9), RACHEL (4), ANNE (5), ROHAN (45), ULRICH (34), KENJI (26), WARREN (8) |
| 971 | 109 | ALAN (4), KENNY (19), DIMITRI (4), CHRISTOPHER (4), TAÏNA (44), MARVIN (7), MIKE (17), LEÏLA (4) |
| 75 | 357 | JOSÉPHINE (3), LÉONARD (3), ULYSSE (4), NOA (4), MADELEINE (4), THÉODORE (5), HECTOR (4), OCTAVE (4) |
| 93 | 339 | MOHAMED (4), MARYAM (5), SOFIANE (3), MYRIAM (3), MAMADOU (8), ALI (4), FATOUMATA (7), HAWA (7) |
| 13 | 62 | GIANNI (5), SANDRO (4), FABIO (4), HEDI (3), GIULIAN (6), LISANDRO (4), CARMEN (6), DJENNA (5) |
| 12 | 2 | JUSTIN (5), ZÉLIE (3) |
| 23 | 2 | DAMIEN (4), AMÉLIE (3) |

Prénoms tests :

| prénom | sexe | département de q max | q | naissances 1990-2025 dans le dpt | retenu |
|---|---|---|---|---|---|
| NOLWENN | filles | 29 | 7.4 | 820 | oui |
| GUILHEM | garçons | 66 | 15.4 | 365 | oui |
| ENZO | garçons | 23 | 2 | 110 | non |
| YANN | garçons | 972 | 2.5 | 385 | non |
| LOUISE | filles | 48 | 2.3 | 75 | non |
| GABRIEL | garçons | 2A | 2 | 280 | non |
| LISANDRU | garçons | 2A | 330.8 | 355 | oui |
| ENEKO | garçons | 64 | 83.3 | 685 | oui |

## I. Poids du catalogue (un fichier par sexe)

Une ligne par famille du catalogue ; fenêtres en `round(10 × W)` (pas de 0,1 en log10, ≈ 26 %).

| sexe | contenu | lignes | brut (ko) | gz (ko) |
|---|---|---|---|---|
| garçons | clé, naissances 2025 | 4823 | 66 | 19.5 |
| garçons | + 25 fenêtres | 4823 | 537 | 68.7 |
| garçons | + tendance, profil, décennies, département, nom du sexe s'il diffère (format retenu) | 4823 | 609 | 73.4 |
| filles | clé, naissances 2025 | 5223 | 73 | 20.4 |
| filles | + 25 fenêtres | 5223 | 580 | 75.3 |
| filles | + tendance, profil, décennies, département, nom du sexe s'il diffère (format retenu) | 5223 | 658 | 80.4 |

## J. Sonorité : terminaisons et longueurs (familles d'au moins 20 naissances en 2025)

- **Garçons** (1415 familles) : terminaisons les plus données en 2025 -an (177), -el (75), -en (71), -io (52), -in (49), -is (34), -am (27), -on (41) ; courts (≤ 4 lettres) 296, moyens (5-6) 814, longs (≥ 7) 305 ; composés 9.
- **Filles** (1458 familles) : terminaisons les plus données en 2025 -na (192), -ia (127), -ne (143), -ya (65), -ie (72), -la (58), -se (17), -ra (78) ; courts (≤ 4 lettres) 268, moyens (5-6) 811, longs (≥ 7) 379 ; composés 7.

