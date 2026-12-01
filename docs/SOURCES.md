# Sources de données

> Provenance des fichiers lus par `pipeline/` (règle dure `docs/PLAN.md`
> §4.3). Les URL, sommes de contrôle et dates sont **épinglées** dans
> `pipeline/prenoms_pipeline/sources.py` ; `make download` refuse un fichier
> dont le sha256 diffère. Les fichiers sont dans `pipeline/data/raw/`, non
> versionnés. Dernière mise à jour : 04/09/2026 (Claude Code).

## Millésime 2025

| Source | Fichier | Page Insee | Publication | Récupéré le | Taille | sha256 |
|---|---|---|---|---|---|---|
| Fichier des prénoms, édition 2025 (naissances 1900-2025) | [`prenoms-2025.parquet`](https://www.insee.fr/fr/statistiques/fichier/8595130/prenoms-2025.parquet) | https://www.insee.fr/fr/statistiques/8595130 | 16/07/2026 | 04/09/2026 | 18 946 679 o | `f78a41de5b4aa77af3f4ba2fbf29fcdf428250ae9a49a019fb61246269075070` |
| Naissances vivantes et enfants sans vie selon le sexe, séries longues (T35) | [`T35.csv`](https://www.insee.fr/fr/statistiques/fichier/8582138/T35.csv) | https://www.insee.fr/fr/statistiques/8582138 | — | 04/09/2026 | 29 859 o | `7f235f19011d1a506553d7a9344c1f1de65d85832957e70438139bfa4523a22a` |

**Licence** : Licence Ouverte 2.0 (Etalab) pour les deux fichiers.
Attribution affichée : « Source : Insee, fichier des prénoms, édition 2025 ».

Le Parquet est la **source unique** des séries, tops, index et agrégats.
T35 ne sert qu'à la courbe de couverture de la vue globale (jamais en
dénominateur, `docs/FONCTIONS.md` §3). Les CSV de l'édition 2025 présents
dans `pipeline/data/raw/` ne servent qu'aux scripts exploratoires de
`pipeline/explo/` ; le national du Parquet leur est identique ligne à ligne
(vérifié le 04/09/2026).

## Wiktionnaire (cycle Carte d'identité)

| Source | Fichier versionné | Instantané | Taille | sha256 |
|---|---|---|---|---|
| Wiktionnaire français, sections « Étymologie » des pages de prénoms (API MediaWiki, `https://fr.wiktionary.org/w/api.php`) | `pipeline/sources/origines.csv` | 01/12/2026 | 124 395 o | `b99a3eac1c04fe8bca97c9ec6f54d525982618948150f17b95a7f6d0b2e4dee0` |

**Licence** : CC BY-SA 4.0, contributeurs du Wiktionnaire ; le CSV et la
citation de chaque carte (`carte/{sexe}.json`) sont sous la même licence,
attribution sur la carte et la page méthode. 3 405 titres demandés (noms
par sexe des familles K3 d'au moins 20 naissances en 2025 ou 100 une
année), 2 648 pages, 1 340 citations. Le pipeline lit le CSV et ne
contacte jamais le Wiktionnaire : l'instantané se régénère à la main
(`explo/origines_wiktionnaire.py fetch` puis `extraire`, ≈ 10 min avec les
limites de débit de l'API, wikitexte brut gardé dans `pipeline/data/raw/`,
gitignoré). Usage et limites : `docs/CARTE.md` §3.

## Note de lecture du Parquet

- 6 622 949 lignes, colonnes `sexe` (chaîne `1`/`2`), `prenom`, `periode`
  (**chaîne** `1900`…`2025`), `niveau_geographique` (`FRANCE` 724 645 lignes,
  `REG` 1 928 764, `DEP` 3 969 540), `geographie` (`F` pour la France, codes
  région, codes département en chaînes `01`…`95`, `2A`, `2B`, `971`…`976`),
  `valeur` (int32, multiples de 5, minimum 5), `rang` (int32).
- Le pipeline ne lit que `FRANCE` et `DEP` (pas de région en v1).
- `rang` est une permutation `1..n` par (sexe, année, zone), et `valeur` est
  non croissante le long du rang (vérifié).
- Le prénom `NA` existe (une ligne nationale, filles 2003) ; il est lu comme
  chaîne par pyarrow, mais tout `read_csv` doit passer `keep_default_na=False`.
- Aucune valeur manquante ; Mayotte (`976`) apparaît en 2012.
- Règles Insee : diffusion si ≥ 3 naissances par sexe × année × zone,
  effectif arrondi au multiple de 5, `rang` calculé sur les effectifs non
  arrondis, géographie actuelle appliquée rétroactivement.

## Note de lecture de T35

Colonnes `CHAMP2;NAISS;ANNEE_1901_2024;SEXE;NBNAIS`. `CHAMP2` : `FM`
(France métropolitaine, 1901-2024) ou `FR` (France entière, `nd` avant
1994) ; `NAISS` : `VIV` (vivantes) ou `ESV` (enfants sans vie) ; `SEXE` :
`1`, `2`, `E` (ensemble). Le pipeline garde **`FM`, `VIV`, sexes 1 et 2**
(décision de Max, 04/09/2026) : série continue sur 1901-2024, cohérente avec
`docs/INDICE.md`. Le fichier des prénoms couvrant la France entière, la
couverture calculée est surestimée d'environ 4 % après 1994 (FR 2024 :
660 787 naissances, FM : 626 776) ; à dire sur la page méthode.

## Écarts mesurés (04/09/2026, testés par `pipeline/tests/test_sortie.py`)

- **Sommes départementales / somme nationale**, par sexe et année : le seuil
  de 3 s'applique dans chaque département, la longue traîne des prénoms rares
  n'y est donc pas diffusée. Ratio mesuré de **0,73** (filles 2023-2025) à
  **0,98** (garçons 1946-1948), médiane 0,95 ; le test exige [0,70 ; 1,00].
  Un total national ne se retrouve pas en additionnant les départements.
- **Couverture du fichier par rapport à l'état civil (FM)** : 49 % en 1901,
  77 % en 1920, 91 % en 1940, ≈ 100 % de 1946 à 1993, 96 % en 2000, 92 % en
  2022 et 2024 (`docs/INDICE.md` §F).
- **Points de contrôle de l'indice** : GABRIEL 2025 France 102,98 ; GABRIEL
  2025 Paris 17,82 (17,8 dans la spec, arrondi) ; LOUISE 2025 80,09 ; MARIE
  1950 105,68.

## Mise à jour annuelle

1. Relever l'URL, la taille et le sha256 du nouveau Parquet (`sha256sum`), et
   de T35 s'il a changé ; ajouter une entrée `SOURCES[millesime]` dans
   `sources.py` ; compléter ce fichier.
2. `cd pipeline && make data MILLESIME=2026` puis `make test`.
3. Mettre à jour les points de contrôle et fourchettes des tests si l'Insee a
   changé le fichier.
