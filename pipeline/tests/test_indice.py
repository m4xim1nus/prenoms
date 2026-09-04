import pandas as pd

from prenoms_pipeline.indice import ajouter_indice


def test_formule_nat(mini_nat):
    d = ajouter_indice(mini_nat, ["sexe", "annee"]).set_index(["prenom", "sexe", "annee"])["indice"]
    # garçons 2024 : T = 125, N = 3 → moyenne 41,67 ; GABRIEL = 100 / 41,67 = 2,4
    assert d[("GABRIEL", "1", 2024)] == 2.4
    assert d[("LÉA", "1", 2024)] == 0.12
    # garçons 2025 : T = 135, N = 2 → GABRIEL = 120 / 67,5 = 1,78 (arrondi 2 décimales)
    assert d[("GABRIEL", "1", 2025)] == 1.78
    # filles 2025 : T = 80, N = 2 → LÉA = 1,25
    assert d[("LÉA", "2", 2025)] == 1.25


def test_par_zone(mini_dpt):
    """T et N sont ceux de la zone : GABRIEL 2025 vaut 1 à Paris (seul prénom) et à Mayotte."""
    d = ajouter_indice(mini_dpt, ["sexe", "annee", "dpt"]).set_index(["prenom", "sexe", "annee", "dpt"])["indice"]
    assert d[("GABRIEL", "1", 2025, "75")] == 1.0
    assert d[("GABRIEL", "1", 2025, "976")] == 1.0
    assert d[("GABRIEL", "1", 2024, "75")] == 1.71  # 30 / (35 / 2)


def test_ne_modifie_pas_l_entree(mini_nat):
    avant = mini_nat.copy()
    ajouter_indice(mini_nat, ["sexe", "annee"])
    pd.testing.assert_frame_equal(mini_nat, avant)
