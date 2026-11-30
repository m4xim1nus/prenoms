"""Catalogue de la vue Idées (docs/CHOIX.md) sur des jeux synthétiques où les réponses se calculent à la main."""

import numpy as np
import pandas as pd

from prenoms_pipeline.choix import (
    construire_choix,
    decennies,
    departements_typiques,
    fenetres,
    profils,
)
from prenoms_pipeline.graphies import noms_par_sexe
from prenoms_pipeline.indice import ajouter_indice

COLONNES = ["sexe", "prenom", "annee", "valeur", "rang"]


def _df(lignes, colonnes=COLONNES):
    df = pd.DataFrame(lignes, columns=colonnes[:4] + colonnes[5:])
    cles = ["sexe", "annee"] + (["dpt"] if "dpt" in df.columns else [])
    df["rang"] = df.groupby(cles)["valeur"].rank(ascending=False, method="first").astype(int)
    return df[colonnes]


def test_fenetres_finissent_la_derniere_annee():
    annees = list(range(1900, 1912))                       # 12 années : deux fenêtres de 5, 1902-1906 et 1907-1911
    M = np.arange(12, dtype=float)[None, :]
    debut, W = fenetres(M, annees)
    assert debut == 1902 and W.tolist() == [[4.0, 9.0]]


def test_decennies_civiles():
    annees = list(range(1908, 1913))                       # 1908-1909 puis 1910-1912
    X = np.array([[1.0, 3.0, 5.0, 7.0, 9.0]])
    assert decennies(X, annees, np.mean)[0] == [1900, 1910]
    assert decennies(X, annees, np.mean)[1].tolist() == [[2.0, 7.0]]
    assert decennies(X, annees, np.sum)[1].tolist() == [[4.0, 21.0]]


def test_profils():
    annees = list(range(1900, 2026))
    a = np.array(annees)
    dec = a // 10 * 10
    # M en log10 de la popularité, V en naissances, par décennie
    plat = np.zeros(126)                                    # toujours au niveau du prénom moyen : intemporel
    retour = np.where(dec < 1950, 0.5, np.where(dec < 2000, -1.0, 0.5))   # creux 1,5 sous les deux sommets
    retour_mou = np.where(dec < 1950, 0.5, np.where(dec < 2000, 0.0, 0.5))  # creux 0,5 : intemporel, pas revenu
    nouveau = np.where(a < 1995, -2.0, 1.0)
    M = np.stack([plat, retour, retour_mou, nouveau])
    V = np.full((4, 126), 100.0)
    V[3, a < 1995] = 0
    V[3, a < 1990] = 15                                      # jamais 20 avant 1990
    _, W = fenetres(M, annees)
    assert profils(M, V, W, annees) == ["i", "r", "i", "n"]
    V[:, -1] = 15                                            # sous 20 naissances la dernière année : aucun profil
    assert profils(M, V, W, annees) == ["", "", "", ""]


def test_departements_typiques():
    lignes = []
    for a in (1989, 1990):
        # 29 : 1 000 garçons dont 100 EWEN ; 75 : 9 000 garçons dont 20 EWEN ; LOUIS partout pareil
        lignes += [("1", "EWEN", a, 100, "29"), ("1", "LOUIS", a, 900, "29"),
                   ("1", "EWEN", a, 20, "75"), ("1", "LOUIS", a, 8980, "75")]
    dpt = _df(lignes, COLONNES + ["dpt"])
    t = departements_typiques(dpt, {})
    # 1990 seulement : q(EWEN, 29) = (100 / 120) / (1 000 / 10 000) = 8,3 ; LOUIS ≈ 1
    assert t == {("1", "EWEN"): "29"}
    dpt.loc[(dpt["prenom"] == "EWEN") & (dpt["dpt"] == "29"), "valeur"] = 40   # sous 50 naissances : écarté
    assert departements_typiques(dpt, {}) == {}


def test_noms_par_sexe():
    nat = _df([("1", "JEAN", 2012, 50), ("2", "JEANNE", 2012, 100), ("2", "JEAN", 2012, 5),
               ("1", "JEANNE", 2012, 5)])
    lib = {"JEAN": "JEANNE", "JEANNE": "JEANNE"}
    assert noms_par_sexe(nat, lib) == {("1", "JEANNE"): "JEAN", ("2", "JEANNE"): "JEANNE"}


def test_construire_choix():
    annees = list(range(2015, 2026))
    lignes = []
    for a in annees:
        lignes += [("1", "JEANNE", a, 100), ("1", "OSCAR", a, 50 if a < 2020 else 150),
                   ("1", "RARE", a, 5 if a == 2016 else 0), ("2", "JEANNE", a, 80)]
    nat = _df([l for l in lignes if l[3] > 0])
    k3 = ajouter_indice(nat, ["sexe", "annee"])
    dpt = _df([("1", "OSCAR", 2020, 60, "29")], COLONNES + ["dpt"])
    out = construire_choix(k3, dpt, {}, {("1", "JEANNE"): "JEAN"}, annees)
    g = out["1"]
    assert g["debut"] == 2016 and g["pas"] == 5
    cles = [l[0] for l in g["lignes"]]
    assert cles == ["OSCAR", "JEANNE"]                      # RARE : absent en 2025 et jamais 20
    oscar, jeanne = g["lignes"]
    assert oscar[1] == 150 and jeanne[1] == 100
    assert oscar[2] > 0 and jeanne[2] < 0                   # OSCAR monte, JEANNE baisse (en popularité)
    assert len(oscar[7]) == 2 and oscar[5] == "" and oscar[6] == 1 and jeanne[8:] == ["JEAN"]
    assert out["2"]["lignes"][0][:2] == ["JEANNE", 80] and len(out["2"]["lignes"][0]) == 8
