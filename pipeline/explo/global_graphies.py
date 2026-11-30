#!/usr/bin/env python3
"""Vue globale et orthographes : ce que les graphies disent du nombre de prénoms.

Exploration du cycle Graphies (30/11/2026), PAS le pipeline : imprime en
Markdown les tableaux de la section « Vue globale » de `docs/GRAPHIES.md`, à
partir du Parquet de l'édition 2025 (France entière). N'écrit aucun fichier.

Usage :
    cd pipeline && uv run python explo/global_graphies.py data/raw/prenoms-2025.parquet

Tout passe par `graphies.py` (`cle_k2`, `cle_k3`, `libelles`, `fusionner`) :
si les clés changent, les tableaux se rejouent tels quels.

Vocabulaire : « famille » = famille K3 ; « orthographe » = une famille K2 (un
« prénom » des JSON) ; le niveau K0 (graphie brute de l'Insee) ne sert qu'à
mesurer l'artefact des accents.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prenoms_pipeline.graphies import cle_k2, cle_k3, fusionner, libelles  # noqa: E402
from prenoms_pipeline.load import lire_parquet  # noqa: E402

ANNEES_REPERES = [1900, 1925, 1950, 1975, 2000, 2010, 2012, 2025]
SEXE = {"1": "garçons", "2": "filles"}


def md(df: pd.DataFrame, fmt: str = "{:.1f}") -> str:
    lignes = ["| " + " | ".join(str(c) for c in df.columns) + " |", "|" + "|".join("---" for _ in df.columns) + "|"]
    for _, r in df.astype(object).iterrows():
        cel = []
        for c, v in r.items():
            if c == "annee":
                cel.append(str(int(v)))
            elif isinstance(v, (float, np.floating)):
                cel.append(fmt.format(v).replace(".", ","))
            elif isinstance(v, (int, np.integer)):
                cel.append(f"{int(v):,}".replace(",", " "))
            else:
                cel.append(str(v))
        lignes.append("| " + " | ".join(cel) + " |")
    return "\n".join(lignes)


def preparer(nat0: pd.DataFrame) -> pd.DataFrame:
    """Tableau K2 (colonne `prenom` = libellé K2) avec `famille` = libellé K3."""
    nat = fusionner(nat0, libelles(nat0, cle_k2), ["sexe", "annee"])
    lib3 = libelles(nat, cle_k3)
    return nat.assign(famille=nat["prenom"].map(lib3))


def stats_familles(nat: pd.DataFrame, plancher: int = 0) -> pd.DataFrame:
    """Une ligne par (sexe, annee, famille) : T, dominante, Σv², nombre d'orthographes.

    `plancher` ignore les orthographes sous cet effectif (test de sensibilité au seuil de diffusion).
    """
    d = nat[nat["valeur"] >= plancher]
    d = d.assign(v2=d["valeur"].astype("float64") ** 2)
    g = d.groupby(["sexe", "annee", "famille"], sort=False).agg(
        T=("valeur", "sum"), dom=("valeur", "max"), s2=("v2", "sum"), n=("prenom", "size")).reset_index()
    g["neff"] = g["T"].astype("float64") ** 2 / g["s2"]   # 1 / Σ p²
    return g


def synthese(f: pd.DataFrame) -> pd.DataFrame:
    """Par (sexe, annee) : N2, N3, hors dominante (%), nombre effectif pondéré, orthographes par famille."""
    f = f.assign(pond=f["neff"] * f["T"])
    g = f.groupby(["sexe", "annee"]).agg(
        N3=("famille", "size"), N2=("n", "sum"), T=("T", "sum"), dom=("dom", "sum"), pond=("pond", "sum"),
        multi=("n", lambda s: int((s > 1).sum()))).reset_index()
    g["hors_dom"] = 100 * (1 - g["dom"] / g["T"])
    g["neff_pond"] = g["pond"] / g["T"]
    g["par_famille"] = g["N2"] / g["N3"]
    g["extra"] = g["N2"] - g["N3"]
    return g


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("parquet", type=Path)
    args = ap.parse_args()
    nat0, _ = lire_parquet(args.parquet)
    n0 = nat0.groupby(["sexe", "annee"]).size().rename("N0")
    nat = preparer(nat0)
    s = synthese(stats_familles(nat)).merge(n0.reset_index(), on=["sexe", "annee"])
    print("# Vue globale : les orthographes (sortie de `pipeline/explo/global_graphies.py`)\n")
    print(f"{len(nat0)} lignes nationales ; {nat['prenom'].nunique()} orthographes K2, "
          f"{nat['famille'].nunique()} familles K3.\n")

    for x in ("1", "2"):
        t = s[(s["sexe"] == x) & s["annee"].isin(ANNEES_REPERES)]
        print(f"## A. Nombre de prénoms, trois niveaux — {SEXE[x]}\n")
        print("`N0` = graphies brutes de l'Insee, `N2` = orthographes (accents et ponctuation réunis), "
              "`N3` = familles K3. `N2 − N3` = orthographes « en plus » dans les familles.\n")
        print(md(t[["annee", "N0", "N2", "N3", "extra", "par_famille"]].rename(
            columns={"extra": "N2−N3", "par_famille": "N2/N3"}), "{:.2f}"))
        print()

    print("## B. Décomposition de la hausse de N (orthographes = N2)\n")
    print("`ΔN2 = ΔN3 + Δ(N2−N3)` : la hausse du nombre d'orthographes, partagée entre nouvelles familles "
          "(`ΔN3`) et nouvelles orthographes de familles qui existent déjà (`Δextra`).\n")
    for x in ("1", "2"):
        rows = []
        pts = [1950, 1975, 2000, 2012, 2025]
        for a, b in zip(pts[:-1], pts[1:]):
            u = s[(s["sexe"] == x) & (s["annee"] == a)].iloc[0]
            v = s[(s["sexe"] == x) & (s["annee"] == b)].iloc[0]
            d2, d3 = v["N2"] - u["N2"], v["N3"] - u["N3"]
            rows.append({"période": f"{a}-{b}", "ΔN2": int(d2), "ΔN3 (familles)": int(d3),
                         "Δextra (orthographes)": int(d2 - d3), "part orthographes (%)": 100 * (d2 - d3) / d2})
        print(f"### {SEXE[x]}\n")
        print(md(pd.DataFrame(rows)))
        print()

    print("## C. Part des naissances hors de l'orthographe dominante de sa famille (%)\n")
    print("Orthographe dominante = la plus donnée l'année même dans la famille K3 ; naissances arrondies.\n")
    c = s[s["annee"].isin(ANNEES_REPERES)].pivot(index="annee", columns="sexe", values="hors_dom")
    c.columns = [SEXE[x] for x in c.columns]
    print(md(c.reset_index()))
    print()

    print("## D. Nombre effectif d'orthographes (1 / Σp², pondéré par les naissances)\n")
    print("« Pour un bébé tiré au hasard, combien d'orthographes comptait le prénom (famille K3) ? » "
          "1 = une seule orthographe pratiquée.\n")
    d = s[s["annee"].isin(ANNEES_REPERES)].pivot(index="annee", columns="sexe", values="neff_pond")
    d.columns = [SEXE[x] for x in d.columns]
    print(md(d.reset_index(), "{:.3f}"))
    print()

    print("## E. Sensibilité au seuil : on ignore les orthographes sous 20 naissances\n")
    print("Si la hausse venait surtout d'orthographes de 3 à 15 naissances, elle disparaîtrait ici.\n")
    s20 = synthese(stats_familles(nat, 20))
    for x in ("1", "2"):
        t = s20[(s20["sexe"] == x) & s20["annee"].isin(ANNEES_REPERES)]
        print(f"### {SEXE[x]}\n")
        print(md(t[["annee", "N2", "N3", "extra", "hors_dom", "neff_pond"]].rename(
            columns={"extra": "N2−N3", "hors_dom": "hors dominante (%)", "neff_pond": "neff pondéré"}), "{:.2f}"))
        print()

    print("## F. Concentration : où se joue la dispersion en 2025 ?\n")
    f = stats_familles(nat)
    f25 = f[f["annee"] == 2025]
    for x in ("1", "2"):
        g = f25[f25["sexe"] == x]
        tot = g["T"].sum()
        hors = g["T"] - g["dom"]
        print(f"### {SEXE[x]}\n")
        print(f"{len(g)} familles, {int((g['n'] > 1).sum())} à plusieurs orthographes ; "
              f"{100 * hors.sum() / tot:.1f} % des naissances hors dominante ; "
              f"les 20 familles les plus dispersées (en naissances hors dominante) en portent "
              f"{100 * hors.nlargest(20).sum() / hors.sum():.0f} % ; les 100 plus : "
              f"{100 * hors.nlargest(100).sum() / hors.sum():.0f} %.\n")
        g = g[g["T"] >= 500].assign(hors=lambda t: 100 * (1 - t["dom"] / t["T"]))
        top = g.sort_values(["hors", "T"], ascending=[False, False]).head(12)
        dom = nat[(nat["annee"] == 2025) & (nat["sexe"] == x)].sort_values("valeur", ascending=False)
        ortho = dom.groupby("famille")["prenom"].apply(lambda s: ", ".join(s.head(4)))
        top = top.assign(orthographes=top["famille"].map(ortho))
        print(md(top[["famille", "T", "n", "hors", "neff", "orthographes"]].rename(
            columns={"T": "naissances", "n": "orthogr.", "hors": "hors dominante (%)", "neff": "n effectif"}), "{:.1f}"))
        print()

    print("## G. Accents 2010-2012 : N0, N2, N3 et dispersion autour de l'artefact (garçons)\n")
    t = s[s["annee"].between(2007, 2014) & (s["sexe"] == "1")]
    print(md(t[["annee", "N0", "N2", "N3", "hors_dom"]], "{:.2f}"))


if __name__ == "__main__":
    main()
