"""Lecture des sources : Parquet Insee (niveaux FRANCE et DEP) et T35.

Pièges : `periode` est une chaîne dans le Parquet ; le prénom `NA` existe
(pandas le lit comme valeur manquante si on le laisse faire) ; codes
département en chaînes ; T35 contient `nd` avant 1994 pour le champ FR.
"""

from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

COLONNES = ["sexe", "prenom", "annee", "valeur", "rang"]
T35_CHAMP = "FM"  # métropole, série continue 1901-2024 (décision de Max, 04/09/2026)


def lire_parquet(chemin: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Renvoie (nat, dpt) : colonnes sexe, prenom, annee, valeur, rang (+ dpt)."""
    t = pq.read_table(chemin)
    df = t.to_pandas(types_mapper=None)
    df["annee"] = df["periode"].astype(int)
    df["sexe"] = df["sexe"].astype(str)
    df["prenom"] = df["prenom"].astype(str)
    df["valeur"] = df["valeur"].astype("int64")
    df["rang"] = df["rang"].astype("int64")
    nat = df.loc[df["niveau_geographique"] == "FRANCE", COLONNES].reset_index(drop=True)
    dep = df.loc[df["niveau_geographique"] == "DEP"].copy()
    dep["dpt"] = dep["geographie"].astype(str)
    dpt = dep[COLONNES + ["dpt"]].reset_index(drop=True)
    return nat, dpt


def lire_t35(chemin: Path, champ: str = T35_CHAMP) -> pd.DataFrame:
    """Naissances vivantes par sexe et année : colonnes sexe ("1"/"2"), annee, naissances."""
    t = pd.read_csv(chemin, sep=";", dtype=str, keep_default_na=False)
    t = t[(t["CHAMP2"] == champ) & (t["NAISS"] == "VIV") & (t["SEXE"].isin(["1", "2"]))]
    t = t[t["NBNAIS"] != "nd"]
    return pd.DataFrame({
        "sexe": t["SEXE"].values,
        "annee": t["ANNEE_1901_2024"].astype(int).values,
        "naissances": t["NBNAIS"].astype(int).values,
    }).sort_values(["sexe", "annee"]).reset_index(drop=True)
