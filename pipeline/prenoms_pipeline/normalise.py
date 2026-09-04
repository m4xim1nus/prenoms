"""Normalisation d'un prénom pour l'index d'autocomplétion et la recherche.

Même fonction dans le site (`normalise.ts`), testée sur les mêmes vecteurs :
NFD, suppression des marques diacritiques, minuscules (LÉA → lea).
"""

import unicodedata

LETTRES = "abcdefghijklmnopqrstuvwxyz"
LETTRE_AUTRE = "_"


def normaliser(prenom: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", prenom) if unicodedata.category(c) != "Mn"
    ).lower()


def lettre_index(prenom: str) -> str:
    """Première lettre normalisée (a…z), sinon `_`."""
    n = normaliser(prenom)
    return n[0] if n and n[0] in LETTRES else LETTRE_AUTRE
