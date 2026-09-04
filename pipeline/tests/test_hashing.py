import pytest

from prenoms_pipeline.hashing import SEAUX_DPT, SEAUX_NAT, crc32, nom_seau, seau

VECTEURS = [  # docs/SPEC.md §2, partagés avec le site
    ("LOUISE", 121853563, "7b", "1b"),
    ("LÉA", 2297774724, "84", "04"),
    ("JEAN-PIERRE", 1757628787, "73", "13"),
    ("NA", 788005234, "72", "12"),
]


@pytest.mark.parametrize("prenom, crc, nat, dpt", VECTEURS)
def test_vecteurs(prenom, crc, nat, dpt):
    assert crc32(prenom) == crc
    assert nom_seau(seau(prenom, SEAUX_NAT), SEAUX_NAT) == nat
    assert nom_seau(seau(prenom, SEAUX_DPT), SEAUX_DPT) == dpt


def test_noms_de_seaux():
    assert [nom_seau(i, 256) for i in (0, 15, 255)] == ["00", "0f", "ff"]
    assert [nom_seau(i, 32) for i in (0, 31)] == ["00", "1f"]
    assert len({nom_seau(i, 256) for i in range(256)}) == 256
