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

## Cycle Graphies

- [→Graphies] Gérer les différentes orthographes d'un même prénom :
  regrouper, comparer, statistiques internes à la famille (part de chaque
  graphie dans le temps) (user:moi, 2026-11-30)
- [→Graphies] Le fichier Insee sépare `JEROME` (sans accents, 13 050
  naissances en 1974, absent en 2025) et `JÉRÔME` (1 500 en 1974, 5 en
  2025) ; les listes de voisins et les courbes les traitent comme deux
  prénoms, ce qui surprend (« Jerome méga présent puis absent »)
  (user:moi, 2026-09-07). Mesuré le 30/11 : la part des naissances sous
  une graphie accentuée passe de 10,4 % en 2008 à 8,9 % en 2010 puis
  16,9 % en 2012 (CLEMENT 0 → 1 210 → 535, LEA 5 → 1 900 → 755) ; les
  accents sont en partie un artefact de la source, pas un choix des
  parents (claude, 2026-11-30)
- [→Graphies] Comparaison d'un prénom avec ses variantes orthographiques
  (LÉA/LEA) : l'index en montre l'ampleur, 4 750 formes normalisées pour
  10 453 prénoms ; recoupe le cycle Jumeaux (`docs/SPEC.md` §7,
  2026-09-04). Mesuré le 30/11 : clé « accents » = 4 904 familles à ≥ 2
  graphies, 1,4 M naissances hors graphie dominante ; clé phonétique
  simple (h muet, lettres doublées, y→i, ph→f) = 9 008 familles, 5,2 M
  naissances ; en 2025, la famille ALYA/ALIYAH/AALIYAH (21 graphies)
  passerait 2ᵉ chez les filles (claude, 2026-11-30)
- [→Graphies] Banc d'essai chiffré des clés de regroupement avant tout
  code (`docs/GRAPHIES.md`, `pipeline/explo/graphies_candidats.py`)
  (claude, 2026-11-30)
- [→Graphies] Top et tendances par famille d'orthographes (K3) : +126
  fichiers « année » en national (les fichiers actuels perdent jusqu'à
  17 % d'une famille sous le plancher de 20), rang calculé ; renvoyé du
  cycle Graphies (claude, 2026-11-30) ; redemandé : l'interrupteur
  « Orthographes » aussi dans Top et Tendances (user:moi, 2026-11-30)
- [→Graphies] Vue globale, orthographes : interrupteur « regroupées » pour le
  nombre de prénoms et les naissances par prénom (`graphies_regroupees`
  déjà dans `global/nat.json`), et part des naissances hors orthographe
  dominante de leur famille K3 (garçons 0,6 % en 1950, 7,5 % en 2000,
  12,9 % en 2025 ; filles 4,0 %, 7,1 %, 16,0 %, règles du §6) (user:moi,
  2026-11-30)
- [→Graphies] Règles K3 affinées : « se prononce pareil » (EDDY/HÉDI,
  ANNA/HANNA, AURÈLE/AUREL/OREL sont un même prénom) ; h initial, ph, c
  dur, au, e final muet (`docs/GRAPHIES.md` §6) (user:moi, 2026-11-30)

## À trier

- [ ] Recette automatisée : la copie du lien (`navigator.clipboard`) sur
  téléphone et le département Mayotte (données dès 2012) n'ont été vérifiés
  qu'à la main (claude, 2026-09-04)
- [ ] Vue globale : part du top 10 par sexe (garçons 43,9 % en 1950,
  25,7 % en 1981, 10,7 % en 2025 ; filles 31,4 % → 8,7 %) et nombre de
  prénoms nouveaux par an (première apparition dans le fichier : 1 012 en
  2015, 722 en 2025). Deux « signatures » de la vidéo Fouloscopie
  (diversification, « mutations ») ; se calcule sur les fichiers existants
  (claude, 2026-11-30)
- [ ] Page méthode, « pour aller plus loin » : blog de Baptiste Coulmont,
  Hahn & Bentley 2003 (dérive culturelle), Berger & Le Mens 2009 (feu de
  paille), Newberry & Plotkin 2022 (prénoms et races de chiens), cités par
  la vidéo Fouloscopie (claude, 2026-11-30)
- [ ] En-tête « 125 ans de prénoms en France » : sous-titre posé par claude
  pour « mieux marketer » le titre ; Max à valider ou remplacer (claude,
  2026-09-07)

## À creuser

- [creuser] Orthographes regroupées (K3) en département : séries de
  familles par département hors limite Cloudflare (+3 232 fichiers), à
  calculer dans le navigateur (≤ 32 seaux) ; national seul au cycle
  Graphies (claude, 2026-11-30)

- [creuser] Jumeaux de plusieurs prénoms (voisins communs) : la fusion des
  listes stockées suffit si elles font 20 (`docs/JUMEAUX.md` §3, section F) ;
  gardé pour un autre cycle ou module (user:moi, 2026-09-06) ; redemandé
  comme aide au choix (« je donne des prénoms, on m'en propose des
  similaires ») (user:moi, 2026-11-30)
- [creuser] Aide au choix par filtres de profil sur les données
  existantes : « rare mais pas trop » (entre X et Y naissances en 2025),
  « en décollage », « intemporel » (popularité stable sur le siècle), « pas
  celui de ma génération » (user:moi, 2026-11-30)
- [creuser] Troisième notion de « similaire » : la sonorité (même
  terminaison -ine, -o, -an ; longueur ; initiale). Écartée du cycle Jumeaux
  faute de source fiable ; une règle sur la forme normalisée suffirait
  peut-être (user:moi, 2026-11-30)
- [creuser] « Similaire » par profil géographique : parts par département
  proches (NOLWENN en Bretagne, GUILHEM dans le Sud-Ouest) (claude,
  2026-11-30)
- [creuser] Carte d'identité d'un prénom : année du pic, demi-vie (années
  du pic à la moitié), vitesse de montée et de descente (« feu de paille »,
  Berger & Le Mens 2009). Médiane mesurée : 9-10 ans pour les pics ≥ 500 ;
  **dépend de Graphies** (CLEMENT et LEA ont une demi-vie d'un an en 2011,
  pur artefact d'accents) (claude, 2026-11-30, vidéo Fouloscopie)
- [creuser] Liste « en décollage » : prénoms dans la zone où la croissance
  d'une année à l'autre est la plus forte (≈ 30 à 1 000 naissances selon
  la vidéo). À mesurer en popularité, pas en effectifs : en effectifs bruts
  2000-2025, toutes les tranches baissent avec la natalité (claude,
  2026-11-30, vidéo Fouloscopie)
- [creuser] Revenants : prénoms à deux pics de popularité (JULES, ALICE)
  (claude, 2026-11-30, vidéo Fouloscopie)
- [creuser] Âge des porteurs vivants d'un prénom (« les Jean-Claude ont
  75 ans ») : demande le fichier des personnes décédées de l'Insee (open
  data, prénoms, dates de naissance et de décès), nouvelle source lourde
  (claude, 2026-11-30, vidéo Fouloscopie)
- [creuser] Jumeaux par département : Paris lisible, petits départements =
  bruit, ≈ 9,5 Mo bruts par liste de 10 pour les couples de cumul ≥ 100
  (`docs/JUMEAUX.md` §3, section G) ; France seule en v1 (user:moi,
  2026-09-06)
- [creuser] Régions comme zone intermédiaire entre France et département
  (`docs/PLAN.md` post-v1, 2026-09-04)
- [creuser] Carte par département d'un prénom donné, le fichier s'y prête
  (`docs/PLAN.md` post-v1, 2026-09-04) ; **animée dans le temps**, elle
  montrerait la diffusion de proche en proche (STÉPHANE depuis la
  Seine-Maritime dans les années 1950, LOÏC qui glisse vers le sud-est)
  (claude, 2026-11-30, vidéo Fouloscopie)
- [creuser] Export PNG d'un graphe (`docs/PLAN.md` post-v1, 2026-09-04)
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
