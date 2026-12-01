# Carte d'identité — banc d'essai et définitions

> Annexe de cadrage du cycle *Carte d'identité* (`ROADMAP.md`). Mesures
> faites le 01/12/2026 par Claude Code sur le Parquet de l'édition 2025 du
> fichier des prénoms Insee (`pipeline/data/raw/prenoms-2025.parquet`) et
> sur un instantané du Wiktionnaire français du même jour
> (`pipeline/sources/origines.csv`). Les tableaux des sections A à H (après
> le `---`) sont la sortie brute de `pipeline/explo/carte_candidats.py`.
> **Décisions** : recommandations de Claude adoptées par délégation de Max
> le 01/12/2026 (« je suis tes recos sur origine & classe […] fais-toi
> confiance sur tes recos après évaluation ») ; elles restent amendables à
> sa recette.

## 1. Le besoin

- La **carte d'identité** d'un prénom (`BACKLOG.md`, vidéo Fouloscopie) :
  année du pic, vitesse de montée et de descente, « feu de paille »
  (Berger & Le Mens 2009), revenants à deux pics, génération des porteurs ;
- une liste **« en décollage »** ;
- un retour de la famille et des amis (01/12/2026) : une classification
  par **« origines » ou « classes »**, dans la carte et en filtre d'Idées,
  « si faisable sans trop de biais » ;
- deux « signatures » de la **vue globale** : part du top 10, prénoms
  nouveaux par an.

Unité : la **famille K3** France entière, par sexe, nommée par sexe, comme
le catalogue d'Idées (`docs/CHOIX.md` §2) : la carte de Mattéo est celle de
toutes les orthographes qui se prononcent [ma'teo]. `P` = popularité F2 en
familles K3 (0 si absent), `V` = naissances. Une carte existe pour les
familles d'au moins **20 naissances une année** (2 977 garçons, 3 455
filles) : en dessous, un pic ou une demi-vie ne disent rien.

## 2. Les définitions retenues

| # | Trait | Formule retenue | Lecture | Ce que disent les chiffres |
|---|---|---|---|---|
| 1 | **Pic** | année du maximum de `P` lissée sur 5 ans (moyenne mobile centrée, tronquée aux bords) ; naissances de cette année-là | « au plus haut en 1992 : 13 375 garçons nés cette année-là » | Le lissage sur 3 ou 7 ans déplace le pic de plus de 2 ans pour 2 à 10 % des familles, la série brute pour 3 à 12 % (section A). KEVIN 1992, NATHALIE 1967, JEAN 1944, LÉA 2001 |
| 2 | **Montée, descente** | années entre le dernier passage sous la moitié du pic et le pic ; entre le pic et le premier passage sous la moitié ; « inconnue » hors du fichier | « 6 ans pour monter de la moitié de son pic à son pic, 6 ans pour retomber à la moitié » | Médianes 9 ans (montée) et 11 ans (descente), quartiles 6-14 ans, quelle que soit la taille du pic (section B). La montée ne prédit presque pas la descente (corrélation 0,04 à 0,23) |
| 3 | **Feu de paille** | montée + descente ≤ 15 ans, pic d'au moins 100 naissances | « monté et retombé en 15 ans ou moins » : un prénom sur cinq environ (19 % des garçons, 24 % des filles dont la montée et la descente sont connues, pic ≥ 100) | 84 garçons (STÉPHANE, PASCAL, SÉBASTIEN, THIERRY, KEVIN, CÉDRIC, ENZO, DYLAN…), 163 filles (NATHALIE, SYLVIE, MARTINE, VALÉRIE, SANDRINE, STÉPHANIE…) |
| 4 | **Durable** | au-dessus de la moitié de son pic au moins 40 ans d'affilée (bornes du fichier comprises), pic d'au moins 100 naissances | « resté haut pendant plus d'une génération » | 33 garçons (JEAN, PIERRE, HENRI, GEORGES, FRANÇOIS, MAURICE, YVES, SIMON…), 29 filles (ANNE, GENEVIÈVE, CHARLOTTE, ELISE, MYRIAM…) |
| 5 | **Deux époques** | deux sommets de `P` lissée sur 9 ans, chacun au-dessus du prénom moyen, séparés par un creux au moins **10 fois** plus bas que les deux | « donné à deux époques : 1900, puis 2013 (creux en 1976) » | 27 garçons, 49 filles (section C) ; contient **tous** les « de retour » d'Idées (23 et 31) et y ajoute les retours d'avant 2000 (JULIE 1900/1987, PAULINE, MÉLANIE, GUILLAUME 1906/1985). Facteur 4 : 45 et 57, avec des creux peu marqués ; facteur 20 : perd 10 et 15 « de retour » |
| 6 | **En décollage** (profil `d` d'Idées) | popularité 2023-2025 au moins **2 fois** celle de 2018-2020, 50 à 999 naissances en 2025, au moins 10 par an en 2018-2020 | « deux fois plus donné qu'il y a cinq ans, déjà là, pas encore courant » | 92 garçons (ISAÏAH, ZAYD, EMILIO, AYAN, MATTIA, JUDE, ORSO…), 59 filles (ALBANE, LAYA, AYLA, VALENTINA, BILLIE, LIV, ATHÉNA…). La croissance médiane sur 5 ans est à peu près la même de 20 à 999 naissances et tombe au-delà de 1 000 (section D) : la « zone de décollage » est tout ce qui est sous 1 000 |
| 7 | **Génération** | années où le cumul des naissances depuis 1900 atteint le quart, la moitié, les trois quarts | « la moitié des Nathalie sont nées avant 1969 » | Ce n'est pas l'âge des porteurs vivants (les décès n'y sont pas) ; pour un prénom ancien la médiane est un peu tardive (le fichier couvre 49 % des naissances de 1901). JULES : un quart avant 1919, la moitié avant 2002 (section E) |
| 8 | **Où on le donne** | jusqu'à **3 départements** où la famille est au moins 3 fois plus donnée qu'en moyenne depuis 1990 (définition du département typique d'Idées, `docs/CHOIX.md` §2, question 10) | « Finistère × 7, Côtes-d'Armor × 6, Morbihan × 6 » | 1 113 cartes de garçons et 1 051 de filles en ont un ; 650 et 563 familles en ont au moins deux (section G) |
| 9 | **Origine du mot** | la phrase de l'étymologie du **Wiktionnaire**, citée telle quelle (section française, ligne qui parle du prénom), avec un lien vers la page | « De l’anglais Kevin. » — « Diminutif de Charles ou Charlotte. » | Une citation pour 65 % des naissances 2025 des garçons et 55 % des filles (familles ≥ 20 naissances), 77 % et 65 % des prénoms très courants (section F) |

## 3. Origines et « classes » : ce qui est retenu, ce qui ne l'est pas

Recommandation de Claude du 01/12/2026, suivie par Max (« je suis tes
recos sur origine & classe ») :

| Forme | Retenu ? | Pourquoi |
|---|---|---|
| **Origine culturelle des porteurs** (« prénom maghrébin, africain… ») | **Non** | Aucune source ne la donne ; elle étiquette des personnes, pas des mots. Beaucoup de prénoms circulent entre cultures (SARAH, ADAM, YANIS, INÈS). Le nom et le prénom sont l'un des critères cités du racisme ressenti (enquête TeO2) : le site reproduirait ce tri |
| **Classe sociale** | **Non** | Pas de source ouverte par prénom ; les données de Baptiste Coulmont (mentions au bac) ne portent que sur les admis qui ont accepté la publication, n'ont pas de licence, concernent des générations nées vers 1995, et l'étiquette est stigmatisante (Coulmont lui-même critique les palmarès que la presse en tire). Un lien vers son blog dans « pour aller plus loin » |
| **Ancrage régional** mesuré | **Oui**, dans la carte | Mesuré dans le fichier lui-même (trait 8) ; le filtre « typique d'un département » d'Idées existe déjà |
| **Origine du mot**, en citation | **Oui**, dans la carte | La source dit ce qu'elle dit, la carte la cite et y renvoie ; aucune classification n'est inférée par le site. La carte rappelle que « l'origine d'un mot ne dit rien des personnes qui le portent » |
| **Origine du mot en filtre d'Idées** (groupes : hébreu, latin, celtique…) | **Non** | Voir ci-dessous |

Le filtre a été mesuré puis écarté (section F) :

- **couverture inégale selon les régions et les cultures** : une langue
  est reconnue pour 28 % des prénoms typiques de Bretagne (AWEN, BRIAC,
  BRIEUC, EWEN, NOLWENN n'ont pas d'étymologie), 25 % de ceux d'Alsace-
  Moselle (ARDA, BERAT, DENIZ, EYMEN : prénoms turcs), 51 % de ceux
  d'outre-mer, 34 % des prénoms sans département typique. Un filtre
  « celtique » cacherait la plupart des prénoms bretons : le trou de la
  source deviendrait un tri ;
- **profondeur inégale** : le Wiktionnaire fait venir GABRIEL et RAPHAËL
  « du latin, de l'hébreu », mais ISAAC, AARON et EDEN « du latin »
  seulement. Classés par la langue la plus ancienne, les deux premiers
  seraient hébreux, les trois autres latins ;
- **homonymes** : la page MILAN donne l'étymologie de la ville (gaulois),
  SOFIA celle de la capitale bulgare, ALMA celle d'un mot turc des noms de
  lieux, NOÉ celle de la noue. Les lignes qui parlent d'un lieu ou d'un
  nom propre sans dire « prénom » sont écartées : mieux vaut pas de
  citation qu'une fausse ;
- **énumérations** : « De l’allemand, du néerlandais, du suédois, du
  norvégien ou du danois Mia » n'est pas une chaîne d'emprunts.

Une citation lue par une personne garde tout son sens. Réduite à une
étiquette de filtre, elle en perd la moitié.

## 4. Les écrans

- **Courbes** : sous la légende, en France entière et le sexe choisi,
  « Carte d'identité : Louise · Alice » ; un nom ouvre le panneau de sa
  carte (`c=` dans le lien, un seul à la fois). Le panneau dit : pic,
  montée et descente, étiquette (feu de paille, durable, deux époques,
  intemporel, de retour, nouveau, en décollage), génération, départements,
  origine du mot (citation, lien vers le Wiktionnaire). Une famille de
  plusieurs orthographes le dit (« toutes orthographes qui se prononcent
  pareil »). Sous 20 naissances une année : « trop rare pour une carte ».
- **Idées** : profil « En décollage » (code `d`, à côté d'intemporel, de
  retour, nouveau) ; le nom d'une ligne ouvre ses courbes **avec sa carte**.
- **Vue globale** (France entière) : deux panneaux, *Part du top 10*
  (garçons 43,9 % en 1950, 10,9 % en 2025 ; filles 31,4 % → 8,7 %) et
  *Prénoms nouveaux* (diffusés pour la première fois : 446 garçons en
  2010, 296 en 2025).
- **Méthode** : section « La carte d'identité » et « Pour aller plus
  loin » (Coulmont, Hahn & Bentley 2003, Berger & Le Mens 2009, Newberry &
  Plotkin 2022).

## 5. Les fichiers

`carte/{sexe}.json` (85 ko gz au pire, budget 100) :

```
{"lignes": {clé: [pic, naissances au pic, montée, descente, étiquette, époques, génération, départements, origine, profils, tendance]}}
```

- `clé` : clé K3 de la famille (celle de `choix`) ;
- `montée`, `descente` : années, `null` si la série ne passe pas sous la
  moitié du pic dans le fichier ;
- `étiquette` : `f` feu de paille, `d` durable, `""` ;
- `époques` : `[sommet, creux, sommet]` ou `null` ;
- `génération` : `[naissances depuis 1900, quart, moitié, trois quarts]` ;
- `départements` : `[[code, q arrondi], …]`, trois au plus ;
- `origine` : citation du Wiktionnaire (`""` sinon), sous CC BY-SA 4.0 ;
- `profils`, `tendance` : ceux de la ligne d'Idées (la carte ne charge
  pas le catalogue).

`choix/{sexe}.json` : la lettre `d` (en décollage) s'ajoute aux profils.
`global/nat.json` : `signatures`, `{sexe: [[année, naissances du top 10,
prénoms nouveaux, naissances sous un prénom nouveau], …]}` (7,5 ko gz au
lieu de 5,4, budget 8). 16 999 JSON au total.

L'instantané du Wiktionnaire n'est **pas** relu à chaque build : le
pipeline lit `pipeline/sources/origines.csv`, versionné (3 405 titres,
1 340 citations), que `explo/origines_wiktionnaire.py` régénère
(`fetch` puis `extraire`, ≈ 10 min à cause des limites de l'API).

## 6. Hors cycle

- Âge des porteurs vivants : fichier des personnes décédées, nouvelle
  source lourde (`BACKLOG.md`).
- Filtre « origine du mot » dans Idées : écarté (§3) ; à rouvrir si une
  source plus complète et plus régulière apparaît.
- Carte animée par département, similarité par profil départemental
  complet.

## 7. Reproduire

```
cd pipeline && uv run python explo/carte_candidats.py data/raw/prenoms-2025.parquet
cd pipeline && uv run python explo/origines_wiktionnaire.py fetch data/raw/prenoms-2025.parquet   # réseau
cd pipeline && uv run python explo/origines_wiktionnaire.py extraire
```

La section C compare aux profils de la 1.4.0 (`site/static/data/2025/choix`,
produit par `make build`).

---

# Sortie du script (01/12/2026)

## A. Le pic : quel lissage ?

Effectifs arrondis à 5 et petites séries bruitées : l'année du pic d'une série brute peut tenir à un arrondi. Pour chaque lissage, part des familles du catalogue dont l'année du pic bouge de plus de 2 ans par rapport au lissage sur 5 ans, selon les naissances au pic (série brute).

| sexe | lissage (ans) | pic 20-99 : bouge > 2 ans | pic 100-499 : bouge > 2 ans | pic ≥ 500 : bouge > 2 ans |
|---|---|---|---|---|
| garçons | 1 | 12 % (1998) | 9 % (594) | 3 % (385) |
| garçons | 3 | 8 % (1998) | 5 % (594) | 2 % (385) |
| garçons | 5 | 0 % (1998) | 0 % (594) | 0 % (385) |
| garçons | 7 | 10 % (1998) | 5 % (594) | 3 % (385) |
| garçons | 9 | 15 % (1998) | 10 % (594) | 6 % (385) |
| filles | 1 | 12 % (2249) | 6 % (686) | 4 % (520) |
| filles | 3 | 8 % (2249) | 3 % (686) | 3 % (520) |
| filles | 5 | 0 % (2249) | 0 % (686) | 0 % (520) |
| filles | 7 | 9 % (2249) | 4 % (686) | 2 % (520) |
| filles | 9 | 15 % (2249) | 9 % (686) | 7 % (520) |

Prénoms témoins (popularité lissée sur 5 ans) :

| prénom | pic brut | pic lissé 3 | pic lissé 5 | naissances au pic | popularité au pic | montée | descente | 2025 / pic |
|---|---|---|---|---|---|---|---|---|
| JEAN | 1939 | 1943 | 1944 | 39995 | 109 | 42 | 17 | 7 % |
| KEVIN | 1991 | 1992 | 1992 | 13375 | 87 | 6 | 6 | 2 % |
| NICOLAS | 1980 | 1981 | 1982 | 17810 | 102 | 7 | 18 | 3 % |
| THIERRY | 1965 | 1965 | 1965 | 24585 | 70 | 6 | 7 | 0 % |
| JULES | 2016 | 2015 | 2015 | 5155 | 53 | 12 | — | 78 % |
| LOUIS | 2013 | 2013 | 2014 | 5000 | 55 | 17 | — | 83 % |
| GABRIEL | 2016 | 2017 | 2017 | 5555 | 66 | 11 | — | 96 % |
| ENZO | 2005 | 2005 | 2006 | 8345 | 78 | 6 | 9 | 15 % |
| NOAH | 2008 | 2009 | 2009 | 6645 | 68 | 6 | — | 84 % |
| PAUL | 2015 | 2015 | 2016 | 3385 | 39 | 23 | — | 64 % |
| DYLAN | 1996 | 1996 | 1997 | 6365 | 45 | 4 | 8 | 6 % |
| ELIO | 2025 | 2025 | 2025 | 3645 | 44 | 6 | — | 100 % |
| MOHAMED | 2019 | 2018 | 2017 | 2920 | 35 | 14 | — | 90 % |
| YANIS | 2007 | 2008 | 2008 | 4580 | 45 | 8 | 9 | 29 % |
| MARIE | 1901 | 1900 | 1900 | 48695 | 186 | — | 34 | 4 % |
| NATHALIE | 1966 | 1966 | 1967 | 29280 | 121 | 4 | 9 | 0 % |
| LOUISE | 2015 | 2014 | 2014 | 4645 | 54 | 10 | — | 86 % |
| ALICE | 2019 | 2018 | 2017 | 3395 | 43 | 9 | — | 76 % |
| LÉA | 2001 | 2001 | 2001 | 10755 | 97 | 6 | 14 | 21 % |
| JADE | 2009 | 2009 | 2009 | 5510 | 57 | 8 | — | 76 % |
| EMMA | 2006 | 2006 | 2007 | 7050 | 81 | 9 | 17 | 47 % |
| CAMILLE | 2000 | 1999 | 1999 | 7190 | 65 | 11 | 18 | 17 % |
| MANON | 2002 | 2001 | 2002 | 7565 | 73 | 11 | 15 | 11 % |
| OCÉANE | 2000 | 2000 | 2000 | 6385 | 55 | 6 | 9 | 7 % |
| AMBRE | 2022 | 2023 | 2024 | 2815 | 44 | 20 | — | 98 % |
| NOLWENN | 2002 | 2002 | 2001 | 665 | 8 | 8 | 4 | 11 % |
| INÈS | 2010 | 2011 | 2011 | 5060 | 57 | 13 | 10 | 29 % |
| MIA | 2020 | 2020 | 2020 | 4415 | 55 | 6 | — | 82 % |

## B. Demi-vies : montée, descente, « feu de paille »

Montée = années entre le dernier passage sous la moitié du pic et le pic ; descente = années entre le pic et le premier passage sous la moitié. Popularité lissée sur 5 ans. Familles dont le pic atteint 100 naissances (série brute), pic entre 1910 et 2015 (sinon une moitié est hors du fichier) :

| sexe | naissances au pic | familles | montée q1/méd/q3 | descente q1/méd/q3 | largeur q1/méd/q3 | corr. montée-descente |
|---|---|---|---|---|---|---|
| garçons | 100-499 | 217 | 6/9/12 | 9/11/14 | 17/20/27 | 0.10 |
| garçons | 500-1 999 | 91 | 7/9/14 | 9/12/16 | 18/23/28 | 0.15 |
| garçons | ≥ 2 000 | 133 | 7/9/12 | 10/12/16 | 17/22/28 | 0.18 |
| filles | 100-499 | 329 | 6/8/11 | 7/10/13 | 15/19/25 | 0.13 |
| filles | 500-1 999 | 163 | 6/9/12 | 8/11/14 | 16/20/26 | 0.04 |
| filles | ≥ 2 000 | 171 | 7/9/11 | 9/11/14 | 16/20/26 | 0.23 |

Lecture « feu de paille » (Berger & Le Mens 2009) : la corrélation montée-descente dit si ce qui monte vite redescend vite.

- **Garçons, pics ≥ 500** : les plus brefs JORDY (1994, 4+2), JORDAN (1994, 4+6), BRANDON (1996, 4+7), CARLOS (1973, 5+6), KEVIN (1992, 6+6), DYLAN (1997, 4+8), GEOFFREY (1990, 6+6), TANGUY (2000, 7+5), THIERRY (1965, 6+7), EWAN (2006, 5+8), GARY (1985, 4+9), STÉPHANE (1972, 6+8), SÉBASTIEN (1978, 6+8), JONATHAN (1986, 5+9), NOLAN (2013, 7+7) ; les plus longs JEAN (1944, 42+17), NOËL (1951, 32+23), NORBERT (1957, 37+16), HUBERT (1958, 37+12), HEDI (1981, 14+34), JOHAN (1986, 12+33), YVES (1952, 28+16), TONY (1991, 19+23), YANN (1978, 9+33), YVON (1950, 24+16), JACQUES (1932, 11+29), GILBERT (1931, 10+29), MARC (1961, 11+28), GUY (1936, 13+26), MEHDI (2003, 22+16).
- **Filles, pics ≥ 500** : les plus brefs PAMELA (1983, 4+2), MÉGANE (1994, 3+4), FRANCE (1916, 4+4), BRENDA (1995, 3+5), OPHÉLIE (1996, 5+4), PEGGY (1975, 4+5), ILONA (2003, 4+5), FLAVIE (2003, 4+5), BRIGITTE (1958, 5+5), MARIELLE (1966, 4+6), DOROTHÉE (1981, 5+5), KARINE (1974, 5+6), SÉVERINE (1976, 5+6), LOANE (2005, 4+7), VALÉRIE (1968, 5+7) ; les plus longs ANNE (1970, 49+18), MYRIAM (1969, 11+49), RACHEL (1972, 6+50), GENEVIÈVE (1926, 15+35), SAMIA (1984, 13+31), NELLY (1982, 36+7), SOLANGE (1928, 17+26), YOLANDE (1951, 29+13), BLANDINE (1988, 23+17), CHARLINE (2011, 27+13), LUCIE (2003, 20+18), MARINETTE (1932, 9+28), PAULE (1923, 22+15), LYDIE (1972, 18+19), TATIANA (1989, 14+22).

| sexe | feu de paille : largeur ≤ | durable : largeur ≥ | feu de paille | entre les deux | durable | largeur inconnue (pic ≥ 100) |
|---|---|---|---|---|---|---|
| garçons | 15 | 40 | 84 | 346 | 20 | 529 |
| garçons | 20 | 50 | 214 | 231 | 5 | 529 |
| garçons | 25 | 60 | 315 | 135 | 0 | 529 |
| filles | 15 | 40 | 163 | 484 | 25 | 534 |
| filles | 20 | 50 | 375 | 292 | 5 | 534 |
| filles | 25 | 60 | 499 | 171 | 2 | 534 |

## C. Revenants : deux pics

Deux sommets de la popularité lissée sur 9 ans, chacun au moins au prénom moyen (P ≥ 1), séparés par un creux au moins `f` fois plus bas que **les deux** ; comparé au profil « de retour » de la vue Idées (`r`, docs/CHOIX.md §E, qui exige un sommet avant 1950 et un en 2021-2025).

| sexe | creux ≥ f fois plus bas | revenants | dont « de retour » (r) | r sans deux pics | second pic avant 2000 |
|---|---|---|---|---|---|
| garçons | 4 | 45 | 23 | 0 | 5 |
| garçons | 10 | 27 | 23 | 0 | 2 |
| garçons | 20 | 15 | 13 | 10 | 0 |
| filles | 4 | 57 | 31 | 0 | 17 |
| filles | 10 | 49 | 31 | 0 | 13 |
| filles | 20 | 21 | 16 | 15 | 3 |

- **Garçons** (f = 10, les plus donnés) : LOUIS (1906 → creux 1973 → 2014), MARCEL (1924 → creux 1993 → 2025), GUILLAUME (1906 → creux 1948 → 1985), LUCIEN (1924 → creux 1977 → 2025), JULES (1900 → creux 1976 → 2013), EMILE (1902 → creux 1974 → 2025), ADRIEN (1906 → creux 1965 → 1997), ARTHUR (1901 → creux 1956 → 2017), LÉON (1900 → creux 1976 → 2025), EUGÈNE (1900 → creux 1985 → 2025), GASTON (1908 → creux 1976 → 2025), MARIUS (1900 → creux 1976 → 2022), CAMILLE (1908 → creux 1970 → 2025), AUGUSTE (1900 → creux 1983 → 2025), ERNEST (1902 → creux 1989 → 2022), AUGUSTIN (1900 → creux 1970 → 2020), ANTONIN (1901 → creux 1965 → 2005), ALPHONSE (1904 → creux 1983 → 2025), AIMÉ (1924 → creux 1977 → 2025), GUSTAVE (1900 → creux 1977 → 2025), MARCEAU (1909 → creux 1975 → 2025), ABEL (1905 → creux 1963 → 2025), JUSTIN (1900 → creux 1972 → 2006), LÉOPOLD (1900 → creux 1966 → 2023), THÉOPHILE (1900 → creux 1968 → 2001), OCTAVE (1900 → creux 1975 → 2025), CÉLESTIN (1902 → creux 1973 → 2025).
  Second pic avant 2000 : GUILLAUME (1906/1985), ADRIEN (1906/1997).
- **Filles** (f = 10, les plus donnés) : JEANNE (1910 → creux 1973 → 2016), MADELEINE (1923 → creux 1978 → 2025), SUZANNE (1924 → creux 1971 → 2025), LOUISE (1900 → creux 1972 → 2016), LÉA (1908 → creux 1967 → 2002), JULIE (1900 → creux 1951 → 1987), LUCIE (1900 → creux 1956 → 2002), ALICE (1909 → creux 1962 → 2018), EMILIE (1900 → creux 1960 → 1984), EMMA (1905 → creux 1950 → 2007), COLETTE (1937 → creux 1999 → 2025), JULIETTE (1909 → creux 1955 → 2009), VIRGINIE (1900 → creux 1947 → 1978), ANNA (1901 → creux 1949 → 2022), PAULINE (1900 → creux 1949 → 1994), CAROLINE (1901 → creux 1941 → 1981), CHARLOTTE (1910 → creux 1958 → 1990), MATHILDE (1901 → creux 1948 → 1998), MARIA (1900 → creux 1991 → 2025), MÉLANIE (1900 → creux 1949 → 1991), ROSE (1902 → creux 1986 → 2022), GABRIELLE (1901 → creux 1971 → 2025), JOSÉPHINE (1900 → creux 1975 → 2025), AMÉLIE (1900 → creux 1956 → 1987), EVA (1909 → creux 1949 → 2007), JUSTINE (1900 → creux 1964 → 1996), CLÉMENCE (1900 → creux 1961 → 2009), JULIA (1900 → creux 1950 → 2018), ANGÈLE (1901 → creux 1974 → 2005), LÉONIE (1900 → creux 1966 → 2023).
  Second pic avant 2000 : JULIE (1900/1987), EMILIE (1900/1984), VIRGINIE (1900/1978), PAULINE (1900/1994), CAROLINE (1901/1981), CHARLOTTE (1910/1990), MATHILDE (1901/1998), MÉLANIE (1900/1991), AMÉLIE (1900/1987), JUSTINE (1900/1996), ANDRÉA (1910/1999), CLAUDIA (1910/1997).

## D. « En décollage » : où la croissance est-elle la plus forte ?

Croissance sur 5 ans d'une famille = popularité moyenne de [t+3, t+5] ÷ celle de [t−2, t], pour toutes les années t de 1950 à 2017, selon la tranche de naissances de la famille en t (moyenne [t−2, t]) ; part des cas qui doublent au moins.

| sexe | naissances en t | cas | croissance médiane | q90 | doublent |
|---|---|---|---|---|---|
| garçons | 5-19 | 72089 | × 1.09 | × 2.42 | 16.7 % |
| garçons | 20-49 | 22165 | × 1.13 | × 2.26 | 14.1 % |
| garçons | 50-99 | 9927 | × 1.14 | × 2.29 | 14.5 % |
| garçons | 100-199 | 6410 | × 1.12 | × 2.23 | 14.2 % |
| garçons | 200-499 | 6075 | × 1.10 | × 2.23 | 13.2 % |
| garçons | 500-999 | 2788 | × 1.01 | × 2.21 | 13.4 % |
| garçons | 1000-2999 | 3097 | × 0.94 | × 2.05 | 10.5 % |
| garçons | ≥ 3000 | 2308 | × 0.85 | × 1.56 | 5.2 % |
| filles | 5-19 | 76058 | × 1.00 | × 2.43 | 16.1 % |
| filles | 20-49 | 24134 | × 1.08 | × 2.29 | 14.2 % |
| filles | 50-99 | 11655 | × 1.08 | × 2.29 | 13.9 % |
| filles | 100-199 | 8526 | × 1.07 | × 2.21 | 12.9 % |
| filles | 200-499 | 7347 | × 1.02 | × 2.24 | 12.6 % |
| filles | 500-999 | 3540 | × 0.97 | × 2.13 | 11.9 % |
| filles | 1000-2999 | 3546 | × 0.90 | × 1.89 | 8.6 % |
| filles | ≥ 3000 | 1867 | × 0.81 | × 1.55 | 5.1 % |

Candidats pour 2025 : `d = popularité moyenne 2023-2025 ÷ 2018-2020`, naissances 2025 entre 20 et 999 ; comparé au filtre « en hausse » de la vue Idées (× 1,5, docs/CHOIX.md §2, question 4).

| sexe | d ≥ | familles | dont nouvelles (aucune naissance en 2018-2020) | les plus fortes (naissances 2025) |
|---|---|---|---|---|
| garçons | 1.5 | 375 | 13 | OSSAID (90), LYNAO (55), OUSSEYD (45), LEAO (55), USAYD (40), TAYEM (20), MAËCIO (65), LOËWEN (20) |
| garçons | 2 | 206 | 13 | OSSAID (90), LYNAO (55), OUSSEYD (45), LEAO (55), USAYD (40), TAYEM (20), MAËCIO (65), LOËWEN (20) |
| garçons | 3 | 95 | 13 | OSSAID (90), LYNAO (55), OUSSEYD (45), LEAO (55), USAYD (40), TAYEM (20), MAËCIO (65), LOËWEN (20) |
| filles | 1.5 | 358 | 9 | MENCIA (110), LEEWANE (40), SIMÉA (90), EFNAN (25), EFLIN (50), GIUSEPPA (25), WATEEN (25), YUMNA (20) |
| filles | 2 | 187 | 9 | MENCIA (110), LEEWANE (40), SIMÉA (90), EFNAN (25), EFLIN (50), GIUSEPPA (25), WATEEN (25), YUMNA (20) |
| filles | 3 | 86 | 9 | MENCIA (110), LEEWANE (40), SIMÉA (90), EFNAN (25), EFLIN (50), GIUSEPPA (25), WATEEN (25), YUMNA (20) |

Variante retenue pour l'étiquette (section « décisions ») : `d ≥ 2`, 50 à 999 naissances en 2025, au moins 10 par an en moyenne en 2018-2020 (déjà là, pas un nouveau-venu) :

| sexe | familles | liste (naissances 2025, × d) |
|---|---|---|
| garçons | 87 | ISAÏAH (840, × 2.2), ZAYD (680, × 2.4), EMILIO (660, × 2.1), AYAN (655, × 2.1), MAYLONE (530, × 2.3), MATTIA (475, × 5.2), LIZIO (395, × 4.9), LOWEN (310, × 2.4), KAYLAN (295, × 2.0), ADRIEL (290, × 2.6), ZAYAN (290, × 4.1), AMAËL (285, × 2.5), KAHIL (275, × 2.1), KENAN (275, × 2.2), MAÏLO (260, × 3.2), THYAM (255, × 4.4), PIO (250, × 2.8), ORSO (245, × 4.8), JUDE (240, × 3.3), LEYANN (230, × 5.7), LEEROY (210, × 2.9), KAYSAN (195, × 9.1), ADONIS (190, × 2.1), ISAO (190, × 4.3), LAYAN (190, × 2.0) |
| filles | 60 | ALBANE (960, × 2.2), LAYA (760, × 2.3), AYLA (740, × 3.3), RYM (675, × 2.5), VALENTINA (645, × 2.3), ANAYA (585, × 2.3), LAYANE (465, × 3.3), BILLIE (455, × 2.3), YSÉE (450, × 2.5), LIV (445, × 2.1), ATHÉNA (440, × 2.4), MIRA (390, × 2.1), YARA (335, × 2.4), ENOLA (245, × 2.2), ZAÏNA (235, × 2.0), LEYANA (205, × 2.1), ROSALIA (200, × 8.0), KADIATOU (175, × 2.2), AIMÉE (170, × 2.7), HAYLIE (165, × 2.0), ADA (150, × 3.0), ALAÏA (150, × 2.1), GIORGIA (150, × 6.6), ELIORA (145, × 4.1), ZEYNA (145, × 2.0) |

## E. Année médiane de naissance des porteurs

Année où le cumul des naissances depuis 1900 atteint la moitié du total. Le fichier couvre 49 % des naissances de 1901 et ≈ 100 % après 1946 (T35) : pour un prénom ancien, la médiane est un peu trop tardive ; elle dit « de quelle génération » sont les porteurs nés en France, pas leur âge aujourd'hui (les décès n'y sont pas).

| prénom | nés depuis 1900 | un quart avant | moitié avant | trois quarts avant |
|---|---|---|---|---|
| JEAN | 1 911 525 | 1924 | 1938 | 1950 |
| KEVIN | 168 250 | 1989 | 1992 | 1996 |
| NICOLAS | 406 910 | 1977 | 1983 | 1992 |
| THIERRY | 290 655 | 1961 | 1965 | 1969 |
| JULES | 175 905 | 1919 | 2002 | 2014 |
| LOUIS | 542 200 | 1912 | 1928 | 1990 |
| GABRIEL | 213 590 | 1931 | 2001 | 2015 |
| ENZO | 121 205 | 2003 | 2007 | 2012 |
| NOAH | 113 315 | 2007 | 2012 | 2019 |
| PAUL | 434 520 | 1918 | 1934 | 1991 |
| DYLAN | 71 605 | 1996 | 1999 | 2004 |
| ELIO | 26 805 | 2016 | 2021 | 2024 |
| MOHAMED | 113 955 | 1984 | 2003 | 2015 |
| YANIS | 85 235 | 2002 | 2007 | 2013 |
| MARIE | 2 230 225 | 1911 | 1929 | 1950 |
| NATHALIE | 384 235 | 1966 | 1969 | 1973 |
| LOUISE | 287 990 | 1910 | 1927 | 2007 |
| ALICE | 210 885 | 1915 | 1946 | 2005 |
| LÉA | 218 760 | 1995 | 2001 | 2009 |
| JADE | 110 540 | 2006 | 2011 | 2018 |
| EMMA | 182 705 | 2000 | 2006 | 2014 |
| CAMILLE | 210 365 | 1990 | 1998 | 2006 |
| MANON | 174 110 | 1996 | 2002 | 2009 |
| OCÉANE | 90 155 | 1998 | 2001 | 2006 |
| AMBRE | 65 145 | 2006 | 2013 | 2020 |
| NOLWENN | 15 730 | 1987 | 1996 | 2002 |
| INÈS | 121 935 | 2001 | 2007 | 2014 |
| MIA | 48 475 | 2016 | 2019 | 2022 |

## F. Origine du mot : ce que donne le Wiktionnaire

Instantané du Wiktionnaire français (`sources/origines.csv`, `explo/origines_wiktionnaire.py`) : pour chaque famille, la page de son nom pour ce sexe (Louise, Mathéo…), section française, sous-section Étymologie ; chaîne des langues citées, de la plus proche à la plus ancienne ; un renvoi « Féminin de Louis » prend la chaîne de LOUIS. « Citation » : la ligne de l'étymologie qui parle du prénom, nettoyée (ce que montre la carte, même sans langue reconnue : « Diminutif de Charles ou Charlotte »). Couverture sur les familles d'au moins 20 naissances en 2025, en nombre et en naissances :

| sexe | naissances 2025 | familles | langue reconnue | en naissances 2025 | citation | citation, en naissances |
|---|---|---|---|---|---|---|
| garçons | 20-199 | 1135 | 31 % | 34 % | 34 % | 38 % |
| garçons | 200-999 | 210 | 61 % | 64 % | 63 % | 66 % |
| garçons | ≥ 1 000 | 70 | 73 % | 73 % | 76 % | 77 % |
| garçons | toutes ≥ 20 | 1415 | 37 % | 61 % | 40 % | 65 % |
| filles | 20-199 | 1170 | 25 % | 28 % | 29 % | 33 % |
| filles | 200-999 | 231 | 45 % | 47 % | 56 % | 58 % |
| filles | ≥ 1 000 | 57 | 58 % | 59 % | 63 % | 65 % |
| filles | toutes ≥ 20 | 1458 | 29 % | 47 % | 34 % | 55 % |

Couverture selon le département typique (familles ≥ 20 naissances en 2025, deux sexes) — un trou de la source qui toucherait une région ou une culture plus qu'une autre ferait d'un filtre un tri biaisé :

| département typique | familles | origine connue | exemples sans origine |
|---|---|---|---|
| Bretagne (22, 29, 35, 56) | 60 | 25 % | AWEN, AËL, BRIAC, BRIEUC, ELIAZ, ELOAN, EWAN, EWEN |
| Pays basque, Corse (64, 2A, 2B) | 65 | 40 % | ANGE, ANTON, BAPTISTE, ENEKO, HODEI, IBAN, ILYAS, JEAN-BAPTISTE |
| Outre-mer (971-976) | 450 | 45 % | ABDEL, ABDOU, ADRIANO, AKRAM, ALBERT, AMAR, ANDREW, ANGELO |
| Île-de-France | 576 | 35 % | ABDERRAHMANE, ABDOUL, ABDOULAYE, ABDOULLAH, ABDULLAH, ABOUBACAR, ADNAN, AKSEL |
| Alsace, Moselle (57, 67, 68) | 44 | 20 % | AHMET, ARDA, AYAZ, BERAT, DENIZ, EDIZ, EMIN, EYMEN |
| autres départements | 329 | 31 % | ABD, ACHRAF, ALARIC, ALESSANDRO, ALONZO, AMJAD, ANOUAR, ANTHIME |
| sans département typique | 1349 | 29 % | ABDOUL-KARIM, ABDOURAHMANE, ABDUL, ABOUBAKR, ADAN, ADAR, ADIB, ADRIAN |

Groupes (langue la plus ancienne de la chaîne), familles ≥ 20 naissances en 2025 :

| sexe | groupe | familles | les plus données |
|---|---|---|---|
| garçons | inconnue | 888 | NOAH, ELIO, LIAM, MARCEAU, AYDEN, NOÉ, MILAN, NAËL, IBRAHIM, ETHAN |
| garçons | latin | 125 | LÉO, JULES, ISAAC, LÉON, EDEN, AARON, MATHÉO, GABIN, LUCAS, PAUL |
| garçons | arabe | 110 | IMRAN, MOHAMED, SOHAN, KAÏS, RAYAN, AMIR, NAÏM, ALI, SOULEYMANE, ANAS |
| garçons | anglais | 69 | ARTHUR, ELIOTT, OSCAR, TOM, LENNY, JAYDEN, WILLIAM, SWAN, LOGAN, ELIJAH |
| garçons | hébreu | 52 | GABRIEL, RAPHAËL, ADAM, ISMAËL, GASPARD, SIMON, YANIS, ZAKARIA, JOSEPH, ABEL |
| garçons | grec | 36 | ANDRÉA, BASILE, TIMÉO, ANTOINE, TIMOTHÉE, ACHILLE, ALEXANDRE, HAROUN, ULYSSE, HECTOR |
| garçons | germanique | 35 | LOUIS, HUGO, CHARLIE, CHARLES, AXEL, LÉONARD, ARMAND, HENRI, GUSTAVE, AMAURY |
| garçons | celtique | 25 | MAËL, MALO, MAHÉ, MALONE, GAËL, KYLIAN, ERWAN, RYAN, ARMEL, CORENTIN |
| garçons | italien | 20 | NINO, ALESSIO, ENZO, EMILIO, SANDRO, LINO, GIANNI, LORENZO, PAOLO, ENEA |
| garçons | espagnol, portugais | 19 | TIAGO, PABLO, ESTEBAN, LUIS, DARIO, ALPHONSE, SANTIAGO, MIGUEL, JOAQUIM, CURTIS |
| garçons | slave | 13 | SACHA, IVAN, ALEC, ALIOCHA, VADIM, PAVEL, DIMITRI, STANISLAS, YOURI, ILYA |
| garçons | autres | 10 | ISSA, ISAO, KENZO, SAMBA, EDWIN, MIKA, TENZIN, LASZLO, RAVI, SADIO |
| garçons | persan, turc | 5 | AYLAN, ASLAN, MANI, ABOU, ARMAN |
| garçons | langues de France | 5 | ALBAN, JAMES, MARTY, UNAI, GUSTIN |
| garçons | français | 3 | MILO, MALLORY, LANCELOT |
| filles | inconnue | 1033 | JADE, AMBRE, ALMA, ALBA, ELENA, ROMY, SOFIA, OLIVIA, LYANA, GIULIA |
| filles | latin | 107 | ANNA, ROSE, EVA, JULIA, JEANNE, VICTOIRE, VICTORIA, LÉA, ROMANE, LUCIE |
| filles | arabe | 77 | INAYA, NOUR, AÏCHA, ASSIA, NAÏLA, CAMÉLIA, SAFIYA, ISRA, FATIMA, AMINA |
| filles | anglais | 55 | MIA, ELLA, ELLIE, LANA, JOY, BILLIE, MADDY, SELMA, TIANA, TESSA |
| filles | grec | 46 | IRIS, AGATHE, ZOÉ, CHLOÉ, THÉA, ANDRÉA, THAÏS, ATHÉNA, CLÉO, SASHA |
| filles | hébreu | 27 | ALYA, SARAH, GABRIELLE, ANAÉ, LISE, MARIE, SALOMÉ, NOÉMIE, NINON, MYRIAM |
| filles | germanique | 23 | LOUISE, EMMA, ADÈLE, ALICE, LOU, CHARLIE, ALIX, MATHILDE, ELSA, NOOR |
| filles | espagnol, portugais | 22 | LINA, LUNA, MILA, MAYA, INÈS, LOLA, CATALEYA, ANAYA, AMAYA, ALICIA |
| filles | italien | 20 | ELISA, PAOLA, CHIARA, STELLA, RITA, MILENA, GIULIANA, GIORGIA, ADRIA, ALESSIA |
| filles | slave | 14 | LARA, INNA, ANGELA, NEVA, ALMAS, NADIA, RAÏSSA, OLGA, SONIA, LESIA |
| filles | autres | 13 | AYA, LOUNA, NAOMI, ILONA, BINTOU, SIA, KIANA, MOANA, OHANA, FRANCE |
| filles | persan, turc | 10 | MARGOT, YASMINE, MARGAUX, ESTHER, SIRINE, ELIF, ZEYNEP, SORAYA, NESRINE, SALIHA |
| filles | celtique | 8 | YUNA, MAËLYS, LOUANE, KIRA, CIARA, ROZENN, CASSIDY, OONA |
| filles | langues de France | 3 | ARIA, AINHOA, OLIANA |

Les 25 familles les plus données en 2025, chaîne lue et citation :

| sexe | prénom | chaîne | citation |
|---|---|---|---|
| garçons | GABRIEL | la>he | Du latin Gabriel, lui-même issu de l’hébreu גבריאל. |
| garçons | RAPHAËL | la>he | Via le latin Raphael, de l’hébreu רפאל. |
| garçons | NOAH | — | — |
| garçons | ELIO | — | — |
| garçons | LIAM | — | Prénom apparu en France dans les années 1980. La forme féminine date des années 1990. |
| garçons | LÉO | la | Du latin leo (lion). |
| garçons | LOUIS | frk | Du nom du roi des Francs Clovis, lui-même issu du francique (cf. vieux haut-allemand Hlodowig), composé des racines hlod (« renommée, illustre ») et wig (« combat »). |
| garçons | JULES | la | Du latin Julius. Julius (latinisme). |
| garçons | ISAAC | la | Du latin Isaac. |
| garçons | LÉON | la | Du latin Leo. |
| garçons | ARTHUR | en | De l’anglais Arthur. |
| garçons | MAËL | br | Du breton Mael, de mael. |
| garçons | SACHA | ru | Du russe Саша, diminutif de Александр. |
| garçons | ADAM | la>he | Du latin Adam, emprunté à l’hébreu אדם, de אדמה. |
| garçons | EDEN | la | Du latin Eden. |
| garçons | MARCEAU | — | — |
| garçons | AYDEN | — | — |
| garçons | IMRAN | ar | De l’arabe. |
| garçons | AARON | la | Du latin Aaron. |
| garçons | NOÉ | — | — |
| garçons | ELIOTT | en | De l’anglais Elliott. |
| garçons | MOHAMED | ar | De l’arabe محمد. |
| garçons | MILAN | — | — |
| garçons | MATHÉO | it>la | À rapprocher de l’italien Matteo. Matheo vient du latin don de dieu dont est aussi derivé de Mathieu. |
| garçons | GABIN | la | Du latin Gabinus. |
| filles | ANNA | la | Du latin Anna. |
| filles | LOUISE | frk | Féminin de Louis, du nom du roi des Francs Clovis, lui-même issu du francique (cf. vieux haut-allemand Hlodowig), composé des racines hlod (« renommée, illustre ») et wig (« combat »). |
| filles | ALYA | he | De l’hébreu עליה. |
| filles | JADE | — | De jade. |
| filles | AMBRE | — | — |
| filles | MIA | de>nl>sv>no>da>en | De l’allemand, du néerlandais, du suédois, du norvégien ou du danois Mia, contraction de Maria, en passant par l’anglais Mia. |
| filles | LINA | it>es | De l’italien Lina ou de l’espagnol Lina. |
| filles | ALMA | — | — |
| filles | EMMA | gem | Altération de Imma (VIIe s.), du germanique ermin, irmin qui signifie « du monde, entier, immense ». |
| filles | ALBA | — | — |
| filles | ELENA | — | — |
| filles | ROSE | la | Du latin Rosa. |
| filles | INAYA | ar | Prénom arabe عناية, du mot عناية. |
| filles | ROMY | — | — |
| filles | ADÈLE | goh>gem | Dérivé du vieux haut-allemand adal, du germanique. |
| filles | IRIS | la>grc | Via le latin Iris, du grec Ἶρις. |
| filles | ALICE | goh | Du vieux haut-allemand Adalheidis, lui-même composé de adal et de heit. |
| filles | SOFIA | — | — |
| filles | LOU | frk | Diminutif de Louis ou de Louise. |
| filles | AGATHE | la>grc | Du latin Agatha, du grec Ἀγαθή. |
| filles | NOUR | ar | Prénom arabe نور, de نور. |
| filles | EVA | la | Du latin Eva, Eve. |
| filles | JULIA | la | Du latin Julia. |
| filles | CHARLIE | fro>la>goh>gem | Diminutif de Charles ou Charlotte. |
| filles | OLIVIA | — | — |

## G. Où on le donne : départements typiques

Le département typique de la vue Idées (docs/CHOIX.md §2, question 10) en garde un seul : `q = (naissances de la famille dans le dpt ÷ en France) ÷ (naissances du sexe dans le dpt ÷ en France)`, 1990-2025, `q ≥ 3` et au moins 50 naissances dans le département. La carte peut en montrer jusqu'à trois : un prénom breton l'est dans les quatre départements bretons.

| sexe | familles avec ≥ 1 dpt | ≥ 2 | ≥ 3 | ≥ 5 |
|---|---|---|---|---|
| garçons | 1166 | 650 | 360 | 88 |
| filles | 1101 | 563 | 303 | 66 |

- **Garçons** : NOLWEN : aucun ; EWEN : Finistère × 9, Morbihan × 8, Côtes-d'Armor × 8 ; GWENDAL : Finistère × 13, Côtes-d'Armor × 12, Morbihan × 12 ; IBAN : Pyrénées-Atlantiques × 64, Landes × 14, Gironde × 5 ; ENEKO : Pyrénées-Atlantiques × 83, Gironde × 4 ; LISANDRU : Corse-du-Sud × 331, Haute-Corse × 303, Bouches-du-Rhône × 4 ; GUILHEM : Pyrénées-Orientales × 15, Hérault × 8, Aveyron × 7 ; KYLIAN : aucun ; MAËL : aucun ; CLOVIS : Doubs × 3, Manche × 3 ; MOHAMED : Seine-Saint-Denis × 4 ; JOSÉ : Guyane × 14, Pyrénées-Orientales × 13, Bouches-du-Rhône × 5 ; LOUISE : aucun.
- **Filles** : NOLWENN : Finistère × 7, Côtes-d'Armor × 6, Morbihan × 6 ; ENORA : Finistère × 7, Côtes-d'Armor × 7, Morbihan × 6 ; EWENN : aucun ; GWENDALLE : aucun ; KILIANE : aucun ; MAËLLE : aucun ; KADIATOU : Seine-Saint-Denis × 7, Val-de-Marne × 4, Val-d'Oise × 4 ; JOSEE : aucun ; LOUISE : aucun.

## H. Vue globale : part du top 10, prénoms nouveaux

Sur les familles K2 (le « prénom » du site). Part du top 10 = naissances des 10 premiers ÷ naissances du fichier, l'année et le sexe ; nouveau = première année où le prénom est diffusé pour ce sexe (dès 1901 : 1900 n'a pas d'avant).

| sexe | année | part du top 10 | prénoms nouveaux | naissances sous un prénom nouveau |
|---|---|---|---|---|
| garçons | 1901 | 41.3 % | 136 | 715 |
| garçons | 1925 | 46.0 % | 114 | 590 |
| garçons | 1950 | 43.9 % | 70 | 350 |
| garçons | 1975 | 33.0 % | 234 | 1220 |
| garçons | 1981 | 26.2 % | 227 | 1160 |
| garçons | 2000 | 18.1 % | 348 | 1790 |
| garçons | 2010 | 12.9 % | 446 | 2320 |
| garçons | 2015 | 12.6 % | 371 | 1860 |
| garçons | 2020 | 10.8 % | 335 | 1685 |
| garçons | 2025 | 10.9 % | 296 | 1555 |
| filles | 1901 | 45.3 % | 219 | 1120 |
| filles | 1925 | 33.1 % | 118 | 605 |
| filles | 1950 | 31.4 % | 93 | 475 |
| filles | 1975 | 28.8 % | 205 | 1040 |
| filles | 1981 | 23.1 % | 211 | 1150 |
| filles | 2000 | 18.1 % | 427 | 2190 |
| filles | 2010 | 12.8 % | 443 | 2250 |
| filles | 2015 | 10.6 % | 411 | 2080 |
| filles | 2020 | 9.1 % | 367 | 1915 |
| filles | 2025 | 8.7 % | 289 | 1500 |

