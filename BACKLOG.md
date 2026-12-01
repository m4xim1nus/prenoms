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

## Cycle Carte d'identité

- [→Carte d'identité] Carte d'identité d'un prénom : année du pic, demi-vie (années
  du pic à la moitié), vitesse de montée et de descente (« feu de paille »,
  Berger & Le Mens 2009). Médiane mesurée : 9-10 ans pour les pics ≥ 500 ;
  dépendait de Graphies (CLEMENT et LEA avaient une demi-vie d'un an en
  2011, pur artefact d'accents), débloqué par la fusion K2 de la 1.2.0
  (claude, 2026-11-30, vidéo Fouloscopie)
- [→Carte d'identité] Revenants : prénoms à deux pics de popularité (JULES, ALICE)
  (claude, 2026-11-30, vidéo Fouloscopie)
- [→Carte d'identité] Liste « en décollage » : prénoms dans la zone où la croissance
  d'une année à l'autre est la plus forte (≈ 30 à 1 000 naissances selon
  la vidéo). À mesurer en popularité, pas en effectifs : en effectifs bruts
  2000-2025, toutes les tranches baissent avec la natalité (claude,
  2026-11-30, vidéo Fouloscopie)
- [→Carte d'identité] Classer les prénoms par « origines » ou « classes »
  (tags), dans la carte d'identité et en filtres d'Idées, si c'est faisable
  sans trop de biais (user:F&F, 2026-12-01). Pistes de claude : origine
  **du mot** (langue de l'étymologie, source ouverte à trouver et à mesurer,
  Wiktionnaire CC BY-SA ?) et ancrage régional mesuré dans le fichier
  plutôt qu'origine supposée des porteurs ; classe sociale sans source
  ouverte (données bac de Coulmont : admis seuls, pas de licence) ; à
  trancher par Max sur le banc d'essai (claude, 2026-12-01)
- [→Carte d'identité] Vue globale : part du top 10 par sexe (garçons 43,9 % en 1950,
  25,7 % en 1981, 10,7 % en 2025 ; filles 31,4 % → 8,7 %) et nombre de
  prénoms nouveaux par an (première apparition dans le fichier : 1 012 en
  2015, 722 en 2025). Deux « signatures » de la vidéo Fouloscopie
  (diversification, « mutations ») ; se calcule sur les fichiers existants
  (claude, 2026-11-30)
- [→Carte d'identité] Page méthode, « pour aller plus loin » : blog de Baptiste Coulmont,
  Hahn & Bentley 2003 (dérive culturelle), Berger & Le Mens 2009 (feu de
  paille), Newberry & Plotkin 2022 (prénoms et races de chiens), cités par
  la vidéo Fouloscopie (claude, 2026-11-30)
- [→Carte d'identité] Recette automatisée : la copie du lien (`navigator.clipboard`) sur
  téléphone et le département Mayotte (données dès 2012) n'ont été vérifiés
  qu'à la main (claude, 2026-09-04)

## À trier

- [ ] En-tête « 125 ans de prénoms en France » : sous-titre posé par claude
  pour « mieux marketer » le titre ; Max à valider ou remplacer (claude,
  2026-09-07)

## À creuser

- [creuser] Orthographes regroupées (K3) en département : séries de
  familles par département hors limite Cloudflare (+3 232 fichiers), à
  calculer dans le navigateur (≤ 32 seaux) ; national seul au cycle
  Graphies (claude, 2026-11-30)

- [creuser] « Similaire » par profil géographique : parts par département
  proches (NOLWENN en Bretagne, GUILHEM dans le Sud-Ouest) (claude,
  2026-11-30) ; le cycle Aide au choix en prend une version simple, le
  département typique (`docs/CHOIX.md` §2, question 10), la comparaison
  des profils départementaux complets reste à creuser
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
- [creuser] Héberger le site sur le NAS de Max plutôt que Cloudflare Pages
  (d'autres projets y tournent) : lèverait la limite de 20 000 fichiers
  (16 999 JSON aujourd'hui, marge 3 000). Les échecs de build des 1.2.0,
  1.3.0 et du 01/12/2026 ne venaient pas de Cloudflare mais du Parquet
  Insee arrivé tronqué (sha256 différent) : téléchargement retenté depuis
  le 01/12/2026. À rouvrir si la limite de fichiers bloque un cycle
  (user:moi, 2026-12-01)
- [creuser] Aperçus Cloudflare par branche (`*.prenoms-6vj.pages.dev`) :
  chaque push relance le pipeline chez Cloudflare (3 à 5 min, 500 builds
  par mois) ; surveiller si les branches se multiplient (claude,
  2026-09-05)

## Refusé

- [refusé] Classer les prénoms par origine culturelle des porteurs
  (« prénom maghrébin, africain… ») ou par classe sociale : aucune source
  ouverte, étiquette posée sur des personnes, stigmatisante ; seule
  l'origine **du mot** est citée dans la carte d'identité (user:F&F,
  2026-12-01 ; décision par délégation de Max, `docs/CARTE.md` §3)
- [refusé] Filtre « origine du mot » dans Idées : le Wiktionnaire renseigne
  28 % des prénoms bretons, 25 % de ceux d'Alsace-Moselle, 51 % de ceux
  d'outre-mer, va plus ou moins loin d'une page à l'autre (ISAAC « du
  latin », RAPHAËL « du latin, de l'hébreu ») et confond des homonymes
  (MILAN, SOFIA) ; à rouvrir seulement avec une source plus régulière
  (claude, 2026-12-01, `docs/CARTE.md` §3)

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
