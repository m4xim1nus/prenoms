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
vue Idées. Trait de départ : année du pic, demi-vie, vitesse de montée et
de descente (« feu de paille » ou « durable », Berger & Le Mens 2009) ;
s'y rattachent les revenants à deux pics, la zone « en décollage » et,
si le banc d'essai le permet, une **origine** du prénom (retour de la
famille et des amis, 01/12/2026). Le cycle Graphies l'a débloqué : la
fusion des accents (1.2.0) ne laisse plus mesurer de demi-vie d'un an à
CLEMENT ou LEA. Items `[→Carte d'identité]` dans `BACKLOG.md`.

1. **Banc d'essai** (`pipeline/explo/carte_candidats.py`,
   `docs/CARTE.md`), sur les familles K2 et K3, **en popularité** (les
   effectifs bruts baissent tous avec la natalité depuis 2010), lissage
   à mesurer (effectifs arrondis à 5) :
   - pic : année, popularité, rang ; demi-vie de montée et de descente
     (années entre la moitié du pic et le pic), étiquette « feu de
     paille » / « durable » (médiane mesurée le 30/11 : 9-10 ans pour
     les pics ≥ 500) ; prénoms sans pic (encore en hausse en 2025) ;
   - revenants à deux pics (JULES, ALICE), à confronter au profil
     « de retour » de la vue Idées (`docs/CHOIX.md` §E) : l'un remplace
     l'autre ou ils coexistent ;
   - « en décollage » : la tranche de popularité où la croissance d'une
     année à l'autre est la plus forte (≈ 30 à 1 000 naissances selon la
     vidéo Fouloscopie), liste et seuils ;
   - année médiane de naissance des porteurs nés depuis 1900 (« la
     moitié des Nathalie sont nées avant telle année ») : dit la
     génération sans le fichier des décès ;
   - **origines** : inventaire des sources (licence, couverture mesurée
     sur le catalogue d'Idées, exemples d'erreurs), formes possibles
     (langue de l'étymologie, ancrage régional mesuré dans le fichier),
     biais de chaque forme ; « classes » sociales : sources et raisons
     de les écarter ou non ;
   - poids : traits embarqués dans le catalogue `choix/{sexe}.json` et
     dans les séries ou fichiers à part, coût en fichiers et en ko gz.
2. **Questions à Max** (par petits lots, formule + lecture + chiffres) :
   origines oui ou non, sous quelle forme et avec quelle source ; où vit
   la carte (panneau sous la légende de Courbes, comme les
   orthographes ; ligne dépliée d'Idées ; route `/prenom` à part) ;
   seuils des étiquettes. Livrable `docs/CARTE.md` validé avant le code.
3. **Pipeline** : `prenoms_pipeline/carte.py`, traits dans les JSON,
   tests (pics cohérents avec les séries, demi-vies bornées, budgets).
4. **Site** : maquette si un nouvel écran apparaît, carte d'identité,
   filtres d'Idées (« feu de paille », « durable », « revenant », « en
   décollage », origine si retenue), phrase en clair, page méthode
   (section de la carte, « pour aller plus loin » : Coulmont, Hahn &
   Bentley 2003, Berger & Le Mens 2009, Newberry & Plotkin 2022).
5. **En annexe, si le temps le permet** : vue globale, part du top 10
   par sexe et prénoms nouveaux par an (calculables sur les fichiers
   existants).
6. **Recette** automatisée sur les cas du banc (plus la copie du lien
   sur téléphone et Mayotte, jamais automatisées), recette de Max sur
   téléphone, `CHANGELOG.md`, tag.

**Hors scope assumé** : âge des porteurs vivants (fichier des décès,
nouvelle source lourde) ; carte animée par département ; similarité par
profil départemental complet.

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
