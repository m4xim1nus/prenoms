"""Prénoms jumeaux : deux listes de voisins par couple (prénom, sexe), France entière (docs/JUMEAUX.md).

Conventions du banc d'essai (docs/JUMEAUX.md §1), pour un sexe : `M` =
log10(indice) par année ; une année absente (« moins de 3 ») reçoit
l'effectif fictif EFFECTIF_ABSENT, soit log10(EFFECTIF_ABSENT / (T / N)) avec
T / N la moyenne par prénom de l'année. Deux notions, décidées le
06/09/2026 :

- « courbe » : distance brute sqrt(mean((M_p − M_q)²)), les voisins qui ont
  été donnés à peu près autant, chaque année ;
- « rythme » : corrélation de Pearson entre M_p et M_q, les voisins qui
  montent et descendent en même temps, quel que soit leur niveau.

Même sexe seulement, NB_VOISINS par liste, noms seuls dans l'ordre. Toutes
paires par blocs en float32, puis rescore exact en float64 des CANDIDATS
meilleurs et tri par (score, prénom) : la sortie ne dépend pas du BLAS.
"""

import numpy as np
import pandas as pd

from .hashing import nom_seau, seau

NB_VOISINS = 10
EFFECTIF_ABSENT = 2
CANDIDATS = 15
LISTES = ("courbe", "rythme")
BLOC = 512


def matrice_log(df: pd.DataFrame, annees_: list[int]) -> tuple[list[str], np.ndarray]:
    """Pour un sexe : (prénoms triés, M) avec M[i, t] = log10(indice) et le plancher aux années absentes."""
    moy = df.groupby("annee")["valeur"].agg(["sum", "size"])
    moy = (moy["sum"] / moy["size"]).reindex(annees_)
    plancher = np.log10(EFFECTIF_ABSENT / moy.values)
    piv = df.pivot_table(index="prenom", columns="annee", values="indice", aggfunc="first")
    piv = piv.reindex(columns=annees_).sort_index()
    M = np.log10(piv.values.astype(np.float64))
    M = np.where(np.isnan(M), plancher[None, :], M)
    return list(piv.index), M


def _meilleurs(scores: np.ndarray, noms: list[str], candidats: np.ndarray, n: int) -> list[str]:
    """Les n premiers candidats par (score croissant, prénom)."""
    ordre = sorted(zip(scores.tolist(), (noms[j] for j in candidats)))[:n]
    return [p for _, p in ordre]


def voisins(noms: list[str], M: np.ndarray, n: int = NB_VOISINS) -> dict[str, dict[str, list[str]]]:
    """{prenom: {"courbe": [...], "rythme": [...]}} ; listes de n prénoms au plus, soi-même exclu."""
    nb = len(noms)
    if nb < 2:
        return {p: {l: [] for l in LISTES} for p in noms}
    k = min(CANDIDATS, nb - 1)
    F = M.astype(np.float32)
    sq = (F ** 2).sum(axis=1)
    Mc = M - M.mean(axis=1, keepdims=True)
    norme = np.sqrt((Mc ** 2).sum(axis=1))
    U = np.divide(Mc, norme[:, None], out=np.zeros_like(Mc), where=norme[:, None] > 0).astype(np.float32)
    out: dict[str, dict[str, list[str]]] = {}
    for deb in range(0, nb, BLOC):
        fin = min(deb + BLOC, nb)
        lig = np.arange(deb, fin)
        d2 = sq[None, :] + sq[deb:fin][:, None] - 2 * F[deb:fin] @ F.T
        d2[lig - deb, lig] = np.inf
        cand_d = np.argpartition(d2, k - 1, axis=1)[:, :k]
        c = U[deb:fin] @ U.T
        c[lig - deb, lig] = -np.inf
        cand_c = np.argpartition(-c, k - 1, axis=1)[:, :k]
        for r, i in enumerate(lig):
            cd = cand_d[r]
            dist = np.sqrt(((M[cd] - M[i]) ** 2).mean(axis=1))
            cc = cand_c[r]
            corr = (Mc[cc] @ Mc[i]) / np.maximum(norme[cc] * norme[i], 1e-300)
            corr = np.where(norme[cc] * norme[i] > 0, corr, 0.0)
            out[noms[i]] = {"courbe": _meilleurs(dist, noms, cd, n),
                            "rythme": _meilleurs(-corr, noms, cc, n)}
    return out


def construire_jumeaux(df: pd.DataFrame, n_seaux: int, annees_: list[int]) -> dict[str, dict]:
    """{nom_seau: {prenom: {sexe: {"courbe": [...], "rythme": [...]}}}} ; tous les seaux existent."""
    out: dict[str, dict] = {nom_seau(i, n_seaux): {} for i in range(n_seaux)}
    for x, d in df.groupby("sexe", sort=True):
        noms, M = matrice_log(d, annees_)
        for p, listes in voisins(noms, M).items():
            out[nom_seau(seau(p, n_seaux), n_seaux)].setdefault(p, {})[x] = listes
    return out
