#!/usr/bin/env python3
"""Banc d'essai des définitions candidates de l'indice de popularité.

Exploration de la phase 1 (septembre 2026), PAS le pipeline : ce script
imprime, en Markdown, les tableaux de `docs/INDICE.md` à partir du fichier
national de l'édition 2025 du fichier des prénoms Insee. Le pipeline de la
phase 3 reprend la formule retenue, pas ce fichier.

Usage :
    python3 pipeline/explo/indice_candidats.py NAT_CSV [--dpt DPT_CSV] [--dpt2022 CSV_2022]

    NAT_CSV   : prenoms-2025-nat.csv (colonnes sexe;prenom;periode;valeur;rang)
    --dpt     : prenoms-2025-dpt.csv, pour comparer N national et N départemental
    --dpt2022 : dpt2022.csv (édition 2022), pour mesurer le poids de l'estimation
                des prénoms rares dans l'ancien dénominateur
    --t35     : T35.csv (Insee, « Naissances vivantes et enfants sans vie selon
                le sexe », séries longues), pour la couverture du fichier des
                prénoms par rapport à l'état civil

Notations (pour un sexe, une année, une zone) :
    n(p)  effectif arrondi du prénom p dans le fichier
    T     somme des effectifs du fichier
    N     nombre de prénoms distincts diffusés (donc donnés au moins 3 fois)
    part  n(p) / T
"""

import argparse

import numpy as np
import pandas as pd

ANNEES = [1900, 1920, 1946, 1950, 1975, 2000, 2010, 2022, 2025]
TEMOINS = [
    ("MARIE", 2), ("JEAN", 1), ("MARTINE", 2), ("NATHALIE", 2), ("LOUISE", 2),
    ("GABRIEL", 1), ("SUZANNE", 2), ("CAMILLE", 2), ("CAMILLE", 1), ("PIERRE", 1),
]
SEXE = {1: "garçons", 2: "filles"}


def md_table(df, floatfmt="{:.2f}"):
    """Rend un DataFrame en tableau Markdown (pas de dépendance à tabulate)."""
    cols = list(df.columns)
    lines = ["| " + " | ".join(str(c) for c in cols) + " |",
             "|" + "|".join("---" for _ in cols) + "|"]
    for _, row in df.iterrows():
        cells = []
        for c in cols:
            v = row[c]
            if isinstance(v, (float, np.floating)):
                cells.append(f"{int(v)}" if float(v).is_integer() else floatfmt.format(v))
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def agregats(df):
    """Par (sexe, periode) : T, N, Σpart², nombre effectif de prénoms, part du n°1."""
    def f(x):
        p = x / x.sum()
        return pd.Series({
            "total": int(x.sum()),
            "N": int(len(x)),
            "somme_part2": float((p ** 2).sum()),
            "N_eff": float(1 / (p ** 2).sum()),
            "part_n1": float(p.max()),
        })
    return df.groupby(["sexe", "periode"])["valeur"].apply(f).unstack().reset_index()


def indices(df, agg):
    """Ajoute à chaque ligne les trois indices candidats."""
    d = df.merge(agg, on=["sexe", "periode"])
    d["part"] = d["valeur"] / d["total"]
    d["pour_10000"] = d["part"] * 10_000
    d["indice"] = d["part"] * d["N"]            # moyenne par prénom (retenu)
    d["simpson"] = d["part"] * d["N_eff"]       # nombre effectif de prénoms
    return d


def section_national(nat):
    agg = agregats(nat)
    print("## A. Agrégats nationaux par sexe et année\n")
    for s in (1, 2):
        t = agg[(agg.sexe == s) & agg.periode.isin(ANNEES)][["periode", "total", "N", "N_eff", "part_n1"]].copy()
        t["part_n1"] = (t["part_n1"] * 100).round(1)
        t["N_eff"] = t["N_eff"].round(0)
        t.columns = ["année", "T (naissances du fichier)", "N (prénoms diffusés)", "N effectif (Simpson)", "part du n°1 (%)"]
        print(f"### {SEXE[s].capitalize()}\n")
        print(md_table(t, "{:.1f}"))
        print()

    d = indices(nat, agg)
    print("## B. Le prénom n°1 de l'année selon chaque définition\n")
    top = d[(d.rang == 1) & d.periode.isin(ANNEES)].sort_values(["sexe", "periode"])
    for s in (1, 2):
        t = top[top.sexe == s][["periode", "prenom", "valeur", "pour_10000", "indice", "simpson"]].copy()
        t.columns = ["année", "prénom", "effectif", "pour 10 000", "moyenne par prénom", "Simpson"]
        print(f"### {SEXE[s].capitalize()}\n")
        print(md_table(t.round(1), "{:.1f}"))
        print()

    print("## C. Trajectoires de prénoms témoins\n")
    for nom, s in TEMOINS:
        t = d[(d.prenom == nom) & (d.sexe == s) & d.periode.isin(ANNEES)].sort_values("periode")
        t = t[["periode", "valeur", "rang", "pour_10000", "indice", "simpson"]].copy()
        t.columns = ["année", "effectif", "rang", "pour 10 000", "moyenne par prénom", "Simpson"]
        print(f"### {nom} ({SEXE[s]})\n")
        print(md_table(t.round(2)))
        print()
    return agg


def section_dpt(dpt, agg_nat, code="75", annee=2025):
    """Compare, pour un département, l'indice avec N départemental et avec N national."""
    print(f"## D. Département {code}, {annee} : N départemental contre N national\n")
    sub = dpt[(dpt.dpt == code) & (dpt.periode == annee)]
    agg_d = agregats(sub).rename(columns={"total": "total_dpt", "N": "N_dpt"})
    d = sub.merge(agg_d[["sexe", "periode", "total_dpt", "N_dpt"]], on=["sexe", "periode"])
    d = d.merge(agg_nat[["sexe", "periode", "N"]].rename(columns={"N": "N_nat"}), on=["sexe", "periode"])
    d["part_dpt"] = d["valeur"] / d["total_dpt"]
    d["indice_N_dpt"] = d["part_dpt"] * d["N_dpt"]
    d["indice_N_nat"] = d["part_dpt"] * d["N_nat"]
    for s in (1, 2):
        t = d[(d.sexe == s) & (d.rang <= 5)].sort_values("rang")
        t = t[["rang", "prenom", "valeur", "N_dpt", "N_nat", "indice_N_dpt", "indice_N_nat"]].copy()
        t.columns = ["rang", "prénom", "effectif", "N dpt", "N national", "indice (N dpt)", "indice (N national)"]
        print(f"### {SEXE[s].capitalize()}\n")
        print(md_table(t.round(1), "{:.1f}"))
        print()


def section_2022(path):
    """Édition 2022 : poids de l'estimation des rares dans l'ancien dénominateur."""
    print("## E. Édition 2022 : ce que pesait l'estimation des prénoms rares\n")
    df = pd.read_csv(path, sep=";", dtype={"dpt": str, "annais": str}, low_memory=False)
    df = df[df.annais != "XXXX"].copy()
    df["annee"] = df.annais.astype(int)
    nat = df.groupby(["annee", "preusuel"], as_index=False)["nombre"].sum()
    rares = nat[nat.preusuel == "_PRENOMS_RARES"].set_index("annee")["nombre"]
    reg = nat[nat.preusuel != "_PRENOMS_RARES"]
    t = reg.groupby("annee")["nombre"].agg(nommes="sum", N_reel="count")
    t["rares"] = rares
    t["total_ancien"] = t.nommes + t.rares
    t["N_estime"] = (t.rares * 2 / 3)
    t["N_ancien"] = (t.N_reel + t.N_estime).astype(int)
    t["part_estimee_pct"] = (t.N_estime / t.N_ancien * 100).round(0)
    t["moyenne_ancienne"] = (t.total_ancien / t.N_ancien).round(1)
    t = t.loc[[a for a in ANNEES if a in t.index]].reset_index()
    t = t[["annee", "total_ancien", "N_reel", "rares", "N_ancien", "part_estimee_pct", "moyenne_ancienne"]]
    t.columns = ["année", "naissances (nommés + rares)", "prénoms nommés", "naissances rares", "N ancien (nommés + rares × 2/3)", "part estimée de N (%)", "moyenne par prénom (ancien indice)"]
    print(md_table(t, "{:.1f}"))
    print()


def section_t35(path, agg_nat):
    """Couverture : naissances du fichier des prénoms ÷ naissances vivantes de l'état civil.

    T35 : CHAMP2 = FM (métropole, depuis 1901) ou FR (France entière, depuis 1994) ;
    NAISS = VIV (vivantes) ; SEXE = 1, 2 ou E (ensemble). Le fichier des prénoms
    couvre la France entière (hors Mayotte avant 2012) : on prend FR quand il
    existe, FM sinon (la couverture avant 1994 est donc légèrement surestimée).
    """
    print("## F. Couverture du fichier des prénoms par rapport à l'état civil (T35)\n")
    t = pd.read_csv(path, sep=";", dtype=str)
    t = t[(t.NAISS == "VIV") & (t.SEXE.isin(["1", "2"])) & t.NBNAIS.str.isdigit()].copy()  # "nd" = non disponible
    t["annee"] = t.iloc[:, 2].astype(int)
    t["sexe"] = t.SEXE.astype(int)
    t["B"] = t.NBNAIS.astype(int)
    fr = t[t.CHAMP2 == "FR"][["annee", "sexe", "B"]]
    fm = t[(t.CHAMP2 == "FM") & ~t.annee.isin(fr.annee.unique())][["annee", "sexe", "B"]]
    ec = pd.concat([fm, fr]).rename(columns={"annee": "periode"})
    d = agg_nat[["sexe", "periode", "total"]].merge(ec, on=["sexe", "periode"])
    d["couverture_pct"] = (d.total / d.B * 100).round(0)
    for s in (1, 2):
        x = d[(d.sexe == s) & d.periode.isin(ANNEES)][["periode", "total", "B", "couverture_pct"]].copy()
        x.columns = ["année", "T (fichier des prénoms)", "naissances vivantes (état civil)", "couverture (%)"]
        print(f"### {SEXE[s].capitalize()}\n")
        print(md_table(x))
        print()
    both = d.groupby("periode")[["total", "B"]].sum()
    both["couverture_pct"] = (both.total / both.B * 100).round(0)
    print("### Les deux sexes, quelques repères\n")
    x = both.loc[[a for a in ANNEES if a in both.index]].reset_index()
    x.columns = ["année", "T (fichier des prénoms)", "naissances vivantes (état civil)", "couverture (%)"]
    print(md_table(x))
    print()
    mn = both.loc[1946:].couverture_pct
    print(f"Couverture minimale 1901-1945 : {both.loc[:1945].couverture_pct.min():.0f} % ; "
          f"1946-2024 : entre {mn.min():.0f} % et {mn.max():.0f} %.\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nat_csv")
    ap.add_argument("--dpt")
    ap.add_argument("--dpt2022")
    ap.add_argument("--t35")
    args = ap.parse_args()

    nat = pd.read_csv(args.nat_csv, sep=";", dtype={"prenom": str})
    agg = section_national(nat)
    if args.dpt:
        dpt = pd.read_csv(args.dpt, sep=";", dtype={"prenom": str, "dpt": str})
        section_dpt(dpt, agg)
    if args.dpt2022:
        section_2022(args.dpt2022)
    if args.t35:
        section_t35(args.t35, agg)


if __name__ == "__main__":
    main()
