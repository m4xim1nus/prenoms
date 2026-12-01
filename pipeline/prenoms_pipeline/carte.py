"""Carte d'identité d'un prénom (cycle Carte d'identité, docs/CARTE.md §2).

Un fichier par sexe, `carte/{sexe}.json`, sur les **familles K3** France
entière d'au moins PLANCHER_CARTE naissances une année (sous ce plancher, un
pic ou une demi-vie ne disent rien) : une carte par famille,
lue par le panneau « Carte d'identité » des Courbes et par la vue Idées.

Pour un sexe, `P` = popularité F2 en familles K3 (0 si absent), `V` = naissances :

- **pic** : année du maximum de `P` lissée sur LISSAGE ans (moyenne mobile
  centrée, tronquée aux bords), naissances de cette année-là ;
- **montée / descente** : années entre le passage à la moitié du pic et le pic,
  avant et après ; `null` si la série ne passe pas sous la moitié (avant 1900 ou
  après la dernière année) ;
- **étiquette**, pour un pic d'au moins PLANCHER_ETIQUETTE naissances : `f` feu de
  paille si montée + descente ≤ FEU_DE_PAILLE ; `d` durable si la popularité reste
  au-dessus de la moitié du pic au moins DURABLE ans d'affilée (bornes du fichier
  comprises) ;
- **époques** : deux sommets de `P` lissée sur LISSAGE_EPOQUES ans, au-dessus du
  prénom moyen, séparés par un creux au moins CREUX fois plus bas que les deux :
  `[sommet, creux, sommet]` (JULES : 1900, 1976, 2013) ;
- **génération** : naissances depuis la première année, et années où leur cumul
  atteint le quart, la moitié, les trois quarts ;
- **départements** : jusqu'à NB_DPT départements où la famille est au moins Q_MIN
  fois plus donnée qu'en moyenne depuis ANNEE_DPT (`choix.departements_typiques`) ;
- **origine du mot** : la phrase de l'étymologie du Wiktionnaire, citée telle quelle (`origines.py`).

Le profil « en décollage » est dans `choix.decollage` (lettre `d` des profils d'Idées).
"""

import numpy as np
import pandas as pd

from . import choix

PLANCHER_CARTE = 20
LISSAGE = 5
LISSAGE_EPOQUES = 9
PLANCHER_ETIQUETTE = 100
FEU_DE_PAILLE = 15
DURABLE = 40
CREUX = 10
NB_DPT = 3


def lisser(X: np.ndarray, L: int) -> np.ndarray:
    """Moyenne mobile centrée sur L ans (L impair), fenêtre tronquée aux bords."""
    h = L // 2
    c = np.cumsum(np.pad(X.astype(float), ((0, 0), (1, 0))), axis=1)
    i = np.arange(X.shape[1])
    lo, hi = np.maximum(i - h, 0), np.minimum(i + h + 1, X.shape[1])
    return (c[:, hi] - c[:, lo]) / (hi - lo)


def demi_vies(Ps: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(indice du pic, dernier indice sous la moitié avant le pic ou −1, premier après ou n)."""
    n = Ps.shape[1]
    k = Ps.argmax(axis=1)
    m = Ps[np.arange(len(Ps)), k]
    sous = Ps < (m / 2)[:, None]
    idx = np.arange(n)[None, :]
    avant = np.where(sous & (idx < k[:, None]), idx, -1).max(axis=1)
    apres = np.where(sous & (idx > k[:, None]), idx, n).min(axis=1)
    return k, avant, apres


def epoques(P9: np.ndarray, facteur: float = CREUX, plancher: float = 1.0) -> list[tuple[int, int, int] | None]:
    """Pour chaque série lissée : (sommet gauche, creux, sommet droit) du creux le plus profond qui est au
    moins `facteur` fois plus bas que le maximum avant lui **et** que le maximum après lui, ces deux
    maxima au moins à `plancher` (le prénom moyen) ; None sinon."""
    g = np.maximum.accumulate(P9, axis=1)
    d = np.maximum.accumulate(P9[:, ::-1], axis=1)[:, ::-1]
    prof = np.minimum(g, d) / np.maximum(P9, 1e-9)
    ok = (g >= plancher) & (d >= plancher) & (prof >= facteur)
    out: list[tuple[int, int, int] | None] = []
    for r, o, p in zip(P9, ok, prof):
        if not o.any():
            out.append(None)
            continue
        t = int(np.where(o, p, 0).argmax())
        out.append((int(r[:t].argmax()), t, t + int(r[t:].argmax())))
    return out


def generation(V: np.ndarray, annees_: list[int]) -> np.ndarray:
    """[total, année du quart, de la moitié, des trois quarts] du cumul des naissances, par famille."""
    cum = V.cumsum(axis=1)
    tot = cum[:, -1:]
    a = np.array(annees_)
    qs = [a[(cum >= f * tot).argmax(axis=1)] for f in (0.25, 0.5, 0.75)]
    return np.stack([tot[:, 0]] + qs, axis=1).astype(int)


def departements(dpt: pd.DataFrame, libelle_k3: dict[str, str]) -> dict[tuple[str, str], list[list]]:
    """{(sexe, clé K3): [[code, q arrondi], …]} : jusqu'à NB_DPT départements, `q` décroissant."""
    f = choix.surrepresentation(dpt, libelle_k3)
    f = f[(f["v"] >= choix.V_DPT_MIN) & (f["q"] >= choix.Q_MIN)]
    f = f.sort_values(["sexe", "famille", "q", "dpt"], ascending=[True, True, False, True], kind="stable")
    out: dict[tuple[str, str], list[list]] = {}
    for x, fam, code, q in zip(f["sexe"], f["famille"], f["dpt"], f["q"]):
        l = out.setdefault((x, fam), [])
        if len(l) < NB_DPT:
            l.append([code, int(round(q))])
    return out


def construire_carte(k3: pd.DataFrame, dpt: pd.DataFrame, libelle_k3: dict[str, str],
                     noms: dict[tuple[str, str], str], annees_: list[int],
                     origines: dict[str, str], catalogue_choix: dict[str, dict]) -> dict[str, dict]:
    """{sexe: {"lignes": {clé: [pic, naissances au pic, montée, descente, étiquette, époques, génération,
    départements, origine, profils, tendance]}}} pour les familles d'au moins PLANCHER_CARTE
    naissances une année (toutes dans le catalogue d'Idées).

    `origines` : {prénom: citation de l'étymologie}, cherchée par le nom de la famille pour ce sexe, puis par sa clé ;
    `catalogue_choix` : sortie de `choix.construire_choix`, d'où viennent les profils (`i`, `r`, `n`, `d`) et
    la tendance de la ligne (la carte les montre sans charger le catalogue).
    """
    dpts = departements(dpt, libelle_k3)
    out: dict[str, dict] = {}
    for x, d in k3.groupby("sexe", sort=True):
        idees = {l[0]: l for l in catalogue_choix[x]["lignes"]}
        cles, V, P = matrices(d, annees_)
        catalogue = V.max(axis=1) >= PLANCHER_CARTE
        k, avant, apres = demi_vies(lisser(P, LISSAGE))
        n = len(annees_)
        montee = np.where(avant >= 0, k - avant, -1)
        descente = np.where(apres < n, apres - k, -1)
        vmax = V.max(axis=1)
        feu = (vmax >= PLANCHER_ETIQUETTE) & (montee > 0) & (descente > 0) & (montee + descente <= FEU_DE_PAILLE)
        durable = (vmax >= PLANCHER_ETIQUETTE) & (apres - avant - 1 >= DURABLE)
        ep = epoques(lisser(P, LISSAGE_EPOQUES))
        gen = generation(V, annees_)
        lignes = {}
        for i in np.flatnonzero(catalogue):
            cle = cles[i]
            nom = noms.get((x, cle), cle)
            lignes[cle] = [
                annees_[k[i]], int(V[i, k[i]]),
                int(montee[i]) if montee[i] > 0 else None, int(descente[i]) if descente[i] > 0 else None,
                "f" if feu[i] else "d" if durable[i] else "",
                [annees_[j] for j in ep[i]] if ep[i] else None,
                gen[i].tolist(),
                dpts.get((x, cle), []),
                origines.get(nom, origines.get(cle, "")),
                idees[cle][3], idees[cle][2],
            ]
        out[x] = {"lignes": lignes}
    return out


def matrices(d: pd.DataFrame, annees_: list[int]) -> tuple[list[str], np.ndarray, np.ndarray]:
    """Pour un sexe : (clés triées, naissances V, popularité P), 0 aux années absentes."""
    v = d.pivot_table(index="prenom", columns="annee", values="valeur", aggfunc="first")
    v = v.reindex(columns=annees_).sort_index()
    p = d.pivot_table(index="prenom", columns="annee", values="indice", aggfunc="first")
    p = p.reindex(index=v.index, columns=annees_)
    return list(v.index), v.fillna(0).to_numpy(), p.fillna(0).to_numpy()
