# Changelog

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/).
Les tags `v*` du dépôt suivent ces versions.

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
