"""Hachage des prénoms en seaux (crc32 de zlib sur le prénom UTF-8).

Vecteurs partagés avec le site (docs/SPEC.md §2) : LOUISE → 121853563
(seau national 7b, départemental 1b), LÉA → 2297774724 (84, 04),
JEAN-PIERRE → 1757628787 (73, 13), NA → 788005234 (72, 12).
"""

import zlib

SEAUX_NAT = 256
SEAUX_DPT = 32


def crc32(prenom: str) -> int:
    """crc32 non signé du prénom tel que l'Insee l'écrit (majuscules accentuées)."""
    return zlib.crc32(prenom.encode("utf-8"))


def seau(prenom: str, n: int) -> int:
    """Numéro de seau du prénom parmi n."""
    return crc32(prenom) % n


def nom_seau(i: int, n: int) -> str:
    """Nom de fichier du seau : deux chiffres hexadécimaux (00…ff pour 256, 00…1f pour 32)."""
    largeur = max(2, len(format(n - 1, "x")))
    return format(i, f"0{largeur}x")
