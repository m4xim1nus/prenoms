from pathlib import Path

import pytest

from prenoms_pipeline.sources import SOURCES, annees, download, sha256_fichier


def test_sources_2025_epinglees():
    s = SOURCES[2025]
    assert set(s) == {"parquet", "t35"}
    for v in s.values():
        assert v["url"].startswith("https://www.insee.fr/") and len(v["sha256"]) == 64
        assert v["date_recuperation"]


def test_annees():
    a = annees(2025)
    assert a[0] == 1900 and a[-1] == 2025 and len(a) == 126


def test_download_refuse_une_somme_differente(tmp_path, monkeypatch):
    """Un fichier local dont le sha256 ne correspond pas est rejeté et supprimé."""
    local = tmp_path / "local"
    local.mkdir()
    (local / "prenoms-2025.parquet").write_bytes(b"pas le bon fichier")
    (local / "T35.csv").write_bytes(b"pas le bon fichier")
    raw = tmp_path / "raw"
    with pytest.raises(SystemExit, match="sha256 inattendu"):
        download(2025, raw, copie_depuis=local)
    assert not (raw / "prenoms-2025.parquet").exists()


def test_sha256(tmp_path):
    f = tmp_path / "x"
    f.write_bytes(b"abc")
    assert sha256_fichier(f) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
