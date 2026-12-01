#!/usr/bin/env python3
"""Instantané du Wiktionnaire pour les origines des prénoms (cycle Carte d'identité, docs/CARTE.md §F).

Exploration, PAS le pipeline. Deux temps :

1. `fetch` : pour chaque prénom du catalogue (familles K3 nommées par sexe, au moins
   20 naissances en 2025 ou 100 une année), télécharge le wikitexte de sa page du
   Wiktionnaire français (API MediaWiki, 50 titres par requête, une requête toutes
   les trois secondes, nouvel essai après un refus 429) et le garde tel quel dans `data/raw/wiktionnaire-prenoms.json`
   (gitignoré, avec la date de l'instantané) ;
   un second passage télécharge les pages visées par un renvoi (« Féminin de Louis ») ;
2. `extraire` : lit cet instantané, applique `prenoms_pipeline.origines.extraire`
   et écrit `sources/origines.csv` (versionné, CC BY-SA 4.0 comme sa source) que
   le pipeline lit.

Usage :
    cd pipeline && uv run python explo/origines_wiktionnaire.py fetch data/raw/prenoms-2025.parquet
    cd pipeline && uv run python explo/origines_wiktionnaire.py extraire
"""

import argparse
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prenoms_pipeline.graphies import cle_k2, cle_k3, fusionner, libelles, noms_par_sexe  # noqa: E402
from prenoms_pipeline.load import lire_parquet  # noqa: E402
from prenoms_pipeline.origines import CSV, casse, ecrire_csv, extraire, renvois_manquants  # noqa: E402

API = "https://fr.wiktionary.org/w/api.php"
AGENT = "prenoms-explo/1.0 (site statique personnel, instantané unique)"
BRUT = Path("data/raw/wiktionnaire-prenoms.json")


def prenoms(parquet: Path) -> list[str]:
    nat, _ = lire_parquet(parquet)
    nat2 = fusionner(nat, libelles(nat, cle_k2), ["sexe", "annee"])
    l3 = libelles(nat2, cle_k3)
    noms = noms_par_sexe(nat2, l3)
    d = nat2.assign(famille=nat2["prenom"].map(l3).fillna(nat2["prenom"]))
    f = d.groupby(["sexe", "famille", "annee"])["valeur"].sum().reset_index()
    vmax = f.groupby(["sexe", "famille"])["valeur"].max()
    v25 = f[f["annee"] == f["annee"].max()].set_index(["sexe", "famille"])["valeur"]
    garde = {k for k in vmax.index if vmax[k] >= 100 or v25.get(k, 0) >= 20}
    return sorted({casse(noms.get(k, k[1])) for k in garde if k[0] in ("1", "2")})


def requete(titres: list[str]) -> dict:
    q = urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": 2, "redirects": 1,
                                "prop": "revisions", "rvprop": "content", "rvslots": "main",
                                "titles": "|".join(titres)})
    r = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": AGENT})
    for essai in range(8):
        try:
            with urllib.request.urlopen(r, timeout=60) as rep:
                return json.load(rep)
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            attente = int(e.headers.get("Retry-After", 0) or 0) or 15 * (essai + 1)
            print(f"429, nouvel essai dans {attente} s", file=sys.stderr)
            time.sleep(attente)
    raise SystemExit("API du Wiktionnaire : trop de refus")


def fetch(parquet: Path) -> None:
    titres = prenoms(parquet)
    ancien = json.loads(BRUT.read_text()) if BRUT.exists() else {}   # reprise d'un instantané partiel
    pages: dict[str, str | None] = ancien.get("pages", {})
    redir: dict[str, str] = ancien.get("redirections", {})

    def lots(liste: list[str]) -> None:
        for i in range(0, len(liste), 50):
            lot = liste[i:i + 50]
            d = requete(lot)["query"]
            for r in d.get("normalized", []) + d.get("redirects", []):
                redir[r["from"]] = r["to"]
            for p in d["pages"]:
                pages[p["title"]] = None if p.get("missing") else p["revisions"][0]["slots"]["main"]["content"]
            print(f"{i + len(lot)}/{len(liste)}", file=sys.stderr)
            time.sleep(3)

    lots([t for t in titres if redir.get(t, t) not in pages])
    lots(renvois_manquants(titres, pages, redir))   # « Féminin de Louis » : la page de Louis
    BRUT.write_text(json.dumps({"date": ancien.get("date", dt.date.today().isoformat()), "source": API, "titres": titres,
                                "redirections": redir, "pages": pages}, ensure_ascii=False))
    print(f"{len(titres)} titres, {sum(v is not None for v in pages.values())} pages → {BRUT}", file=sys.stderr)


def extraire_csv() -> None:
    brut = json.loads(BRUT.read_text())
    lignes = extraire(brut["titres"], brut["pages"], brut["redirections"])
    ecrire_csv(lignes, CSV, brut["date"])
    print(f"{len(lignes)} lignes → {CSV}", file=sys.stderr)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("etape", choices=["fetch", "extraire"])
    ap.add_argument("parquet", type=Path, nargs="?")
    a = ap.parse_args()
    if a.etape == "fetch":
        fetch(a.parquet)
    else:
        extraire_csv()


if __name__ == "__main__":
    main()
