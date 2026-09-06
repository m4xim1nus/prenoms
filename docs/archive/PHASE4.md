# Phase 4 — Construire : plan de travail et journal

> **Archivé le 06/09/2026** : journal de phase figé à la clôture de la v1.
> Le suivi vivant est dans `ROADMAP.md`, `BACKLOG.md` et `CHANGELOG.md` à la
> racine.

> Plan de la phase 4 (adopté par Max le 04/09/2026) **et journal
> d'avancement**. Même rôle que `docs/archive/PHASE3.md` : mémoire de la phase entre
> deux `/clear`.

## 1. Contexte

- Rattachement : `docs/PLAN.md` §5 « Phase 4 — Construire », jalons **J4**
  (v0) et **J5** (fonctions v1 complètes, recettées) ; commande de travail :
  `docs/SPEC.md` §4 (stack, routes, chargement, composants, vues, build) et
  §5 (jetons, casse, phrase, info-bulle, mobile) ; rendu :
  `docs/maquette/courbes.html` (données inventées, code non réutilisable).
- Point de départ : `site/` ne contenait que `static/data/2025/` (sortie du
  pipeline, gitignorée, 16 357 fichiers).
- Constat : `bouclage/site/` est **vide** (Bouclage en est à sa phase 1).
  Prénoms écrit donc le premier site des deux ; Bouclage s'alignera dessus.
  Conventions transverses reprises du projet `carnet` de Max
  (`/home/max/dev/lycee/carnet/web/`) : runes Svelte 5 forcées hors
  `node_modules`, Vitest configuré dans `vite.config.ts`, tests colocalisés
  `*.test.ts`, `.npmrc` `engine-strict=true`.

## 2. Décisions de la phase (Max, 04/09/2026)

| Sujet | Décision |
|---|---|
| Ordre | **Commit de la phase 3 d'abord** (`0e6749d`), puis la phase 4 |
| Rythme | **Toute la phase d'un trait**, recette globale sur téléphone à la fin (au lieu d'une recette par fonction) |
| Déploiement | **Différé en phase 5** : J4 se lit « v0 qui tient en preview local » ; wrangler et Cloudflare Pages attendront, aucun outil de déploiement n'est ajouté |

Prises en planification et en exécution (simplicité) :

- Versions épinglées (relevées le 04/09/2026) : svelte 5.57.0, @sveltejs/kit
  2.70.3, adapter-static 3.0.10, vite 8.2.2, vitest 5.0.0, d3-scale 4.0.2,
  d3-shape 3.2.0, d3-array 3.2.4, d3-format 3.1.2, **typescript 6.0.3** (la
  spec disait 7 ; `svelte-check` 4.7 n'accepte que ^5 || ^6). Prettier +
  prettier-plugin-svelte ; pas d'ESLint, pas de Playwright, pas de Makefile
  côté site (scripts npm). Config SvelteKit dans `vite.config.ts` (forme du
  template `sv` 0.17, pas de `svelte.config.js`).
- Police Bricolage Grotesque : le paquet `@fontsource-variable/bricolage-grotesque`
  5.3.0 (OFL) a servi une fois de source ; les deux woff2 variables (axes
  opsz + wght, latin et latin-ext, 108 ko) et la LICENSE sont dans
  `site/static/fonts/`, `@font-face` écrit à la main dans `app.css`. Le paquet
  n'est pas une dépendance.
- D3 **déclaratif** : `d3-scale`/`d3-shape`/`d3-array` calculent, Svelte écrit
  le SVG ; pas de `d3-selection`. Largeur par `bind:clientWidth`.
- État **uniquement dans l'URL** (`url.ts` pur et testé ; `navigation.ts`
  porte la garde `browser`, car le prerender interdit `url.searchParams`).
  `s`/`d`/`n` recopiés dans les liens des onglets. Le masquage d'une puce est
  local, pas dans l'URL.
- Couleur d'un prénom : attribuée à l'arrivée (plus petite libre), conservée
  tant qu'il reste (`traces.ts`) ; une URL partagée réattribue dans l'ordre
  de `p`.
- Chargement : `fetch('/data/2025/…')`, cache par URL, 404 = « absent » ;
  `loadPrenom(prenom, zone)` renvoie les deux sexes (le seau les contient),
  ce qui rend le bouton « autre sexe » gratuit. `meta.json` chargé une fois
  (`meta.svelte.ts`). Vite n'observe pas `static/data/` en dev.
- Sexe absent de l'URL : les vues Courbes, Top et Tendances affichent
  l'invite « Garçons ou filles ? » (la spec ne le disait que pour `/`). Dans
  le champ prénom, choisir un prénom d'un seul sexe fixe `s` ; un prénom
  absent dans le sexe courant mais présent dans l'autre est ajouté avec sa
  série de l'autre sexe en pointillé.
- Les trois phrases de la vue globale sont chiffrées sur la première et la
  dernière année de la zone.

## 3. Étapes

| # | Étape | État |
|---|---|---|
| 0 | Commit phase 3, ouverture de ce journal | ✅ 04/09/2026 |
| 1 | Squelette `site/` : config, jetons, police, layout, onglets, bandeau, cinq routes vides | ✅ 04/09/2026 |
| 2 | Fonctions pures + tests : `hash`, `normalise`, `casse`, `format`, `url`, `segments`, `tendances`, `traces` | ✅ 04/09/2026 (50 tests) |
| 3 | Chargement `lib/data/` : types, client avec cache, `loadMeta/Prenom/Annee/Index/Global` | ✅ 04/09/2026 |
| 4 | **v0** : champ prénom, sexe, courbe nationale, légende, phrase (J4 local) | ✅ 04/09/2026 |
| 5 | Courbes complètes : 8 prénoms, mesure, échelle, plancher « absent », faible, autre sexe, info-bulle, tableau, copier le lien, mise en page | ✅ 04/09/2026 |
| 6 | Département : sélecteur de zone, séries `dpt`, propagation de `d` | ✅ 04/09/2026 |
| 7 | Top (`/top`) | ✅ 04/09/2026 |
| 8 | Tendances (`/tendances`) | ✅ 04/09/2026 |
| 9 | Vue globale (`/global`) | ✅ 04/09/2026 |
| 10 | Méthode (`/methode`), passe finale, docs | ✅ 04/09/2026 |
| 11 | Recette de Max sur téléphone, corrections (J5) | ✅ 05/09/2026 |

## 4. Journal

### 04/09/2026 — phase menée d'un trait
Planification en lecture seule (spec, maquette, JSON réels, projets
SvelteKit existants de Max), trois questions à Max (§2), phase 3 commitée
(`0e6749d`), puis les dix étapes.

Résultat : `cd site && npm run check` (0 erreur), `npm test` (50 tests),
`npm run build` → `build/` de **16 394 fichiers** (5 HTML prérendus + JSON
+ police + JS), preview local vérifié en Chromium headless sur téléphone
(390 px) et grand écran (1 100 px), thème sombre : courbes multi-prénoms,
plancher « absent », effectif faible estompé, autre sexe en pointillé,
info-bulle sous le graphe / flottante, phrase suivant l'année touchée, Paris
en naissances linéaires, top 2025 (Louise rang 1, 3 070, popularité 80),
hausses 2000 → 2025, Corse-du-Sud (message de plancher), vue globale avec
couverture, page méthode. Points de contrôle SPEC à l'écran : Louise 2025
« 80 fois plus, 3 070 naissances ».

Deux pièges rencontrés, à retenir : `url.searchParams` est interdit pendant
le prerender (garde `browser` dans `navigation.ts`) ; un `$effect` qui fait
`enCours++` lit la variable qu'il écrit et se relance en boucle
(`effect_update_depth_exceeded`) → `untrack`.

Non vérifié ici, à voir en recette : thème clair (Chromium headless a rendu
le sombre), toucher réel sur téléphone, `navigator.clipboard` (copier le
lien), sélection au clavier dans le champ prénom, Mayotte.

**Jalon J4 atteint en local** (déploiement différé, décision de Max).

### 05/09/2026 — recette de Max sur téléphone (J5), corrections

Sept retours (Max et un testeur), tous traités sauf le dernier, noté pour
la v2 :

| Retour | Correction |
|---|---|
| Exemples de prénoms identiques garçons/filles | Deux listes selon le sexe choisi : Jean, Gabriel, Louis, Kévin ; Marie, Emma, Louise, Chloé (un classique, un prénom d'aujourd'hui, un revenant, une vague) |
| Entrée dans le champ ne faisait rien, il fallait toucher la liste | Le champ est un `<form>` : Entrée (ou « OK » du clavier virtuel, `enterkeyhint`) soumet et ajoute la proposition active, sinon la première, en attendant la recherche en cours si on valide vite. Les claviers virtuels n'émettent pas un `keydown` Entrée fiable, la soumission de formulaire si. Au passage, les propositions sont **classées par l'effectif du sexe choisi** (« lou » côté filles → Louise, côté garçons → Louis), sinon Entrée aurait ajouté le mauvais |
| Barre des quatre vues pas assez visible | Pictogramme au-dessus du libellé, cibles plus hautes, encre pleine (plus `--ink-2`), coins arrondis 20 px ; en ligne avec pictogramme sur grand écran |
| Prénoms perdus après un aller-retour Top/Tendances/Global → Courbes | **Mémoire des vues** (`lib/memoire.svelte.ts`) : chaque vue mémorise ses derniers paramètres (`sessionStorage`, survit au rechargement) ; les onglets repartent du souvenir de la vue visée, puis recopient `s`/`d`/`n` de la vue courante **pour ceux qu'elle porte** (`/global` n'a pas de sexe, il ne l'efface pas ; revenu à la France entière, il efface bien `d`). Un clic sur un prénom du top ou des tendances **l'ajoute** aux courbes mémorisées (spec §4.5 « ajouté ») ; à 8, le plus ancien cède sa place |
| Zoom sur le graphe, horizontal surtout | **Fenêtre d'années** dans `Courbes` : pincement à deux doigts (`touch-action: pan-y` laisse le défilement à un doigt au navigateur et livre les deux doigts au graphe), sélection d'une plage à la souris, ctrl + molette (pincement du pavé tactile), molette horizontale pour se déplacer, double-clic pour revenir ; bouton « 1980–1999 × » dans la ligne d'en-tête. L'axe des y se recale sur les points visibles, ce qui vaut zoom vertical. Graduations 25/10/5/2/1 ans selon l'étendue, minimum 4 ans. État **local, hors URL** (une navigation par mouvement de doigts serait absurde ; un lien partagé montre toute la période) |
| Allers-retours « < 3 » / « > 3 » : « tonnes de pointillés » | Première passe : liens pointillés seulement depuis une plage réelle ≥ 5 ans. Insuffisant (capture de Max, Zara/Zora : cercles creux sous 20 naissances sur trait estompé + liens = « pointillés et continus mêlés »). **Décision de Max (05/09/2026) : un seul trait continu par série, quel que soit l'effectif, plus aucun codage sous 20 naissances** ; la mention « effectif faible, popularité indicative » ne vit plus que dans l'info-bulle (et la page méthode). Les années absentes sont une **barre pleine** sur la ligne « absent », une par plage absente, légèrement décalée par prénom ; plus aucun lien vers le plancher. Seule la série de l'autre sexe reste en tirets |
| Prénoms similaires (même courbe…), demandé par le testeur | **v2**, noté dans `docs/PLAN.md` post-v1 (« prénoms jumeaux », déjà listé, promu par la demande) |

Découvert et corrigé en recette automatisée : au toucher, Chrome émet
`pointerleave` juste après `pointerup`, ce qui effaçait le survol aussitôt
posé (la bulle et la phrase ne pouvaient pas rester après un tap sur
téléphone). Le survol n'est plus effacé qu'à la sortie de la souris ;
au doigt, toucher deux fois la même année l'efface.

Vérification : `npm run check` 0 erreur, `npm test` **55 tests** (segments
+1, url +4), `npm run build` 16 395 fichiers, recette Playwright
(Chromium de `~/.cache/ms-playwright`, `playwright-core` installé hors
projet) sur téléphone 390 px tactile et grand écran 1 100 px, thèmes clair
et sombre : exemples par sexe, Entrée immédiate et différée, pincement
(1963–1979), tap → bulle, sélection souris, ctrl + molette, double-clic,
onglets `/` → Top → Global → Courbes avec les prénoms conservés, clic
dans le top ajoutant Alma, rechargement. Playwright n'est **pas** ajouté
au projet (décision phase 4 : pas de Playwright).

**Jalon J5 validé par Max le 05/09/2026** sur son téléphone (« tout est
validé, c'est parfait »), après la simplification des courbes en trait
continu seul. Phase 4 close. Suite : phase 5 (nom, domaine, Cloudflare
Pages, README, procédure de mise à jour).

## 5. Écarts avec la spec

| Spec | Fait | Pourquoi |
|---|---|---|
| TypeScript 7 (§4.1) | TypeScript 6.0.3 | `svelte-check` 4.7 refuse TS 7 |
| `svelte.config.js` (§6) | config dans `vite.config.ts` | forme du template `sv` 0.17 |
| Composant `Selecteurs` (§4.4) | `Segment`, `SelecteurZone`, `SelecteurAnnee` + `Selecteurs` (ligne des tableaux) | briques réutilisables entre vues |
| Bandeau sur chaque vue (§4.4) | dans le pied de page du layout (donc sur chaque vue) + légende d'axe sous le graphe | un seul endroit |
| « voir en tableau » (§4.5) | oui, 126 lignes × traces, sous le graphe | — |
| `s` absent : invite sur `/` seulement (§4.2) | invite sur `/`, `/top`, `/tendances` | un top sans sexe n'a pas de sens |
| Onglets : `s`, `d`, `n` recopiés (§4.2) | idem, **par-dessus les derniers paramètres de la vue visée**, et seulement ceux que la vue courante porte | recette 05/09 : les prénoms doivent survivre aux allers-retours |
| Axe des x 1900-2025 fixe (§4.5) | fixe par défaut, **zoom horizontal** local (pincement, souris, molette) | recette 05/09 |
| Années absentes : point creux par année, relié en pointillé aux segments réels (§4.5) | **barre pleine par plage absente** sur la ligne « absent », aucun lien | recette 05/09 (Max) : pointillés illisibles |
| Sous 20 naissances, segment estompé et points creux (§4.5) | **aucun codage sur la courbe** ; mention dans l'info-bulle et la page méthode | recette 05/09 (Max) : « on arrête avec cette complexité » |
| Clic sur un prénom du top → `/` avec ce prénom ajouté (§4.5) | ajouté **aux prénoms mémorisés** (le plus ancien cède sa place à 8) | prolonge la mémoire des vues |
| Propositions classées par effectif cumulé (FONCTIONS §5) | par effectif **du sexe choisi** | Entrée ajoute la première : elle doit être du bon sexe |
