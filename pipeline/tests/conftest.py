"""Fixtures : mini-jeu synthétique (tests unitaires) et sortie réelle du pipeline (tests `donnees`)."""

import json
from pathlib import Path

import pandas as pd
import pytest

MILLESIME = 2025
SORTIE = Path(__file__).resolve().parents[2] / "site" / "static" / "data" / str(MILLESIME)
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def _df(lignes, colonnes):
    return pd.DataFrame(lignes, columns=colonnes)


@pytest.fixture
def mini_nat():
    """Deux années (2024, 2025), deux sexes ; MAX a un trou en 2025 ; LÉA existe pour les deux sexes.

    Valeurs multiples de 5, rang cohérent avec la valeur.
    """
    return _df([
        # sexe, prenom, annee, valeur, rang
        ("1", "GABRIEL", 2024, 100, 1), ("1", "MAX", 2024, 20, 2), ("1", "LÉA", 2024, 5, 3),
        ("1", "GABRIEL", 2025, 120, 1), ("1", "LÉA", 2025, 15, 2),
        ("2", "LÉA", 2024, 60, 1), ("2", "NA", 2024, 10, 2),
        ("2", "LÉA", 2025, 50, 1), ("2", "NA", 2025, 30, 2),
    ], ["sexe", "prenom", "annee", "valeur", "rang"])


@pytest.fixture
def mini_dpt():
    """Deux départements ; 976 n'a que 2025 (comme Mayotte, absente avant 2012)."""
    return _df([
        ("1", "GABRIEL", 2024, 30, 1, "75"), ("1", "MAX", 2024, 5, 2, "75"),
        ("1", "GABRIEL", 2025, 40, 1, "75"),
        ("2", "LÉA", 2024, 20, 1, "75"), ("2", "LÉA", 2025, 25, 1, "75"),
        ("1", "GABRIEL", 2025, 10, 1, "976"), ("2", "LÉA", 2025, 5, 1, "976"),
    ], ["sexe", "prenom", "annee", "valeur", "rang", "dpt"])


@pytest.fixture(scope="session")
def sortie():
    if not (SORTIE / "meta.json").exists():
        pytest.skip(f"sortie du pipeline absente : {SORTIE} (lancer `make data`)")
    return SORTIE


@pytest.fixture(scope="session")
def lire(sortie):
    cache = {}

    def _lire(rel):
        if rel not in cache:
            cache[rel] = json.loads((sortie / rel).read_text(encoding="utf-8"))
        return cache[rel]
    return _lire


@pytest.fixture(scope="session")
def meta(lire):
    return lire("meta.json")


@pytest.fixture(scope="session")
def parquet_brut():
    """(nat, dpt) relus depuis le Parquet tels que l'Insee les écrit, sans fusion ni indice."""
    from prenoms_pipeline.load import lire_parquet
    chemin = RAW / f"prenoms-{MILLESIME}.parquet"
    if not chemin.exists():
        pytest.skip(f"Parquet absent : {chemin}")
    return lire_parquet(chemin)


@pytest.fixture(scope="session")
def parquet(parquet_brut):
    """(nat, dpt) avec graphies fusionnées (K2) et indice, comme le pipeline ; pour comparer la sortie à la source."""
    from prenoms_pipeline.graphies import cle_k2, fusionner, libelles
    from prenoms_pipeline.indice import ajouter_indice
    nat, dpt = parquet_brut
    lib = libelles(nat, cle_k2)
    nat = fusionner(nat, lib, ["sexe", "annee"])
    dpt = fusionner(dpt, lib, ["sexe", "annee", "dpt"])
    return ajouter_indice(nat, ["sexe", "annee"]), ajouter_indice(dpt, ["sexe", "annee", "dpt"])
