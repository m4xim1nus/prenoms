import pytest

from prenoms_pipeline.normalise import lettre_index, normaliser


@pytest.mark.parametrize("prenom, attendu", [
    ("LÉA", "lea"), ("LEA", "lea"), ("LÉÀ", "lea"), ("JEAN-PIERRE", "jean-pierre"),
    ("RAPHAËL", "raphael"), ("ÜMMÜ", "ummu"), ("D'ARCY", "d'arcy"), ("NA", "na"),
])
def test_normaliser(prenom, attendu):
    assert normaliser(prenom) == attendu


@pytest.mark.parametrize("prenom, lettre", [
    ("LÉA", "l"), ("ÉLISE", "e"), ("ÜMMÜ", "u"), ("A'LIA", "a"), ("'AISHA", "_"), ("", "_"),
])
def test_lettre_index(prenom, lettre):
    assert lettre_index(prenom) == lettre
