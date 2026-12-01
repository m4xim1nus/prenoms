"""Rapport de poids (gzip niveau 6) et de nombre de fichiers, contre les budgets de docs/SPEC.md §2.

`verifier(out)` renvoie (ok, lignes) ; `rapport(lignes)` rend un tableau
Markdown. La commande `check` échoue (code 1) si un fichier dépasse le budget
de sa famille ou si le nombre de fichiers dépasse MAX_FICHIERS.
"""

import gzip
import re
import statistics
from pathlib import Path

MAX_FICHIERS = 18_000
LIMITE_CLOUDFLARE = 20_000

# (famille, motif sur le chemin relatif, budget gz en ko) — ordre = ordre du rapport
BUDGETS: list[tuple[str, str, float]] = [
    ("meta.json", r"^meta\.json$", 10),
    ("series/nat", r"^series/nat/[0-9a-f]{2}\.json$", 35),
    ("series/dpt", r"^series/dpt/[0-9AB]+/[0-9a-f]{2}\.json$", 40),
    ("jumeaux/nat", r"^jumeaux/nat/[0-9a-f]{2}\.json$", 25),
    ("graphies/nat", r"^graphies/nat/[0-9a-f]{2}\.json$", 35),
    ("graphies/annees", r"^graphies/annees/\d{4}\.json$", 35),
    ("choix", r"^choix/[12]\.json$", 100),
    ("carte", r"^carte/[12]\.json$", 100),
    ("annees/nat", r"^annees/nat/\d{4}\.json$", 35),
    ("annees/dpt", r"^annees/dpt/[0-9AB]+/\d{4}\.json$", 20),
    ("index", r"^index/[a-z_]\.json$", 35),
    ("global/nat", r"^global/nat\.json$", 8),   # 4,7 ko avant le cycle Graphies (+ N_K3, + H : 5,4 ko)
    ("global/dpt", r"^global/dpt/[0-9AB]+\.json$", 5),
]

# budgets par requête utilisateur (SPEC §2) : (libellé, famille, multiplicateur, ko)
REQUETES = [
    ("courbe de 3 prénoms (3 seaux nat)", "series/nat", 3, 105),
    ("courbe de 3 prénoms en département", "series/dpt", 3, 120),
    ("top (1 fichier année)", "annees/nat", 1, 35),
    ("tendances (2 fichiers année nat)", "annees/nat", 2, 70),
    ("top en orthographes regroupées (1 fichier)", "graphies/annees", 1, 35),
    ("tendances en orthographes regroupées (2 fichiers)", "graphies/annees", 2, 70),
    ("tendances en département", "annees/dpt", 2, 40),
    ("première frappe (1 fichier index)", "index", 1, 35),
    ("vue globale", "global/nat", 1, 8),
    ("jumeaux d'un prénom (1 fichier)", "jumeaux/nat", 1, 25),
    ("graphies regroupées d'un prénom (1 fichier)", "graphies/nat", 1, 35),
    ("idées (catalogue d'un sexe)", "choix", 1, 100),
    ("carte d'identité (cartes d'un sexe)", "carte", 1, 100),
]


def ko_gz(chemin: Path) -> float:
    return len(gzip.compress(chemin.read_bytes(), compresslevel=6)) / 1024


def mesurer(out: Path) -> dict[str, list[tuple[str, float]]]:
    """{famille: [(chemin relatif, ko gz), …]} ; les fichiers hors famille vont dans « autres »."""
    motifs = [(f, re.compile(m)) for f, m, _ in BUDGETS]
    res: dict[str, list[tuple[str, float]]] = {f: [] for f, _, _ in BUDGETS}
    res["autres"] = []
    for chemin in sorted(out.rglob("*")):
        if not chemin.is_file():
            continue
        rel = chemin.relative_to(out).as_posix()
        famille = next((f for f, m in motifs if m.match(rel)), "autres")
        res[famille].append((rel, ko_gz(chemin)))
    return res


def verifier(out: Path) -> tuple[bool, list[dict]]:
    mesures = mesurer(out)
    lignes = []
    ok = True
    for famille, _, budget in BUDGETS:
        tailles = mesures[famille]
        if not tailles:
            lignes.append({"famille": famille, "fichiers": 0, "budget ko": budget, "état": "ABSENT"})
            ok = False
            continue
        pire, maxi = max(tailles, key=lambda t: t[1])
        depasse = maxi > budget
        ok &= not depasse
        lignes.append({"famille": famille, "fichiers": len(tailles),
                       "médiane ko": statistics.median(t for _, t in tailles), "max ko": maxi,
                       "budget ko": budget, "pire fichier": pire,
                       "total ko": sum(t for _, t in tailles),
                       "état": "DÉPASSE" if depasse else "ok"})
    if mesures["autres"]:
        ok = False
        lignes.append({"famille": "autres (hors spec)", "fichiers": len(mesures["autres"]),
                       "pire fichier": mesures["autres"][0][0], "état": "INATTENDU"})
    nb = sum(len(v) for v in mesures.values())
    lignes.append({"famille": "TOTAL", "fichiers": nb, "budget ko": f"≤ {MAX_FICHIERS} fichiers",
                   "total ko": sum(t for v in mesures.values() for _, t in v),
                   "état": "ok" if nb <= MAX_FICHIERS else "DÉPASSE"})
    ok &= nb <= MAX_FICHIERS
    maxis = {l["famille"]: l.get("max ko", 0) for l in lignes}
    for libelle, famille, mult, budget in REQUETES:
        pire = mult * maxis.get(famille, 0)
        ok &= pire <= budget
        lignes.append({"famille": f"requête : {libelle}", "max ko": pire, "budget ko": budget,
                       "état": "ok" if pire <= budget else "DÉPASSE"})
    return ok, lignes


COLONNES = ["famille", "fichiers", "médiane ko", "max ko", "budget ko", "total ko", "pire fichier", "état"]


def rapport(lignes: list[dict]) -> str:
    def cellule(v):
        return f"{v:.1f}" if isinstance(v, float) else ("" if v is None else str(v))
    out = ["| " + " | ".join(COLONNES) + " |", "|" + "|".join("---" for _ in COLONNES) + "|"]
    out += ["| " + " | ".join(cellule(l.get(c)) for c in COLONNES) + " |" for l in lignes]
    return "\n".join(out)
