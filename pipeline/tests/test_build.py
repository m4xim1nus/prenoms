import json

from prenoms_pipeline.build import (construire_annees, construire_global, construire_global_k3, construire_index,
                                    construire_meta, construire_series)
from prenoms_pipeline.hashing import nom_seau, seau
from prenoms_pipeline.indice import ajouter_indice
from prenoms_pipeline.jumeaux import construire_jumeaux

ANNEES = [2024, 2025]


def _nat(mini_nat):
    return ajouter_indice(mini_nat, ["sexe", "annee"])


def test_series_forme(mini_nat):
    s = construire_series(_nat(mini_nat), 4, ANNEES)
    assert sorted(s) == ["00", "01", "02", "03"]  # tous les seaux existent, même vides
    for p in ("GABRIEL", "MAX", "LÉA", "NA"):
        assert p in s[nom_seau(seau(p, 4), 4)]
    gab = s[nom_seau(seau("GABRIEL", 4), 4)]["GABRIEL"]
    assert list(gab) == ["1"]                            # sexe absent → clé absente
    assert gab["1"] == [[100, 1, 2.4], [120, 1, 1.78]]   # [valeur, rang, indice] par année
    lea = s[nom_seau(seau("LÉA", 4), 4)]["LÉA"]
    assert list(lea) == ["1", "2"]


def test_series_absence_est_null(mini_nat):
    s = construire_series(_nat(mini_nat), 1, ANNEES)["00"]
    assert s["MAX"]["1"] == [[20, 2, 0.48], None]        # 2025 absent → null, jamais 0
    assert len(s["MAX"]["1"]) == len(ANNEES)
    texte = json.dumps(s, ensure_ascii=False, separators=(",", ":"))
    assert "null" in texte and ",0," not in texte and "[0," not in texte


def test_series_dpt_annees_manquantes(mini_dpt):
    d = ajouter_indice(mini_dpt, ["sexe", "annee", "dpt"])
    s = construire_series(d[d["dpt"] == "976"], 1, ANNEES)["00"]
    assert s["GABRIEL"]["1"] == [None, [10, 1, 1.0]]     # Mayotte : null avant sa première année


def test_annees(mini_nat):
    a = construire_annees(_nat(mini_nat))
    assert sorted(a) == ANNEES
    assert [l[0] for l in a[2024]["1"]] == ["GABRIEL", "MAX", "LÉA"]   # trié par rang
    assert a[2025]["2"] == [["LÉA", 50, 1, 1.25], ["NA", 30, 2, 0.75]]
    filtre = construire_annees(_nat(mini_nat), plancher=20)
    assert [l[0] for l in filtre[2024]["1"]] == ["GABRIEL", "MAX"]     # LÉA (5) écartée
    assert [l[0] for l in filtre[2025]["1"]] == ["GABRIEL"]


def test_index(mini_nat):
    i = construire_index(_nat(mini_nat))
    assert sorted(i) == ["g", "l", "m", "n"]
    assert i["l"] == [["LÉA", 20, 110]]                  # cumuls garçons, filles
    assert i["n"] == [["NA", 0, 40]]
    tous = [e for l in i.values() for e in l]
    assert {e[0] for e in tous} == {"GABRIEL", "MAX", "LÉA", "NA"}


def test_global(mini_nat):
    g = construire_global(_nat(mini_nat))
    assert g["1"] == [[2024, 125, 3], [2025, 135, 2]]
    assert g["2"] == [[2024, 70, 2], [2025, 80, 2]]


def test_global_k3(mini_nat):
    """Famille explicite (la clé K3 n'est pas en jeu) : GABRIEL et MAX réunis, LÉA seule."""
    nat = _nat(mini_nat)
    g = construire_global_k3(nat, {"MAX": "GABRIEL"})
    assert g["1"] == [[2024, 125, 2, 20], [2025, 135, 2, 0]]    # T, N_K3, naissances hors dominante (MAX absent en 2025)
    assert g["2"] == [[2024, 70, 2, 0], [2025, 80, 2, 0]]       # rien à réunir : H = 0, N inchangé
    n2 = {x: [l[2] for l in lignes] for x, lignes in construire_global(nat).items()}
    for x, lignes in g.items():
        assert all(l[2] <= n for l, n in zip(lignes, n2[x]))
        assert all(0 <= l[3] <= l[1] for l in lignes)


def test_jumeaux_forme(mini_nat):
    j = construire_jumeaux(_nat(mini_nat), 4, ANNEES)
    assert sorted(j) == ["00", "01", "02", "03"]                        # tous les seaux existent, même vides
    for p in ("GABRIEL", "MAX", "LÉA", "NA"):
        assert p in j[nom_seau(seau(p, 4), 4)]
    lea = j[nom_seau(seau("LÉA", 4), 4)]["LÉA"]
    assert list(lea) == ["1", "2"]
    assert set(lea["1"]) == {"courbe", "rythme"} and set(lea["1"]["courbe"]) == {"GABRIEL", "MAX"}
    assert lea["2"] == {"courbe": ["NA"], "rythme": ["NA"]}             # filles : NA seul autre prénom


def test_meta():
    m = construire_meta(2025)
    assert m["millesime"] == 2025 and m["annee_min"] == 1900 and m["annee_max"] == 2025
    assert len(m["departements"]) == 101 and m["departements"]["2A"] == "Corse-du-Sud"
    assert m["seaux"] == {"nat": 256, "dpt": 32}
    assert m["jumeaux"] == {"voisins": 10, "listes": ["courbe", "rythme"], "effectif_absent": 2}
    assert m["sources"]["parquet"]["sha256"].startswith("f78a41de")
    assert "Insee" in m["attribution"] and "2025" in m["attribution"]
