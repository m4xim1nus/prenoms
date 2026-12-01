# Prénoms — Spécification v1

> **Statut.** Rédigée le 04/09/2026 par Claude Code, livrable de la phase 2
> (`docs/PLAN.md` §5). **Validée par Max le 04/09/2026 (jalon J2).**
> Elle fige le modèle de données, le squelette du site et les règles
> d'affichage ; les chiffres viennent de `docs/DECOUPAGE.md`, les décisions
> de `docs/archive/PHASE2.md` §5-6, la maquette de `docs/maquette/courbes.html`.
> Ordre d'autorité : réponses de Max > cette spec > `FONCTIONS.md` >
> `PLAN.md`. Les points où elle amende `FONCTIONS.md` sont listés au §8.

## 1. Vue d'ensemble

```
Insee (Parquet + T35)  →  pipeline/ (Python)  →  site/static/data/2025/*.json
                                                        ↓
                       site/ (SvelteKit adapter-static + D3)  →  build/  →  Cloudflare Pages
```

- Un millésime = un dossier `data/{millesime}/`. L'édition 2025 couvre
  1900-2025 (126 années). Tout fichier de données porte le millésime dans
  son chemin ; `meta.json` porte la date et les sommes de contrôle.
- Le navigateur **charge et trace**. Il ne calcule que trois choses,
  triviales et testées : la casse d'affichage, la normalisation de la saisie
  (accents, casse) et, pour les tendances, la jointure de deux fichiers
  « année » avec le ratio de deux popularités précalculées (décision de Max,
  04/09/2026, écart assumé avec `FONCTIONS.md` §2).
- Identifiants : **métier en français** (`prenom`, `sexe`, `annee`,
  `valeur`, `rang`, `indice`, `dpt`, `zone`), **technique en anglais**
  (`load`, `fetch`, `store`, noms de composants et de fonctions utilitaires).
- Vocabulaire affiché : la mesure s'appelle **« popularité »** (Max,
  04/09/2026) ; `indice` reste le nom du champ dans les données et le code.

## 2. Données : les fichiers JSON

Conventions : JSON compact (pas d'espaces), UTF-8, clés = prénoms **tels
que l'Insee les écrit** (majuscules accentuées, `LÉA`, `JEAN-PIERRE`) ;
**depuis le cycle Graphies (30/11/2026), un « prénom » est une famille K2** :
les graphies qui ne diffèrent que par les accents ou la ponctuation
(JÉRÔME/JEROME, LÉO-PAUL/LÉOPAUL) sont additionnées dès la lecture, et la
clé est le libellé de la famille, sa graphie la plus donnée depuis 2012
(`docs/GRAPHIES.md` §4, `pipeline/prenoms_pipeline/graphies.py`) ; les
sexes sont les chaînes `"1"` (garçons) et `"2"` (filles) ; les années sont
implicites (case 0 = 1900) dans les séries, explicites ailleurs ; `indice`
est arrondi à 2 décimales ; **une absence est `null`, jamais 0** (moins de
3 naissances). Les effectifs sont ceux du fichier (arrondis au multiple de 5,
minimum 5) ; `rang` est le rang Insee là où rien n'a fusionné, sinon la
position par effectif décroissant puis meilleur rang Insee des graphies.

| Fichier | Contenu | Fichiers | Poids gz max mesuré | Budget gz |
|---|---|---|---|---|
| `meta.json` | millésime, date, sha256 des sources, années min/max, départements (code → nom), planchers, tailles de listes | 1 | ≈ 3 ko | 10 ko |
| `series/nat/{seau}.json` | `{prenom: {sexe: [[valeur, rang, indice] \| null] × 126}}` ; `seau` = crc32(prenom) mod 256, deux chiffres hexadécimaux `00`…`ff` | 256 | 27 ko | 35 ko |
| `series/dpt/{dpt}/{seau}.json` | même forme ; `seau` = crc32(prenom) mod 32, `00`…`1f` ; Mayotte a ses 126 cases, `null` avant 2012 | 3 232 | 30 ko | 40 ko |
| `jumeaux/nat/{seau}.json` | `{prenom: {sexe: {"courbe": [prenom × 10], "rythme": [prenom × 10]}}}` ; même `seau` que `series/nat` ; voisins du même sexe, noms seuls dans l'ordre, définitions dans `docs/JUMEAUX.md` §1 et §4. **Ajouté au cycle Jumeaux (06/09/2026)** ; calculé sur les familles K2 depuis le cycle Graphies | 256 | 16 ko | 25 ko |
| `graphies/nat/{seau}.json` | `{libellé K3: {sexe: {"serie": [[valeur, rang, indice] \| null] × 126, "graphies": [[prénom, [valeur \| null] × 126], …]}}}` ; familles K3 (même prononciation : h, y → i, lettres doublées, ph → f, c dur → k, au → o, e final muet ; `docs/GRAPHIES.md` §6) d'au moins deux prénoms K2, France entière ; `seau` = crc32(libellé) mod 256 ; `serie` avec rang et popularité calculés sur les familles K3 ; `graphies` = effectif de chaque membre du même sexe, par cumul décroissant. **Ajouté au cycle Graphies (30/11/2026)** | 256 | 14 ko | 35 ko |
| `graphies/annees/{annee}.json` | `{sexe: [[nom, valeur, rang, indice(, nb), …], …]}` trié par `rang` : le fichier `annees/nat` des **familles K3**, France entière, mêmes années et même plancher (valeur ≥ 20). Une ligne = une famille K3 (singletons compris), nommée **pour ce sexe** depuis le cycle Aide au choix (graphie la plus donnée depuis 2012 chez ce sexe : GABRIELLE et non GABRIEL chez les filles, JEAN et non JEANNE chez les garçons ; la clé K3 se retrouve par l'index), `valeur` = somme des effectifs de ses familles K2 (libellé de `graphies/nat`), `rang` = position par effectif décroissant puis meilleur rang Insee de ses membres (règle de la fusion K2 : rang calculé, pas celui de l'Insee), `indice` = `valeur × N_K3 / T` (F2, mêmes valeurs que `graphies/nat` et `global/nat.json` · `graphies_regroupees`, calculé sur les effectifs). 5ᵉ élément `nb`, seulement si la famille réunit au moins deux orthographes chez ce sexe : leur nombre, toutes années confondues (celui du panneau « Les orthographes de… »). **Ajouté au cycle Graphies (30/11/2026, top et tendances regroupés)** | 126 | 26 ko | 35 ko |
| `annees/nat/{annee}.json` | `{sexe: [[prenom, valeur, rang, indice(, nb)], …]}` trié par `rang`, **prénoms d'effectif ≥ 20 seulement** (plancher de début des tendances ; les tops ≤ 200 et les tendances n'y perdent rien) ; `nb` (v1.3.1) = nombre d'orthographes de la famille K3 du prénom chez ce sexe, s'il y en a au moins deux (bouton « N orthographes » de Top et Tendances) | 126 | 30 ko | 35 ko |
| `annees/dpt/{dpt}/{annee}.json` | même forme, **tous les prénoms** du département (14 ko max, et un top 100 dans un petit département a besoin des effectifs 5) ; Mayotte : 2012-2025 seulement | 12 614 | 14 ko | 20 ko |
| `index/{lettre}.json` | `[[prenom, cumul garçons, cumul filles(, libellé K3)], …]` (4ᵉ élément si le prénom appartient à une famille de `graphies/nat`) trié par cumul total décroissant ; `lettre` = première lettre du prénom normalisé (`a`…`z`, sinon `_`) ; construit depuis le fichier national, **pas** depuis la liste Insee (135 k couples sans série) | ≤ 27 | 26 ko | 35 ko |
| `global/nat.json` | `{"1": [[annee, T, N], …], "2": […], "etat_civil": {"1": [[annee, naissances], …], "2": […]}, "graphies_regroupees": {"1": [[annee, T, N_K3, H], …], "2": […]}, "signatures": {"1": [[annee, top 10, nouveaux, naissances nouveaux], …], "2": […]}}` (T35, 1901-2024 ; `N` compte les familles K2, `N_K3` les familles K3 ; `H` = naissances données sous une autre orthographe que la plus donnée de leur famille K3 l'année même, soit T − Σ des dominantes, cycle Graphies « Vue globale », 30/11/2026 : 5,4 ko gz avec `H`, budget inchangé ; `signatures` = naissances des dix prénoms K2 les plus donnés, prénoms diffusés pour la première fois et leurs naissances, cycle Carte d'identité, 01/12/2026 : 7,5 ko gz) | 1 | 7,5 ko | 8 ko |
| `global/dpt/{dpt}.json` | `{"1": [[annee, T, N], …], "2": […]}` | 101 | 2 ko | 5 ko |
| `choix/{sexe}.json` | `{"debut": 1901, "pas": 5, "lignes": [[clé K3, naissances 2025, tendance, profils, décennies, dpt, nb, [W × 25](, nom)], …]}` : catalogue de la vue Idées, familles K3 France entière présentes en 2025 ou d'au moins 20 naissances une année (4 823 garçons, 5 223 filles), triées par naissances 2025 ; définitions et format dans `docs/CHOIX.md` §2 et §4 ; profil `d` (en décollage) au cycle Carte d'identité (`docs/CARTE.md` §2). **Ajouté au cycle Aide au choix (30/11/2026)** | 2 | 89 ko | 100 ko |
| `carte/{sexe}.json` | `{"lignes": {clé K3: [pic, naissances au pic, montée, descente, étiquette, époques, génération, départements, origine, profils, tendance]}}` : cartes d'identité des familles K3 France entière d'au moins 20 naissances une année (2 977 garçons, 3 455 filles) ; `origine` = citation du Wiktionnaire (CC BY-SA 4.0, `pipeline/sources/origines.csv`) ; définitions et format dans `docs/CARTE.md` §2 et §5. **Ajouté au cycle Carte d'identité (01/12/2026)** | 2 | 85 ko | 100 ko |

Total : **16 999 fichiers** (16 357 à la v1, plus 256 au cycle Jumeaux,
plus 256 + 126 au cycle Graphies, plus 2 au cycle Aide au choix, plus 2 au cycle Carte d'identité ; limite Cloudflare Pages : 20 000, marge 3 000 ; le site lui-même en ajoute
quelques dizaines), ≈ 60 Mo gz. Le
hachage est le `crc32` de zlib sur le prénom encodé en UTF-8 ; vecteurs de
test partagés pipeline / site : `LOUISE` → 121853563 (seau nat `7b`, dpt
`1b`), `LÉA` → 2297774724 (`84`, `04`), `JEAN-PIERRE` → 1757628787 (`73`,
`13`), `NA` → 788005234 (`72`, `12`).

**Budget par requête utilisateur** (gz, à tester en phase 3) : courbe de
3 prénoms ≤ 105 ko (3 seaux) ; ajout d'un prénom ≤ 35 ko ; top ≤ 35 ko ;
tendances ≤ 70 ko (2 fichiers année) ; top et tendances en orthographes regroupées : mêmes budgets (`graphies/annees`, 1 et 2 fichiers) ; vue globale ≤ 5 ko ; première
frappe dans le champ ≤ 35 ko ; jumeaux d'un prénom : listes ≤ 25 ko (1
fichier), plus les séries de la référence et des 8 premiers voisins de
chaque liste pour les deux graphes, **≤ 320 ko** (≤ 17 seaux ; mesuré le
06/09/2026 : Louise 295, Gabriel 303, Jean 275, Aalyah 289 ; décision de
Max, étape 3 du cycle Jumeaux). Le test de phase 3 casse si un fichier
dépasse son budget ou si le nombre de fichiers dépasse 18 000.

### Définitions calculées par le pipeline

- `indice = valeur / (T / N)` avec `T` = somme des `valeur` et `N` = nombre
  de prénoms diffusés, pour le sexe, l'année **et la zone**
  (`FONCTIONS.md` §3). **Depuis le cycle Graphies (décision de Max du
  30/11/2026, « F2 partout »)**, `valeur` et `N` portent sur les familles
  K2 (et K3 dans `graphies/nat`, avec `N_K3`) : la popularité se calcule
  après fusion, depuis les effectifs, jamais en additionnant des
  popularités arrondies. Cela corrige une surestimation de 11 % (garçons)
  à 15 % (filles) de toutes les popularités après 2010, due aux doublons
  sans accents (`docs/GRAPHIES.md` §3 et §I). Points de contrôle testés :
  GABRIEL 2025 France = 92,83 (102,98 avant) ; GABRIEL 2025 Paris = 17,01
  (17,82) ; LOUISE 2025 = 70,59 (80,09) ; MARIE 1950 = 102,89 (105,68) ;
  JÉRÔME 1974 = 82,33 (8,69 pour la seule graphie accentuée).
- Normalisation d'un prénom pour l'index et la recherche : NFD, suppression
  des marques diacritiques, minuscules (`LÉA` → `lea`). Même fonction dans
  le site (`normalise.ts`), testée sur les mêmes vecteurs.

## 3. Pipeline (phase 3)

- `pipeline/` : `pyproject.toml` (uv, Python ≥ 3.12, pandas, pyarrow,
  pytest), package `prenoms_pipeline/` : `sources.py` (URL, millésime,
  sha256 épinglés ; téléchargement du Parquet Insee et de `T35.csv` vers
  `pipeline/data/raw/`, gitignoré), `build.py` (Parquet → JSON), `check.py`
  (rapport de poids et de compte de fichiers), `tests/`.
- Commande unique : `make data` (ou `uv run prenoms-pipeline build
  --millesime 2025`) écrit `site/static/data/2025/`. Les JSON ne sont
  **pas versionnés** (≈ 60 Mo gz, 16 k fichiers) : ils se régénèrent en
  quelques minutes et se déploient avec le build du site (§4.6).
- Pièges connus : `keep_default_na=False` (le prénom `NA` est lu comme NaN
  par pandas) ; codes département en chaînes ; Mayotte à partir de 2012 ;
  liste Insee inutilisable comme index.
- Tests (règle dure PLAN §4.4 + trouvailles de phase 2) : tops cohérents
  avec `rang` ; sommes nationales ≈ sommes départementales (écart mesuré et
  documenté) ; aucun prénom de l'index sans série, aucune série hors index ;
  budgets de poids et de nombre de fichiers ; `null` jamais 0 et jamais
  d'effectif < 5 ; points de contrôle de l'indice ; vecteurs crc32 et de
  normalisation ; `NA` présent dans l'index ; Mayotte `null` avant 2012.
- `docs/SOURCES.md` : URL, date, sha256, licence, pour le Parquet et T35.

## 4. Site (phase 4)

### 4.1 Stack et versions

Node 22 ; **Svelte 5.57, SvelteKit 2.70, adapter-static 3.0, Vite 8, TypeScript
7, D3 7.9** (modules `d3-scale`, `d3-shape`, `d3-array`, `d3-format` seulement ;
versions relevées le 04/09/2026, à épingler dans `package.json`). Vitest
pour les fonctions pures. Pas de bibliothèque de composants, pas de Tailwind.
Police **Bricolage Grotesque** (OFL) **auto-hébergée** dans
`site/static/fonts/` : aucune requête vers un tiers au runtime (PLAN §4.5).

### 4.2 Routes et état dans l'URL

| Route | Vue | Paramètres d'URL |
|---|---|---|
| `/` | Courbes | `p` prénoms (clés Insee en minuscules accentuées, séparées par des virgules, ordre = ordre des couleurs), `s` sexe `1`/`2`, `d` département (absent = France), `m` `popularite` (défaut) / `naissances`, `e` `log` (défaut) / `lin`, `o` prénoms avec l'autre sexe ajouté, `g` `1` = orthographes regroupées (cycle Graphies, sans effet en département), `c` prénom dont la carte d'identité est ouverte (un prénom de `p`, cycle Carte d'identité, sans effet en département) ; un prénom inconnu (graphie fusionnée d'un lien ancien, `jerome`) est réécrit vers le libellé de sa famille |
| `/top` | Top d'une année | `a` année (défaut : dernière du millésime), `s`, `d`, `n`, `g` `1` = orthographes regroupées (sans effet en département) |
| `/tendances` | Tendances | `a1` (défaut 2015), `a2` (défaut 2025), `s`, `d`, `n`, `sens` `hausses` (défaut) / `baisses`, `g` `1` = orthographes regroupées (sans effet en département) |
| `/global` | Vue globale | `d`, `g` (`g=1` : orthographes regroupées, France entière seulement, comme dans Courbes) |
| `/idees` | Idées (cycle Aide au choix, 30/11/2026, `docs/CHOIX.md` §3) | `s`, `p` prénoms aimés (8 au plus), `f` tranches de naissances (défaut `12345`), `t` tendances, `q` profils, `ev` décennies évitées, `deb`, `fin`, `l` longueur, `dep` département typique ; **jamais `d`** : vue nationale |
| `/similaires` | Similaires (cycle Jumeaux, 06/09/2026 ; route et mot d'écran « Similaires » depuis le 07/09/2026, « jumeaux » reste le nom de code et le nom de la famille de fichiers) | `p` un seul prénom, `s` ; **jamais `d`** : vue nationale |
| `/methode` | Méthode et limites | — |

Les six routes sont prérendues ; l'état vit dans `page.url.searchParams`
(`$app/state`) et s'écrit avec `goto(url, {replaceState: true, keepFocus:
true, noScroll: true})`. `s` absent sur `/` : la vue demande de choisir
garçons ou filles avant de tracer. `s`, `d` et `n` sont **conservés** d'une
vue à l'autre par les onglets, pour ceux que la vue quittée porte et que la
vue visée lit (`/similaires` ne reçoit ni ne retire jamais `d`). Le bouton « copier le lien » copie l'URL
courante.

### 4.3 Chargement des données

`lib/data/` : une fonction par famille de fichiers (`loadSerie(prenom,
sexe, zone)`, `loadAnnee(annee, zone)`, `loadIndex(lettre)`, `loadGlobal(zone)`,
`loadMeta()`), `fetch` relatif à `/data/2025/` suivi de `?v=` + version du build (les JSON se cachent un jour sous un nom stable : sans ce paramètre, un navigateur gardait les données d'un déploiement précédent, v1.3.1), cache mémoire par URL,
requêtes parallèles quand plusieurs seaux sont nécessaires. Pendant un
chargement, la vue précédente reste affichée en opacité réduite (pas de
squelette, pas de saut de mise en page). Un fichier manquant (prénom sans
série dans la zone) n'est pas une erreur : la série est « absente » partout.

### 4.4 Composants

`Onglets` (barre en ligne dans l'en-tête au-delà de 760 px ; sur téléphone,
depuis le cycle Jumeaux, un **bouton de menu** dans l'en-tête portant le nom
de la vue courante, qui ouvre la liste des six vues (Idées depuis le cycle Aide au choix) et de la page méthode ;
plus de barre fixe en bas) ·
`Bandeau` (source, millésime, arrondi, seuil, sur chaque vue) ·
`Courbes` (SVG, échelles D3) · `Legende` (puces cliquables : masquer,
retirer) · `Phrase` (la mesure en une phrase, §5.3) · `ChampPrenom`
(autocomplétion) · `Selecteurs` (sexe, zone, mesure, échelle, année, taille
de liste, sens) · `Tableau` (top, tendances) · `InfoBulle` ·
`PanneauGlobal` · `ListeVoisins` et `GrapheVoisins` (vue Jumeaux) ·
`MiniCourbe` (vue Idées).

Fonctions pures testées (`lib/`) : `casse.ts`, `normalise.ts`, `hash.ts`
(crc32), `url.ts` (lecture/écriture des paramètres), `tendances.ts`
(jointure, planchers, tri), `idees.ts` (filtres et ressemblance de la vue Idées).

### 4.5 Les cinq vues

**Courbes.** 1 à **8 prénoms** (au lieu de 10 ; une couleur validée par
prénom). La couleur suit le prénom (ordre d'ajout dans `p`) et ne change
pas quand on en retire un autre. Axe des x 1900-2025 fixe, graduations tous
les 25 ans ; axe des y log par défaut (graduations 0,1 / 1 / 10 / 100 pour
la popularité, 10 / 100 / 1 000 / 10 000 pour les naissances), linéaire à
la demande. Sous l'axe, une **ligne plancher « absent »** reçoit un point
creux par année absente, relié en pointillé fin aux segments réels (en
linéaire, cette ligne est celle du 0). Sous un effectif de 20, le segment
s'estompe (opacité 0,35) et les points sont creux : « popularité
indicative ». La série de l'autre sexe d'un même prénom (bouton sur la
puce si elle existe) est en pointillé, même couleur. Pas d'étiquette sur
les courbes : la légende suffit. Un bouton « voir en tableau » affiche les
mêmes séries en tableau (accessibilité, copie).
**Orthographes (cycle Graphies, Max, 30/11/2026)**, France entière
seulement : réglage « Orthographes : Séparées / Regroupées » (`g=1`) ;
regroupées, chaque courbe devient celle de sa famille K3 (`graphies/nat`),
et un prénom sans famille garde ses effectifs mais sa popularité se
recalcule contre le prénom moyen compté en familles K3
(`valeur × N_K3 / T`, rang inconnu, masqué dans la bulle) ; la phrase dit
« toutes orthographes confondues ». Sur la puce d'un prénom dont la famille
a plusieurs orthographes, un bouton « N orthographes » (même éteint) ouvre
sous la légende le panneau « Les orthographes de… » : phrase de la
répartition de la dernière année, parts empilées depuis l'année où la
famille atteint 5 % de son record (4 orthographes en couleur, les autres
réunies), tableau (cumul, dernière année, pic) ; toucher une orthographe
l'ajoute aux courbes et repasse en « séparées ». Regroupées, deux prénoms
de la même famille (Aurèle et Orel) ne donnent qu'une courbe, celle du
premier de la liste (v1.3.1).

**Top.** Tableau rang, prénom, effectif, popularité, pour l'année, le sexe
et la zone ; `n` ∈ {20 (défaut), 50, 200} en France, {10, 20, 100} en
département (Max, 04/09/2026). Rang Insee tel quel. Clic sur un prénom →
`/` avec ce prénom ajouté.
**Orthographes (Max, 30/11/2026)**, France entière seulement : même réglage
« Orthographes : Séparées / Regroupées » que les courbes (`g=1`, masqué en
département où `g` est ignoré, retenu par la mémoire de session de la vue).
Regroupées, le tableau lit `graphies/annees/{a}.json` : une ligne par famille
K3, libellé de la famille, rang calculé (la note de bas de page le dit) ;
l'en-tête ajoute « toutes orthographes confondues » ; un clic ouvre les
courbes avec `g=1` (le réglage de la vue d'origine, regroupé ou non,
s'impose à celui des courbes). Dans les deux modes (v1.3.1), un prénom dont
la famille K3 a plusieurs orthographes porte un bouton discret « N
orthographes » qui déplie sous sa ligne le panneau « Les orthographes de… »
de la vue Courbes ; toucher une orthographe ouvre sa courbe. Même chose
dans Tendances.

**Tendances.** Le navigateur charge les fichiers « année » `a1` et `a2`,
joint sur le prénom, puis :

```
hausses : garder les prénoms avec valeur(a1) ≥ P_debut et valeur(a2) ≥ P_fin
baisses : garder les prénoms avec valeur(a1) ≥ P_fin   et valeur(a2) ≥ P_debut
variation = indice(a2) / indice(a1) ; tri décroissant (hausses) ou croissant (baisses) ; n premiers
France : P_debut = 20, P_fin = 50 ; département : P_debut = 10, P_fin = 20
```

Affichage « × 3,2 » ou « ÷ 3,2 ». Sous le tableau, une ligne « `k` prénoms
présents en `a2` étaient absents ou sous `P_debut` naissances en `a1`, dont
… » (les 5 plus donnés en `a2`) : les apparus ne sont pas classés mais pas
cachés. En orthographes regroupées (`g=1`, France entière, mêmes règles que
pour le Top), la jointure se fait sur `graphies/annees` avec les mêmes
planchers, la variation est le rapport des popularités F2 en familles K3, et
la phrase d'en-tête dit « toutes orthographes confondues ». S'il y a moins de 3 prénoms classables (petits départements), le
tableau laisse place à « Pas assez de prénoms au-dessus du plancher dans ce
département entre ces deux années ». Tableau prénom, effectif `a1 → a2`,
popularité `a1 → a2`, variation ; sur écran étroit, une seule cellule
« a1 → a2 ».

**Vue globale.** Trois panneaux empilés (naissances du fichier `T`, prénoms
diffusés `N`, moyenne `T / N`, tout en linéaire depuis le 07/09/2026), une courbe par sexe ; pour la France,
un quatrième panneau « couverture du fichier » `T / B` (T35). Trois phrases
sous les panneaux (`FONCTIONS.md` §4.4).

*Orthographes (cycle Graphies, 30/11/2026, `GRAPHIES.md` « Vue globale »).* En
France entière, un segment « Orthographes : Séparées / Regroupées » (`g=1`, comme
Courbes ; absent en département) fait lire `N` et `T / N` dans
`graphies_regroupees` (familles K3) plutôt que dans les orthographes K2 ; `T` et
la couverture ne changent pas. Deux panneaux s'ajoutent, indépendants du réglage
(ils comparent les deux niveaux), après « Le prénom moyen » : **Orthographes en
plus** (`100 × (N_K2 − N_K3) / N_K3`, pour 100 prénoms) et **Une autre
orthographe que la principale** (`100 × H / T`). Deux phrases les accompagnent
(100 prénoms s'écrivent de x façons ; part de la hausse du nombre d'orthographes
venue d'orthographes nouvelles de prénoms existants). Rien n'est calculé dans le
navigateur au-delà de ces quotients (`lib/orthographes.ts`).

**Similaires** (nom de code Jumeaux, maquette `docs/maquette/jumeaux.html` validée
par Max le 06/09/2026). Un seul prénom (le champ *remplace*), un sexe (par
défaut celui où le prénom est le plus donné, segment pour basculer), vue
nationale sans sélecteur de zone. Deux blocs, « Prénoms qui ont suivi la
même courbe que Louise » et « … le même rythme que Louise » : un graphe
compact (`GrapheVoisins`, popularité en log, x 1900-2025, la référence en
encre, les **8 voisins** en couleur `--s1`…`--s8`, années absentes en
trou, sans zoom ni bulle), puis la liste des mêmes 8 voisins (rang, trait de
couleur, nom, popularité 2025, bouton « Courbes › »). Le pipeline en stocke
10 par liste, le navigateur n'affiche que les 8 premiers (Max, 07/09/2026 :
un voisin sans couleur ni courbe passait pour un bug). Toucher un nom
surligne sa courbe ; « Courbes › » = `lienCourbe` vers les courbes
mémorisées, département compris. Sur téléphone, un bloc à la fois avec une bascule « Même courbe /
Même rythme » (état local, hors URL) ; côte à côte au-delà de 760 px. Vue
vide : puces des prénoms des courbes en cours, sinon les exemples de la vue
Courbes. Une ligne de lecture par bloc et le lien « Comment sont-ils
choisis ? » vers `/methode#similaires`.

**Idées** (cycle Aide au choix, `docs/CHOIX.md` §3). Un sexe, des prénoms
aimés et des filtres ; le navigateur filtre le catalogue `choix/{sexe}.json`
et, s'il y a des prénoms aimés, classe par ressemblance « même histoire »
(seul calcul de la vue, ≈ 5 000 distances sur 25 nombres). Une ligne par
famille : mini-courbe (forme 1901-2025, échelle propre à la ligne), nom pour
le sexe (ouvre les courbes regroupées), naissances 2025, tendance, « comme
X », orthographes, profils, département typique, bouton « + ». 30 lignes,
« 30 de plus ». Liens entrants : « D'autres idées comme… » de Similaires.

**Méthode.** Page statique : source, millésime, arrondi, seuil, définition
de la popularité et ses limites, couverture avant 1946, géographie,
planchers, mise à jour annuelle, licence ouverte 2.0, lien Insee.

### 4.6 Build et déploiement

`npm run build` → `site/build/` (statique, ~16 k fichiers de données
inclus via `static/`). Déploiement par `wrangler pages deploy site/build`
depuis la machine de Max, puisque les JSON ne sont pas dans le dépôt ; un
déploiement automatique depuis GitHub demanderait de faire tourner le
pipeline chez Cloudflare (Python + 18 Mo de Parquet), à décider en phase 5.
Cloudflare sert les JSON compressés (gzip/brotli) sans réglage.

## 5. Interface : règles d'affichage

### 5.1 Jetons (maquette validée le 04/09/2026)

| Rôle | Clair | Sombre |
|---|---|---|
| Fond de page | `#f2f4f6` | `#13171c` |
| Surface (graphe, cartes) | `#ffffff` | `#1b2128` |
| Encre | `#1b2430` | `#eef1f4` |
| Encre secondaire / tertiaire | `#57636f` / `#8a949e` | `#aab3bc` / `#7d8792` |
| Filets, grille | `#dde2e7` / `#eceff2` | `#2c343d` / `#232a32` |
| Séries 1 → 8 | `#2a78d6` `#eb6834` `#1baf7a` `#eda100` `#e87ba4` `#008300` `#4a3aa7` `#e34948` | `#3987e5` `#d95926` `#199e70` `#c98500` `#d55181` `#008300` `#9085e9` `#e66767` |

Le chrome est neutre : la couleur n'appartient qu'aux prénoms ; l'état
sélectionné d'un bouton est encre sur surface. Police Bricolage Grotesque
(axe optique : 14 pour le texte, 24-40 pour les titres et les prénoms en
légende), système en repli. Thème clair et sombre suivent le système.
Rayons : 999 px pour les puces et segments, 12-16 px pour les cartes.
Traits de courbe 2 px, grille 1 px pleine, marqueurs ≥ 8 px avec anneau de
surface. Focus clavier visible, `prefers-reduced-motion` respecté.

### 5.2 Texte et casse

- **Casse d'affichage** : majuscule initiale et après espace, tiret ou
  apostrophe, minuscules ailleurs : `LÉO` → Léo, `JEAN-PIERRE` → Jean-Pierre,
  `D'ARCY` → D'Arcy, `MARIE DE LOURDES` → Marie De Lourdes (toléré). Les
  clés (URL, fichiers, index) restent en forme Insee.
- **Nombres** : espace fine insécable pour les milliers (3 070), virgule
  décimale ; popularité sans décimale au-dessus de 10, une décimale en
  dessous ; « pour 10 000 » avec une décimale.
- **Bandeau** sur chaque vue : « Source : Insee, fichier des prénoms,
  édition 2025. Effectifs arrondis au multiple de 5. Un prénom absent une
  année a été donné moins de 3 fois. »

### 5.3 La popularité en une phrase (Max, 04/09/2026)

- Étiquette de la mesure : **« Popularité »** (bouton, axe, colonnes),
  jamais « indice » à l'écran ; légende d'axe « 1 = le prénom moyen de
  l'année » (« … du département »).
- Sous la légende des courbes, le composant `Phrase` reformule le dernier
  point du premier prénom (ou du prénom touché) : « En 2025, **Louise** est
  donnée **80 fois** plus que le prénom moyen de l'année, 3 070
  naissances. » Sous 1 : « … 8 fois moins que le prénom moyen ». Année
  absente : « En 1980, Célestine a été donnée moins de 3 fois. » Suivi du
  lien « Comment est calculée la popularité ? » vers `/methode`.
- Top et tendances : l'en-tête de colonne « Popularité » porte une
  info-bulle avec la même phrase générique et le lien.

### 5.4 Info-bulle et absence

- Une ligne verticale suit le doigt ou la souris et s'aimante à l'année la
  plus proche ; **une seule bulle** liste tous les prénoms de l'année :
  prénom, naissances, « × le prénom moyen », rang Insee ; « pour 10 000 »
  en dernière ligne. Sur téléphone (< 600 px) la bulle s'affiche **sous**
  le graphe, jamais par-dessus ; sur grand écran elle flotte à côté du
  pointeur.
- Effectif < 20 : ligne « effectif faible, popularité indicative ».
- Année absente : « absent : moins de 3 naissances ». Le mot « absent »
  est le même sur la ligne plancher, dans la puce de légende quand la
  dernière année manque, et dans la bulle, quelle que soit la mesure ou
  l'échelle (Max, 04/09/2026 : « < 3 » sous un axe de popularité mélange
  les unités).

### 5.5 Mobile

Portrait d'abord : graphe pleine largeur (hauteur ≈ 0,72 × largeur), puces
de légende, champ d'ajout, réglages **toujours visibles** sous le graphe
(mesure, échelle, zone), phrase, bandeau ; navigation par le bouton de
menu de l'en-tête (la barre fixe en bas de la v1 a disparu au cycle Jumeaux,
cinq vues ne tenant plus). Au delà de 760 px, réglages et légende passent
en colonne à droite du graphe, onglets en haut. Tableaux natifs, quatre colonnes en portrait.

## 6. Squelette du dépôt

```
pipeline/
  pyproject.toml  Makefile
  prenoms_pipeline/{sources,build,check}.py   tests/
  data/raw/            (gitignoré)
  explo/               (scripts d'exploration des phases 1-2, hors pipeline)
site/
  package.json  svelte.config.js  vite.config.ts
  src/routes/{+layout.svelte,+page.svelte,top,tendances,global,methode}/
  src/lib/{data,casse.ts,normalise.ts,hash.ts,url.ts,tendances.ts,components/}
  static/data/2025/    (gitignoré, produit par le pipeline)
  static/fonts/
docs/  SPEC.md  SOURCES.md  …
```

## 7. Hors v1 et renvoyé

Zoom temporel ; régions ; carte ; prénoms jumeaux (livrés au cycle Jumeaux,
`docs/JUMEAUX.md`) ; export PNG ; variantes
orthographiques (l'index en montre l'ampleur : 4 750 formes normalisées
couvrent 10 453 prénoms, « lea » propose LÉA, LEA, LÉÀ… classés par
effectif, ce qui suffit en v1). Renvoyé en phase 5 : nom public, domaine,
déploiement automatique.

## 8. Ce que cette spec amende dans `FONCTIONS.md`

| `FONCTIONS.md` | Spec (décision de Max, 04/09/2026) |
|---|---|
| Le navigateur ne recalcule rien (§2) | Il joint deux fichiers « année » et divise deux popularités précalculées pour les tendances |
| Jusqu'à 10 prénoms sur une courbe (§4.1) | **8** |
| Réglages dans un panneau repliable (§4.1) | Toujours visibles sous le graphe |
| Tailles de liste 10 / 25 / 50 / 100, défaut 10 (§4.2) | **20 / 50 / 200** en France, **10 / 20 / 100** en département, défaut 20 (10) |
| Plancher des tendances à l'année de fin seulement (§4.3) | **Aux deux années** : 20 puis 50 en France, 10 puis 20 en département ; les apparus sont listés à part |
| « < 3 » à la place du 0 (§2, PLAN §7) | Le mot **« absent »** partout, points creux sur une ligne plancher |
| Nom affiché « indice de popularité » (§3) | **« Popularité »**, plus une phrase en clair sur chaque vue |
| Casse à définir (§2) | **Capitalisé** |
