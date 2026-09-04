"""Sources épinglées par millésime et téléchargement vérifié (docs/SOURCES.md).

Le Parquet Insee est la source unique des séries ; T35 (état civil) ne sert
qu'à la courbe de couverture de la vue globale. Chaque fichier est identifié
par URL, sha256 et taille ; `download` ne retélécharge pas un fichier déjà
présent et conforme, et refuse un fichier dont la somme diffère.
"""

import hashlib
import shutil
import sys
import urllib.request
from pathlib import Path

LICENCE = "Licence Ouverte 2.0 (Etalab)"
ATTRIBUTION = "Source : Insee, fichier des prénoms, édition {millesime}"

SOURCES: dict[int, dict[str, dict]] = {
    2025: {
        "parquet": {
            "fichier": "prenoms-2025.parquet",
            "url": "https://www.insee.fr/fr/statistiques/fichier/8595130/prenoms-2025.parquet",
            "page": "https://www.insee.fr/fr/statistiques/8595130",
            "sha256": "f78a41de5b4aa77af3f4ba2fbf29fcdf428250ae9a49a019fb61246269075070",
            "taille": 18946679,
            "date_recuperation": "2026-09-04",
            "publication": "2026-07-16",
        },
        "t35": {
            "fichier": "T35.csv",
            "url": "https://www.insee.fr/fr/statistiques/fichier/8582138/T35.csv",
            "page": "https://www.insee.fr/fr/statistiques/8582138",
            "sha256": "7f235f19011d1a506553d7a9344c1f1de65d85832957e70438139bfa4523a22a",
            "taille": None,
            "date_recuperation": "2026-09-04",
            "publication": None,
        },
    },
}

ANNEE_MIN = 1900


def annees(millesime: int) -> list[int]:
    return list(range(ANNEE_MIN, millesime + 1))


def sha256_fichier(chemin: Path) -> str:
    h = hashlib.sha256()
    with chemin.open("rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def chemin_source(millesime: int, cle: str, raw: Path) -> Path:
    return raw / SOURCES[millesime][cle]["fichier"]


def download(millesime: int, raw: Path, copie_depuis: Path | None = None) -> None:
    """Télécharge (ou copie depuis `copie_depuis`) chaque source dans `raw`, puis vérifie le sha256."""
    raw.mkdir(parents=True, exist_ok=True)
    for cle, src in SOURCES[millesime].items():
        cible = raw / src["fichier"]
        if cible.exists() and sha256_fichier(cible) == src["sha256"]:
            print(f"{cle} : {cible} présent et conforme", file=sys.stderr)
            continue
        local = copie_depuis / src["fichier"] if copie_depuis else None
        if local and local.exists():
            print(f"{cle} : copie depuis {local}", file=sys.stderr)
            shutil.copyfile(local, cible)
        else:
            print(f"{cle} : téléchargement de {src['url']}", file=sys.stderr)
            with urllib.request.urlopen(src["url"], timeout=120) as r, cible.open("wb") as f:
                shutil.copyfileobj(r, f)
        somme = sha256_fichier(cible)
        if somme != src["sha256"]:
            cible.unlink()
            raise SystemExit(
                f"{cle} : sha256 inattendu {somme} (attendu {src['sha256']}) ; "
                "la source a changé, mettre à jour sources.py et docs/SOURCES.md"
            )
        print(f"{cle} : {cible} vérifié", file=sys.stderr)
