# Backlog

File d'attente brute. Tout retour, idée ou bug atterrit ici en une ligne :

```
- [TAG] description courte (origine, date)
```

**Tags** : `[ ]` à trier, `[→Codename]` rangé dans un cycle, `[creuser]`
mérite réflexion avant arbitrage, `[refusé]` tranché négatif (on garde la
trace pour ne pas re-débattre).
**Origines** : `user:moi`, `user:F&F` (famille et amis), `claude`, `gh#N`.

Triage en lot au début de chaque cycle. Process complet dans `CLAUDE.md`
(*Workflow & docs*).

---

## À trier

- [ ] Recette automatisée : la copie du lien (`navigator.clipboard`) sur
  téléphone et le département Mayotte (données dès 2012) n'ont été vérifiés
  qu'à la main (claude, 2026-09-04)

- [ ] Graphies : le fichier Insee sépare `JEROME` (sans accents, 13 050
  naissances en 1974, absent en 2025) et `JÉRÔME` (1 500 en 1974, 5 en
  2025) ; les listes de voisins et les courbes les traitent comme deux
  prénoms, ce qui surprend (« Jerome méga présent puis absent »). Rejoint
  l'item `[creuser]` variantes orthographiques (user:moi, 2026-09-07)
- [ ] En-tête « 125 ans de prénoms en France » : sous-titre posé par claude
  pour « mieux marketer » le titre ; Max à valider ou remplacer (claude,
  2026-09-07)

## Cycle Jumeaux

- [→Jumeaux] Zoom à deux doigts : garder l'année de fin fixée à 2025
  (dernier millésime), ne faire bouger que l'année de début (user:moi,
  2026-09-06)
- [→Jumeaux] Les quatre vues sont peu visibles : changer la couleur de la
  barre d'onglets (user:moi, 2026-09-06)
- [→Jumeaux] Menu hamburger (ou équivalent) pour la navigation dès qu'un
  cinquième module arrive (user:moi, 2026-09-06)
- [→Jumeaux] Prénoms similaires : à partir d'un ou plusieurs prénoms,
  proposer d'autres prénoms du même sexe et de même courbe, et d'autres
  « même » à définir (user:F&F recette 2026-09-05 ; promu cycle par
  user:moi, 2026-09-06)
- [→Jumeaux] Banc d'essai chiffré des définitions de similarité sur
  données réelles avant toute décision, comme `docs/INDICE.md` (claude,
  2026-09-06)
- [→Jumeaux] Voisins précalculés dans le pipeline et rangés dans les
  fichiers de séries existants : 16 400 fichiers déployés pour 20 000
  autorisés par Cloudflare (claude, 2026-09-06)

## À creuser

- [creuser] Jumeaux de plusieurs prénoms (voisins communs) : la fusion des
  listes stockées suffit si elles font 20 (`docs/JUMEAUX.md` §3, section F) ;
  gardé pour un autre cycle ou module (user:moi, 2026-09-06)
- [creuser] Jumeaux par département : Paris lisible, petits départements =
  bruit, ≈ 9,5 Mo bruts par liste de 10 pour les couples de cumul ≥ 100
  (`docs/JUMEAUX.md` §3, section G) ; France seule en v1 (user:moi,
  2026-09-06)
- [creuser] Régions comme zone intermédiaire entre France et département
  (`docs/PLAN.md` post-v1, 2026-09-04)
- [creuser] Carte par département d'un prénom donné, le fichier s'y prête
  (`docs/PLAN.md` post-v1, 2026-09-04)
- [creuser] Export PNG d'un graphe (`docs/PLAN.md` post-v1, 2026-09-04)
- [creuser] Comparaison d'un prénom avec ses variantes orthographiques
  (LÉA/LEA) : l'index en montre l'ampleur, 4 750 formes normalisées pour
  10 453 prénoms ; recoupe le cycle Jumeaux (`docs/SPEC.md` §7,
  2026-09-04)
- [creuser] Fenêtre de zoom dans l'URL partagée ; tranché hors URL le
  2026-09-05 (un lien montre toute la période), à rouvrir seulement si le
  partage d'une plage manque à quelqu'un (`docs/PLAN.md` post-v1)
- [creuser] Aperçus Cloudflare par branche (`*.prenoms-6vj.pages.dev`) :
  chaque push relance le pipeline chez Cloudflare (3 à 5 min, 500 builds
  par mois) ; surveiller si les branches se multiplient (claude,
  2026-09-05)

## Refusé

- [refusé] Codage visuel sous 20 naissances sur la courbe (segment estompé,
  points creux) : un seul trait continu par série, la mention « effectif
  faible » ne vit que dans l'info-bulle (user:moi, 2026-09-05, « on arrête
  avec cette complexité »)
- [refusé] Années absentes en points creux reliés en pointillé : barre
  pleine par plage absente sur la ligne « absent » (user:moi, 2026-09-05,
  pointillés illisibles)
- [refusé] Playwright comme dépendance du site : recette avec le Chromium
  de `~/.cache/ms-playwright` et `playwright-core` hors projet (user:moi,
  phase 4, 2026-09-04)
- [refusé] Calcul côté navigateur (DuckDB-WASM ou similaire) : tout est
  précalculé en JSON budgétés (`docs/PLAN.md` §3, 2026-09-04)
- [refusé] Estimation des prénoms rares au dénominateur de l'indice : plus
  de `_PRENOMS_RARES` dans l'édition 2025, indice par sexe et par zone sans
  estimation (`docs/FONCTIONS.md` §3, 2026-09-04)
- [refusé] Libellé « < 3 » sous l'axe : le mot « absent » partout, il
  mélangeait les unités sous un axe de popularité (`docs/SPEC.md`,
  2026-09-04)
- [refusé] Indexation par les moteurs de recherche : `noindex` à trois
  niveaux, famille et amis ont le lien (user:moi, 2026-09-05)
- [refusé] Déploiement par GitHub Actions + wrangler avec jetons : le
  tableau de bord ne crée plus de projet Pages vide, l'intégration Git de
  Cloudflare fait la même chose sans secret (user:moi, 2026-09-05)
