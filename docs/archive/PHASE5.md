# Phase 5 — Publier : plan de travail et journal

> **Archivé le 06/09/2026** : journal de phase figé à la clôture de la v1.
> Le suivi vivant est dans `ROADMAP.md`, `BACKLOG.md` et `CHANGELOG.md` à la
> racine.

> Plan de la phase 5 (adopté par Max le 05/09/2026) **et journal
> d'avancement**. Même rôle que `docs/archive/PHASE4.md` : mémoire de la phase entre
> deux `/clear`.

## 1. Contexte

- Rattachement : `docs/PLAN.md` §5 « Phase 5 — Publier », jalon **J6**
  (publication : domaine, page méthode, procédure de mise à jour). J5 est
  validé (« tout est validé », 05/09/2026).
- Objectif fixé par Max le 05/09/2026 : **le site en ligne sur
  `prenoms.technoperchoir.fr`**, et **un dépôt GitHub** qui permette de
  corriger et redéployer dans les semaines qui viennent.
- Point de départ mesuré :
  - le dépôt n'a **aucun remote** ; `gh` est connecté au compte `m4xim1nus` ;
    100 fichiers versionnés, 1,7 Mo ;
  - `technoperchoir.fr` est **déjà servi par les DNS Cloudflare**
    (`brad`/`irena.ns.cloudflare.com`) ; `prenoms.technoperchoir.fr` ne
    résout pas encore ;
  - `site/build/` : 16 395 fichiers, 350 Mo non compressés (56 Mo gz), sous
    les limites Cloudflare Pages (20 000 fichiers par déploiement, 25 Mio par
    fichier) ;
  - les JSON ne sont pas versionnés (décision de spec) : **le déploiement
    doit rejouer le pipeline** (≈ 1 min) ou partir de la machine de Max ;
  - `wrangler` n'est pas installé ; aucun outil de déploiement n'a été
    ajouté en phase 4 (décision de Max).
- Précédents chez Max : CanoPaname (dépôt GitHub public, GitHub Actions) ;
  les sous-domaines de `technoperchoir.fr` servent aujourd'hui des services
  auto-hébergés via Cloudflare Tunnel (wiki `cloudflared`). Ici, rien à
  héberger : du statique sur Cloudflare Pages, comme prévu au PLAN §3.

## 2. Architecture de publication proposée

**Recommandation : GitHub Actions rejoue le pipeline et pousse le build sur
Cloudflare Pages (« direct upload » via `wrangler`).**

```
push sur main ──► GitHub Actions
                    1. tests pipeline (pytest) et site (vitest, svelte-check)
                    2. make data   (téléchargement Insee vérifié par sha256, cache)
                    3. npm run build
                    4. wrangler pages deploy site/build ──► Cloudflare Pages
                                                              └─ prenoms.technoperchoir.fr
```

Pourquoi celle-là :

- Le pipeline est reproductible et épinglé (règle dure 3) : le rejouer à
  chaque déploiement **est** la garantie que le site en ligne correspond au
  code. Une minute de calcul, pas de JSON à versionner ni à transporter.
- La procédure de mise à jour annuelle devient « changer le millésime,
  pousser » : l'action refait tout.
- Cloudflare déduplique les fichiers par empreinte : seul le premier envoi
  transfère les 350 Mo, les suivants n'envoient que ce qui a changé.
- Un secours manuel reste possible depuis la machine de Max
  (`npx wrangler pages deploy build`), documenté.

Écartées :

- **Intégration Git de Cloudflare Pages** (Cloudflare clone le dépôt et
  construit chez lui). Avantage : aucun secret à gérer, aperçus par branche.
  Inconvénient : il faudrait installer Python, uv, pandas et pyarrow dans
  l'image de build Cloudflare à chaque fois, et déboguer là-bas plutôt qu'en
  local. Possible, mais moins simple à tenir.
- **Déploiement uniquement depuis la machine de Max.** Marche, mais lie la
  publication à un poste et ne satisfait pas « mettre à jour via GitHub ».

Détails techniques figés par le plan (simplicité) :

- Action `cloudflare/wrangler-action`, secrets `CLOUDFLARE_API_TOKEN` et
  `CLOUDFLARE_ACCOUNT_ID` dans le dépôt GitHub, projet Pages `prenoms`.
- `pipeline/data/raw/` mis en cache entre deux exécutions (clé = sha256 du
  Parquet) pour ne pas retélécharger 19 Mo chez l'Insee à chaque push.
- Déploiement **à chaque push sur `main`** ; les branches et PR exécutent
  seulement les tests (pas d'aperçu Cloudflare en v1).
- Fichier `site/static/_headers` : `_app/immutable/*` immuable un an
  (SvelteKit hache ces noms) ; `data/*` en cache court (un jour), car un
  correctif de pipeline peut réécrire un JSON sous le même nom.
- `site/static/robots.txt` : `Disallow: /` (Max a choisi `noindex`, §4).

## 3. Répartition : ce que Claude fait seul, ce que Max doit faire

### Claude, sans intervention (dans l'ordre)

| # | Étape | Livrable |
|---|---|---|
| 1 | Ce journal ; mise à jour de `PLAN.md` (§7 tranché, J6) et `CLAUDE.md` | docs |
| 2 | `LICENSE` (MIT), `README.md` (quoi, comment lancer, comment déployer, attribution Insee), `CHANGELOG.md` (v1.0.0) | racine |
| 3 | Nom public et métadonnées : `<title>` et `description` sur chaque route, `lang`, `theme-color`, favicon vérifié, page 404 statique | `site/` |
| 4 | `_headers`, `robots.txt` | `site/static/` |
| 5 | Workflow `.github/workflows/deploy.yml` : job `tests` sur push et PR, job `deploy` (data → build → deploy) sur `main` | `.github/` |
| 6 | Création du dépôt GitHub avec `gh`, premier push de `main` | GitHub |
| 7 | `docs/MISE_A_JOUR.md` : procédure annuelle (« l'Insee a publié l'édition 2026 ») ; ajout d'un test qui vérifie que le millésime est cohérent entre `sources.py`, `Makefile` et `millesime.ts` | docs + tests |
| 8 | Une fois les secrets posés par Max : relance du workflow, vérification en ligne (`curl`, recette automatisée Chromium sur l'URL publique, vérification des en-têtes de cache et du gzip) | journal |

### Max, dans le tableau de bord Cloudflare et GitHub

| # | Action | Où | Quand |
|---|---|---|---|
| A | Répondre aux questions du §4 (visibilité du dépôt, nom public, indexation) | session | avant l'étape 3 |
| B | Créer le projet **Pages** « prenoms » en mode *Direct Upload* (Workers & Pages → Create → Pages → Upload assets, sans rien envoyer) | dashboard Cloudflare | avant l'étape 8 |
| C | Ajouter le domaine personnalisé `prenoms.technoperchoir.fr` au projet (Custom domains → Set up) ; la zone étant chez Cloudflare, le CNAME est créé automatiquement | dashboard Cloudflare | idem |
| D | Créer un **jeton d'API** avec le gabarit « Cloudflare Pages — Edit » (User Profile → API Tokens), et relever l'**Account ID** (page d'accueil Workers & Pages, colonne de droite) | dashboard Cloudflare | idem |
| E | Poser les deux secrets sur le dépôt GitHub, **depuis son terminal, jamais dans la session** : | terminal | idem |

```
gh secret set CLOUDFLARE_ACCOUNT_ID --repo m4xim1nus/prenoms
gh secret set CLOUDFLARE_API_TOKEN  --repo m4xim1nus/prenoms
```

(chaque commande lit la valeur au clavier). Puis prévenir Claude pour
l'étape 8.

Aucune de ces actions n'est destructive ni payante (offre Cloudflare Free :
500 builds par mois, bande passante illimitée pour Pages).

## 4. Questions tranchées par Max (05/09/2026)

Toutes les recommandations retenues sauf l'indexation : **dépôt public
`m4xim1nus/prenoms`**, nom public « Prénoms » (titre de page « Prénoms — 125
ans de prénoms en France, d'après l'Insee »), **`noindex`** (balise meta,
en-tête `X-Robots-Tag`, `robots.txt`), **déploiement à chaque push sur
`main`**.

| Question | Options | Recommandation |
|---|---|---|
| **Visibilité du dépôt** | public (MIT, comme CanoPaname) / privé | **Public** : le projet est MIT et ne contient ni donnée personnelle ni secret (vérifié : 100 fichiers, 1,7 Mo ; `docs/old/` = ancien notebook et scripts). Un dépôt privé fonctionne aussi, les Actions restent gratuites dans la limite de 2 000 min/mois |
| **Nom du dépôt** | `prenoms` / `prenoms-app` (nom du dossier) | **`prenoms`**, aligné sur le projet Pages et le sous-domaine |
| **Nom public du site** | « Prénoms » (nom de travail) / autre | Garder **« Prénoms »** dans l'en-tête, titre de page « Prénoms — 125 ans de prénoms en France, d'après l'Insee » (ou formulation de Max) |
| **Indexation par les moteurs** | ouvert / `noindex` | **Ouvert** : site public, données publiques ; famille et amis le trouveront aussi par le lien direct |
| **Déclencheur du déploiement** | chaque push sur `main` / uniquement sur tag `v*` | **Chaque push sur `main`** : c'est le plus simple pour « corriger dans les semaines qui viennent » ; les tags servent au changelog |

## 5. Étapes

| # | Étape | État |
|---|---|---|
| 0 | Ouverture de ce journal, plan soumis à Max | ✅ 05/09/2026 |
| 1 | Réponses de Max (§4) | ✅ 05/09/2026 |
| 2 | LICENSE, README, CHANGELOG, métadonnées du site, `_headers`, `robots.txt`, 404 | ✅ 05/09/2026 |
| 3 | Workflow GitHub Actions (`deploy.yml` : tests sur push et PR, déploiement sur `main`) | ✅ 05/09/2026 |
| 4 | Dépôt GitHub créé, premier push, tests verts en CI | ✅ 05/09/2026 (voir journal) |
| 5 | Max : projet Pages, domaine, jeton, secrets (§3 B-E) | ⏳ |
| 6 | Premier déploiement, vérification en ligne, recette sur téléphone par Max (J6) | |
| 7 | `docs/MISE_A_JOUR.md`, test de cohérence du millésime | ✅ 05/09/2026 |
| 8 | Clôture : PLAN J6, CLAUDE.md, wiki de Max si demandé | |

## 6. Journal

### 05/09/2026 — ouverture

Plan écrit après relevé de l'état (remote absent, DNS Cloudflare en place,
poids du build). En attente des réponses de Max (§4) et de ses actions
Cloudflare (§3).

### 05/09/2026 — étapes 1 à 7

- Décisions de Max reçues (§4). Un seul workflow, `deploy.yml`, avec deux
  jobs : `tests` (pytest hors `lent`, svelte-check, vitest, prettier) sur
  push et PR ; `deploy` (cache des sources Insee par empreinte de
  `sources.py`, `make data`, tests `donnees`, build, `wrangler-action`) sur
  push `main` et lancement manuel. Le premier run échouera sur le dernier
  pas tant que les secrets manquent : c'est attendu.
- `noindex` à trois niveaux : `<meta name="robots">` dans le layout,
  `X-Robots-Tag` dans `site/static/_headers` (couvre aussi les JSON),
  `robots.txt`. Caches : `_app/immutable/*` et `fonts/*` un an immuables,
  `data/*` un jour.
- Page 404 : route `/404` prérendue → `build/404.html`, que Cloudflare Pages
  sert pour toute adresse inconnue. Les JSON absents restent des 404 lus par
  le chargeur (« absent »).
- Titre de l'accueil sans prénom : « Prénoms — 125 ans de prénoms en France,
  d'après l'Insee » ; `description` et `theme-color` dans le layout.
- La CLI prend par défaut le millésime le plus récent de `SOURCES` ; le
  test `test_millesime.py` impose la concordance avec le Makefile et
  `millesime.ts`. Procédure annuelle : `docs/MISE_A_JOUR.md`.
- Build : 16 400 fichiers (16 395 + `404.html`, `_headers`, `robots.txt`
  et leurs entrées), 55 tests vitest, 52 pytest.
- Dépôt créé : <https://github.com/m4xim1nus/prenoms> (public, homepage
  `prenoms.technoperchoir.fr`). Premier run Actions (33962766234) : job
  `tests` vert en 22 s ; job `deploy` vert jusqu'au dernier pas (cache
  vide, `make data`, tests `donnees`, build : 2 min 36), puis échec attendu
  de wrangler : « it's necessary to set a CLOUDFLARE_API_TOKEN ». Reste à
  faire par Max : §3 B-E. Ensuite `gh run rerun --failed` ou
  `gh workflow run deploy.yml`.

### 05/09/2026 — révision : intégration Git de Cloudflare Pages

Le tableau de bord Cloudflare ne permet plus de créer un projet Pages en
direct upload **sans** déposer de fichiers, et le chemin « Create »
mène par défaut à un Worker connecté au dépôt. Max a pris le chemin Pages
« Import an existing Git repository ». Décision : **on l'adopte**, c'est le
chemin prévu par Cloudflare, et il supprime jetons et secrets.

- `build.sh` à la racine : installe uv si absent (`pip install --user`),
  lit le millésime le plus récent de `sources.py`, enchaîne `download`,
  `build`, `check`, puis `npm ci` et `npm run build` ; vérifie la présence
  de `index.html`, `404.html`, `_headers`. Testé en local : 16 400 fichiers.
  `.node-version` (22) à la racine, lu par Cloudflare et par `setup-node`.
- `.github/workflows/deploy.yml` → `tests.yml`, job `tests` seul. Le job
  `deploy` et les secrets `CLOUDFLARE_*` disparaissent ; le §3 ci-dessus
  (B-E) est remplacé par : projet Pages connecté au dépôt, build command
  `bash build.sh`, output `site/build`, domaine personnalisé.
- Conséquence : chaque branche poussée obtient un aperçu
  `*.prenoms-6vj.pages.dev` (noindex compris). Le pipeline tourne chez
  Cloudflare à chaque push (3 à 5 min estimées ; 500 builds par mois en
  offre Free).
- Reste vrai : un correctif se publie par un simple push sur `main`.
