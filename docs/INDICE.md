# Indice de popularité — banc d'essai des définitions

> Annexe méthodologique de `docs/FONCTIONS.md` §3. Mesures faites le
> 04/09/2026 par Claude Code sur le fichier national de l'édition 2025 du
> fichier des prénoms Insee, l'édition 2022 (`docs/old/Prénoms/data/input/`)
> et le tableau T35 de l'état civil. Décision de Max le 04/09/2026 : **indice
> « moyenne par prénom »**, avec le `N` de la zone (section 2). Les tableaux
> des sections A à F sont la sortie brute de
> `pipeline/explo/indice_candidats.py`.

## 1. Le problème : l'étalement des prénoms

Deux mouvements se cumulent depuis 1950, mesurés au niveau national :

- **en tête**, les gros prénoms pèsent de moins en moins : le n°1 garçon
  passe de 8,5 % des naissances du fichier (JEAN, 1950) à 1,5 % (GABRIEL,
  2025) ; le n°1 fille de 20,6 % (MARIE, 1900) à 1,1 % (LOUISE, 2025) ;
- **en queue**, il y a beaucoup plus de prénoms : le nombre de prénoms
  diffusés `N` passe de 1 230 à 6 740 chez les garçons, de 1 628 à 7 482
  chez les filles.

Conséquence : toute mesure en « part des naissances » baisse pour tous les
prénoms, et une courbe de MARIE ou de JEAN dit surtout « les prénoms se
dispersent », pas « ce prénom recule ». L'indice doit neutraliser cet effet.

## 2. Les trois définitions comparées

Notations, pour un sexe, une année et une zone : `n(p)` effectif arrondi du
prénom p dans le fichier ; `T` somme des effectifs du fichier ; `N` nombre de
prénoms distincts diffusés (donc donnés au moins 3 fois) ; `part = n(p) / T`.

| Définition | Formule | Lecture | n°1 garçons 1950 → 2025 | Verdict |
|---|---|---|---|---|
| **Moyenne par prénom** (retenue) | `part × N` = `n(p) / (T / N)` | « donné 100 fois plus que le prénom moyen de l'année » | 104 → 103 | Compense presque exactement l'étalement de 1946 à 2025 |
| Nombre effectif de prénoms (Simpson) | `part / Σ part²` | « donné 5 fois plus que le prénom du bébé moyen » | 3,0 → 5,2 | Insensible au seuil et à l'arrondi, mais ne voit que la tête : dérive ×1,7 ; valeurs peu parlantes |
| Pour 10 000 naissances | `part × 10 000` | « 153 bébés sur 10 000 » | 845 → 153 | Aucune correction ; gardée en info-bulle |

Ce que la définition retenue change par rapport à l'ancien outil
(`docs/old/Prénoms/scripts/data_analysis.py`) :

1. **Plus d'estimation des prénoms rares.** L'ancien `N` ajoutait
   `naissances rares × 2/3` au nombre de prénoms nommés ; cette estimation
   représentait 66 % de `N` en 1900 et **89 % en 2022** (section E). Elle
   n'a plus d'objet : l'édition 2025 ne publie plus `_PRENOMS_RARES`.
2. **Par sexe des deux côtés.** L'ancien dénominateur mélangeait les sexes
   (`nunique` sur tous les prénoms) alors que le numérateur était par sexe.
   Désormais `T` et `N` sont calculés pour le sexe considéré.
3. **`N` de la zone, comme avant.** Pour un département, `part` et `N` sont
   tous deux calculés dans le département : GABRIEL 2025 vaut 18 à Paris
   (970 prénoms diffusés) et 103 en France (6 740 prénoms diffusés). Les
   deux valeurs ne se comparent pas entre elles, et c'est voulu : pour qui
   regarde Paris, l'information utile est « 18 fois le prénom parisien
   moyen ». L'alternative « `N` national partout » (section D, colonne
   « indice (N national) »), qui aurait rendu Paris et France comparables
   (124 contre 103), a été proposée et écartée par Max le 04/09/2026.

Limites assumées (reprises dans la page méthode) :

- `N` dépend du seuil de diffusion. Il est constant dans une édition, donc
  la série est cohérente ; mais quand les naissances reculent, moins de
  prénoms franchissent le seuil et `N` baisse un peu (filles : 7 947 en
  2022, 7 482 en 2025), ce qui relève mécaniquement l'indice des gros
  prénoms d'environ 6 %.
- Les effectifs sont arrondis au multiple de 5 : un effectif affiché de 5
  correspond à 3 à 7 naissances, donc un indice incertain de ± 40 %. D'où un
  plancher d'affichage (FONCTIONS.md §3).
- Avant 1946 le fichier ne couvre qu'une partie des naissances (section F).
  L'indice reste défini, puisqu'il ne dépend que des parts internes au
  fichier, sous l'hypothèse que les naissances manquantes ne dépendent pas
  du prénom.
- Un changement d'édition Insee recalcule toutes les valeurs : le millésime
  est affiché partout (règle dure PLAN §4.1).

## 3. Reproduire

```
python3 pipeline/explo/indice_candidats.py NAT_CSV --dpt DPT_CSV --dpt2022 CSV_2022 --t35 T35.csv
```

- `NAT_CSV`, `DPT_CSV` : `prenoms-2025-nat.csv` et `prenoms-2025-dpt.csv`
  extraits des zips Insee (https://www.insee.fr/fr/statistiques/8595130).
- `CSV_2022` : `docs/old/Prénoms/data/input/dpt2022.csv` (non versionné).
- `T35.csv` : https://www.insee.fr/fr/statistiques/fichier/8582138/T35.csv
  (« Naissances vivantes et enfants sans vie selon le sexe », séries longues,
  téléchargé le 04/09/2026, sha256
  `7f235f19011d1a506553d7a9344c1f1de65d85832957e70438139bfa4523a22a`).
  Champ `FM` = métropole depuis 1901, `FR` = France entière (les DOM sont
  dans le fichier des prénoms mais pas dans `FM`, d'où des couvertures
  légèrement supérieures à 100 % entre 1946 et 1993). Pas de 1900 (la série
  commence en 1901) ni de 2025 (l'Insee annonce 645 000 naissances
  provisoires pour 2025, soit ≈ 91 % de couverture).

Couverture (deux sexes, fichier ÷ état civil) : 49 % en 1901, 64 % en 1910,
77 % en 1920, 87 % en 1930, 91 % en 1940, ≈ 100 % de 1946 à 1993, 96 % en
2000, 92 % en 2022 et 2024. Documentation Insee de l'édition 2022 : « avant
1946, l'exhaustivité n'est pas garantie, écarts importants en début de
période ».

---

# Sortie du script (04/09/2026)

## A. Agrégats nationaux par sexe et année

### Garçons

| année | T (naissances du fichier) | N (prénoms diffusés) | N effectif (Simpson) | part du n°1 (%) |
|---|---|---|---|---|
| 1900 | 176390 | 734 | 40 | 8 |
| 1920 | 316810 | 834 | 32 | 9.1 |
| 1946 | 443135 | 1022 | 27 | 12 |
| 1950 | 451305 | 1230 | 36 | 8.5 |
| 1975 | 388325 | 2481 | 67 | 4.3 |
| 2000 | 399880 | 4437 | 145 | 2.6 |
| 2010 | 402610 | 6377 | 251 | 1.7 |
| 2022 | 343840 | 7266 | 338 | 1.4 |
| 2025 | 302690 | 6740 | 339 | 1.5 |

### Filles

| année | T (naissances du fichier) | N (prénoms diffusés) | N effectif (Simpson) | part du n°1 (%) |
|---|---|---|---|---|
| 1900 | 236320 | 999 | 19 | 20.6 |
| 1920 | 328855 | 1197 | 37 | 11.6 |
| 1946 | 420130 | 1464 | 55 | 7.4 |
| 1950 | 430345 | 1628 | 62 | 6.5 |
| 1975 | 369905 | 2809 | 76 | 5.3 |
| 2000 | 377415 | 5103 | 161 | 2.8 |
| 2010 | 381940 | 7455 | 317 | 1.7 |
| 2022 | 324760 | 7947 | 421 | 1.1 |
| 2025 | 286795 | 7482 | 427 | 1.1 |

## B. Le prénom n°1 de l'année selon chaque définition

### Garçons

| année | prénom | effectif | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | JEAN | 14090 | 798.8 | 58.6 | 3.2 |
| 1920 | JEAN | 28885 | 911.7 | 76 | 2.9 |
| 1946 | JEAN | 53380 | 1204.6 | 123.1 | 3.3 |
| 1950 | JEAN | 38155 | 845.4 | 104 | 3 |
| 1975 | SÉBASTIEN | 16775 | 432 | 107.2 | 2.9 |
| 2000 | THOMAS | 10450 | 261.3 | 116 | 3.8 |
| 2010 | NATHAN | 7035 | 174.7 | 111.4 | 4.4 |
| 2022 | GABRIEL | 4885 | 142.1 | 103.2 | 4.8 |
| 2025 | GABRIEL | 4625 | 152.8 | 103 | 5.2 |

### Filles

| année | prénom | effectif | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | MARIE | 48695 | 2060.6 | 205.8 | 3.8 |
| 1920 | MARIE | 38265 | 1163.6 | 139.3 | 4.3 |
| 1946 | MARIE | 31090 | 740 | 108.3 | 4.1 |
| 1950 | MARIE | 27935 | 649.1 | 105.7 | 4 |
| 1975 | STÉPHANIE | 19595 | 529.7 | 148.8 | 4 |
| 2000 | LÉA | 10640 | 281.9 | 143.9 | 4.5 |
| 2010 | EMMA | 6400 | 167.6 | 124.9 | 5.3 |
| 2022 | LOUISE | 3415 | 105.2 | 83.6 | 4.4 |
| 2025 | LOUISE | 3070 | 107 | 80.1 | 4.6 |

## C. Trajectoires de prénoms témoins

### MARIE (filles)

| année | effectif | rang | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | 48695 | 1 | 2060.55 | 205.85 | 3.82 |
| 1920 | 38265 | 1 | 1163.58 | 139.28 | 4.31 |
| 1946 | 31090 | 1 | 740.01 | 108.34 | 4.10 |
| 1950 | 27935 | 1 | 649.13 | 105.68 | 4.03 |
| 1975 | 5015 | 15 | 135.58 | 38.08 | 1.03 |
| 2000 | 6385 | 6 | 169.18 | 86.33 | 2.72 |
| 2010 | 1910 | 31 | 50.01 | 37.28 | 1.58 |
| 2022 | 540 | 108 | 16.63 | 13.21 | 0.70 |
| 2025 | 510 | 101 | 17.78 | 13.31 | 0.76 |

### JEAN (garçons)

| année | effectif | rang | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | 14090 | 1 | 798.80 | 58.63 | 3.20 |
| 1920 | 28885 | 1 | 911.75 | 76.04 | 2.93 |
| 1946 | 53380 | 1 | 1204.60 | 123.11 | 3.27 |
| 1950 | 38155 | 1 | 845.44 | 103.99 | 3.03 |
| 1975 | 3120 | 29 | 80.35 | 19.93 | 0.54 |
| 2000 | 995 | 86 | 24.88 | 11.04 | 0.36 |
| 2010 | 800 | 96 | 19.87 | 12.67 | 0.50 |
| 2022 | 610 | 112 | 17.74 | 12.89 | 0.60 |
| 2025 | 580 | 103 | 19.16 | 12.91 | 0.65 |

### MARTINE (filles)

| année | effectif | rang | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | 75 | 197 | 3.17 | 0.32 | 0.01 |
| 1920 | 70 | 231 | 2.13 | 0.25 | 0.01 |
| 1946 | 3555 | 30 | 84.62 | 12.39 | 0.47 |
| 1950 | 16290 | 2 | 378.53 | 61.63 | 2.35 |
| 1975 | 610 | 99 | 16.49 | 4.63 | 0.13 |
| 2000 | 30 | 1002 | 0.79 | 0.41 | 0.01 |
| 2010 | 5 | 4281 | 0.13 | 0.10 | 0 |
| 2022 | 5 | 4517 | 0.15 | 0.12 | 0.01 |
| 2025 | 5 | 5513 | 0.17 | 0.13 | 0.01 |

### NATHALIE (filles)

| année | effectif | rang | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | 135 | 155 | 5.71 | 0.57 | 0.01 |
| 1920 | 75 | 219 | 2.28 | 0.27 | 0.01 |
| 1946 | 85 | 237 | 2.02 | 0.30 | 0.01 |
| 1950 | 125 | 221 | 2.90 | 0.47 | 0.02 |
| 1975 | 10955 | 3 | 296.16 | 83.19 | 2.26 |
| 2000 | 150 | 332 | 3.97 | 2.03 | 0.06 |
| 2010 | 65 | 830 | 1.70 | 1.27 | 0.05 |
| 2022 | 40 | 1023 | 1.23 | 0.98 | 0.05 |
| 2025 | 10 | 2507 | 0.35 | 0.26 | 0.01 |

### LOUISE (filles)

| année | effectif | rang | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | 6690 | 5 | 283.09 | 28.28 | 0.52 |
| 1920 | 5420 | 18 | 164.81 | 19.73 | 0.61 |
| 1946 | 665 | 98 | 15.83 | 2.32 | 0.09 |
| 1950 | 515 | 119 | 11.97 | 1.95 | 0.07 |
| 1975 | 75 | 388 | 2.03 | 0.57 | 0.02 |
| 2000 | 2595 | 27 | 68.76 | 35.09 | 1.11 |
| 2010 | 3925 | 7 | 102.76 | 76.61 | 3.25 |
| 2022 | 3415 | 1 | 105.15 | 83.57 | 4.42 |
| 2025 | 3070 | 1 | 107.05 | 80.09 | 4.58 |

### GABRIEL (garçons)

| année | effectif | rang | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | 1300 | 32 | 73.70 | 5.41 | 0.30 |
| 1920 | 2195 | 29 | 69.28 | 5.78 | 0.22 |
| 1946 | 1005 | 59 | 22.68 | 2.32 | 0.06 |
| 1950 | 935 | 66 | 20.72 | 2.55 | 0.07 |
| 1975 | 320 | 158 | 8.24 | 2.04 | 0.05 |
| 2000 | 1550 | 58 | 38.76 | 17.20 | 0.56 |
| 2010 | 4530 | 6 | 112.52 | 71.75 | 2.82 |
| 2022 | 4885 | 1 | 142.07 | 103.23 | 4.80 |
| 2025 | 4625 | 1 | 152.80 | 102.98 | 5.18 |

### SUZANNE (filles)

| année | effectif | rang | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | 4955 | 8 | 209.67 | 20.95 | 0.39 |
| 1920 | 9485 | 4 | 288.42 | 34.52 | 1.07 |
| 1946 | 2510 | 49 | 59.74 | 8.75 | 0.33 |
| 1950 | 1725 | 69 | 40.08 | 6.53 | 0.25 |
| 1975 | 135 | 277 | 3.65 | 1.03 | 0.03 |
| 2000 | 165 | 309 | 4.37 | 2.23 | 0.07 |
| 2010 | 290 | 241 | 7.59 | 5.66 | 0.24 |
| 2022 | 590 | 97 | 18.17 | 14.44 | 0.76 |
| 2025 | 720 | 62 | 25.11 | 18.78 | 1.07 |

### CAMILLE (filles)

| année | effectif | rang | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | 735 | 60 | 31.10 | 3.11 | 0.06 |
| 1920 | 680 | 83 | 20.68 | 2.48 | 0.08 |
| 1946 | 160 | 186 | 3.81 | 0.56 | 0.02 |
| 1950 | 140 | 210 | 3.25 | 0.53 | 0.02 |
| 1975 | 235 | 185 | 6.35 | 1.78 | 0.05 |
| 2000 | 7350 | 3 | 194.75 | 99.38 | 3.13 |
| 2010 | 4160 | 5 | 108.92 | 81.20 | 3.45 |
| 2022 | 1100 | 51 | 33.87 | 26.92 | 1.42 |
| 2025 | 640 | 75 | 22.32 | 16.70 | 0.95 |

### CAMILLE (garçons)

| année | effectif | rang | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | 1200 | 34 | 68.03 | 4.99 | 0.27 |
| 1920 | 1515 | 40 | 47.82 | 3.99 | 0.15 |
| 1946 | 445 | 84 | 10.04 | 1.03 | 0.03 |
| 1950 | 310 | 102 | 6.87 | 0.84 | 0.02 |
| 1975 | 70 | 323 | 1.80 | 0.45 | 0.01 |
| 2000 | 405 | 169 | 10.13 | 4.49 | 0.15 |
| 2010 | 720 | 109 | 17.88 | 11.40 | 0.45 |
| 2022 | 1100 | 61 | 31.99 | 23.25 | 1.08 |
| 2025 | 915 | 61 | 30.23 | 20.37 | 1.02 |

### PIERRE (garçons)

| année | effectif | rang | pour 10 000 | moyenne par prénom | Simpson |
|---|---|---|---|---|---|
| 1900 | 7450 | 3 | 422.36 | 31 | 1.69 |
| 1920 | 15635 | 3 | 493.51 | 41.16 | 1.59 |
| 1946 | 12395 | 11 | 279.71 | 28.59 | 0.76 |
| 1950 | 10305 | 11 | 228.34 | 28.09 | 0.82 |
| 1975 | 2410 | 39 | 62.06 | 15.40 | 0.41 |
| 2000 | 4150 | 19 | 103.78 | 46.05 | 1.50 |
| 2010 | 1230 | 60 | 30.55 | 19.48 | 0.77 |
| 2022 | 350 | 193 | 10.18 | 7.40 | 0.34 |
| 2025 | 260 | 206 | 8.59 | 5.79 | 0.29 |

## D. Département 75, 2025 : N départemental contre N national

### Garçons

| rang | prénom | effectif | N dpt | N national | indice (N dpt) | indice (N national) |
|---|---|---|---|---|---|---|
| 1 | GABRIEL | 290 | 970 | 6740 | 17.8 | 123.8 |
| 2 | RAPHAËL | 220 | 970 | 6740 | 13.5 | 93.9 |
| 3 | ADAM | 205 | 970 | 6740 | 12.6 | 87.5 |
| 4 | LOUIS | 205 | 970 | 6740 | 12.6 | 87.5 |
| 5 | NOAH | 190 | 970 | 6740 | 11.7 | 81.1 |

### Filles

| rang | prénom | effectif | N dpt | N national | indice (N dpt) | indice (N national) |
|---|---|---|---|---|---|---|
| 1 | ALMA | 175 | 994 | 7482 | 11.9 | 89.7 |
| 2 | LOUISE | 170 | 994 | 7482 | 11.6 | 87.1 |
| 3 | OLIVIA | 155 | 994 | 7482 | 10.5 | 79.4 |
| 4 | SOFIA | 135 | 994 | 7482 | 9.2 | 69.2 |
| 5 | IRIS | 130 | 994 | 7482 | 8.8 | 66.6 |

## E. Édition 2022 : ce que pesait l'estimation des prénoms rares

| année | naissances (nommés + rares) | prénoms nommés | naissances rares | N ancien (nommés + rares × 2/3) | part estimée de N (%) | moyenne par prénom (ancien indice) |
|---|---|---|---|---|---|---|
| 1900 | 393439 | 997 | 2934 | 2953 | 66 | 133.2 |
| 1920 | 624698 | 1132 | 3467 | 3443 | 67 | 181.4 |
| 1946 | 838680 | 1266 | 3821 | 3813 | 67 | 220 |
| 1950 | 854211 | 1456 | 4268 | 4301 | 66 | 198.6 |
| 1975 | 699770 | 1996 | 10076 | 8713 | 77 | 80.3 |
| 2000 | 681499 | 3107 | 26082 | 20495 | 85 | 33.3 |
| 2010 | 646698 | 4320 | 43144 | 33082 | 87 | 19.5 |
| 2022 | 535514 | 4611 | 56692 | 42405 | 89 | 12.6 |

## F. Couverture du fichier des prénoms par rapport à l'état civil (T35)

### Garçons

| année | T (fichier des prénoms) | naissances vivantes (état civil) | couverture (%) |
|---|---|---|---|
| 1920 | 316810 | 432044 | 73 |
| 1946 | 443135 | 433825 | 102 |
| 1950 | 451305 | 441795 | 102 |
| 1975 | 388325 | 381804 | 102 |
| 2000 | 399880 | 414038 | 97 |
| 2010 | 402610 | 425804 | 95 |
| 2022 | 343840 | 371309 | 93 |

### Filles

| année | T (fichier des prénoms) | naissances vivantes (état civil) | couverture (%) |
|---|---|---|---|
| 1920 | 328855 | 406093 | 81 |
| 1946 | 420130 | 410079 | 102 |
| 1950 | 430345 | 420515 | 102 |
| 1975 | 369905 | 363261 | 102 |
| 2000 | 377415 | 393367 | 96 |
| 2010 | 381940 | 406995 | 94 |
| 2022 | 324760 | 354688 | 92 |

### Les deux sexes, quelques repères

| année | T (fichier des prénoms) | naissances vivantes (état civil) | couverture (%) |
|---|---|---|---|
| 1920 | 645665 | 838137 | 77 |
| 1946 | 863265 | 843904 | 102 |
| 1950 | 881650 | 862310 | 102 |
| 1975 | 758230 | 745065 | 102 |
| 2000 | 777295 | 807405 | 96 |
| 2010 | 784550 | 832799 | 94 |
| 2022 | 668600 | 725997 | 92 |

Couverture minimale 1901-1945 : 49 % ; 1946-2024 : entre 92 % et 103 %.

