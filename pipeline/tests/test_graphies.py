"""Familles de graphies (docs/GRAPHIES.md) : clés, libellés, fusion, popularité F2, fichiers K3."""

import pandas as pd
import pytest

from prenoms_pipeline.build import (
    ajouter_orthographes,
    construire_annees,
    construire_annees_k3,
    construire_graphies,
    construire_index,
    nombre_orthographes,
)
from prenoms_pipeline.graphies import cle_k2, cle_k3, familles, fusionner, libelles
from prenoms_pipeline.hashing import nom_seau, seau
from prenoms_pipeline.indice import ajouter_indice

COLONNES = ["sexe", "prenom", "annee", "valeur", "rang"]
ZONE = ["sexe", "annee"]


@pytest.mark.parametrize("prenom, k2, k3", [
    ("JÉRÔME", "jerome", "jerom"),
    ("JEROME", "jerome", "jerom"),
    ("LÉO-PAUL", "leopaul", "leopol"),
    ("ROSE LINE", "roseline", "roselin"),
    ("N'DEYE", "ndeye", "ndeie"),
    ("LÆTITIA", "lætitia", "lætitia"),        # æ gardé : la clé ne retire que tiret, espace, apostrophe
    ("MATTHÉO", "mattheo", "mateo"),
    ("MATHÉO", "matheo", "mateo"),
    ("KYLLIAN", "kyllian", "kilian"),
    ("CHLOÉ", "chloe", "kloe"),
    ("HUGO", "hugo", "ugo"),                   # h initial supprimé aussi (Max, 30/11/2026)
    ("HANNAH", "hannah", "ana"),
    ("ANNA", "anna", "ana"),
    ("AURÈLE", "aurele", "orel"),
    ("AUREL", "aurel", "orel"),
    ("OREL", "orel", "orel"),
    ("MICHAEL", "michael", "mikael"),
    ("MICKAËL", "mickael", "mikael"),
    ("RAPHAËL", "raphael", "rafael"),
    ("SASHA", "sasha", "sacha"),
    ("SACHA", "sacha", "sacha"),
    ("CHANEL", "chanel", "chanel"),           # « ch » chuintant gardé : ≠ CANNELLE (kanel)
    ("CANNELLE", "cannelle", "kanel"),
    ("ERICH", "erich", "erik"),
    ("MARCEAU", "marceau", "marceau"),          # « eau » ≠ « au » : ≠ MARCO (marko)
    ("MARCO", "marco", "marko"),
    ("AMÉDÉE", "amedee", "amede"),             # e final après d gardé : ≠ AHMED (amed)
    ("AHMED", "ahmed", "amed"),
    ("JOSÉ", "jose", "jose"),                  # ≠ JOSS
    ("TIMOTHÉE", "timothee", "timote"),
    ("TIMOTHÉ", "timothe", "timote"),
])
def test_cles(prenom, k2, k3):
    assert cle_k2(prenom) == k2 and cle_k3(prenom) == k3


def _df(lignes):
    return pd.DataFrame(lignes, columns=COLONNES)


@pytest.fixture
def mini():
    """CLÉMENT : forme sans accent dominante avant 2012 seulement ; MATHÉO/MATTÉO : deux familles K2, une K3 ;
    EMMA seule ; LÉA fille et garçon."""
    return _df([
        ("1", "CLEMENT", 2010, 100, 1), ("1", "CLÉMENT", 2010, 50, 2), ("1", "EMMA", 2010, 10, 3),
        ("1", "CLÉMENT", 2012, 60, 1), ("1", "CLEMENT", 2012, 20, 3), ("1", "MATHÉO", 2012, 25, 2),
        ("1", "MATTÉO", 2012, 15, 4), ("1", "MATHEO", 2012, 5, 5),
        ("2", "EMMA", 2010, 40, 1), ("2", "LÉA", 2010, 30, 2),
        ("2", "EMMA", 2012, 35, 1), ("2", "LEA", 2012, 10, 2), ("2", "LÉA", 2012, 5, 3),
        ("1", "LÉA", 2012, 5, 6),
    ])


def test_libelles(mini):
    lib = libelles(mini, cle_k2)
    assert lib["CLEMENT"] == lib["CLÉMENT"] == "CLÉMENT"   # dominante depuis 2012, pas sur toute la période
    assert lib["LEA"] == lib["LÉA"] == "LÉA"               # deux sexes confondus : 15 (LÉA) contre 10 (LEA)
    assert lib["MATHEO"] == lib["MATHÉO"] == "MATHÉO"
    assert lib["MATTÉO"] == "MATTÉO" and lib["EMMA"] == "EMMA"
    k3 = libelles(fusionner(mini, lib, ZONE), cle_k3)
    assert k3["MATTÉO"] == k3["MATHÉO"] == "MATHÉO"


def test_libelle_sans_naissance_recente():
    d = _df([("1", "JEROME", 1974, 100, 1), ("1", "JÉRÔME", 1974, 10, 2)])
    assert libelles(d, cle_k2)["JÉRÔME"] == "JEROME"      # repli : dominante sur toute la période


def test_fusion_somme_et_rang(mini):
    f = fusionner(mini, libelles(mini, cle_k2), ZONE)
    assert list(f.columns) == COLONNES
    g = f[(f["sexe"] == "1") & (f["annee"] == 2012)].sort_values("rang")
    assert g[["prenom", "valeur", "rang"]].values.tolist() == [
        ["CLÉMENT", 80, 1], ["MATHÉO", 30, 2], ["MATTÉO", 15, 3], ["LÉA", 5, 4]]
    g = f[(f["sexe"] == "1") & (f["annee"] == 2010)].sort_values("rang")
    assert g[["prenom", "valeur", "rang"]].values.tolist() == [["CLÉMENT", 150, 1], ["EMMA", 10, 2]]
    assert f["valeur"].sum() == mini["valeur"].sum()


def test_fusion_garde_le_rang_insee_sans_fusion():
    d = _df([("1", "A", 2025, 50, 1), ("1", "B", 2025, 50, 2), ("1", "C", 2025, 5, 3)])
    f = fusionner(d, libelles(d, cle_k2), ZONE)
    assert f.sort_values("rang")["prenom"].tolist() == ["A", "B", "C"]   # égalité tranchée par le rang Insee


def test_popularite_f2(mini):
    """Après fusion, le prénom moyen vaut 1 et N compte les familles (docs/GRAPHIES.md §I, C1)."""
    f = ajouter_indice(fusionner(mini, libelles(mini, cle_k2), ZONE), ZONE)
    s = f.groupby(ZONE).agg(somme=("indice", "sum"), n=("prenom", "size"))
    assert ((s["somme"] - s["n"]).abs() < 0.02).all()
    assert s.loc[("1", 2012), "n"] == 4                     # 5 graphies, 4 familles K2
    clement = f[(f["prenom"] == "CLÉMENT") & (f["annee"] == 2012)]["indice"].item()
    assert clement == round(80 * 4 / 130, 2)           # T = 130 garçons en 2012


def test_familles(mini):
    lib = libelles(mini, cle_k2)
    assert familles(mini, lib) == {"CLÉMENT": ["CLEMENT", "CLÉMENT"], "LÉA": ["LÉA", "LEA"],
                                   "MATHÉO": ["MATHÉO", "MATHEO"]}


def test_construire_graphies(mini):
    k2 = ajouter_indice(fusionner(mini, libelles(mini, cle_k2), ZONE), ZONE)
    out, membre_de, k3 = construire_graphies(k2, libelles(k2, cle_k3), 4, [2010, 2011, 2012])
    assert sorted(out) == ["00", "01", "02", "03"]
    assert membre_de == {"MATHÉO": "MATHÉO", "MATTÉO": "MATHÉO"}
    bloc = out[nom_seau(seau("MATHÉO", 4), 4)]["MATHÉO"]
    assert list(bloc) == ["1"]
    assert bloc["1"]["graphies"] == [["MATHÉO", [None, None, 30]], ["MATTÉO", [None, None, 15]]]
    v, r, i = bloc["1"]["serie"][2]
    assert (v, r) == (45, 2) and bloc["1"]["serie"][:2] == [None, None]
    assert i == round(45 * 3 / 130, 2)                    # N_K3 = 3 familles (CLÉMENT, MATHÉO, LÉA), T = 130
    idx = construire_index(k2, membre_de)
    assert ["MATTÉO", 15, 0, "MATHÉO"] in idx["m"] and ["EMMA", 10, 75] in idx["e"]


def test_construire_annees_k3(mini):
    k2 = ajouter_indice(fusionner(mini, libelles(mini, cle_k2), ZONE), ZONE)
    graphies, membre_de, k3 = construire_graphies(k2, libelles(k2, cle_k3), 4, [2010, 2011, 2012])
    nb = nombre_orthographes(graphies)
    out = construire_annees_k3(k3, nb)
    garcons = out[2012]["1"]
    assert [l[2] for l in garcons] == list(range(1, len(garcons) + 1))            # rang = position
    assert [l[1] for l in garcons] == sorted((l[1] for l in garcons), reverse=True)
    famille = next(l for l in garcons if l[0] == "MATHÉO")
    assert famille[1] == 45 and len(famille) == 5 and famille[4] == 2             # MATHÉO + MATTÉO
    assert all(len(l) == 4 for l in garcons if l[0] != "MATHÉO")                  # pas de 5ᵉ élément sans famille
    assert famille[3] == round(45 * 3 / 130, 2)                                   # N_K3 = 3, T = 130
    assert construire_annees_k3(k3, nb, 40)[2012]["1"] == [l for l in garcons if l[1] >= 40]
    # Fichiers séparés : chaque orthographe porte le nombre d'orthographes de sa famille, par sexe.
    separes = ajouter_orthographes(construire_annees(k2), nb, membre_de.get)[2012]["1"]
    assert {l[0]: l[4:] for l in separes if l[0] in ("MATHÉO", "MATTÉO", "CLÉMENT")} == {
        "MATHÉO": [2], "MATTÉO": [2], "CLÉMENT": []}
