#!/usr/bin/env python3
"""Banc d'essai des définitions candidates de « prénoms jumeaux ».

Exploration du cycle Jumeaux (septembre 2026), PAS le pipeline : ce script
imprime, en Markdown, les tableaux de `docs/JUMEAUX.md` à partir du Parquet
de l'édition 2025 du fichier des prénoms Insee. L'étape 2 du cycle reprend la
définition retenue, pas ce fichier.

Usage :
    cd pipeline && uv run python explo/jumeaux_candidats.py data/raw/prenoms-2025.parquet [--dpt 75 --dpt 09]

Conventions du banc (pour un sexe, une zone) :
    indice     popularité du site : valeur / (T / N), cf. docs/FONCTIONS.md §3
    absent     une année absente (« moins de 3 ») reçoit l'effectif fictif 2,
               soit indice = 2 / (T / N) de l'année
    M          log10(indice), une ligne par couple (prénom, sexe), 126 colonnes (1900-2025)
    F          M − max(M) : la courbe ramenée à son sommet (la « forme »)
    niveau     max(M) : ordre de grandeur du prénom à son sommet
    pic        centre de la fenêtre de 5 ans où M est le plus haut en moyenne

Candidats :
    A  distance brute           sqrt(mean((M_p − M_q)²)) : même popularité chaque année, en décades log
    B  distance de forme        sqrt(mean((F_p − F_q)²)) : même courbe une fois ramenée au sommet
    C  corrélation              Pearson entre M_p et M_q : même rythme, quel que soit le niveau
    D  brute avec décalage      min sur k ∈ [−5, +5] de A entre M_p(t) et M_q(t + k), sur les années communes ;
                                k > 0 : le voisin est venu k ans plus tard
    E  même époque de pic       filtre |pic_p − pic_q| ≤ 5, appliqué à B
    F  même ordre de grandeur   filtre |niveau_p − niveau_q| ≤ 0,5 (facteur 3), appliqué à B
    G  famille orthographique   normaliser(p) == normaliser(q), listée à part
"""

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prenoms_pipeline.indice import ajouter_indice  # noqa: E402
from prenoms_pipeline.load import lire_parquet  # noqa: E402
from prenoms_pipeline.normalise import normaliser  # noqa: E402

ANNEES = list(range(1900, 2026))
EFFECTIF_ABSENT = 2
FENETRE_PIC = 5
DECALAGE_MAX = 5
TOL_PIC = 5
TOL_NIVEAU = 0.5
NB_VOISINS = 10
TESTS = [("JEAN", "1"), ("GABRIEL", "1"), ("LOUISE", "2"), ("NATHALIE", "2"), ("CAMILLE", "2")]
RARE = {"max_min": 20, "max_max": 60, "presence_min": 25, "presence_max": 40}
PAIRES = [(("LOUISE", "2"), ("ALICE", "2")), (("JEAN", "1"), ("PIERRE", "1"))]
PLANCHERS_CUMUL = [0, 200, 1000]
PLANCHERS_MAX = [20, 50]
SEXE = {"1": "garçons", "2": "filles"}
SUFFIXE = {"1": " (g)", "2": " (f)"}


def md_table(df, floatfmt="{:.2f}"):
    """Rend un DataFrame en tableau Markdown (pas de dépendance à tabulate)."""
    cols = list(df.columns)
    lines = ["| " + " | ".join(str(c) for c in cols) + " |",
             "|" + "|".join("---" for _ in cols) + "|"]
    for _, row in df.iterrows():
        cells = []
        for c in cols:
            v = row[c]
            if isinstance(v, (float, np.floating)):
                cells.append(f"{int(v)}" if float(v).is_integer() else floatfmt.format(v))
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# Représentation des courbes
# --------------------------------------------------------------------------

class Zone:
    """Matrices d'une zone : M (log10 indice), F (forme), attributs par couple."""

    def __init__(self, df: pd.DataFrame, cles: list[str]):
        df = ajouter_indice(df, cles)
        moy = df.groupby(["sexe", "annee"])["valeur"].agg(["sum", "size"])
        moy = (moy["sum"] / moy["size"]).unstack()                       # T/N par (sexe, année)
        plancher = {x: np.log10(EFFECTIF_ABSENT / moy.loc[x].reindex(ANNEES).values) for x in moy.index}

        piv = df.pivot_table(index=["prenom", "sexe"], columns="annee", values="indice", aggfunc="first")
        piv = piv.reindex(columns=ANNEES)
        self.couples = list(piv.index)
        self.idx = {c: i for i, c in enumerate(self.couples)}
        self.prenom = np.array([p for p, _ in self.couples])
        self.sexe = np.array([x for _, x in self.couples])
        M = np.log10(piv.values)
        for x, pl in plancher.items():
            lignes = self.sexe == x
            bloc = M[lignes]
            M[lignes] = np.where(np.isnan(bloc), pl[None, :], bloc)
        self.M = M
        self.niveau = M.max(axis=1)
        self.F = M - self.niveau[:, None]
        Mc = M - M.mean(axis=1, keepdims=True)
        self.Mc = Mc
        self.norme = np.sqrt((Mc ** 2).sum(axis=1))
        cs = np.cumsum(np.pad(M, ((0, 0), (1, 0))), axis=1)
        ma = (cs[:, FENETRE_PIC:] - cs[:, :-FENETRE_PIC]) / FENETRE_PIC
        self.pic = ANNEES[0] + FENETRE_PIC // 2 + ma.argmax(axis=1)
        agg = df.groupby(["prenom", "sexe"])["valeur"].agg(["sum", "max", "size"]).reindex(piv.index)
        self.cumul = agg["sum"].values
        self.maxi = agg["max"].values
        self.presence = agg["size"].values
        self.indice_2025 = piv[2025].values
        self.norm = np.array([normaliser(p) for p in self.prenom])

    # --- scores : un vecteur par couple, relatif à la ligne i ---------------

    def dist_brute(self, i):
        return np.sqrt(((self.M - self.M[i]) ** 2).mean(axis=1))

    def dist_brute_vers(self, m):
        return np.sqrt(((self.M - m) ** 2).mean(axis=1))

    def dist_forme(self, i):
        return np.sqrt(((self.F - self.F[i]) ** 2).mean(axis=1))

    def correlation(self, i):
        return self.Mc @ self.Mc[i] / (self.norme * self.norme[i] + 1e-12)

    def dist_decalee(self, i):
        """min sur k de la distance brute entre M_i(t) et M_j(t+k), années communes ; renvoie (dist, k)."""
        nb = len(ANNEES)
        meilleure = np.full(len(self.M), np.inf)
        k_ret = np.zeros(len(self.M), dtype=int)
        for k in range(-DECALAGE_MAX, DECALAGE_MAX + 1):
            if k >= 0:
                a, b = self.M[i, :nb - k], self.M[:, k:]
            else:
                a, b = self.M[i, -k:], self.M[:, :nb + k]
            d = np.sqrt(((b - a) ** 2).mean(axis=1))
            mieux = d < meilleure
            meilleure[mieux] = d[mieux]
            k_ret[mieux] = k
        return meilleure, k_ret

    # --- sélection --------------------------------------------------------

    def masque(self, i=None, meme_sexe=True, cumul_min=0, max_min=0, pic_tol=None, niveau_tol=None, exclure=()):
        m = (self.cumul >= cumul_min) & (self.maxi >= max_min)
        if i is not None:
            if meme_sexe:
                m &= self.sexe == self.sexe[i]
            if pic_tol is not None:
                m &= np.abs(self.pic - self.pic[i]) <= pic_tol
            if niveau_tol is not None:
                m &= np.abs(self.niveau - self.niveau[i]) <= niveau_tol
            m[i] = False
        for j in exclure:
            m[j] = False
        return m

    def voisins(self, score, masque, n=NB_VOISINS, croissant=True):
        s = np.where(masque, score, np.inf if croissant else -np.inf)
        ordre = np.argsort(s if croissant else -s, kind="stable")[:n]
        return [j for j in ordre if masque[j]]

    def libelle(self, j, sexe=False):
        return self.prenom[j] + (SUFFIXE[self.sexe[j]] if sexe else "")

    def detail(self, js, score, sexe=False, decalage=None):
        rows = []
        for r, j in enumerate(js, 1):
            row = {"rang": r, "voisin": self.libelle(j, sexe), "score": round(float(score[j]), 3)}
            if decalage is not None:
                row["décalage"] = int(decalage[j])
            row.update({"pic": int(self.pic[j]), "max annuel": int(self.maxi[j]),
                        "années présentes": int(self.presence[j])})
            rows.append(row)
        return pd.DataFrame(rows)


def choisir_rare(z: Zone):
    """Premier couple, par ordre alphabétique, dont le max annuel et la présence sont dans RARE."""
    ok = ((z.maxi >= RARE["max_min"]) & (z.maxi <= RARE["max_max"])
          & (z.presence >= RARE["presence_min"]) & (z.presence <= RARE["presence_max"]))
    cand = sorted(z.couples[j] for j in np.flatnonzero(ok))
    return cand[0], int(ok.sum())


def colonnes(z: Zone, listes: dict[str, list[int]], sexe=False):
    """Tableau rang × variantes : chaque colonne est une liste de voisins."""
    n = max(len(v) for v in listes.values())
    rows = []
    for r in range(n):
        row = {"rang": r + 1}
        for nom, js in listes.items():
            row[nom] = z.libelle(js[r], sexe) if r < len(js) else ""
        rows.append(row)
    return pd.DataFrame(rows)


def entete_test(z: Zone, i):
    p, x = z.couples[i]
    print(f"### {p} ({SEXE[x]})\n")
    print(f"Pic {int(z.pic[i])}, max annuel {int(z.maxi[i])}, cumul {int(z.cumul[i])}, "
          f"{int(z.presence[i])} années présentes, popularité 2025 = "
          f"{'absent' if np.isnan(z.indice_2025[i]) else round(float(z.indice_2025[i]), 1)}.\n")


# --------------------------------------------------------------------------
# Sections
# --------------------------------------------------------------------------

def section_a(z: Zone, tests):
    print("## A. Les dix voisins de chaque prénom test selon A, B, C et D (même sexe, sans plancher)\n")
    for i in tests:
        entete_test(z, i)
        m = z.masque(i)
        dA, dB, dC = z.dist_brute(i), z.dist_forme(i), z.correlation(i)
        dD, k = z.dist_decalee(i)
        assert dA[i] == 0 and dB[i] == 0 and abs(dC[i] - 1) < 1e-9 and dD[i] == 0
        assert np.all(dD <= dA + 1e-12)
        print("**A — distance brute** (0 = mêmes popularités toutes les années)\n")
        print(md_table(z.detail(z.voisins(dA, m), dA)), "\n")
        print("**B — distance de forme** (0 = superposables une fois ramenées au sommet) "
              "et **C — corrélation** (1 = même rythme)\n")
        lb, lc = z.voisins(dB, m), z.voisins(dC, m, croissant=False)
        t = pd.DataFrame({"rang": range(1, NB_VOISINS + 1),
                          "B forme (score)": [f"{z.prenom[j]} ({dB[j]:.2f})" for j in lb],
                          "pic": [int(z.pic[j]) for j in lb],
                          "max annuel": [int(z.maxi[j]) for j in lb],
                          "C corrélation (score)": [f"{z.prenom[j]} ({dC[j]:.2f})" for j in lc],
                          "pic ": [int(z.pic[j]) for j in lc],
                          "max annuel ": [int(z.maxi[j]) for j in lc]})
        print(md_table(t), "\n")
        print("**D — brute avec décalage toléré** (décalage > 0 : le voisin est venu plus tard)\n")
        print(md_table(z.detail(z.voisins(dD, m), dD, decalage=k)), "\n")


def section_b(z: Zone, tests):
    print("## B. Effet du plancher sur les voisins A (distance brute)\n")
    rows = []
    for c in PLANCHERS_CUMUL:
        rows.append({"plancher": f"cumul ≥ {c}", "couples candidats": int((z.cumul >= c).sum())})
    for mx in PLANCHERS_MAX:
        rows.append({"plancher": f"max annuel ≥ {mx}", "couples candidats": int((z.maxi >= mx).sum())})
    rows.append({"plancher": "cumul ≥ 200 et max annuel ≥ 20",
                 "couples candidats": int(((z.cumul >= 200) & (z.maxi >= 20)).sum())})
    print("Nombre de couples (prénom, sexe) au-dessus de chaque plancher, sur "
          f"{len(z.couples)} :\n")
    print(md_table(pd.DataFrame(rows)), "\n")
    for i in tests:
        dA = z.dist_brute(i)
        listes = {}
        for c in PLANCHERS_CUMUL:
            listes[f"cumul ≥ {c}"] = z.voisins(dA, z.masque(i, cumul_min=c))
        for mx in PLANCHERS_MAX:
            listes[f"max ≥ {mx}"] = z.voisins(dA, z.masque(i, max_min=mx))
        p, x = z.couples[i]
        print(f"### {p} ({SEXE[x]})\n")
        print(md_table(colonnes(z, listes)), "\n")


def section_c(z: Zone, tests):
    print("## C. Filtres E (même époque de pic) et F (même ordre de grandeur) sur la forme B, "
          "comparés à la distance brute A (cumul ≥ 200)\n")
    for i in tests:
        dA, dB = z.dist_brute(i), z.dist_forme(i)
        la = z.voisins(dA, z.masque(i, cumul_min=200))
        base = z.voisins(dB, z.masque(i, cumul_min=200))
        listes = {
            "A brute": la,
            "B forme": base,
            f"B + E (pic ± {TOL_PIC} ans)": z.voisins(dB, z.masque(i, cumul_min=200, pic_tol=TOL_PIC)),
            "B + F (niveau × 3)": z.voisins(dB, z.masque(i, cumul_min=200, niveau_tol=TOL_NIVEAU)),
            "B + E + F": z.voisins(dB, z.masque(i, cumul_min=200, pic_tol=TOL_PIC, niveau_tol=TOL_NIVEAU)),
        }
        p, x = z.couples[i]
        chg = {k: len(set(base) - set(v)) for k, v in listes.items() if k.startswith("B +")}
        commun = {k: len(set(la) & set(v)) for k, v in listes.items() if k != "A brute"}
        print(f"### {p} ({SEXE[x]}) — pic {int(z.pic[i])}, niveau 10^{z.niveau[i]:.1f}\n")
        print("Voisins de « B forme » écartés par chaque filtre : "
              + ", ".join(f"{k} : {v}" for k, v in chg.items()) + ". Voisins communs avec « A brute » : "
              + ", ".join(f"{k} : {v}" for k, v in commun.items()) + ".\n")
        print(md_table(colonnes(z, listes)), "\n")


def section_d(z: Zone, tests):
    print("## D. Même sexe imposé ou non (A brute, cumul ≥ 200)\n")
    for i in tests:
        dA = z.dist_brute(i)
        meme = z.voisins(dA, z.masque(i, cumul_min=200))
        deux = z.voisins(dA, z.masque(i, meme_sexe=False, cumul_min=200))
        autres = [z.prenom[j] for j in deux if z.sexe[j] != z.sexe[i]]
        p, x = z.couples[i]
        print(f"### {p} ({SEXE[x]})\n")
        print(f"Sur les deux sexes, {len(autres)} voisin(s) de l'autre sexe sur {len(deux)}"
              + (" : " + ", ".join(autres) if autres else "") + ".\n")
        print(md_table(colonnes(z, {"même sexe": meme, "deux sexes": deux}, sexe=True)), "\n")


def section_e(z: Zone, tests):
    print("## E. Familles orthographiques (même forme normalisée, même sexe)\n")
    print("Dernière colonne : parmi les 10 voisins A (cumul ≥ 200), combien sont une variante "
          "orthographique d'un autre voisin de la même liste (doublons visuels).\n")
    fam = pd.DataFrame({"norm": z.norm, "sexe": z.sexe, "prenom": z.prenom, "cumul": z.cumul})
    taille = fam.groupby(["norm", "sexe"])["prenom"].transform("size")
    gros = fam[fam.cumul >= 200]
    tg = taille[gros.index]
    print(f"Sur les {len(gros)} couples de cumul ≥ 200, {(tg > 1).sum()} ont au moins une variante "
          f"orthographique du même sexe dans le fichier (toutes tailles confondues).\n")
    rows = []
    cibles = list(tests) + [z.idx[c] for c in _top_cumul(z, 10) if z.idx[c] not in tests]
    for i in cibles:
        f = fam[(fam.norm == z.norm[i]) & (fam.sexe == z.sexe[i])].sort_values("cumul", ascending=False)
        variantes = ", ".join(f"{p} ({int(c)})" for p, c in zip(f.prenom, f.cumul) if p != z.prenom[i])
        dA = z.dist_brute(i)
        vois = z.voisins(dA, z.masque(i, cumul_min=200))
        nv = sum(z.norm[j] == z.norm[i] for j in vois)
        formes = pd.Series([z.norm[j] for j in vois]).value_counts()
        doublons = int((formes - 1).clip(lower=0).sum())
        rows.append({"prénom": z.libelle(i, True), "variantes (cumul)": variantes or "—",
                     "variantes du prénom parmi ses 10 voisins A": nv,
                     "voisins A variantes les uns des autres": doublons})
    print(md_table(pd.DataFrame(rows)), "\n")


def _top_cumul(z: Zone, n):
    ordre = np.argsort(-z.cumul, kind="stable")[:n]
    return [z.couples[j] for j in ordre]


def section_f(z: Zone):
    print("## F. Entrée multiple (A brute, même sexe, cumul ≥ 200)\n")
    print("Trois lectures : voisins du **centre** (courbe moyenne des prénoms choisis), voisins "
          "**communs** (somme des distances à chacun), et ce que permettrait le navigateur avec des "
          "listes précalculées : la **fusion** des listes de chaque prénom (prénoms présents dans "
          "toutes les listes, classés par somme des distances), avec des listes de 10 ou de 20.\n")
    for a, b in PAIRES:
        i, j = z.idx[a], z.idx[b]
        di, dj = z.dist_brute(i), z.dist_brute(j)
        dij = float(di[j])
        d_centre = z.dist_brute_vers((z.M[i] + z.M[j]) / 2)
        d_commun = di + dj
        m = z.masque(i, cumul_min=200, exclure=(j,))
        lc, lco = z.voisins(d_centre, m), z.voisins(d_commun, m)
        fusions = {}
        for n in (10, 20):
            li = z.voisins(di, z.masque(i, cumul_min=200, exclure=(j,)), n=n)
            lj = z.voisins(dj, z.masque(j, cumul_min=200, exclure=(i,)), n=n)
            inter = sorted(set(li) & set(lj), key=lambda x: d_commun[x])
            fusions[n] = inter
        print(f"### {a[0]} + {b[0]} ({SEXE[a[1]]}) — distance entre les deux : {dij:.3f}\n")
        print(f"Centre et communs ont {len(set(lc) & set(lco))} voisins en commun sur {NB_VOISINS}. "
              f"Fusion de listes de 10 : {len(fusions[10])} prénoms dans les deux listes, dont "
              f"{len(set(fusions[10]) & set(lco))} parmi les 10 communs ; listes de 20 : "
              f"{len(fusions[20])} prénoms, dont {len(set(fusions[20]) & set(lco))} parmi les 10 communs.\n")
        print(md_table(colonnes(z, {"centre": lc, "communs": lco,
                                    "fusion, listes de 10": fusions[10][:NB_VOISINS],
                                    "fusion, listes de 20": fusions[20][:NB_VOISINS]})), "\n")


def section_g(dpt: pd.DataFrame, codes, nat: Zone):
    print("## G. Département : les mêmes listes (A brute) calculées dans la zone\n")
    agg = dpt.groupby(["dpt", "prenom", "sexe"])["valeur"].sum()
    par_dpt = agg.groupby("dpt").agg(tous="size", c100=lambda x: int((x >= 100).sum()),
                                     c200=lambda x: int((x >= 200).sum()))
    print(f"Sur les {len(par_dpt)} départements : {int(par_dpt.tous.sum())} couples au total, "
          f"{int(par_dpt.c100.sum())} de cumul ≥ 100 (de {int(par_dpt.c100.min())} à "
          f"{int(par_dpt.c100.max())} par département), {int(par_dpt.c200.sum())} de cumul ≥ 200. "
          f"Poids brut de {NB_VOISINS} voisins par couple de cumul ≥ 100 : "
          f"≈ {int(par_dpt.c100.sum()) * NB_VOISINS * 12 / 1000:.0f} ko avant gzip, "
          f"répartis dans les {len(par_dpt)} × 32 fichiers de séries.\n")
    for code in codes:
        sub = dpt[dpt.dpt == code].drop(columns="dpt")
        t0 = time.time()
        z = Zone(sub, ["sexe", "annee"])
        dt = time.time() - t0
        rows = [{"plancher": "tous", "couples candidats": len(z.couples)}]
        for c in (50, 100, 200):
            rows.append({"plancher": f"cumul ≥ {c}", "couples candidats": int((z.cumul >= c).sum())})
        rows.append({"plancher": "max annuel ≥ 10", "couples candidats": int((z.maxi >= 10).sum())})
        print(f"### Département {code} — {len(z.couples)} couples, matrices construites en {dt:.1f} s\n")
        print(md_table(pd.DataFrame(rows)), "\n")
        for p, x in (("LOUISE", "2"), ("GABRIEL", "1")):
            if (p, x) not in z.idx:
                print(f"{p} absent du département {code}.\n")
                continue
            i = z.idx[(p, x)]
            dA = z.dist_brute(i)
            listes = {f"{code}, tous": z.voisins(dA, z.masque(i)),
                      f"{code}, cumul ≥ 100": z.voisins(dA, z.masque(i, cumul_min=100)),
                      "France, cumul ≥ 200": z.voisins(nat.dist_brute(nat.idx[(p, x)]),
                                                        nat.masque(nat.idx[(p, x)], cumul_min=200))}
            listes["France, cumul ≥ 200"] = [nat.couples[j] for j in listes["France, cumul ≥ 200"]]
            print(f"**{p} ({SEXE[x]})** — dans le département : pic {int(z.pic[i])}, max annuel "
                  f"{int(z.maxi[i])}, {int(z.presence[i])} années présentes\n")
            n = NB_VOISINS
            df = pd.DataFrame({"rang": range(1, n + 1)})
            for k, v in listes.items():
                df[k] = [(z.libelle(v[r]) if k.startswith(code) else v[r][0]) if r < len(v) else ""
                         for r in range(n)]
            print(md_table(df), "\n")


def section_cout(z: Zone):
    print("## H. Coût du précalcul « toutes paires » (étape 2), national\n")
    rows = []
    for c in (0, 200, 1000):
        sel = np.flatnonzero(z.cumul >= c)
        F = z.M[sel].astype(np.float32)
        n = len(sel)
        bloc = min(500, n)
        t0 = time.time()
        for deb in range(0, bloc, 100):
            b = F[deb:deb + 100]
            d2 = (F ** 2).sum(1)[None, :] + (b ** 2).sum(1)[:, None] - 2 * b @ F.T
            np.argpartition(d2, NB_VOISINS + 1, axis=1)[:, :NB_VOISINS + 1]
        dt = (time.time() - t0) * n / bloc
        octets = n * NB_VOISINS * 12
        rows.append({"plancher": "tous" if c == 0 else f"cumul ≥ {c}", "couples": n,
                     "temps toutes paires (s)": round(dt, 1),
                     "poids brut des voisins (ko)": round(octets / 1000)})
    print("Temps extrapolé d'un bloc de 500 lignes (numpy float32, un cœur) ; poids = "
          f"{NB_VOISINS} voisins × ≈ 12 octets par couple, avant gzip.\n")
    print(md_table(pd.DataFrame(rows)), "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("parquet")
    ap.add_argument("--dpt", action="append", default=[], help="code département (répétable)")
    args = ap.parse_args()

    t0 = time.time()
    nat, dpt = lire_parquet(Path(args.parquet))
    z = Zone(nat, ["sexe", "annee"])
    print(f"<!-- {len(z.couples)} couples nationaux, matrices construites en {time.time() - t0:.1f} s -->\n")
    rare, nb_rares = choisir_rare(z)
    tests = [z.idx[c] for c in TESTS] + [z.idx[rare]]
    print(f"Prénoms tests : {', '.join(f'{p} ({SEXE[x]})' for p, x in TESTS)} et, pour le rare, "
          f"{rare[0]} ({SEXE[rare[1]]}), premier par ordre alphabétique des {nb_rares} couples "
          f"dont le max annuel est entre {RARE['max_min']} et {RARE['max_max']} et la présence entre "
          f"{RARE['presence_min']} et {RARE['presence_max']} années.\n")

    section_a(z, tests)
    section_b(z, tests)
    section_c(z, tests)
    section_d(z, tests)
    section_e(z, tests)
    section_f(z)
    if args.dpt:
        section_g(dpt, args.dpt, z)
    section_cout(z)
    print(f"<!-- terminé en {time.time() - t0:.1f} s -->")


if __name__ == "__main__":
    main()
