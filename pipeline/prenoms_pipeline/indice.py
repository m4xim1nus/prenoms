"""Indice de popularité (docs/FONCTIONS.md §3).

indice = valeur / (T / N), avec T = somme des `valeur` et N = nombre de prénoms
diffusés, pour le sexe, l'année et la zone. Arrondi à 2 décimales.
Lecture : « 100 = cent fois le prénom moyen de l'année (de la zone) ».
"""

import pandas as pd

DECIMALES = 2


def ajouter_indice(df: pd.DataFrame, cles: list[str]) -> pd.DataFrame:
    """Ajoute la colonne `indice` ; `cles` = ["sexe", "annee"] ou ["sexe", "annee", "dpt"]."""
    g = df.groupby(cles, sort=False)["valeur"]
    T = g.transform("sum")
    N = g.transform("size")
    return df.assign(indice=(df["valeur"] / T * N).round(DECIMALES))
