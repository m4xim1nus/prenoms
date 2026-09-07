# Prénoms

125 ans de prénoms en France, d'après le fichier des prénoms de l'Insee.
Courbes d'évolution d'une liste de prénoms (naissances ou popularité), top
d'une année, prénoms en tendance entre deux années, vue globale, prénoms
similaires (même courbe, même rythme), France entière ou par département.

**En ligne : <https://prenoms.technoperchoir.fr>**

Le site est entièrement statique : le pipeline Python transforme le Parquet
Insee en JSON précalculés et budgétés, le site SvelteKit + D3 les lit dans le
navigateur. Pas de backend, pas de tracking, aucune requête tierce.

## Lancer en local

Prérequis : [uv](https://docs.astral.sh/uv/) (Python 3.12) et Node 22.

```
cd pipeline
make data            # télécharge les sources Insee (sha256 vérifié), construit
                     # ../site/static/data/2025/ (16 613 fichiers), vérifie les budgets ; ≈ 1 min
make test            # pytest

cd ../site
npm install
npm run dev          # http://localhost:5173
npm test             # vitest
npm run check        # svelte-check
npm run build        # → site/build/, puis npm run preview
```

## Déployer

Cloudflare Pages est connecté au dépôt GitHub : à chaque push sur `main`,
il exécute `bash build.sh` (sources Insee vérifiées par sha256, pipeline,
build du site) et publie `site/build/` sur `prenoms.technoperchoir.fr`
(projet `prenoms`). Les JSON ne sont pas versionnés : ils sont reconstruits
à chaque déploiement, en 3 à 5 min. Les autres branches obtiennent un
aperçu sur `*.prenoms-6vj.pages.dev`. GitHub Actions ne fait que les tests
(`.github/workflows/tests.yml`).

Secours manuel, depuis un poste où `bash build.sh` a tourné (connexion
`npx wrangler@4 login` une fois) :

```
cd site
npx wrangler@4 pages deploy build --project-name prenoms --branch main
```

## Mettre à jour le millésime

L'Insee publie une édition par an. La procédure est dans
[`docs/MISE_A_JOUR.md`](docs/MISE_A_JOUR.md).

## Organisation

- `pipeline/` : paquet Python `prenoms_pipeline` (sources épinglées,
  chargement Parquet, indice, découpage, budgets), `Makefile`, tests.
- `site/` : SvelteKit (adapter-static) + D3, Svelte 5, Vitest.
- `ROADMAP.md` (cycle en cours et cycles livrés), `BACKLOG.md` (retours et
  idées), `CHANGELOG.md` (versions).
- `docs/` : cadrage (`PLAN.md`), périmètre (`FONCTIONS.md`), spécification
  (`SPEC.md`), bancs d'essai chiffrés de l'indice (`INDICE.md`) et des
  prénoms similaires (`JUMEAUX.md`), sources et écarts mesurés
  (`SOURCES.md`), procédure annuelle (`MISE_A_JOUR.md`), journaux des
  phases de la v1 (`archive/`).

## Données et licences

Code sous licence MIT (`LICENSE`).

Données : Insee, [fichier des prénoms](https://www.insee.fr/fr/statistiques/8595130),
édition 2025, et séries longues de l'état civil (T35), diffusés sous
[Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).
Les effectifs sont arrondis au multiple de 5 par l'Insee ; un prénom absent
une année a été donné moins de 3 fois. Provenance, sommes de contrôle et
écarts mesurés : `docs/SOURCES.md`. Méthode et limites : page
[Méthode](https://prenoms.technoperchoir.fr/methode) du site.
