"""Le millésime est écrit à trois endroits (docs/MISE_A_JOUR.md) : ils doivent concorder.

- `sources.py` : la clé la plus récente de SOURCES (et le défaut de la CLI) ;
- `Makefile` : `MILLESIME ?= …` ;
- `site/src/lib/data/millesime.ts` : `MILLESIME`, `ANNEE_MAX` et `PAGE_INSEE`.
"""

import re
from pathlib import Path

from prenoms_pipeline.sources import SOURCES

RACINE = Path(__file__).resolve().parents[2]


def test_millesime_coherent_entre_pipeline_et_site():
    millesime = max(SOURCES)

    makefile = (RACINE / "pipeline" / "Makefile").read_text(encoding="utf-8")
    assert re.search(rf"^MILLESIME \?= {millesime}$", makefile, re.M), "Makefile : MILLESIME"

    ts = (RACINE / "site" / "src" / "lib" / "data" / "millesime.ts").read_text(encoding="utf-8")
    assert re.search(rf"^export const MILLESIME = {millesime};$", ts, re.M), "millesime.ts : MILLESIME"
    assert re.search(rf"^export const ANNEE_MAX = {millesime};$", ts, re.M), "millesime.ts : ANNEE_MAX"
    page = SOURCES[millesime]["parquet"]["page"]
    assert f"'{page}'" in ts, "millesime.ts : PAGE_INSEE doit être la page Insee de sources.py"
