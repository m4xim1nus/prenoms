# Phase 2 — Concevoir : plan de travail et journal

> **Archivé le 06/09/2026** : journal de phase figé à la clôture de la v1.
> Le suivi vivant est dans `ROADMAP.md`, `BACKLOG.md` et `CHANGELOG.md` à la
> racine.

> Plan de la phase 2 (adopté par Max le 04/09/2026) **et journal
> d'avancement**. Max fait `/clear` entre les étapes : ce fichier est la
> mémoire de la phase. **Le lire en premier en début de session de phase 2,
> et le mettre à jour avant chaque clear** (cocher, dater, noter où on s'est
> arrêté et ce qui vient ensuite).

## 1. Contexte

- Rattachement : `docs/PLAN.md` §5 « Phase 2 — Concevoir », jalon **J2**.
- Livrable : `docs/SPEC.md` **courte**, validée par Max avant tout code
  applicatif : modèle de données et découpage des JSON avec budgets,
  squelette SvelteKit, maquette, comportement sous le seuil.
- Renvoyé à cette phase par `FONCTIONS.md` §7 et `PLAN.md` §7 : casse
  d'affichage des prénoms ; rendu des points « < 3 » sur échelle log ;
  palette ; découpage et budget des JSON ; valeur définitive des deux
  planchers (tendances 50/20, indice 20) ; langue des identifiants.
- Matière première : CSV Insee 2025 dans `pipeline/data/raw/` (non
  versionnés ; `prenoms-2025-nat.csv`, `prenoms-2025-dpt.csv`,
  `prenoms-2025-liste.csv`, `T35.csv`). Le Parquet et pyarrow attendent la
  phase 3.

## 2. Décisions de méthode (Max, 04/09/2026)

- Chaque choix est présenté à Max avec **option, lecture et conséquences
  chiffrées sur les vraies données**, par petits lots (AskUserQuestion).
- La **maquette reste dans la phase 2** : page HTML + SVG jetable, données
  **inventées**, publiée en Artifact ; ni pipeline, ni SvelteKit, ni code
  réutilisé en phase 4.
- Le script de mesure `pipeline/explo/decoupage_json.py` est exploratoire,
  comme `indice_candidats.py` : il n'écrit aucun JSON du site.
- Commit à la fin de chaque étape, sur demande de Max.

## 3. Étapes

| # | Étape | Livrable | État |
|---|---|---|---|
| 0 | Mise en place : CSV dans `pipeline/data/raw/`, ce journal | — | ✅ 04/09/2026 |
| A | Mesures découpage, budgets, planchers | `pipeline/explo/decoupage_json.py` → `docs/DECOUPAGE.md` | ✅ 04/09/2026 |
| B | Questions lot 1 (données) : découpage nat/dpt, tendances (jointure navigateur vs fenêtres), index d'autocomplétion, encodage de l'absence, planchers, langue des identifiants | réponses consignées ici (§5) | ✅ 04/09/2026 |
| C | Maquette HTML jetable (données factices) : rendu « < 3 », casse, palette, bascules, légende, bandeau | `docs/maquette/courbes.html` + Artifact | ✅ 04/09/2026 |
| D | Questions lot 2 (UI) : casse, « < 3 », direction visuelle, navigation, panneau mobile | réponses consignées ici (§6) | ✅ 04/09/2026 |
| E | Rédaction `docs/SPEC.md`, validation Max (J2), mise à jour `CLAUDE.md` et `PLAN.md` §7 | `docs/SPEC.md` | ✅ 04/09/2026 |

### Contraintes déjà repérées (mesures rapides du 04/09/2026)

- Séries nationales entières : 3,2 Mo gz → à sharder. Le shard par
  préfixe de 2 lettres est très déséquilibré (`MA` = 3 359 prénoms,
  253 ko gz ; médiane 10 prénoms) → hash à mesurer.
- Fichier « année » national (2 sexes, tous prénoms) ≈ 85 ko gz sans
  indice ; top 100 ≈ 1 ko.
- Index d'autocomplétion complet ≈ 210 ko gz : trop lourd d'un bloc.
- Dpt 75 : séries complètes 499 ko gz, par 1re lettre max 65 ko.
- **Tendances** : toutes les paires d'années ne se précalculent pas
  (126² × 2 × 102). Jointure de deux fichiers « année » côté navigateur,
  ou fenêtres figées : à trancher (étape B).
- **Cloudflare Pages : 20 000 fichiers max** ; le compte de fichiers est
  un budget au même titre que le poids.

## 4. Journal

### 04/09/2026 — ouverture de la phase
Plan adopté. CSV Insee copiés dans `pipeline/data/raw/` (gitignoré).

### 04/09/2026 — étapes A et B closes
`docs/DECOUPAGE.md` produit (synthèse + sortie brute du script, ≈ 3 min
d'exécution). Lot 1 posé et tranché (§5). Trouvailles à reporter dans la
spec et le pipeline : le prénom `NA` est lu comme NaN par pandas
(`keep_default_na=False`) ; la liste Insee (172 k prénoms) ne peut pas
servir d'index (135 k couples sans série) ; Mayotte n'a que 14 années ;
les tendances sont vides dans les petits départements (Corse-du-Sud : 0
prénom classable à 20).
### 04/09/2026 — étapes C et D closes
Maquette `docs/maquette/courbes.html` publiée en Artifact
(https://claude.ai/code/artifact/6b69cebe-3e7f-4f7d-ab09-76eefe9d7570) :
vue Courbes en portrait, trois rendus « < 3 », trois casses, palette,
info-bulle. Lot 2 posé et tranché (§6).
Deux remarques de Max en cours de route, intégrées à la maquette et à la
spec : la mesure s'appelle « Popularité » et chaque vue la reformule en
une phrase ; « < 3 » sous un axe de popularité mélange les unités, le
plancher s'appelle « absent » partout.

### 04/09/2026 — phase 2 close, jalon J2
`docs/SPEC.md` validée par Max. `CLAUDE.md`, `PLAN.md` (§5, §6, §7) et le
préambule de `FONCTIONS.md` mis à jour.
**Prochaine action** : phase 3, le pipeline (`docs/SPEC.md` §2-3) :
`pipeline/pyproject.toml` avec uv, téléchargement épinglé du Parquet Insee
et de T35, `build.py`, tests, `docs/SOURCES.md`. Critère de sortie :
`make data` produit `site/static/data/2025/`, tests verts, budgets
respectés (J3).

## 6. Décisions du lot 2 (Max, 04/09/2026, maquette à l'appui)

| Sujet | Décision |
|---|---|
| Années « < 3 » | **B, points creux sur le plancher** : ligne plancher « < 3 » sous l'axe, un point vide par année absente, relié en pointillé fin aux segments réels ; l'info-bulle dit « < 3 » |
| Casse d'affichage | **capitalisé** : majuscule en début et après espace, tiret ou apostrophe, minuscules ailleurs (« Léo », « Jean-Pierre », « D'Arcy ») |
| Prénoms max sur une courbe | **8** (remplace 10), une couleur validée par prénom, jamais de doublon |
| Info-bulle | **une bulle pour tous les prénoms de l'année**, ligne verticale aimantée ; sous le graphe sur téléphone |
| Direction visuelle | **celle de la maquette** : chrome neutre gris bleuté, encre marine, couleur réservée aux prénoms, Bricolage Grotesque (auto-hébergée), thème clair et sombre |
| Navigation | **barre d'onglets en bas** sur téléphone (Courbes, Top, Tendances, Global), en haut sur grand écran ; Méthode dans le pied de page |
| Réglages des courbes | **toujours visibles sous le graphe** (mesure, échelle, zone), en colonne à côté sur grand écran ; remplace le panneau repliable de FONCTIONS §4.1 |

## 5. Décisions du lot 1 (Max, 04/09/2026, chiffres dans `docs/DECOUPAGE.md`)

| Sujet | Décision |
|---|---|
| Séries nationales | **hash 256** du prénom (crc32), 256 fichiers de 27 ko max ; une courbe de 3 prénoms = 80 ko au pire |
| Encodage d'une série | **dense** : 126 cases 1900-2025, `[valeur, rang, indice]` ou `null` ; l'absence (« < 3 ») est `null`, jamais 0 |
| Indice | **embarqué** dans les JSON, calculé et testé par le pipeline (+ 24 % de poids accepté) |
| Séries départementales | **(dpt, hash 32)**, même hachage que le national ; 3 232 fichiers de 30 ko max |
| Tendances | **jointure de deux fichiers « année » dans le navigateur** (années libres) ; écart assumé avec « le navigateur ne recalcule rien » : il divise deux indices précalculés et trie |
| Plancher des tendances | Laissé à la spec par Max. Réglé : **aux deux années**, 20 au début et 50 à la fin en France, 10 et 20 en département ; les prénoms sous le plancher de début sont listés à part comme « apparus ou trop rares au début » |
| Taille des listes (top, tendances) | **20 par défaut, 50, 200** en France ; **10, 20, 100** en département (demande de Max, remplace 10/25/50/100 de FONCTIONS §4.2) |
| Index d'autocomplétion | **26 fichiers par première lettre** (normalisée), chargés à la première frappe ; entrées `[prenom, cumul garçons, cumul filles]` construites depuis le fichier national, pas depuis la liste Insee |
| Plancher d'affichage de l'indice | **20** confirmé tacitement (ne touche que MARTINE parmi les témoins) |
| Identifiants | **métier en français** (`prenom`, `sexe`, `annee`, `valeur`, `rang`, `indice`, `dpt`), **technique en anglais** |
