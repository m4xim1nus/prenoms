"""Prénoms jumeaux sur un jeu synthétique où les bonnes réponses se calculent à la main."""

import math

import numpy as np
import pandas as pd

from prenoms_pipeline.indice import ajouter_indice
from prenoms_pipeline.jumeaux import EFFECTIF_ABSENT, LISTES, construire_jumeaux, matrice_log, voisins

ANNEES = [2020, 2021, 2022, 2023]


def _jeu():
    """Filles : ALPHA et BETA identiques ; GAMMA = ALPHA × 3 ; DELTA en miroir ; garçons : ALPHA seul avec OMEGA.

    Les effectifs sont choisis pour que le rang soit cohérent avec la valeur.
    """
    lignes = []
    alpha = [10, 20, 40, 80]
    for a, v in zip(ANNEES, alpha):
        lignes += [("2", "ALPHA", a, v), ("2", "BETA", a, v), ("2", "GAMMA", a, v * 3),
                   ("2", "DELTA", a, alpha[-1 - ANNEES.index(a)])]
        lignes += [("1", "ALPHA", a, v), ("1", "OMEGA", a, 5)]
    df = pd.DataFrame(lignes, columns=["sexe", "prenom", "annee", "valeur"])
    df["rang"] = df.groupby(["sexe", "annee"])["valeur"].rank(ascending=False, method="min").astype(int)
    return ajouter_indice(df, ["sexe", "annee"])


def test_matrice_log_forme_et_plancher(mini_nat):
    d = ajouter_indice(mini_nat, ["sexe", "annee"])
    noms, M = matrice_log(d[d["sexe"] == "1"], [2024, 2025])
    assert noms == ["GABRIEL", "LÉA", "MAX"] and M.shape == (3, 2)
    assert M[2, 0] == math.log10(0.48)                       # MAX 2024 : log10 de l'indice
    assert M[2, 1] == math.log10(EFFECTIF_ABSENT / (135 / 2))  # MAX 2025 absent : effectif 2 sur T/N = 67,5
    assert not np.isnan(M).any()


def test_voisins_courbe_et_rythme():
    df = _jeu()
    noms, M = matrice_log(df[df["sexe"] == "2"], ANNEES)
    v = voisins(noms, M)
    assert set(v) == {"ALPHA", "BETA", "GAMMA", "DELTA"}
    assert v["ALPHA"]["courbe"] == ["BETA", "GAMMA", "DELTA"]   # distances 0, log10(3) = 0,48 et 0,67
    assert v["ALPHA"]["rythme"][:2] == ["BETA", "GAMMA"]        # corrélation 1 pour les deux (BETA par ordre alphabétique)
    assert v["ALPHA"]["rythme"][-1] == "DELTA"                  # corrélation −1
    assert v["GAMMA"]["rythme"][:2] == ["ALPHA", "BETA"]
    for p, listes in v.items():
        assert set(listes) == set(LISTES)
        for l in listes.values():
            assert p not in l and len(l) == len(set(l)) == 3


def test_voisins_scores_exacts():
    df = _jeu()
    noms, M = matrice_log(df[df["sexe"] == "2"], ANNEES)
    i, j = noms.index("ALPHA"), noms.index("GAMMA")
    # facteur 3 chaque année = log10(3) décade, à l'arrondi de l'indice (2 décimales) près
    assert math.isclose(math.sqrt(((M[i] - M[j]) ** 2).mean()), math.log10(3), abs_tol=0.01)
    a, b = M[i] - M[i].mean(), M[j] - M[j].mean()
    assert math.isclose(a @ b / math.sqrt((a @ a) * (b @ b)), 1.0, abs_tol=1e-4)
    k = noms.index("DELTA")                                             # miroir : 0,9 et 0,3 décade d'écart
    assert math.isclose(math.sqrt(((M[i] - M[k]) ** 2).mean()), math.sqrt(0.45), abs_tol=0.01)


def test_voisins_taille_et_cas_limites():
    noms = [f"P{i:02d}" for i in range(30)]
    rng = np.random.default_rng(0)
    M = rng.normal(size=(30, 6))
    v = voisins(noms, M, n=10)
    assert all(len(l["courbe"]) == 10 and len(l["rythme"]) == 10 for l in v.values())
    assert voisins(noms, M, n=10) == v                          # déterministe
    assert voisins(["SEUL"], M[:1]) == {"SEUL": {"courbe": [], "rythme": []}}
    plat = np.zeros((3, 6))                                     # lignes constantes : corrélation 0, pas de NaN
    v = voisins(["A", "B", "C"], plat)
    assert v["A"] == {"courbe": ["B", "C"], "rythme": ["B", "C"]}


def test_construire_jumeaux_meme_sexe_et_seaux():
    j = construire_jumeaux(_jeu(), 4, ANNEES)
    assert sorted(j) == ["00", "01", "02", "03"]
    tous = {p: x for obj in j.values() for p, x in obj.items()}
    assert set(tous) == {"ALPHA", "BETA", "GAMMA", "DELTA", "OMEGA"}
    assert sorted(tous["ALPHA"]) == ["1", "2"]
    assert tous["ALPHA"]["1"] == {"courbe": ["OMEGA"], "rythme": ["OMEGA"]}   # garçons : un seul autre prénom
    assert "OMEGA" not in tous["ALPHA"]["2"]["courbe"]                     # jamais un prénom de l'autre sexe
    assert list(tous["OMEGA"]) == ["1"]
