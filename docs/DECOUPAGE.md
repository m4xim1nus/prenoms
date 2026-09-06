# Découpage des JSON et planchers — banc d'essai

> Annexe chiffrée de `docs/SPEC.md` (phase 2). Mesures faites le 04/09/2026
> par Claude Code sur les CSV de l'édition 2025 du fichier des prénoms Insee
> (`pipeline/data/raw/`, non versionnés). Les tableaux de la seconde partie
> sont la sortie brute de `pipeline/explo/decoupage_json.py` ; les décisions
> de Max sont consignées dans `docs/archive/PHASE2.md` et `docs/SPEC.md`.

## Ce qu'il faut retenir

- **Séries nationales** : 3,2 à 4,5 Mo gz au total selon l'encodage, à
  sharder. Le préfixe (1 ou 2 lettres) est très déséquilibré (`M` = 504 ko,
  `MA` = 330 ko). Un hachage du prénom équilibre : 256 seaux → 27 ko max,
  512 seaux → 14 ko max. Une courbe de 3 prénoms coûte au pire 3 fichiers.
- **Encodage** : embarquer l'indice coûte + 24 % ; l'encodage dense (126
  cases, `null` pour « absent ») est 7 % plus léger que le creux et répond
  de lui-même à la question « trou ou 0 » : `null`, jamais 0.
- **Séries départementales** : 17 à 23 Mo gz au total. (dpt, hash 32) donne
  3 232 fichiers de 30 ko max ; (dpt, 1 lettre) 2 779 fichiers de 89 ko max.
  Grouper les 101 départements par seau de prénoms fait des fichiers de
  183 ko : trop lourd.
- **Fichiers « année »** (zone, année, 2 sexes, tous prénoms) : 12 740
  fichiers ; en France jusqu'à 102 ko (2015-2022, ≈ 14 000 prénoms), 14 ko
  au pire par département. Le top 100 seul pèse 2 ko. Les tendances entre
  deux années quelconques ne se précalculent pas (toutes les paires : 54 000
  fichiers) : soit le navigateur joint deux fichiers « année » (≈ 200 ko en
  France), soit les fenêtres sont figées. Si le plancher des tendances
  s'applique aux deux années, le fichier « année » peut ne garder que les
  prénoms au-dessus du plancher : 28 ko max en France (≥ 20), 15 ko (≥ 50).
- **Plancher des tendances** : appliqué à la seule année de fin (règle
  actuelle), le classement 2015 → 2025 est dominé par des prénoms partis
  d'un effectif 5 (MAYLONE × 69, LYZIO × 52), c'est-à-dire de 3 à 7
  naissances, indiscernables d'un prénom apparu. Avec un plancher aux deux
  années (20 au début, 50 à la fin), la tête devient ESMÉE × 40, IMRÂN × 31,
  ZAYN × 30, ALBA × 25, ALMA × 15. Dans les petits départements, les
  tendances sont vides : Corse-du-Sud 0 prénom classable à 20, 6 à 10 ;
  Mayotte 18 à 20.
- **Plancher d'affichage de l'indice (20)** : 71 % des points du fichier
  national sont sous 20 (la longue traîne), mais sur les prénoms témoins il
  ne touche que MARTINE (22 années) et NATHALIE (2). Aucun témoin n'a
  d'année absente au niveau national.
- **Index d'autocomplétion** : 212 ko gz d'un bloc (49 163 prénoms avec
  cumuls), 26 fichiers de 26 ko max par première lettre. La **liste Insee
  ne peut pas servir d'index** : 172 266 prénoms dont 134 801 couples
  (prénom, sexe) n'ont aucune série (donnés 3 fois sur 1900-2025 cumulés,
  jamais 3 fois la même année). Les variantes d'accents sont nombreuses
  (4 750 formes normalisées couvrent 10 453 prénoms : EDEN/ÉDEN/EDÈN…).
- **Agrégats globaux** : 2 ko par zone, 137 ko pour les 102 zones.
- **Nombre de fichiers** : 13 000 à 16 500 selon le scénario, sous la limite
  Cloudflare Pages de 20 000 ; séparer « tête » et « complet » par (zone,
  année) ou précalculer trois fenêtres de tendances pour toute année de fin
  dépasse la limite.
- **Piège pandas** : le prénom `NA` est lu comme valeur manquante par défaut
  (`keep_default_na=False` obligatoire dans le pipeline).

## Reproduire

```
python3 pipeline/explo/decoupage_json.py pipeline/data/raw
```

`pipeline/data/raw/` contient `prenoms-2025-nat.csv`, `prenoms-2025-dpt.csv`,
`prenoms-2025-liste.csv` (zips Insee, https://www.insee.fr/fr/statistiques/8595130)
et `T35.csv` (état civil, voir `docs/INDICE.md` §3). Durée : environ 3 minutes.

---

# Sortie de `pipeline/explo/decoupage_json.py`

Poids en ko gzip (niveau 6), JSON compact sans espaces. Indice arrondi à 2 décimales. Fichiers nationaux : 724645 lignes ; départementaux : 3969540 lignes.

## A. Séries nationales : stratégies de découpage

Encodage creux `[annee, valeur, rang, indice]` par (prénom, sexe). Requête typique : une courbe de 3 prénoms = jusqu'à 3 fichiers.

| stratégie | fichiers | min ko | médiane ko | max ko | total ko | prénoms/fichier max | 3 fichiers max ko |
|---|---|---|---|---|---|---|---|
| 1 lettre | 37 | 0.1 | 88.9 | 504 | 4208 | 5733 | 1511 |
| 2 lettres | 538 | 0.1 | 0.6 | 330 | 4312 | 3359 | 989 |
| hash 64 | 64 | 61.4 | 68.2 | 81.2 | 4390 | 815 | 244 |
| hash 128 | 128 | 27.9 | 34.4 | 47.2 | 4451 | 429 | 142 |
| hash 256 | 256 | 10.8 | 17.7 | 26.7 | 4539 | 229 | 80.0 |
| hash 512 | 512 | 4.7 | 9.0 | 14.3 | 4661 | 127 | 42.8 |

### Coût de l'encodage (hash 256, total des shards)

| encodage | total ko | par rapport au creux avec indice |
|---|---|---|
| creux `[annee, valeur, rang]` (indice recalculé côté navigateur depuis T/N) | 3668 | 0.81 |
| creux `[annee, valeur, rang, indice]` | 4539 | 1.00 |
| dense 126 cases `[valeur, rang, indice] | null` | 4231 | 0.93 |

Lignes nationales : 724645 ; prénoms : 49163 ; couples (prénom, sexe) : 52340. Part des couples présents toutes les années : 0.7 %.

## B. Séries départementales : stratégies de découpage

Même encodage creux. Requête typique : une courbe de 3 prénoms dans un département = jusqu'à 3 fichiers (ou 1 si les 3 prénoms tombent dans le même).

| stratégie | fichiers | min ko | médiane ko | max ko | total ko | pire fichier | 3 fichiers max ko |
|---|---|---|---|---|---|---|---|
| (dpt, 1 lettre) | 2779 | 0.0 | 4.7 | 89.2 | 21006 | 75/A | 268 |
| (dpt, hash 16) | 1616 | 2.3 | 11.5 | 50.0 | 21413 | 75/15 | 150 |
| (dpt, hash 32) | 3232 | 1.0 | 6.1 | 29.5 | 22330 | 75/31 | 88.6 |
| (dpt, hash 64) | 6464 | 0.3 | 3.2 | 16.0 | 23386 | 75/60 | 48.1 |
| (hash 256) × 101 dpt | 256 | 12.8 | 63.5 | 183 | 17162 | 41 | 548 |

Lignes départementales : 3969540 ; prénoms : 17671 ; lignes par département : min 8173 (976), médiane 35491, max 128640 (75).

Note : dans « (hash 256) × 101 dpt », un fichier porte les 101 séries départementales d'un seau de prénoms ; la courbe d'un prénom dans un département charge donc tout le seau, mais changer de département ne recharge rien.

## C. Fichiers « année » (zone, année) : top et tendances

`{sexe: [[prenom, valeur, rang, indice], ...]}` trié par rang Insee. Le top lit les `n` premières lignes ; les tendances chargent deux fichiers et les joignent dans le navigateur. « Tête » = rang ≤ 100 seulement.

| zone | fichiers | complet médiane ko | complet max ko | pire fichier | tête médiane ko | tête max ko | total complet ko | total tête ko |
|---|---|---|---|---|---|---|---|---|
| France | 126 | 28.1 | 102 | 2022 | 2.2 | 2.4 | 5064 | 281 |
| départements (tous) | 12614 | 1.8 | 14.4 | ('75', 2011) | 1.5 | 1.9 | 29219 | 17962 |
| dpt 75 | 126 | 6.2 | 14.4 | ('75', 2011) | 1.8 | 1.9 | 926 | 228 |
| dpt 59 | 126 | 5.8 | 12.8 | ('59', 2011) | 1.8 | 1.9 | 813 | 228 |
| dpt 2A | 126 | 0.8 | 1.1 | ('2A', 1990) | 0.8 | 1.1 | 105 | 105 |
| dpt 976 | 14 | 3.7 | 4.4 | ('976', 2022) | 1.3 | 1.4 | 50.8 | 18.6 |

France, quelques années (complet / tête, ko) : 1900 : 13 / 2.2 ; 1950 : 21 / 2.3 ; 2000 : 66 / 2.3 ; 2015 : 100 / 2.2 ; 2025 : 95 / 2.1.

Tendances : une paire d'années = 2 fichiers complets, soit au pire 203 ko gz en France et 29 ko dans le pire département.

Variante « fichier année réduit aux prénoms au-dessus du plancher » (utile seulement si le plancher s'applique aussi à l'année de début) :

| zone | prénoms gardés | médiane ko | max ko | prénoms 2025 | 2 fichiers max ko |
|---|---|---|---|---|---|
| France | effectif ≥ 20 | 10.3 | 28.1 | 3553 | 56.2 |
| France | effectif ≥ 50 | 6.3 | 15.0 | 1654 | 30.1 |
| dpt 75 | effectif ≥ 20 | 2.4 | 3.5 | 415 | 7.0 |
| dpt 75 | effectif ≥ 10 | 3.5 | 6.4 | 824 | 12.8 |

## D. Index d'autocomplétion

| variante | entrées | ko gz |
|---|---|---|
| complet `[prenom, cumul garçons, cumul filles]` | 49163 | 212 |
| complet + forme normalisée précalculée | 49163 | 357 |
| sans cumul `[prenom, sexes]` (1, 2 ou 3) | 49163 | 140 |
| liste Insee brute `[prenom, sexe]` | 187141 | 496 |

Découpé par première lettre (normalisée) : 26 fichiers, médiane 6.8 ko, max 25.5 ko, total 214 ko.

Formes normalisées en collision (« lea » ↔ LÉA, LEA…) : 4750 formes couvrent 10453 prénoms. Exemples : EDEN/EDÈN/EDÉN/EDËN/ÉDEN/ËDEN, ELEA/ELÈA/ELÉA/ELËA/ÉLEA/ÉLÉA, ELENA/ELÈNA/ELÉNA/ÉLENA/ÉLÈNA/ÉLÉNA, ELEONORE/ELÈONORE/ELÉONORE/ÉLEONORE/ÉLÈONORE/ÉLÉONORE, ENES/ENÈS/ÈNES/ÈNÈS/ÉNES/ÉNÈS, ESTEBAN/ESTEBÀN/ESTÈBAN/ESTÉBAN/ESTÉBÀN/ÉSTÉBAN.

Prénoms nationaux : 49163 ; liste Insee : 172266 prénoms, 187141 couples (prénom, sexe) contre 52340 dans le fichier national. Couples du national absents de la liste : 0 ; couples de la liste sans aucune série nationale : 134801 (donnés au moins 3 fois sur 1900-2025 cumulés, jamais 3 fois la même année). La liste Insee ne peut donc pas servir d'index : l'index se construit depuis le fichier national.

## E. Agrégats globaux (vue globale)

`{sexe: [[annee, T, N], ...]}` par zone (+ état civil T35 pour la France) : France 1.9 ko ; départements médiane 1.4 ko, max 1.6 ko ; 102 fichiers, 137 ko au total.

Ces fichiers contiennent T et N : ils suffiraient à recalculer l'indice dans le navigateur (section A, encodage sans indice).

## F. Planchers

### F.1 Tendances 2015 → 2025 : prénoms classables selon le plancher d'effectif à l'année de fin

| zone | présents aux deux années | ≥ 10 fin | ≥ 20 fin | ≥ 30 fin | ≥ 50 fin | ≥ 100 fin | ≥ 20 début et ≥ 50 fin | ≥ 50 début et ≥ 50 fin | ≥ 20 début et ≥ 20 fin | ≥ 10 début et ≥ 20 fin | apparus entre les deux |
|---|---|---|---|---|---|---|---|---|---|---|---|
| France | 9551 |  | 3415 | 2477 | 1635 | 955 | 1524 | 1291 | 2664 | 3149 | 4671 |
| dpt 75 | 1318 | 774 | 405 | 253 | 139 |  | 134 | 97 | 300 | 369 | 646 |
| dpt 59 | 991 | 574 | 275 | 188 | 95 |  | 88 | 68 | 216 | 260 | 514 |
| dpt 2A | 46 | 6 | 0 | 0 | 0 |  | 0 | 0 | 0 | 0 | 52 |
| dpt 976 | 303 | 105 | 18 | 5 | 0 |  | 0 | 0 | 9 | 12 | 276 |

Un effectif de 5 à l'année de début correspond à 3 à 7 naissances : un prénom parti de 5 est indiscernable d'un prénom apparu. D'où la variante « plancher aux deux années » ci-dessous.


### F.2 À quoi ressemble le classement : 5 premières hausses 2015 → 2025

**France, plancher 50 à l'année de fin (règle FONCTIONS.md)**

| prénom | 2015 | 2025 | indice 2015 → 2025 | variation |
|---|---|---|---|---|
| MAYLONE (garçons) | 5 | 280 | 0.1 → 6.2 | × 69.2 |
| LYZIO (garçons) | 5 | 210 | 0.1 → 4.7 | × 52.0 |
| MAYLO (garçons) | 5 | 185 | 0.1 → 4.1 | × 45.8 |
| ESMÉE (filles) | 45 | 1530 | 1.0 → 39.9 | × 40.3 |
| SANAD (garçons) | 5 | 160 | 0.1 → 3.6 | × 39.6 |

**France, plancher 20 au début et 50 à la fin**

| prénom | 2015 | 2025 | indice 2015 → 2025 | variation |
|---|---|---|---|---|
| ESMÉE (filles) | 45 | 1530 | 1.0 → 39.9 | × 40.3 |
| IMRÂN (garçons) | 25 | 625 | 0.5 → 13.9 | × 30.9 |
| ZAYN (garçons) | 50 | 1245 | 0.9 → 27.7 | × 30.5 |
| ALBA (filles) | 110 | 2360 | 2.4 → 61.6 | × 25.4 |
| ALMA (filles) | 195 | 2500 | 4.3 → 65.2 | × 15.2 |

**France, plancher 50 aux deux années**

| prénom | 2015 | 2025 | indice 2015 → 2025 | variation |
|---|---|---|---|---|
| ZAYN (garçons) | 50 | 1245 | 0.9 → 27.7 | × 30.5 |
| ALBA (filles) | 110 | 2360 | 2.4 → 61.6 | × 25.4 |
| ALMA (filles) | 195 | 2500 | 4.3 → 65.2 | × 15.2 |
| KAYDEN (garçons) | 75 | 865 | 1.4 → 19.3 | × 14.2 |
| AYLA (filles) | 65 | 665 | 1.4 → 17.4 | × 12.1 |

**Paris (75), plancher 20 à l'année de fin (règle FONCTIONS.md)**

| prénom | 2015 | 2025 | indice 2015 → 2025 | variation |
|---|---|---|---|---|
| ZAYN (garçons) | 5 | 75 | 0.3 → 4.6 | × 15.9 |
| YSÉE (filles) | 5 | 60 | 0.3 → 4.1 | × 12.8 |
| ORSO (garçons) | 5 | 50 | 0.3 → 3.1 | × 10.6 |
| LÉANDRE (garçons) | 5 | 45 | 0.3 → 2.8 | × 9.6 |
| CHARLIE (garçons) | 5 | 45 | 0.3 → 2.8 | × 9.6 |

**Paris (75), plancher 20 aux deux années**

| prénom | 2015 | 2025 | indice 2015 → 2025 | variation |
|---|---|---|---|---|
| ÉLÉONORE (filles) | 20 | 65 | 1.3 → 4.4 | × 3.5 |
| ALMA (filles) | 60 | 175 | 3.8 → 11.9 | × 3.1 |
| CÉSAR (garçons) | 20 | 50 | 1.1 → 3.1 | × 2.7 |
| ÉMILE (garçons) | 20 | 50 | 1.1 → 3.1 | × 2.7 |
| THELMA (filles) | 20 | 50 | 1.3 → 3.4 | × 2.7 |

**Nord (59), plancher 20 aux deux années**

| prénom | 2015 | 2025 | indice 2015 → 2025 | variation |
|---|---|---|---|---|
| IRIS (filles) | 20 | 110 | 1.2 → 7.7 | × 6.4 |
| ELIO (garçons) | 25 | 95 | 1.3 → 6.0 | × 4.8 |
| AYDEN (garçons) | 30 | 85 | 1.5 → 5.4 | × 3.6 |
| ROMY (filles) | 50 | 150 | 3.0 → 10.5 | × 3.5 |
| CÉSAR (garçons) | 20 | 55 | 1.0 → 3.5 | × 3.5 |

**Corse-du-Sud (2A), plancher 20 à l'année de fin**

*(aucun prénom classable)*

**Corse-du-Sud (2A), plancher 10 à l'année de fin**

| prénom | 2015 | 2025 | indice 2015 → 2025 | variation |
|---|---|---|---|---|
| ANDREA (garçons) | 5 | 15 | 0.8 → 2.6 | × 3.2 |
| ANGE (garçons) | 5 | 10 | 0.8 → 1.8 | × 2.2 |
| JOSEPH (garçons) | 5 | 10 | 0.8 → 1.8 | × 2.2 |
| LIVIA (filles) | 5 | 10 | 0.9 → 2.0 | × 2.1 |
| GABRIEL (garçons) | 15 | 15 | 2.4 → 2.6 | × 1.1 |

**Mayotte (976), plancher 20 à l'année de fin**

| prénom | 2015 | 2025 | indice 2015 → 2025 | variation |
|---|---|---|---|---|
| INAYA (filles) | 5 | 35 | 0.7 → 5.4 | × 7.4 |
| YOUNES (garçons) | 5 | 30 | 0.7 → 4.0 | × 5.7 |
| IMRAN (garçons) | 5 | 20 | 0.7 → 2.7 | × 3.8 |
| AYMAN (garçons) | 5 | 20 | 0.7 → 2.7 | × 3.8 |
| YOUSSEF (garçons) | 5 | 20 | 0.7 → 2.7 | × 3.8 |

### F.3 Plancher d'affichage de l'indice (effectif < 20 → grisé)

| zone | points | points < 20 (%) | points = 5 (%) | points 2025 < 20 (%) |
|---|---|---|---|---|
| France | 724645 | 71.3 | 51.5 | 75.0 |
| dpt 75 | 128640 | 72.0 | 51.3 | 78.9 |
| dpt 59 | 111609 | 69.4 | 48.4 | 81.0 |
| dpt 2A | 13199 | 91.3 | 70.9 | 100 |
| dpt 976 | 8173 | 95.7 | 78.0 | 96.5 |

Prénoms témoins, France : années présentes / années avec effectif < 20 / années absentes (« < 3 ») sur 126 :

| prénom | présentes | < 20 | absentes |
|---|---|---|---|
| MARIE (filles) | 126 | 0 | 0 |
| JEAN (garçons) | 126 | 0 | 0 |
| MARTINE (filles) | 126 | 22 | 0 |
| NATHALIE (filles) | 126 | 2 | 0 |
| LOUISE (filles) | 126 | 0 | 0 |
| GABRIEL (garçons) | 126 | 0 | 0 |
| SUZANNE (filles) | 126 | 0 | 0 |
| CAMILLE (filles) | 126 | 0 | 0 |
| CAMILLE (garçons) | 126 | 0 | 0 |
| PIERRE (garçons) | 126 | 0 | 0 |

## G. Nombre de fichiers par scénario (limite Cloudflare Pages : 20000)

| scénario | fichiers | marge |
|---|---|---|
| séries nat hash 256 + dpt (dpt, 1 lettre) + année (zone, année) + globaux + index | 15725 | 4275 |
| séries nat hash 256 + dpt (dpt, hash 32) + année (zone, année) + globaux + index | 16331 | 3669 |
| idem, fichiers année séparés tête + complet | 29071 | -9071 |
| idem, tendances précalculées fin = toute année, début ∈ {−5, −10, −25} | 54551 | -34551 |
| idem, tendances précalculées fin = 2025 seulement, 3 fenêtres | 16637 | 3363 |
| séries nat hash 256 + dpt (hash 256 × 101 dpt) + année (zone, année) + globaux + index | 13355 | 6645 |

Les fichiers du site lui-même (HTML, JS, CSS, polices) s'ajoutent : quelques dizaines.

