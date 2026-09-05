# Mettre à jour le millésime

> « L'Insee a publié l'édition 2026 : changer un paramètre, relancer,
> vérifier, déployer » (`docs/PLAN.md` §5, phase 5). Compter une heure, dont
> la moitié de vérification. L'exemple ci-dessous passe de 2025 à 2026.

## 0. Repérer la nouvelle édition

L'Insee publie le fichier des prénoms chaque été (édition 2025 : le
16/07/2026). Chercher « fichier des prénoms » sur insee.fr ; la page porte un
nouveau numéro (`https://www.insee.fr/fr/statistiques/NNNNNNN`) et propose un
Parquet `prenoms-2026.parquet`. Vérifier sur la page que le format n'a pas
changé : colonnes `sexe;prenom;periode;[dpt];valeur;rang`, effectifs arrondis
au multiple de 5, seuil de diffusion 3, niveaux `FRANCE`/`REG`/`DEP`. Si le
format change, ce document ne suffit plus : lire `docs/SOURCES.md` (note de
lecture du Parquet) et `pipeline/prenoms_pipeline/load.py`.

Relever la somme de contrôle et la taille :

```
cd pipeline
curl -L -o data/raw/prenoms-2026.parquet 'https://www.insee.fr/fr/statistiques/fichier/NNNNNNN/prenoms-2026.parquet'
sha256sum data/raw/prenoms-2026.parquet
stat -c %s data/raw/prenoms-2026.parquet
```

Vérifier aussi si T35 (séries longues de l'état civil) a une nouvelle
adresse ; sinon garder l'entrée 2025.

## 1. Les trois endroits où le millésime est écrit

Le test `pipeline/tests/test_millesime.py` échoue tant qu'ils ne concordent
pas.

1. `pipeline/prenoms_pipeline/sources.py` : ajouter une clé `2026` dans
   `SOURCES`, sur le modèle de `2025` (fichier, url, page, sha256, taille,
   `date_recuperation` du jour, `publication` lue sur la page Insee). Laisser
   l'entrée 2025 : elle documente l'édition précédente et la CLI prend la
   plus récente par défaut.
2. `pipeline/Makefile` : `MILLESIME ?= 2026`.
3. `site/src/lib/data/millesime.ts` : `MILLESIME`, `ANNEE_MAX`, `PAGE_INSEE`.

Et deux endroits qui ne bougent pas chaque année mais méritent un coup
d'œil : les graduations de l'axe des années dans
`site/src/lib/components/PanneauGlobal.svelte` (`1900, 1925, …, 2025`), et le
texte de la page méthode (`site/src/routes/methode/+page.svelte`) qui cite
des chiffres de l'édition 2025.

## 2. Relancer

```
cd pipeline
make clean           # supprime ../site/static/data/2025/
make data            # download (sha256 vérifié) → build → check ; ≈ 1 min
make test            # unitaires + tests sur la sortie réelle, rejeu compris
```

`make check` échoue si un budget de poids ou le nombre de fichiers (20 000,
limite Cloudflare Pages) est dépassé : une année de plus ajoute des
prénoms, donc du poids. Si un budget cède de peu, l'ajuster dans
`pipeline/prenoms_pipeline/check.py` et le noter dans `docs/SPEC.md` §2 ; si
le nombre de fichiers approche 20 000, il faut revoir le découpage (SPEC §1).

Les tests `donnees` vérifient les sommes nationales contre les
départementales : l'écart mesuré est documenté dans `docs/SOURCES.md`, à
mettre à jour s'il bouge.

## 3. Vérifier le site en local

```
cd site
npm test && npm run check
npm run build && npm run preview
```

Passer les cinq vues sur un téléphone (tunnel éphémère :
`cloudflared tunnel --url http://localhost:4173`, autorisé dans
`vite.config.ts`). Points à regarder : dernière année présente sur les
courbes et dans le sélecteur d'année, top de la nouvelle année, tendances
vers la nouvelle année, bandeau « édition 2026 ».

## 4. Documenter

- `docs/SOURCES.md` : nouvelle ligne dans le tableau (url, publication,
  date de récupération, taille, sha256), écarts mesurés.
- `CHANGELOG.md` : nouvelle version (`1.1.0` pour un nouveau millésime).
- `CLAUDE.md` : état du projet et compteurs (nombre de fichiers, poids gz).

## 5. Déployer

```
git add -A && git commit -m "Millésime 2026"
git tag v1.1.0
git push && git push --tags
```

Le push sur `main` lance les tests GitHub (`gh run watch`) et, chez
Cloudflare Pages, `bash build.sh` (pipeline puis site, 3 à 5 min) ; suivre
le build dans le tableau de bord Cloudflare, projet `prenoms`, onglet
Deployments. Puis vérifier <https://prenoms.technoperchoir.fr> : bandeau,
dernière année, une courbe, un top. Pour tester avant de publier, pousser
une branche : Cloudflare en construit un aperçu sur `*.prenoms-6vj.pages.dev`.

Les anciens JSON (`/data/2025/…`) disparaissent du site déployé : une URL
partagée continue de fonctionner, puisque l'état est dans les paramètres
d'URL et non dans le chemin des données.
