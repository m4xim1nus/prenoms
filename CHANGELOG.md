# Changelog

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/).
Les tags `v*` du dépôt suivent ces versions.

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
