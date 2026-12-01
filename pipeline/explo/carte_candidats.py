#!/usr/bin/env python3
"""Banc d'essai du cycle « Carte d'identité » (01/12/2026).

Exploration, PAS le pipeline : ce script imprime, en Markdown, les tableaux de
`docs/CARTE.md` à partir du Parquet de l'édition 2025 du fichier des prénoms
Insee (et, pour la section F, de l'instantané du Wiktionnaire
`pipeline/sources/origines.csv`, produit par `explo/origines_wiktionnaire.py`).

Usage :
    cd pipeline && uv run python explo/carte_candidats.py data/raw/prenoms-2025.parquet

Unité : la **famille K3** France entière, par sexe, nommée par sexe, comme le
catalogue de la vue Idées (docs/CHOIX.md §2) : la carte d'un prénom est celle
de sa famille d'orthographes « qui se prononcent pareil ».

Conventions (pour un sexe) :
    P      popularité F2 en familles K3 (valeur × N_K3 / T), 0 si absent
    Ps     P lissée : moyenne mobile centrée sur L ans (bords : fenêtre tronquée)
    V      naissances (effectifs arrondis à 5) ; catalogue = docs/CHOIX.md §2
"""

import argparse
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prenoms_pipeline.departements import DEPARTEMENTS  # noqa: E402
from prenoms_pipeline.graphies import cle_k2, cle_k3, fusionner, libelles, noms_par_sexe  # noqa: E402
from prenoms_pipeline.indice import ajouter_indice  # noqa: E402
from prenoms_pipeline.load import lire_parquet  # noqa: E402

ANNEES = list(range(1900, 2026))
A = np.array(ANNEES)
SEXE = {"1": "garçons", "2": "filles"}
TEMOINS = {"1": ["JEAN", "KEVIN", "NICOLAS", "THIERRY", "JULES", "LOUIS", "GABRIEL", "ENZO", "NOAH", "PAUL",
                 "DYLAN", "ELIO", "MOHAMED", "YANIS"],
           "2": ["MARIE", "NATHALIE", "LOUISE", "ALICE", "LÉA", "JADE", "EMMA", "CAMILLE", "MANON", "OCÉANE",
                 "AMBRE", "NOLWENN", "INÈS", "MIA"]}


def md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if isinstance(v, (float, np.floating)):
                cells.append("—" if np.isnan(v) else
                             f"{int(v)}" if float(v).is_integer() else f"{v:.2f}".rstrip("0").rstrip("."))
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def gz_ko(obj) -> float:
    return len(gzip.compress(json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode(), 9)) / 1000


def lisser(X: np.ndarray, L: int) -> np.ndarray:
    """Moyenne mobile centrée sur L ans (L impair), fenêtre tronquée aux bords."""
    if L <= 1:
        return X.astype(float)
    h = L // 2
    c = np.cumsum(np.pad(X.astype(float), ((0, 0), (1, 0))), axis=1)
    n = X.shape[1]
    i = np.arange(n)
    lo, hi = np.maximum(i - h, 0), np.minimum(i + h + 1, n)
    return (c[:, hi] - c[:, lo]) / (hi - lo)


def demi_vies(Ps: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(indice du pic, montée, descente) : années entre le passage à la moitié du pic et le pic.

    montée = pic − dernière année avant le pic où Ps < pic / 2 (NaN si jamais : déjà haut en 1900) ;
    descente = première année après le pic où Ps < pic / 2 − pic (NaN si jamais : encore au-dessus).
    """
    k = Ps.argmax(axis=1)
    m = Ps[np.arange(len(Ps)), k]
    sous = Ps < (m / 2)[:, None]
    n = Ps.shape[1]
    idx = np.arange(n)[None, :]
    avant = np.where(sous & (idx < k[:, None]), idx, -1).max(axis=1)
    apres = np.where(sous & (idx > k[:, None]), idx, n).min(axis=1)
    montee = np.where(avant >= 0, k - avant, np.nan)
    descente = np.where(apres < n, apres - k, np.nan)
    return k, montee, descente


class Sexe:
    def __init__(self, k3: pd.DataFrame, x: str, noms: dict, l3: dict):
        d = k3[k3["sexe"] == x]
        piv_v = d.pivot_table(index="prenom", columns="annee", values="valeur", aggfunc="first")
        piv_v = piv_v.reindex(columns=ANNEES).sort_index()
        piv_p = d.pivot_table(index="prenom", columns="annee", values="indice", aggfunc="first")
        piv_p = piv_p.reindex(index=piv_v.index, columns=ANNEES)
        self.x = x
        self.cles = list(piv_v.index)
        self.V = piv_v.fillna(0).to_numpy()
        self.P = piv_p.fillna(0).to_numpy()
        self.noms = [noms.get((x, c), c) for c in self.cles]
        self.idx = {c: i for i, c in enumerate(self.cles)}
        self.idx |= {m: self.idx[f] for m, f in l3.items() if f in self.idx}
        self.idx |= {n: i for i, n in enumerate(self.noms)}
        self.catalogue = (self.V[:, -1] > 0) | (self.V.max(axis=1) >= 20)

    def i(self, nom: str) -> int | None:
        return self.idx.get(nom)


# --------------------------------------------------------------------------
def section_lissage(S: dict[str, Sexe]) -> None:
    print("## A. Le pic : quel lissage ?\n")
    print("Effectifs arrondis à 5 et petites séries bruitées : l'année du pic d'une série brute peut tenir à "
          "un arrondi. Pour chaque lissage, part des familles du catalogue dont l'année du pic bouge de plus "
          "de 2 ans par rapport au lissage sur 5 ans, selon les naissances au pic (série brute).\n")
    rows = []
    for x, s in S.items():
        c = np.flatnonzero(s.catalogue)
        vmax = s.V[c].max(axis=1)
        ref = lisser(s.P[c], 5).argmax(axis=1)
        for L in (1, 3, 5, 7, 9):
            k = lisser(s.P[c], L).argmax(axis=1)
            bouge = np.abs(k - ref) > 2
            r = {"sexe": SEXE[x], "lissage (ans)": L}
            for lo, hi, lib in ((20, 99, "pic 20-99"), (100, 499, "pic 100-499"), (500, 10**9, "pic ≥ 500")):
                m = (vmax >= lo) & (vmax <= hi)
                r[f"{lib} : bouge > 2 ans"] = f"{100 * bouge[m].mean():.0f} % ({m.sum()})"
            rows.append(r)
    print(md(pd.DataFrame(rows)) + "\n")
    print("Prénoms témoins (popularité lissée sur 5 ans) :\n")
    rows = []
    for x, s in S.items():
        Ps = lisser(s.P, 5)
        k, mo, de = demi_vies(Ps)
        for n in TEMOINS[x]:
            i = s.i(n)
            if i is None:
                continue
            rows.append({"prénom": s.noms[i], "pic brut": ANNEES[int(s.P[i].argmax())],
                         "pic lissé 3": ANNEES[int(lisser(s.P[i:i + 1], 3).argmax())],
                         "pic lissé 5": ANNEES[k[i]], "naissances au pic": int(s.V[i, k[i]]),
                         "popularité au pic": round(Ps[i, k[i]]), "montée": mo[i], "descente": de[i],
                         "2025 / pic": f"{100 * Ps[i, -1] / Ps[i, k[i]]:.0f} %"})
    print(md(pd.DataFrame(rows)) + "\n")


def section_demi_vie(S: dict[str, Sexe]) -> dict:
    print("## B. Demi-vies : montée, descente, « feu de paille »\n")
    print("Montée = années entre le dernier passage sous la moitié du pic et le pic ; descente = années entre "
          "le pic et le premier passage sous la moitié. Popularité lissée sur 5 ans. Familles dont le pic "
          "atteint 100 naissances (série brute), pic entre 1910 et 2015 (sinon une moitié est hors du "
          "fichier) :\n")
    rows = []
    out = {}
    for x, s in S.items():
        Ps = lisser(s.P, 5)
        k, mo, de = demi_vies(Ps)
        vmax = s.V.max(axis=1)
        ap = A[k]
        m = (vmax >= 100) & (ap >= 1910) & (ap <= 2015) & ~np.isnan(mo) & ~np.isnan(de)
        largeur = mo + de
        out[x] = (k, mo, de)
        for lo, hi, lib in ((100, 499, "100-499"), (500, 1999, "500-1 999"), (2000, 10**9, "≥ 2 000")):
            mm = m & (vmax >= lo) & (vmax <= hi)
            q = lambda v: "/".join(f"{np.percentile(v[mm], p):.0f}" for p in (25, 50, 75))
            rows.append({"sexe": SEXE[x], "naissances au pic": lib, "familles": int(mm.sum()),
                         "montée q1/méd/q3": q(mo), "descente q1/méd/q3": q(de), "largeur q1/méd/q3": q(largeur),
                         "corr. montée-descente": f"{np.corrcoef(mo[mm], de[mm])[0, 1]:.2f}"})
    print(md(pd.DataFrame(rows)) + "\n")
    print("Lecture « feu de paille » (Berger & Le Mens 2009) : la corrélation montée-descente dit si ce qui "
          "monte vite redescend vite.\n")
    for x, s in S.items():
        k, mo, de = out[x]
        vmax = s.V.max(axis=1)
        ap = A[k]
        m = (vmax >= 500) & (ap >= 1910) & (ap <= 2015) & ~np.isnan(mo) & ~np.isnan(de)
        larg = mo + de
        ordre = np.argsort(larg + m * 0 - vmax * 1e-9, kind="stable")
        brefs = [i for i in ordre if m[i]][:15]
        longs = [i for i in ordre[::-1] if m[i]][:15]
        print(f"- **{SEXE[x].capitalize()}, pics ≥ 500** : les plus brefs "
              + ", ".join(f"{s.noms[i]} ({ANNEES[k[i]]}, {mo[i]:.0f}+{de[i]:.0f})" for i in brefs)
              + " ; les plus longs " + ", ".join(f"{s.noms[i]} ({ANNEES[k[i]]}, {mo[i]:.0f}+{de[i]:.0f})" for i in longs) + ".")
    print()
    rows = []
    for x, s in S.items():
        k, mo, de = out[x]
        vmax = s.V.max(axis=1)
        larg = mo + de
        m = (vmax >= 100) & ~np.isnan(larg)
        for seuil_b, seuil_d in ((15, 40), (20, 50), (25, 60)):
            rows.append({"sexe": SEXE[x], "feu de paille : largeur ≤": seuil_b, "durable : largeur ≥": seuil_d,
                         "feu de paille": int((m & (larg <= seuil_b)).sum()),
                         "entre les deux": int((m & (larg > seuil_b) & (larg < seuil_d)).sum()),
                         "durable": int((m & (larg >= seuil_d)).sum()),
                         "largeur inconnue (pic ≥ 100)": int(((vmax >= 100) & np.isnan(larg)).sum())})
    print(md(pd.DataFrame(rows)) + "\n")
    return out


def deux_pics(Ps: np.ndarray, facteur: float, pl: float) -> np.ndarray:
    """Pour chaque série (lissée), True si deux sommets ≥ pl séparés par un creux `facteur` fois plus bas que les deux.

    Sommet gauche = max avant le creux, sommet droit = max après : on teste tous les creux t,
    max_{u<t} ≥ facteur × Ps[t] et max_{u>t} ≥ facteur × Ps[t], les deux ≥ pl.
    """
    gauche = np.maximum.accumulate(Ps, axis=1)
    droite = np.maximum.accumulate(Ps[:, ::-1], axis=1)[:, ::-1]
    ok = (gauche >= facteur * Ps) & (droite >= facteur * Ps) & (gauche >= pl) & (droite >= pl)
    return ok.any(axis=1)


def creux_principal(P: np.ndarray, facteur: float, pl: float) -> tuple[int, int, int] | None:
    """(pic gauche, creux, pic droit) du plus profond creux d'une série (lissée), ou None."""
    g = np.maximum.accumulate(P)
    d = np.maximum.accumulate(P[::-1])[::-1]
    prof = np.minimum(g, d) / np.maximum(P, 1e-9)
    ok = (g >= pl) & (d >= pl) & (prof >= facteur)
    if not ok.any():
        return None
    t = int(np.where(ok, prof, 0).argmax())
    return int(P[:t].argmax()), t, t + int(P[t:].argmax())


def section_revenants(S: dict[str, Sexe], choix_r: dict) -> dict:
    print("## C. Revenants : deux pics\n")
    print("Deux sommets de la popularité lissée sur 9 ans, chacun au moins au prénom moyen (P ≥ 1), séparés "
          "par un creux au moins `f` fois plus bas que **les deux** ; comparé au profil « de retour » "
          "de la vue Idées (`r`, docs/CHOIX.md §E, qui exige un sommet avant 1950 et un en 2021-2025).\n")
    rows = []
    out = {}
    for x, s in S.items():
        P9 = lisser(s.P, 9)
        r = np.array([("r" in choix_r.get((x, c), "")) for c in s.cles])
        for f in (4, 10, 20):
            dp = deux_pics(P9, f, 1.0) & s.catalogue
            rows.append({"sexe": SEXE[x], "creux ≥ f fois plus bas": f, "revenants": int(dp.sum()),
                         "dont « de retour » (r)": int((dp & r).sum()), "r sans deux pics": int((r & ~dp).sum()),
                         "second pic avant 2000": int(sum(1 for i in np.flatnonzero(dp)
                                                          if (cp := creux_principal(P9[i], f, 1.0)) and A[cp[2]] < 2000))})
            if f == 10:
                out[x] = dp
    print(md(pd.DataFrame(rows)) + "\n")
    for x, s in S.items():
        P9 = lisser(s.P, 9)
        ids = np.flatnonzero(out[x])
        ids = ids[np.argsort(-s.V[ids].sum(axis=1), kind="stable")]
        ex = []
        for i in ids[:30]:
            g, t, d = creux_principal(P9[i], 10, 1.0)
            ex.append(f"{s.noms[i]} ({ANNEES[g]} → creux {ANNEES[t]} → {ANNEES[d]})")
        print(f"- **{SEXE[x].capitalize()}** (f = 10, les plus donnés) : " + ", ".join(ex) + ".")
        anciens = [i for i in ids if (cp := creux_principal(P9[i], 10, 1.0)) and A[cp[2]] < 2000]
        print("  Second pic avant 2000 : " + ", ".join(
            f"{s.noms[i]} ({'/'.join(str(ANNEES[j]) for j in (lambda c: (c[0], c[2]))(creux_principal(P9[i], 10, 1.0)))})"
            for i in anciens[:12]) + ".")
    print()
    return out


def section_decollage(S: dict[str, Sexe]) -> None:
    print("## D. « En décollage » : où la croissance est-elle la plus forte ?\n")
    print("Croissance sur 5 ans d'une famille = popularité moyenne de [t+3, t+5] ÷ celle de [t−2, t], "
          "pour toutes les années t de 1950 à 2017, selon la tranche de naissances de la famille en t "
          "(moyenne [t−2, t]) ; part des cas qui doublent au moins.\n")
    rows = []
    for x, s in S.items():
        P, V = s.P, s.V
        av, ap, nv = [], [], []
        for t in range(ANNEES.index(1950), ANNEES.index(2017) + 1):
            av.append(P[:, t - 2:t + 1].mean(axis=1))
            ap.append(P[:, t + 3:t + 6].mean(axis=1))
            nv.append(V[:, t - 2:t + 1].mean(axis=1))
        av, ap, nv = np.concatenate(av), np.concatenate(ap), np.concatenate(nv)
        ok = av > 0
        g = np.where(ok, ap / np.where(ok, av, 1), np.nan)
        for lo, hi in ((5, 19), (20, 49), (50, 99), (100, 199), (200, 499), (500, 999), (1000, 2999), (3000, 10**9)):
            m = ok & (nv >= lo) & (nv <= hi)
            rows.append({"sexe": SEXE[x], "naissances en t": f"{lo}-{hi}" if hi < 10**9 else f"≥ {lo}",
                         "cas": int(m.sum()), "croissance médiane": f"× {np.median(g[m]):.2f}",
                         "q90": f"× {np.percentile(g[m], 90):.2f}", "doublent": f"{100 * (g[m] >= 2).mean():.1f} %"})
    print(md(pd.DataFrame(rows)) + "\n")
    print("Candidats pour 2025 : `d = popularité moyenne 2023-2025 ÷ 2018-2020`, naissances 2025 entre 20 et "
          "999 ; comparé au filtre « en hausse » de la vue Idées (× 1,5, docs/CHOIX.md §2, question 4).\n")
    rows = []
    for x, s in S.items():
        d = s.P[:, -3:].mean(axis=1) / np.maximum(s.P[:, -8:-5].mean(axis=1), 1e-9)
        v = s.V[:, -1]
        for seuil in (1.5, 2, 3):
            m = (v >= 20) & (v <= 999) & (d >= seuil)
            ids = np.flatnonzero(m)
            ids = ids[np.argsort(-d[ids], kind="stable")]
            rows.append({"sexe": SEXE[x], "d ≥": seuil, "familles": int(m.sum()),
                         "dont nouvelles (aucune naissance en 2018-2020)": int((m & (s.V[:, -8:-5].sum(axis=1) == 0)).sum()),
                         "les plus fortes (naissances 2025)": ", ".join(f"{s.noms[i]} ({int(v[i])})" for i in ids[:8])})
    print(md(pd.DataFrame(rows)) + "\n")
    rows = []
    for x, s in S.items():
        d = s.P[:, -3:].mean(axis=1) / np.maximum(s.P[:, -8:-5].mean(axis=1), 1e-9)
        v = s.V[:, -1]
        v20 = s.V[:, -8:-5].mean(axis=1)
        m = (v >= 50) & (v <= 999) & (d >= 2) & (v20 >= 10)
        ids = np.flatnonzero(m)
        ids = ids[np.argsort(-v[ids], kind="stable")]
        rows.append({"sexe": SEXE[x], "familles": int(m.sum()),
                     "liste (naissances 2025, × d)": ", ".join(f"{s.noms[i]} ({int(v[i])}, × {d[i]:.1f})" for i in ids[:25])})
    print("Variante retenue pour l'étiquette (section « décisions ») : `d ≥ 2`, 50 à 999 naissances en 2025, "
          "au moins 10 par an en moyenne en 2018-2020 (déjà là, pas un nouveau-venu) :\n")
    print(md(pd.DataFrame(rows)) + "\n")


def section_mediane(S: dict[str, Sexe]) -> None:
    print("## E. Année médiane de naissance des porteurs\n")
    print("Année où le cumul des naissances depuis 1900 atteint la moitié du total. Le fichier couvre 49 % des "
          "naissances de 1901 et ≈ 100 % après 1946 (T35) : pour un prénom ancien, la médiane est un peu trop "
          "tardive ; elle dit « de quelle génération » sont les porteurs nés en France, pas leur âge "
          "aujourd'hui (les décès n'y sont pas).\n")
    rows = []
    for x, s in S.items():
        cum = s.V.cumsum(axis=1)
        med = A[(cum >= cum[:, -1:] / 2).argmax(axis=1)]
        q1 = A[(cum >= cum[:, -1:] / 4).argmax(axis=1)]
        q3 = A[(cum >= 3 * cum[:, -1:] / 4).argmax(axis=1)]
        for n in TEMOINS[x]:
            i = s.i(n)
            if i is None:
                continue
            rows.append({"prénom": s.noms[i], "nés depuis 1900": f"{int(cum[i, -1]):,}".replace(",", " "),
                         "un quart avant": q1[i], "moitié avant": med[i], "trois quarts avant": q3[i]})
    print(md(pd.DataFrame(rows)) + "\n")


def section_origines(S: dict[str, Sexe], typiques: dict) -> None:
    from prenoms_pipeline.origines import groupe, lire_chaines, lire_origines
    o = lire_chaines()
    cit = lire_origines()
    print("## F. Origine du mot : ce que donne le Wiktionnaire\n")
    print("Instantané du Wiktionnaire français (`sources/origines.csv`, `explo/origines_wiktionnaire.py`) : "
          "pour chaque famille, la page de son nom pour ce sexe (Louise, Mathéo…), section française, "
          "sous-section Étymologie ; chaîne des langues citées, de la plus proche à la plus ancienne ; un "
          "renvoi « Féminin de Louis » prend la chaîne de LOUIS. « Citation » : la ligne de l'étymologie qui "
          "parle du prénom, nettoyée (ce que montre la carte, même sans langue reconnue : « Diminutif de Charles "
          "ou Charlotte »). Couverture sur les familles d'au moins 20 naissances en 2025, en nombre et en "
          "naissances :\n")
    rows = []
    for x, s in S.items():
        v = s.V[:, -1]
        for lo, hi, lib in ((20, 199, "20-199"), (200, 999, "200-999"), (1000, 10**9, "≥ 1 000"), (20, 10**9, "toutes ≥ 20")):
            ids = np.flatnonzero((v >= lo) & (v <= hi))
            ok = np.array([bool(o.get(s.noms[i], "")) for i in ids])
            oc = np.array([bool(cit.get(s.noms[i], "")) for i in ids])
            rows.append({"sexe": SEXE[x], "naissances 2025": lib, "familles": len(ids),
                         "langue reconnue": f"{100 * ok.mean():.0f} %",
                         "en naissances 2025": f"{100 * v[ids][ok].sum() / v[ids].sum():.0f} %",
                         "citation": f"{100 * oc.mean():.0f} %",
                         "citation, en naissances": f"{100 * v[ids][oc].sum() / v[ids].sum():.0f} %"})
    print(md(pd.DataFrame(rows)) + "\n")
    print("Couverture selon le département typique (familles ≥ 20 naissances en 2025, deux sexes) — un trou "
          "de la source qui toucherait une région ou une culture plus qu'une autre ferait d'un filtre un tri "
          "biaisé :\n")
    zones = {"Bretagne (22, 29, 35, 56)": {"22", "29", "35", "56"}, "Pays basque, Corse (64, 2A, 2B)": {"64", "2A", "2B"},
             "Outre-mer (971-976)": {"971", "972", "973", "974", "976"}, "Île-de-France": {"75", "77", "78", "91", "92", "93", "94", "95"},
             "Alsace, Moselle (57, 67, 68)": {"57", "67", "68"}}
    rows = []
    for lib, codes in list(zones.items()) + [("autres départements", None), ("sans département typique", "")]:
        n = k = 0
        ex_sans = []
        for x, s in S.items():
            for i in np.flatnonzero(s.V[:, -1] >= 20):
                t = typiques.get((x, s.cles[i]), "")
                dans = (t == "") if codes == "" else (t != "" and (t in codes if codes else not any(t in c for c in zones.values())))
                if not dans:
                    continue
                n += 1
                if o.get(s.noms[i], ""):
                    k += 1
                elif len(ex_sans) < 8:
                    ex_sans.append(s.noms[i])
        rows.append({"département typique": lib, "familles": n, "origine connue": f"{100 * k / max(n, 1):.0f} %",
                     "exemples sans origine": ", ".join(ex_sans)})
    print(md(pd.DataFrame(rows)) + "\n")
    print("Groupes (langue la plus ancienne de la chaîne), familles ≥ 20 naissances en 2025 :\n")
    rows = []
    for x, s in S.items():
        c: dict[str, list] = {}
        for i in np.argsort(-s.V[:, -1], kind="stable"):
            if s.V[i, -1] < 20:
                break
            ch = o.get(s.noms[i], "")
            g = groupe(ch.split(">")[-1]) if ch else "inconnue"
            c.setdefault(g, []).append(s.noms[i])
        for g, l in sorted(c.items(), key=lambda t: -len(t[1])):
            rows.append({"sexe": SEXE[x], "groupe": g, "familles": len(l), "les plus données": ", ".join(l[:10])})
    print(md(pd.DataFrame(rows)) + "\n")
    print("Les 25 familles les plus données en 2025, chaîne lue et citation :\n")
    rows = []
    for x, s in S.items():
        for i in np.argsort(-s.V[:, -1], kind="stable")[:25]:
            rows.append({"sexe": SEXE[x], "prénom": s.noms[i], "chaîne": o.get(s.noms[i], "") or "—",
                         "citation": cit.get(s.noms[i], "") or "—"})
    print(md(pd.DataFrame(rows)) + "\n")


def section_geo(S: dict[str, Sexe], dpt2: pd.DataFrame, l3: dict) -> None:
    print("## G. Où on le donne : départements typiques\n")
    print("Le département typique de la vue Idées (docs/CHOIX.md §2, question 10) en garde un seul : "
          "`q = (naissances de la famille dans le dpt ÷ en France) ÷ (naissances du sexe dans le dpt ÷ en "
          "France)`, 1990-2025, `q ≥ 3` et au moins 50 naissances dans le département. La carte peut en "
          "montrer jusqu'à trois : un prénom breton l'est dans les quatre départements bretons.\n")
    d = dpt2[dpt2["annee"] >= 1990]
    d = d.assign(famille=d["prenom"].map(l3).fillna(d["prenom"]))
    f = d.groupby(["sexe", "famille", "dpt"])["valeur"].sum().rename("v").reset_index()
    f = f.merge(d.groupby(["sexe", "famille"])["valeur"].sum().rename("vn").reset_index(), on=["sexe", "famille"])
    f = f.merge(d.groupby(["sexe", "dpt"])["valeur"].sum().rename("td").reset_index(), on=["sexe", "dpt"])
    f = f.merge(d.groupby("sexe")["valeur"].sum().rename("tn").reset_index(), on="sexe")
    f["q"] = (f["v"] / f["vn"]) / (f["td"] / f["tn"])
    f = f[(f["v"] >= 50) & (f["q"] >= 3)].sort_values(["sexe", "famille", "q"], ascending=[True, True, False])
    rows = []
    for x, s in S.items():
        g = f[f["sexe"] == x].groupby("famille")
        n = g.size()
        cat = {s.cles[i] for i in np.flatnonzero(s.catalogue)}
        n = n[n.index.isin(cat)]
        rows.append({"sexe": SEXE[x], "familles avec ≥ 1 dpt": int((n >= 1).sum()), "≥ 2": int((n >= 2).sum()),
                     "≥ 3": int((n >= 3).sum()), "≥ 5": int((n >= 5).sum())})
    print(md(pd.DataFrame(rows)) + "\n")
    for x, s in S.items():
        ff = f[f["sexe"] == x]
        ex = []
        for n in ["NOLWENN", "ENORA", "EWEN", "GWENDAL", "IBAN", "ENEKO", "LISANDRU", "GUILHEM", "KILLIAN",
                  "MAËLLE", "CLOVIS", "MOHAMED", "KADIATOU", "JOSÉ", "LOUISE"]:
            i = s.i(n)
            if i is None:
                continue
            r = ff[ff["famille"] == s.cles[i]].head(3)
            ex.append(f"{s.noms[i]} : " + (", ".join(f"{DEPARTEMENTS[c]} × {q:.0f}" for c, q in zip(r["dpt"], r["q"]))
                                          or "aucun"))
        print(f"- **{SEXE[x].capitalize()}** : " + " ; ".join(ex) + ".")
    print()


def section_globale(nat2: pd.DataFrame) -> None:
    print("## H. Vue globale : part du top 10, prénoms nouveaux\n")
    print("Sur les familles K2 (le « prénom » du site). Part du top 10 = naissances des 10 premiers ÷ "
          "naissances du fichier, l'année et le sexe ; nouveau = première année où le prénom est diffusé "
          "pour ce sexe (dès 1901 : 1900 n'a pas d'avant).\n")
    rows = []
    for x, d in nat2.groupby("sexe"):
        if x not in SEXE:
            continue
        t = d.groupby("annee")["valeur"].sum()
        top = d.sort_values("valeur", ascending=False).groupby("annee").head(10).groupby("annee")["valeur"].sum()
        prem = d.groupby("prenom")["annee"].min()
        nouv = prem.value_counts().reindex(ANNEES, fill_value=0)
        for a in (1901, 1925, 1950, 1975, 1981, 2000, 2010, 2015, 2020, 2025):
            rows.append({"sexe": SEXE[x], "année": a, "part du top 10": f"{100 * top[a] / t[a]:.1f} %",
                         "prénoms nouveaux": int(nouv[a]),
                         "naissances sous un prénom nouveau": int(d[(d["annee"] == a) & (d["prenom"].map(prem) == a)]["valeur"].sum())})
    print(md(pd.DataFrame(rows)) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("parquet", type=Path)
    ap.add_argument("--choix", type=Path, default=Path("../site/static/data/2025/choix"),
                    help="catalogue choix/{sexe}.json de la 1.4.0 (profils « de retour »)")
    a = ap.parse_args()
    nat, dpt = lire_parquet(a.parquet)
    l2 = libelles(nat, cle_k2)
    nat2 = fusionner(nat, l2, ["sexe", "annee"])
    dpt2 = fusionner(dpt, l2, ["sexe", "annee", "dpt"])
    l3 = libelles(nat2, cle_k3)
    k3 = ajouter_indice(fusionner(nat2, l3, ["sexe", "annee"]), ["sexe", "annee"])
    noms = noms_par_sexe(nat2, l3)
    S = {x: Sexe(k3, x, noms, l3) for x in ("1", "2")}
    choix_r = {}
    for x in S:
        f = a.choix / f"{x}.json"
        if f.exists():
            for l in json.loads(f.read_text())["lignes"]:
                choix_r[(x, l[0])] = l[3]
    print("# Sortie du script (01/12/2026)\n")
    section_lissage(S)
    section_demi_vie(S)
    section_revenants(S, choix_r)
    section_decollage(S)
    section_mediane(S)
    from prenoms_pipeline.choix import departements_typiques
    section_origines(S, departements_typiques(dpt2, l3))
    section_geo(S, dpt2, l3)
    section_globale(nat2)


if __name__ == "__main__":
    main()
