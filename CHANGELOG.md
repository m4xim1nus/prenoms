# Changelog

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/).
Les tags `v*` du dépôt suivent ces versions.

## [1.4.0] — 2026-11-30

Cycle **Aide au choix** : des idées de prénoms (`docs/CHOIX.md`).

### Ajouté

- Vue **Idées** (`/idees`), sixième onglet : des prénoms proposés pour un
  sexe, France entière, à partir de prénoms aimés (8 au plus) et de
  filtres. Avec des prénoms aimés, la liste se classe par ressemblance de
  leur histoire depuis 1901 (la forme de la courbe, à un facteur près ;
  proche de plusieurs prénoms aimés, un prénom passe devant) : Louise et
  Alice donnent Juliette, Célestine, Andréa ; Jules et Léon, Gustave,
  Marius, Octave.
- Filtres : naissances 2025 en six tranches (absent, très rare, rare, peu
  courant, courant, très courant), tendance (2023-2025 contre 2018-2020),
  profils « intemporel », « de retour », « nouveau », « pas à la mode dans
  les années… » (top 100 d'une décennie, 1950 à 2010), commence par, finit
  par, longueur, département typique (au moins trois fois plus donné
  qu'en moyenne depuis 1990 : Nolwenn dans le Finistère). Tout l'état est
  dans le lien.
- Chaque ligne : mini-courbe 1901-2025, naissances 2025, tendance,
  orthographes, profils, département typique, « comme Louise » ; « + »
  l'ajoute aux prénoms aimés, le nom ouvre ses courbes en orthographes
  regroupées. Les orthographes qui se prononcent pareil comptent ensemble.
- Catalogue précalculé par le pipeline (`prenoms_pipeline/choix.py`,
  `choix/{sexe}.json`, 81 et 85 ko gz, budget 100 ; 16 997 JSON au total) ;
  banc d'essai des définitions dans `docs/CHOIX.md`.
- Similaires : lien « D'autres idées comme… » ; page méthode : section
  « Les idées de prénoms ».

### Corrigé

- Orthographes regroupées : une famille porte le nom de son orthographe la
  plus donnée **chez ce sexe**. Le top et les tendances des filles
  affichaient Gabriel pour Gabrielle (de même Valentin, Maël, Noah), ceux
  des garçons Jeanne pour Jean.

## [1.3.1] — 2026-11-30

Retours de Max sur la 1.3.0.

### Ajouté

- Top et Tendances : le bouton « N orthographes » d'un prénom déplie sous
  sa ligne le panneau « Les orthographes de… » de la vue Courbes, en
  orthographes séparées comme regroupées (France entière) ; toucher une
  orthographe ouvre sa courbe.

### Corrigé

- Les données d'une nouvelle version sont vues tout de suite : chaque JSON
  est demandé avec le numéro du build. Un navigateur gardait jusqu'à un jour
  les données de la version précédente avec le nouveau code (réglage de la
  vue globale sans effet, nouveaux panneaux absents).
- Orthographes regroupées : deux prénoms d'une même famille (Aurèle et
  Orel) ne donnent plus deux fois la même courbe.
- Le nombre d'orthographes affiché est compté par sexe, comme dans le
  panneau.
- La dernière année de l'axe du panneau des orthographes n'est plus coupée.

## [1.3.0] — 2026-11-30

Cycle **Graphies**, suite : règles de regroupement affinées, orthographes
regroupées dans Top, Tendances et la vue globale.

### Ajouté

- Réglage « Orthographes : Séparées / Regroupées » dans Top et Tendances
  (France entière, `g=1` dans le lien) : regroupées, la liste porte sur les
  familles d'orthographes (rang calculé, popularité contre le prénom moyen
  compté en familles), avec le nombre d'orthographes sous chaque nom ; 126
  fichiers `graphies/annees/{annee}.json` (16 995 JSON au total).
- Vue globale : le même réglage sur *Prénoms diffusés* et *Le prénom
  moyen*, et deux panneaux, *Orthographes en plus* (pour 100 prénoms, 10
  orthographes de plus en 1900, 45 en 2025 chez les garçons) et *Une autre
  orthographe que la principale* (part des naissances : 12,9 % des garçons
  et 16,0 % des filles en 2025, moins de 1 % en 1900).

### Modifié

- Les orthographes regroupées sont celles qui se prononcent pareil : en
  plus du h muet, de y pour i et des lettres doublées, le h initial (Anna,
  Hanna ; Hugo, Ugo), ph pour f (Raphaël, Rafael), c, ck ou qu pour k
  (Karine, Carine ; Mickaël, Michael), au pour o (Laura, Lora) et le e
  final muet (Aurèle, Aurel, Orel). Le « ch » chuintant reste distinct
  (Shana et Sana séparées, Sacha et Sasha réunies). 29 317 familles au lieu
  de 32 448 (`docs/GRAPHIES.md` §6).

## [1.2.0] — 2026-11-30

Cycle **Graphies** : les orthographes d'un même prénom (`docs/GRAPHIES.md`).

### Ajouté

- Réglage « Orthographes : Séparées / Regroupées » de la vue Courbes
  (France entière, `g=1` dans le lien) : regroupées, chaque courbe devient
  celle de sa famille d'orthographes (h muet, y à la place d'un i, lettre
  doublée : Mathéo, Mattéo, Matéo ; Kylian, Killian, Kyllian), et la
  popularité se lit contre le prénom moyen compté en familles.
- Bouton « N orthographes » sur la puce d'un prénom et panneau « Les
  orthographes de… » : répartition de la dernière année, parts de chaque
  orthographe dans le temps, tableau (cumul, dernière année, pic) ; toucher
  une orthographe l'ajoute aux courbes.
- Familles d'orthographes précalculées par le pipeline
  (`prenoms_pipeline/graphies.py`, `graphies/nat/{seau}.json`, 256 fichiers
  ≤ 14 ko gz ; 16 869 JSON au total) ; banc d'essai des règles de
  regroupement dans `docs/GRAPHIES.md`.
- Section « Les orthographes » de la page méthode.

### Modifié

- Les orthographes qui ne diffèrent que par les accents, un tiret, une
  espace ou une apostrophe sont réunies partout (Jérôme et Jerome, Léo-Paul
  et Léopaul), sous l'orthographe la plus donnée depuis 2012 : la source
  écrit une partie des prénoms sans accent selon les années (8,9 % des
  naissances accentuées en 2010, 16,9 % en 2012). Courbes, tops, tendances,
  vue globale et prénoms similaires portent sur ces familles ; les anciens
  liens (`?p=jerome`) mènent au prénom réuni.
- La popularité se calcule sur ces familles. Les doublons sans accents
  gonflaient le nombre de prénoms diffusés après 2010, et donc la
  popularité de tous les prénoms, de 11 % (garçons) à 15 % (filles) :
  Gabriel 2025 passe de 103 à 93, Louise 2025 de 80 à 71.
- Le rang d'un prénom réuni est calculé par le site (effectif, puis
  meilleur rang Insee de ses orthographes) ; sans regroupement, c'est le
  rang Insee.

## [1.1.0] — 2026-09-07

Cycle **Jumeaux** : prénoms similaires, navigation à cinq vues, retours de
la recette du 06/09.

### Ajouté

- Vue **Similaires** (`/similaires`) : pour un prénom, deux listes de huit
  prénoms du même sexe qui ont suivi « la même courbe » (écart entre
  popularités en log) ou « le même rythme » (corrélation), France entière ;
  chaque voisin est dessiné en couleur sur un graphe compact, surligné au
  toucher et envoyé aux courbes par le bouton « Courbes › ».
- Voisins précalculés par le pipeline (`prenoms_pipeline/jumeaux.py`,
  famille `jumeaux/nat/{seau}.json`, 256 fichiers ≤ 25 ko gz, 10 voisins
  stockés par liste ; 16 613 JSON au total) ; banc d'essai des définitions
  dans `docs/JUMEAUX.md`.
- Section « Prénoms similaires » de la page méthode.

### Modifié

- Sur téléphone, la navigation passe par un menu en haut (bouton en bleu
  d'accent portant le nom de la vue courante) ; sur grand écran, barre
  d'onglets en couleurs inversées.
- Le zoom à deux doigts et ctrl + molette gardent 2025 en année de fin et ne
  déplacent que l'année de début.
- Vue globale tout en linéaire ; survol ou toucher d'une année pose le
  curseur et la bulle des valeurs dans les quatre panneaux à la fois.
- En-tête « Prénoms · 125 ans de prénoms en France », édition Insee au pied
  de page ; invites de la vue Courbes centrées sur le graphe.

### Corrigé

- Sélecteur de zone trié 01 … 19, 2A, 2B, 21 … 95, 971 … 976 (les codes
  numériques passaient devant 01-09 et la Corse).

## [1.0.0] — 2026-09-05

Première publication sur <https://prenoms.technoperchoir.fr>.

- Données : fichier des prénoms de l'Insee, édition 2025 (naissances
  1900-2025), France entière et 101 départements.
- Courbes : jusqu'à 8 prénoms, naissances ou popularité, échelle linéaire ou
  log, série de l'autre sexe, zoom horizontal, tableau, lien à copier.
- Top d'une année, tendances entre deux années (planchers documentés), vue
  globale (naissances diffusées, couverture de l'état civil, diversité).
- Page méthode et limites ; attribution Insee et Licence Ouverte 2.0 sur
  chaque page.
- Pipeline reproductible (sources épinglées par sha256, budgets de poids),
  déploiement automatique sur Cloudflare Pages à chaque push sur `main`.
