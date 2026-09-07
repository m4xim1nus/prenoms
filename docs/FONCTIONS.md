# Prénoms — Fonctions de la v1

> **Statut.** Rédigé le 04/09/2026 par Claude Code ; livrable de la phase 1
> (`docs/PLAN.md` §5). **Validé par Max le 04/09/2026** (jalon J1), avec un
> amendement : l'indice d'un département se calcule avec le nombre de prénoms
> du département, pas le national (§3). Le détail chiffré de l'indice est
> dans `docs/INDICE.md`.
> **Amendé par `docs/SPEC.md` §8 (phase 2, 04/09/2026)** : nom affiché
> « Popularité », 8 prénoms max, tailles de liste 20/50/200 (10/20/100 en
> département), plancher des tendances aux deux années, réglages visibles,
> « absent » à la place de « < 3 », casse capitalisée, jointure des tendances
> dans le navigateur. En cas de contradiction, la spec prime.

## 1. Périmètre v1

Les quatre fonctions du notebook entrent en v1, plus les « petits plus » du
§5 : autocomplétion, partage par URL, comparaison fille/garçon d'un même
prénom, lien Insee, page méthode.

Hors v1 (PLAN, post-v1) : régions, carte par département, export PNG,
variantes orthographiques. Les « prénoms jumeaux » (vue **Similaires**)
sont livrés au cycle Jumeaux, version 1.1.0 (`docs/JUMEAUX.md`).

Ordre de livraison (PLAN §5, phase 4) : v0 « une courbe nationale » →
courbes complètes → filtre département → top → tendances → vue globale →
page méthode.

## 2. Conventions communes

- **Millésime** : édition 2025 du fichier des prénoms Insee, naissances
  1900-2025. Chaque vue porte un bandeau court : « Source : Insee, fichier
  des prénoms, édition 2025. Effectifs arrondis au multiple de 5. Un prénom
  absent une année a été donné moins de 3 fois. » (règle dure PLAN §4.1).
- **Sexe** toujours explicite. Un prénom épicène a deux séries distinctes
  (CAMILLE fille, CAMILLE garçon) ; aucune vue n'additionne les sexes.
- **Zone** : France entière (par défaut) ou un département, codes en chaînes
  (`01`…`95`, `2A`, `2B`, `971`, `972`, `973`, `974`, `976`). Mayotte n'a de
  données qu'à partir de 2012. Pas de région en v1.
- **Effectifs** : affichés tels que publiés (arrondis, minimum 5). Une
  absence n'est pas un zéro : elle s'affiche « < 3 » (rendu graphique réglé
  en phase 2).
- **État de la vue dans l'URL**, pour partager un lien : `p` prénoms (liste
  séparée par des virgules), `s` sexe (`1` garçons, `2` filles), `d`
  département (absent = France), `m` métrique (`indice` ou `naissances`),
  `e` échelle (`log` ou `lin`), `a` année (top), `a1`/`a2` années
  (tendances), `n` taille de liste. Exemple :
  `/courbes?p=louise,alma&s=2&d=75&m=indice`.
- **Tout est précalculé** par le pipeline (phase 3) : le navigateur charge
  des JSON et trace ; il ne recalcule ni indice ni classement.
- **Textes en français**, prénoms affichés avec leurs accents Insee ; la
  casse d'affichage se règle en phase 2.

## 3. Indice de popularité

### Définition (décision de Max, 04/09/2026)

Pour un prénom `p`, un sexe, une année et une zone :

```
part   = n(p) / T
indice = part × N
```

- `n(p)` : effectif (arrondi) du prénom dans la zone ;
- `T` : somme des effectifs du fichier pour ce sexe, cette année, cette zone ;
- `N` : nombre de prénoms distincts diffusés **dans la zone** pour ce sexe
  et cette année (prénoms donnés au moins 3 fois en France, ou dans le
  département).

Autrement dit `indice = n(p) / (T / N)` : l'effectif du prénom rapporté à
l'effectif moyen d'un prénom la même année, dans la même zone. **Lecture :
« indice 100 = ce prénom est donné 100 fois plus que le prénom moyen de
l'année » (« que le prénom parisien moyen » pour Paris).** Exemples : GABRIEL
2025 en France = 4 625 / 302 690 × 6 740 = 103 ; GABRIEL 2025 à Paris = 18
(970 prénoms diffusés à Paris contre 6 740 en France) ; LOUISE 2025 = 80 ;
MARIE 1950 = 106 ; MARIE 2025 = 13.

C'est l'indice de l'ancien outil, débarrassé de l'estimation des prénoms
rares (qui faisait 89 % du dénominateur en 2022) et calculé par sexe des
deux côtés. Comme dans l'ancien outil, chaque zone a sa propre base : un
indice départemental compare le prénom aux autres prénoms du département, il
**ne se compare pas** à l'indice national du même prénom (décision de Max,
04/09/2026 : pour qui regarde Paris, c'est la comparaison au prénom parisien
moyen qui compte). L'interface ne juxtapose donc jamais deux zones sur une
même courbe. Justification et alternatives écartées : `docs/INDICE.md`.

### Affichage

- Nom affiché : **« indice de popularité »**, avec en légende « 1 = le prénom
  moyen de l'année » (« … du département » quand un département est choisi).
  Pas de décimale au-dessus de 10, une décimale en dessous.
- L'info-bulle d'un point donne toujours : année, effectif (arrondi),
  indice, « pour 10 000 naissances du fichier », rang Insee.
- **Plancher de fiabilité** : sous un effectif de 20 (l'arrondi pèse alors
  ± 12,5 % au plus), l'indice est affiché grisé et l'info-bulle précise
  « effectif faible, indice indicatif » ; il n'est jamais masqué sur une
  courbe, pour ne pas trouer les séries (règle dure PLAN §4.2).

### Propriétés et limites (à reprendre dans la page méthode)

- Corrige l'étalement des prénoms : le n°1 de l'année reste autour de 100
  de 1946 à 2025, alors que sa part des naissances est divisée par 6.
- `N` dépend du seuil de diffusion Insee, constant dans une édition ; quand
  les naissances reculent, `N` recule un peu et l'indice des gros prénoms
  monte mécaniquement (≈ 6 % entre 2022 et 2025 chez les filles). Dans un
  département, `N` est bien plus petit (le seuil de 3 s'applique localement)
  et plus sensible aux effectifs : les indices départementaux sont plus
  bruités que les nationaux, surtout dans les petits départements.
- Avant 1946, le fichier ne couvre qu'une partie des naissances (49 % en
  1901) ; l'indice reste défini car il ne dépend que des parts internes au
  fichier, mais le lecteur en est prévenu (§4.4, page méthode).
- Un nouveau millésime recalcule tout : aucune valeur sans millésime.

## 4. Les quatre fonctions

Gabarit commun : entrées, sorties, réglages exposés / figés, mobile, ce qui
change par rapport au notebook.

### 4.1 Courbes de prénoms

La vue principale, celle de la v0.

- **Entrées** : liste de 1 à 10 prénoms (champ avec autocomplétion, §5) ;
  sexe ; zone ; métrique (`indice` par défaut, `naissances`) ; échelle
  (`log` par défaut, `linéaire`).
- **Sorties** : une courbe par prénom, 1900 → 2025, légende cliquable pour
  masquer une série ; info-bulle par point (§3) ; années sous seuil marquées
  « < 3 » (rendu en phase 2) ; bandeau millésime.
- **Réglages figés** : période complète 1900-2025 (pas de zoom en v1) ;
  palette de 10 couleurs accessibles, définie en phase 2.
- **Mobile** : portrait d'abord ; légende sous le graphe ; info-bulle au
  toucher avec ligne verticale ; les réglages dans un panneau repliable.
- **Changements vs notebook** : l'échelle log devient débrayable (elle était
  forcée, même pour les naissances) ; saisie par autocomplétion au lieu d'un
  texte libre en majuscules ; on peut ajouter la série de l'autre sexe pour
  un prénom (§5) ; la vue est partageable par URL.

### 4.2 Top d'une année

- **Entrées** : année (défaut 2025) ; sexe ; zone ; taille de liste `n`
  (10 par défaut, 25, 50, 100).
- **Sorties** : tableau rang, prénom, effectif, indice. Un clic sur un
  prénom ouvre sa courbe. Bandeau millésime.
- **Classement** : le `rang` publié par l'Insee, calculé sur les effectifs
  non arrondis. Deux prénoms peuvent afficher le même effectif arrondi avec
  des rangs différents : on garde le rang Insee tel quel, sans recalcul.
- **Mobile** : tableau natif, quatre colonnes tiennent en portrait.
- **Changements vs notebook** : classement par `rang` Insee au lieu d'un tri
  sur les effectifs ; l'indice est affiché (il ne l'était pas) ; année par
  défaut = dernière année du millésime.

### 4.3 Tendances entre deux années

- **Entrées** : année de début (défaut 2015) et de fin (défaut 2025) ; sexe ;
  zone ; taille de liste `n` (10 par défaut) ; sens (**hausses** par défaut,
  baisses).
- **Calcul** : `variation = indice_fin / indice_début`, affichée « × 3,2 »
  (ou « ÷ 3,2 » pour une baisse). Ne sont classés que les prénoms présents
  aux deux années **et** dont l'effectif est au moins de **50 en France,
  20 dans un département** à l'année de fin (à l'année de début pour les
  baisses) ; valeurs figées, pas de curseur. Les prénoms
  apparus entre les deux années ne sont pas classés ; une ligne le dit.
- **Sorties** : tableau prénom, effectif début → fin, indice début → fin,
  variation. Clic → courbe. Bandeau millésime et rappel du plancher.
- **Mobile** : tableau natif ; sur écran étroit, effectifs et indices sont
  dans une seule cellule « 2015 → 2025 ».
- **Changements vs notebook** : le plancher s'applique à l'effectif et non à
  l'indice (le notebook l'appliquait par erreur à l'indice de fin, soit un
  seuil variant d'un facteur 10 selon l'année et la zone) ; les baisses sont
  possibles ; la fenêtre par défaut suit le millésime. Le ratio d'indices est
  conservé : depuis 2010, `N` est presque stable, donc il vaut à peu près le
  ratio des parts ; sur une fenêtre longue (2000 → 2025), il intègre la
  hausse de la diversité, ce que la page méthode explique.

### 4.4 Vue globale

La page qui montre l'étalement et fait comprendre l'indice.

- **Entrées** : zone.
- **Sorties** : trois panneaux empilés, une courbe par sexe dans chacun :
  1. naissances du fichier `T` par année ;
  2. nombre de prénoms diffusés `N` dans la zone, celui de l'indice (en
     département, mention qu'il dépend du seuil local) ;
  3. moyenne par prénom `T / N`, échelle log.
  Pour la France entière, un quatrième panneau : **couverture du fichier**
  `T / B`, où `B` est le nombre de naissances vivantes de l'état civil Insee
  (tableau T35, séries longues, épinglé en phase 3 ; décision de Max du
  04/09/2026 : usage informatif seulement, jamais en dénominateur). Sous les
  panneaux, trois phrases : les naissances sont à peu près stables, les
  prénoms se multiplient, le prénom moyen s'effondre ; d'où l'indice.
- **Réglages figés** : période complète ; pas de sélection de sexe (les deux
  sont tracés).
- **Mobile** : panneaux empilés verticalement, pleine largeur.
- **Changements vs notebook** : trois panneaux au lieu de trois séries sur un
  même axe (où la moyenne était invisible) ; le département est pris en
  compte (le notebook l'ignorait) ; par sexe ; couverture ajoutée.

## 5. Petits plus

- **Autocomplétion** : index national des prénoms avec, pour chacun, les
  sexes disponibles et l'effectif cumulé ; recherche insensible à la casse et
  aux accents (« lea » trouve LÉA et LEA), résultats classés par effectif
  cumulé ; un prénom absent de l'index n'est pas traçable, et le champ le
  dit (« aucun prénom Insee ne correspond »).
- **Partage par URL** : voir §2 ; le bouton « copier le lien » est présent
  sur chaque vue.
- **Comparer fille / garçon** : sur une courbe, si le prénom existe dans
  l'autre sexe, un bouton ajoute la seconde série (style pointillé).
- **Lien Insee** : vers la page du fichier des prénoms, dans le pied de page
  et la page méthode, avec la mention de la Licence Ouverte 2.0.
- **Page « méthode et limites »**, courte : source et millésime ; arrondi et
  seuil ; définition et limites de l'indice (§3) ; couverture avant 1946 ;
  géographie actuelle appliquée rétroactivement, Mayotte dès 2012 ;
  procédure de mise à jour annuelle.

## 6. Valeurs par défaut, en un tableau

| Réglage | Défaut | Exposé ? |
|---|---|---|
| Zone | France entière | oui (liste des départements) |
| Sexe | à choisir à la première visite, mémorisé dans l'URL | oui |
| Métrique des courbes | indice | oui (indice / naissances) |
| Échelle des courbes | log | oui (log / linéaire) |
| Année du top | 2025 | oui |
| Fenêtre des tendances | 2015 → 2025 | oui |
| Taille des listes | 10 | oui (10 / 25 / 50 / 100) |
| Plancher des tendances | 50 (France), 20 (département) | non, documenté |
| Plancher d'affichage de l'indice | effectif 20 | non, documenté |
| Nombre max de prénoms sur une courbe | 10 | non |

## 7. Renvoyé à la phase 2

Casse d'affichage des prénoms ; rendu des points « < 3 » sur échelle log ;
palette ; budget de poids des JSON et découpage ; valeur définitive des deux
planchers après essai sur les données ; zoom temporel (non prévu en v1).
