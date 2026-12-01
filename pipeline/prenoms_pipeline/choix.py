"""Catalogue de la vue Idées (cycle Aide au choix, docs/CHOIX.md §2 et §4).

Un fichier par sexe, `choix/{sexe}.json`, sur les **familles K3** France
entière (« se prononce pareil ») : toutes celles présentes la dernière année
ou d'au moins PLANCHER_CATALOGUE naissances une année. Le navigateur y filtre
et y calcule la ressemblance « même histoire » ; le pipeline précalcule ce qui
demande toute la série ou les départements.

Pour un sexe, `M` = log10(popularité F2 en familles K3), une année absente
reçoit l'effectif fictif EFFECTIF_ABSENT (comme `jumeaux.matrice_log`) :

- `W` : moyenne de `M` par fenêtre de PAS ans, la dernière finissant la dernière
  année (1901-1905 … 2021-2025 pour l'édition 2025), stockée `round(10 × W)` ;
- tendance : `t = moyenne(M, 3 dernières années) − moyenne(M, 3 années cinq ans
  plus tôt)`, stockée `round(100 × t)`, `null` sous PLANCHER_TENDANCE naissances ;
- profils, sur `D` = moyenne de `M` par décennie civile (la dernière est partielle) :
  `i` intemporel, `r` revenu, `n` nouveau (définitions dans `profils`), `d` en décollage
  (`decollage`, cycle Carte d'identité) ;
- décennies : masque de bits, bit k = famille dans le top TOP_DECENNIE (naissances
  cumulées) de la décennie 1900 + 10k ;
- département typique : celui où la famille est la plus sur-représentée depuis
  ANNEE_DPT, `q = (v_dpt / v_france) / (T_dpt / T_france)` par sexe, si `q ≥ Q_MIN`
  et au moins V_DPT_MIN naissances de la famille dans le département.
"""

import numpy as np
import pandas as pd

from .jumeaux import matrice_log

PLANCHER_CATALOGUE = 20
PLANCHER_TENDANCE = 20
PAS = 5
TOP_DECENNIE = 100
ANNEE_DPT = 1990
Q_MIN = 3.0
V_DPT_MIN = 50
ANNEE_NOUVEAU = 1990
DECOLLAGE = 2.0
DECOLLAGE_MIN, DECOLLAGE_MAX = 50, 999
DECOLLAGE_AVANT = 10


def fenetres(M: np.ndarray, annees_: list[int]) -> tuple[int, np.ndarray]:
    """(première année de la première fenêtre, W) : fenêtres de PAS ans, la dernière finissant en annees_[-1]."""
    nb = (len(annees_) // PAS) * PAS
    W = M[:, -nb:].reshape(len(M), nb // PAS, PAS).mean(axis=2)
    return annees_[-nb], W


def decennies(X: np.ndarray, annees_: list[int], agg) -> tuple[list[int], np.ndarray]:
    """(débuts de décennie, X agrégé par décennie civile avec `agg` = np.mean ou np.sum)."""
    a = np.array(annees_)
    debuts = sorted({int(y) // 10 * 10 for y in a})
    return debuts, np.stack([agg(X[:, (a // 10 * 10) == d], axis=1) for d in debuts], axis=1)


def profils(M: np.ndarray, V: np.ndarray, W: np.ndarray, annees_: list[int]) -> list[str]:
    """Une chaîne de lettres par famille (docs/CHOIX.md §2, questions 5 à 7), familles de ≥ 20 naissances la dernière année.

    - `i` intemporel : `min(D) ≥ −0,5` et `max(D) − min(D) ≤ 1,3` (jamais moins d'un tiers du prénom moyen
      d'une décennie, jamais plus d'un facteur 20 entre deux décennies) ;
    - `r` revenu : au-dessus du prénom moyen dans une décennie d'avant 1950 (`D ≥ 0`) et dans la dernière
      fenêtre, et au moins 10 fois moins donné au creux des décennies 1960-1990 que ces deux sommets ;
    - `n` nouveau : jamais PLANCHER_CATALOGUE naissances une année avant ANNEE_NOUVEAU.
    """
    debuts, D = decennies(M, annees_, np.mean)
    d = np.array(debuts)
    ok = V[:, -1] >= PLANCHER_TENDANCE
    intemporel = ok & (D.min(axis=1) >= -0.5) & (D.max(axis=1) - D.min(axis=1) <= 1.3)
    avant = D[:, d < 1950].max(axis=1, initial=-np.inf)          # période absente : pas de « revenu »
    creux = D[:, (d >= 1960) & (d < 2000)].min(axis=1, initial=np.inf)
    maintenant = W[:, -1]
    revenu = ok & (avant >= 0) & (maintenant >= 0) & (avant - creux >= 1) & (maintenant - creux >= 1)
    a = np.array(annees_)
    nouveau = ok & (V[:, a < ANNEE_NOUVEAU].max(axis=1, initial=0) < PLANCHER_CATALOGUE)
    return ["".join(c for c, m in (("i", intemporel[k]), ("r", revenu[k]), ("n", nouveau[k])) if m)
            for k in range(len(M))]


def surrepresentation(dpt: pd.DataFrame, libelle_k3: dict[str, str]) -> pd.DataFrame:
    """Par (sexe, famille K3, dpt) depuis ANNEE_DPT : `v` naissances, `q` = (v_dpt / v_france) / (T_dpt / T_france)."""
    d = dpt[dpt["annee"] >= ANNEE_DPT]
    d = d.assign(famille=d["prenom"].map(libelle_k3).fillna(d["prenom"]))
    f = d.groupby(["sexe", "famille", "dpt"])["valeur"].sum().rename("v").reset_index()
    f = f.merge(d.groupby(["sexe", "famille"])["valeur"].sum().rename("vn").reset_index(), on=["sexe", "famille"])
    f = f.merge(d.groupby(["sexe", "dpt"])["valeur"].sum().rename("td").reset_index(), on=["sexe", "dpt"])
    f = f.merge(d.groupby("sexe")["valeur"].sum().rename("tn").reset_index(), on="sexe")
    f["q"] = (f["v"] / f["vn"]) / (f["td"] / f["tn"])
    return f


def departements_typiques(dpt: pd.DataFrame, libelle_k3: dict[str, str]) -> dict[tuple[str, str], str]:
    """{(sexe, clé K3): code du département typique} (docs/CHOIX.md §2, question 10) ; `dpt` = familles K2."""
    f = surrepresentation(dpt, libelle_k3)
    f = f[f["v"] >= V_DPT_MIN].sort_values(["sexe", "famille", "q", "dpt"], ascending=[True, True, False, True],
                                          kind="stable").drop_duplicates(["sexe", "famille"])
    f = f[f["q"] >= Q_MIN]
    return {(x, fam): code for x, fam, code in zip(f["sexe"], f["famille"], f["dpt"])}


def decollage(V: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Profil `d`, « en décollage » (cycle Carte d'identité, docs/CARTE.md §2) : popularité 2023-2025 au moins
    DECOLLAGE fois celle de 2018-2020 (`t` = écart log10 de la tendance), entre DECOLLAGE_MIN et
    DECOLLAGE_MAX naissances la dernière année, au moins DECOLLAGE_AVANT par an en moyenne cinq ans plus
    tôt (un nouveau-venu n'a pas de décollage à mesurer)."""
    v = V[:, -1]
    return (t >= np.log10(DECOLLAGE)) & (v >= DECOLLAGE_MIN) & (v <= DECOLLAGE_MAX) \
        & (V[:, -8:-5].mean(axis=1) >= DECOLLAGE_AVANT)


def construire_choix(k3: pd.DataFrame, dpt: pd.DataFrame, libelle_k3: dict[str, str],
                     noms: dict[tuple[str, str], str], annees_: list[int],
                     nb: dict[tuple[str, str], int] | None = None) -> dict[str, dict]:
    """{sexe: {"debut", "pas", "lignes": [[clé, v, tendance, profils, décennies, dpt, nb, W(, nom)], …]}}.

    `k3` : familles K3 nationales avec indice (F2) ; `dpt` : familles K2 départementales ; `noms` : nom
    de chaque famille par sexe (`graphies.noms_par_sexe`), ajouté en 9ᵉ élément s'il diffère de la clé ;
    `nb` : nombre d'orthographes de la famille chez ce sexe (`build.nombre_orthographes`), 1 par défaut.
    Lignes triées par naissances de la dernière année décroissantes, puis clé.
    """
    typiques = departements_typiques(dpt, libelle_k3)
    out: dict[str, dict] = {}
    for x, d in k3.groupby("sexe", sort=True):
        cles, M = matrice_log(d, annees_)
        V = d.pivot_table(index="prenom", columns="annee", values="valeur", aggfunc="first") \
            .reindex(index=cles, columns=annees_).fillna(0).to_numpy()
        debut, W = fenetres(M, annees_)
        v = V[:, -1]
        catalogue = (v > 0) | (V.max(axis=1) >= PLANCHER_CATALOGUE)
        t = M[:, -3:].mean(axis=1) - M[:, -8:-5].mean(axis=1)
        prof = profils(M, V, W, annees_)
        prof = [p + "d" if dec else p for p, dec in zip(prof, decollage(V, t))]
        debuts, S = decennies(V, annees_, np.sum)
        rang = (-S).argsort(axis=0, kind="stable").argsort(axis=0, kind="stable") + 1
        bits = ((rang <= TOP_DECENNIE) * (1 << ((np.array(debuts) - 1900) // 10))).sum(axis=1)
        Wq = np.round(W * 10).astype(int)
        lignes = []
        for k in np.flatnonzero(catalogue):
            cle = cles[k]
            ligne = [cle, int(v[k]), int(round(100 * t[k])) if v[k] >= PLANCHER_TENDANCE else None, prof[k],
                     int(bits[k]), typiques.get((x, cle), ""), (nb or {}).get((x, cle), 1), Wq[k].tolist()]
            nom = noms.get((x, cle), cle)
            if nom != cle:
                ligne.append(nom)
            lignes.append(ligne)
        lignes.sort(key=lambda l: (-l[1], l[0]))
        out[x] = {"debut": debut, "pas": PAS, "lignes": lignes}
    return out
