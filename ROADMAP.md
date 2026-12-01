# Roadmap

Site perso, pas de calendrier engageant. Ce document est le **plan
opérationnel** : le cycle en cours en détail, les prochains cycles en une
ligne, les cycles livrés en résumé. La vérité release est dans
`CHANGELOG.md`, les idées non planifiées dans `BACKLOG.md`. Process décrit
dans `CLAUDE.md` (section *Workflow & docs*).

## Cycle en cours

### Carte d'identité (ouvert le 2026-12-01)

Les **traits d'un prénom**, calculés une fois et montrés de deux façons :
une fiche par prénom (« carte d'identité ») et de nouveaux filtres dans la
vue Idées. Cadrage et banc d'essai chiffré : `docs/CARTE.md` ; décisions =
recommandations de Claude adoptées par délégation de Max (« je suis tes
recos sur origine & classe […] fais-toi confiance sur tes recos après
évaluation », 01/12/2026), amendables à la recette. Items
`[→Carte d'identité]` dans `BACKLOG.md`.

- [x] **Étape 1 — banc d'essai** (`pipeline/explo/carte_candidats.py`,
  `docs/CARTE.md`) : pic sur la popularité lissée sur 5 ans, montée et
  descente (médianes 9 et 11 ans, corrélation faible), feu de paille
  (≤ 15 ans), durable (≥ 40 ans au-dessus de la moitié du pic), deux
  époques (creux × 10, contient tous les « de retour »), en décollage
  (× 2 en cinq ans, 50 à 999 naissances), génération (quartiles du cumul),
  trois départements typiques, part du top 10 et prénoms nouveaux.
  **Origines** : instantané du Wiktionnaire (`explo/origines_wiktionnaire.py`,
  `pipeline/sources/origines.csv`) ; origine du mot **citée** dans la carte,
  **pas de filtre** dans Idées (couverture de 28 % des prénoms bretons
  contre 51 % de ceux d'outre-mer, profondeur inégale, homonymes) ; ni
  origine des porteurs ni classe sociale (`docs/CARTE.md` §3).
- [x] **Étape 2 — pipeline** : `prenoms_pipeline/carte.py`, `origines.py`,
  `carte/{sexe}.json` (85 ko gz, budget 100, familles d'au moins 20
  naissances une année), profil `d` dans `choix`, `signatures` dans
  `global/nat.json` ; 16 999 JSON ; tests unitaires et de sortie.
- [x] **Étape 3 — site** : panneau « Carte d'identité » dans Courbes
  (`c=` dans le lien), profil « En décollage » et nom qui ouvre la carte
  dans Idées, panneaux *Part du top 10* et *Prénoms nouveaux* dans la vue
  globale, sections « La carte d'identité » et « Pour aller plus loin » de
  la page méthode ; `lib/carte.ts` testé.
- [x] **Étape 4 — recette** automatisée (Chromium, 31 contrôles sur les cas
  du banc : Kevin, Nolwenn, Jules, Nathalie, Mattéo, Jean, prénom trop
  rare, département, Idées → carte, vue globale, méthode, grand écran
  sombre), push.
- [ ] Recette de Max sur téléphone (copie du lien et Mayotte compris,
  jamais automatisées), `CHANGELOG.md`, tag.

**Hors scope assumé** : âge des porteurs vivants (fichier des décès,
nouvelle source lourde) ; carte animée par département ; similarité par
profil départemental complet ; filtre « origine du mot » (écarté au banc).

## Prochains cycles

Aucun cycle nommé. Candidats dans `BACKLOG.md` :
- **orthographes regroupées en département** (calcul dans le navigateur) ;
- **carte par département** d'un prénom, animée dans le temps ;
- jumeaux par département, régions, similarité par profil
  départemental ;
- export PNG, fenêtre de zoom dans l'URL partagée.

## Cycles livrés

### Aide au choix — `1.4.0` (2026-11-30)

Sixième vue **Idées** (`/idees`) : des prénoms proposés pour un sexe à
partir de prénoms aimés (classés par ressemblance de leur histoire depuis
1901) et de filtres (naissances 2025 en six tranches, tendance, profils
intemporel / de retour / nouveau, « pas à la mode dans les années… »,
initiale, terminaison, longueur, département typique), sur un catalogue
précalculé `choix/{sexe}.json` (`docs/CHOIX.md`, décisions déléguées par
Max). Corrigé au passage : le nom d'une famille d'orthographes par sexe
(Gabrielle, plus Gabriel, dans le top des filles). Détails dans
`CHANGELOG.md` `[1.4.0]`.

### Graphies — `1.2.0`, `1.3.0`, `1.3.1` (2026-11-30)

Les **orthographes d'un même prénom** traitées comme une famille, sur banc
d'essai chiffré (`docs/GRAPHIES.md`). L'artefact des accents de la source
est corrigé partout (JEROME/JÉRÔME fusionnés), et la popularité est
recalculée sur les familles (« F2 partout », −11 à −15 % après 2010).
Réglage « Orthographes : Regroupées » (« se prononce pareil » : Mathéo/
Mattéo, Anna/Hanna, Aurèle/Orel) dans Courbes, Top, Tendances et Globale,
panneau « Les orthographes de… », deux panneaux de dispersion dans
Globale. Données versionnées par build (`?v=`) depuis la 1.3.1. Hors scope,
au backlog : orthographes regroupées en département, similaires par
sonorité. Détails dans `CHANGELOG.md` `[1.2.0]` à `[1.3.1]`.

### Jumeaux — `1.1.0` (2026-09-07)

Cinquième vue **Similaires** : pour un prénom, deux listes de huit voisins
du même sexe, « même courbe » et « même rythme », France entière, définies
sur banc d'essai chiffré (`docs/JUMEAUX.md`) et précalculées par le
pipeline (`jumeaux/nat/{seau}.json`, 16 613 JSON). Menu en haut sur
téléphone, barre d'onglets inversée, zoom qui garde 2025, Global en
linéaire avec bulle d'année, sélecteur de zone remis dans l'ordre. Hors
scope, renvoyé au backlog `[creuser]` : entrée multiple, voisins
départementaux. Détails dans `CHANGELOG.md` `[1.1.0]`.

### v1 — `1.0.0` (2026-09-05)

Première mise en ligne sur <https://prenoms.technoperchoir.fr>. Quatre vues
(courbes, top, tendances, globale) plus la page méthode, France entière ou
département, fichier des prénoms Insee édition 2025. Pipeline Python
reproductible (sources épinglées par sha256, 16 357 JSON budgétés en poids),
site SvelteKit + D3 statique, déploiement par l'intégration Git de
Cloudflare Pages à chaque push sur `main`, tests seuls en GitHub Actions.
Détails dans `CHANGELOG.md` `[1.0.0]`.

## Historique pré-1.0

Archive figée des phases qui ont mené à la v1 (04/09 → 05/09/2026). Les
journaux détaillés sont dans `docs/archive/PHASE2.md` à `PHASE5.md`, le
cadrage dans `docs/PLAN.md`.

- **Phase 0 — Cadrage** (04/09/2026, J0) : `docs/PLAN.md`, inventaire de
  l'ancien notebook, fiche des données Insee 2025, décisions figées
  (statique + JS, SvelteKit + D3, pipeline Python sur le Parquet, Cloudflare
  Pages, France + département).
- **Phase 1 — Définir** (04/09/2026, J1) : `docs/FONCTIONS.md`, indice de
  popularité « moyenne par prénom » choisi sur banc d'essai chiffré
  (`docs/INDICE.md`), série T35 en information de couverture seulement.
- **Phase 2 — Concevoir** (04/09/2026, J2) : `docs/SPEC.md`, découpage des
  JSON par hash mesuré (`docs/DECOUPAGE.md`), maquette jetable, « absent »
  à la place de « < 3 », 8 prénoms max.
- **Phase 3 — Récolter** (04/09/2026, J3) : `pipeline/` (uv, pandas,
  pyarrow), `make data` en une minute, 52 tests, budgets tenus,
  `docs/SOURCES.md`.
- **Phase 4 — Construire** (04-05/09/2026, J4-J5) : `site/` en Svelte 5 +
  D3 déclaratif, cinq routes prérendues, recette de Max sur téléphone :
  mémoire des vues, zoom horizontal, courbes en trait continu seul,
  propositions classées par sexe, Entrée ajoute la première ; « prénoms
  similaires » noté pour la suite.
- **Phase 5 — Publier** (05/09/2026, J6) : dépôt public
  `m4xim1nus/prenoms`, LICENSE MIT, README, `noindex`, `_headers`, page
  404, `build.sh` exécuté par Cloudflare Pages, `docs/MISE_A_JOUR.md`
  (procédure annuelle) et test de cohérence du millésime.
