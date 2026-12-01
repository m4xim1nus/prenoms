"""Sources épinglées par millésime et téléchargement vérifié (docs/SOURCES.md).

Le Parquet Insee est la source unique des séries ; T35 (état civil) ne sert
qu'à la courbe de couverture de la vue globale. Chaque fichier est identifié
par URL, sha256 et taille ; `download` ne retélécharge pas un fichier déjà
présent et conforme, et refuse un fichier dont la somme diffère.

Un téléchargement dont la somme diffère est retenté (ESSAIS fois en tout,
pause croissante) : depuis Cloudflare Pages, le Parquet de l'Insee arrive
parfois incomplet (01/12/2026, 4 min de téléchargement et une autre somme ;
sans doute aussi les échecs des tags v1.2.0 et v1.3.0). La taille reçue est
journalisée pour distinguer un fichier tronqué d'une source qui a changé.
"""

import hashlib
import shutil
import sys
import time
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
ESSAIS = 4
PAUSES = (10, 30, 60)            # secondes avant le 2ᵉ, 3ᵉ, 4ᵉ essai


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
            somme = sha256_fichier(cible)
        else:
            somme = telecharger(cle, src, cible)
        if somme != src["sha256"]:
            cible.unlink()
            raise SystemExit(
                f"{cle} : sha256 inattendu {somme} (attendu {src['sha256']}) ; "
                "la source a changé, mettre à jour sources.py et docs/SOURCES.md"
            )
        print(f"{cle} : {cible} vérifié", file=sys.stderr)


def telecharger(cle: str, src: dict, cible: Path, essais: int = ESSAIS) -> str:
    """Télécharge `src["url"]` dans `cible` jusqu'à obtenir la somme attendue (ou `essais` fois) ; renvoie la
    dernière somme obtenue."""
    somme = ""
    for k in range(essais):
        if k:
            pause = PAUSES[min(k - 1, len(PAUSES) - 1)]
            print(f"{cle} : nouvel essai dans {pause} s ({k + 1}/{essais})", file=sys.stderr)
            time.sleep(pause)
        print(f"{cle} : téléchargement de {src['url']}", file=sys.stderr)
        try:
            with urllib.request.urlopen(src["url"], timeout=120) as r, cible.open("wb") as f:
                annonce = r.headers.get("Content-Length")
                shutil.copyfileobj(r, f)
        except OSError as e:                      # coupure réseau, délai dépassé : on retente
            print(f"{cle} : échec du téléchargement ({e})", file=sys.stderr)
            continue
        taille = cible.stat().st_size
        somme = sha256_fichier(cible)
        if somme == src["sha256"]:
            return somme
        print(f"{cle} : {taille} o reçus (annoncés : {annonce or '?'}, attendus : {src.get('taille') or '?'}), "
              f"sha256 {somme[:12]}… inattendu", file=sys.stderr)
    return somme
