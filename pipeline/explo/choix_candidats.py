#!/usr/bin/env python3
"""Banc d'essai du cycle « Aide au choix » (30/11/2026).

Exploration, PAS le pipeline : ce script imprime, en Markdown, les tableaux de
`docs/CHOIX.md` à partir du Parquet de l'édition 2025 du fichier des prénoms
Insee. L'étape 2 du cycle reprend les définitions retenues, pas ce fichier.

Usage :
    cd pipeline && uv run python explo/choix_candidats.py data/raw/prenoms-2025.parquet

Unité : la **famille K3** (« se prononce pareil », docs/GRAPHIES.md §6),
France entière, par sexe : un parent qui hésite sur MATTÉO veut savoir combien
d'enfants s'appellent [ma'teo], pas combien l'écrivent avec deux t.
Une famille est **nommée par sexe** : sa graphie la plus donnée depuis 2012
chez ce sexe (JEAN chez les garçons, JEANNE chez les filles, section A).

Conventions (pour un sexe) :
    indice     popularité F2 sur les familles K3 (valeur × N_K3 / T)
    M          log10(indice) par année, absent = effectif fictif 2 (docs/JUMEAUX.md §1)
    W          moyenne de M par fenêtre de 5 ans, 1901-1905 … 2021-2025 (25 fenêtres)
    D          moyenne de M par décennie, 1900-1909 … 2020-2025 (13 décennies)
    v2025      naissances 2025 de la famille (0 si absente)
"""

import argparse
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prenoms_pipeline.graphies import ANNEE_LIBELLE, cle_k2, cle_k3, fusionner, libelles  # noqa: E402
from prenoms_pipeline.indice import ajouter_indice  # noqa: E402
from prenoms_pipeline.jumeaux import matrice_log  # noqa: E402
from prenoms_pipeline.load import lire_parquet  # noqa: E402
from prenoms_pipeline.normalise import normaliser  # noqa: E402

ANNEES = list(range(1900, 2026))
FEN = 5
SIGMA = 0.25
SEXE = {"1": "garçons", "2": "filles"}
TRANCHES = [(0, 0, "absent en 2025"), (5, 19, "5 à 19"), (20, 49, "20 à 49"), (50, 99, "50 à 99"),
            (100, 199, "100 à 199"), (200, 499, "200 à 499"), (500, 999, "500 à 999"),
            (1000, 10**9, "1 000 et plus")]
AIMES = [("2", ["LOUISE", "ALICE"]), ("1", ["JULES", "LÉON"]), ("1", ["GABRIEL", "RAPHAËL"]),
         ("1", ["NOAH", "LIAM", "GABRIEL"]), ("2", ["CAMILLE", "MANON"]), ("2", ["JADE", "LOUISE"]),
         ("2", ["NOLWENN"]), ("1", ["MATTÉO"])]


def md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if isinstance(v, (float, np.floating)):
                cells.append(f"{int(v)}" if float(v).is_integer() else f"{v:.2f}".rstrip("0").rstrip("."))
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def gz_ko(obj) -> tuple[float, float]:
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()
    return len(s) / 1000, len(gzip.compress(s, 9)) / 1000


def noms_par_sexe(nat2: pd.DataFrame, l3: dict[str, str]) -> dict[tuple[str, str], str]:
    """{(sexe, libellé K3): graphie K2 la plus donnée depuis ANNEE_LIBELLE chez ce sexe (à défaut sur la période)}."""
    d = nat2.assign(famille=nat2["prenom"].map(l3).fillna(nat2["prenom"]))
    cum = d.groupby(["sexe", "famille", "prenom"])["valeur"].sum().rename("cum")
    rec = d[d["annee"] >= ANNEE_LIBELLE].groupby(["sexe", "famille", "prenom"])["valeur"].sum().rename("rec")
    t = pd.concat([cum, rec], axis=1).fillna(0).reset_index()
    t = t.sort_values(["sexe", "famille", "rec", "cum", "prenom"], ascending=[True, True, False, False, True])
    t = t.drop_duplicates(["sexe", "famille"])
    return {(x, f): p for x, f, p in zip(t["sexe"], t["famille"], t["prenom"])}


class Sexe:
    """Matrices d'un sexe sur les familles K3."""

    def __init__(self, k3: pd.DataFrame, x: str, noms: dict[tuple[str, str], str], l3: dict[str, str]):
        d = k3[k3["sexe"] == x]
        self.x = x
        self.cles, self.M = matrice_log(d, ANNEES)
        self.noms = [noms.get((x, c), c) for c in self.cles]
        self.idx = {c: i for i, c in enumerate(self.cles)}
        self.idx |= {m: self.idx[f] for m, f in l3.items() if f in self.idx}   # toute graphie K2 → sa famille
        self.W = self.M[:, 1:].reshape(len(self.cles), -1, FEN).mean(axis=2)
        self.D = np.stack([self.M[:, i:i + 10].mean(axis=1) for i in range(0, 126, 10)], axis=1)
        piv = d.pivot_table(index="prenom", columns="annee", values="valeur", aggfunc="first")
        self.V = piv.reindex(index=self.cles, columns=ANNEES).fillna(0).values
        self.v2025 = self.V[:, -1]
        self.maxi = self.V.max(axis=1)
        self.catalogue = (self.v2025 > 0) | (self.maxi >= 20)
        dec = np.stack([self.V[:, i:i + 10].sum(axis=1) for i in range(0, 126, 10)], axis=1)
        self.rang_dec = (-dec).argsort(axis=0, kind="stable").argsort(axis=0, kind="stable") + 1

    def nom(self, i) -> str:
        return self.noms[i]


# --------------------------------------------------------------------------
def section_noms(S: dict[str, Sexe], k3: pd.DataFrame) -> None:
    print("## A. Le nom d'une famille, par sexe\n")
    print("Le libellé K3 du cycle Graphies est choisi deux sexes confondus. Quand une famille réunit un "
          "prénom de garçon et son féminin muet (JEAN, JEANNE ; GABRIEL, GABRIELLE ; SIMON, SIMONE), "
          "l'un des deux sexes reçoit le nom de l'autre. Dans le top 2025 regroupé de la v1.3.1 :\n")
    rows = []
    for x, s in S.items():
        top = [i for i in np.argsort(-s.v2025, kind="stable")][:200]
        diff = [i for i in top if s.noms[i] != s.cles[i]]
        rows.append({"sexe": SEXE[x], "familles du top 200 dont le nom affiché n'est pas celui du sexe": len(diff),
                     "exemples (affiché en v1.3.1 → nom du sexe)": ", ".join(f"{s.cles[i]} → {s.noms[i]}" for i in diff[:10])})
    print(md(pd.DataFrame(rows)) + "\n")


def section_catalogue(S: dict[str, Sexe]) -> None:
    print("## B. Le catalogue : combien de familles, selon le plancher\n")
    rows = []
    for x, s in S.items():
        cum = s.V.sum(axis=1)
        for nom, m in [("toutes", np.ones(len(s.cles), bool)), ("max annuel ≥ 20", s.maxi >= 20),
                       ("**présent en 2025 ou max annuel ≥ 20** (retenu)", s.catalogue),
                       ("cumul ≥ 200", cum >= 200)]:
            rows.append({"sexe": SEXE[x], "plancher": nom, "familles": int(m.sum()),
                         "part des naissances 1900-2025 (%)": round(s.V[m].sum() / s.V.sum() * 100, 2),
                         "présentes en 2025": int((m & (s.v2025 > 0)).sum())})
    print(md(pd.DataFrame(rows)) + "\n")


def section_frequence(S: dict[str, Sexe]) -> None:
    print("## C. Naissances 2025 par famille : tranches\n")
    print("Familles du catalogue. « 1 sur N » = un bébé du sexe sur N, en 2025, porte un prénom du bas "
          "de la tranche.\n")
    for x, s in S.items():
        tot = s.v2025.sum()
        rows = []
        for lo, hi, nom in TRANCHES:
            m = s.catalogue & (s.v2025 >= lo) & (s.v2025 <= hi)
            ex = [i for i in np.argsort(-s.V.sum(axis=1), kind="stable") if m[i]][:6]
            rows.append({"tranche": nom, "familles": int(m.sum()),
                         "part des naissances 2025 (%)": round(s.v2025[m].sum() / tot * 100, 1),
                         "1 sur N": "—" if lo == 0 else f"{int(tot / lo):,}".replace(",", " "),
                         "exemples (plus fort cumul)": ", ".join(s.nom(i) for i in ex)})
        print(f"### {SEXE[x].capitalize()} — {int(tot):,} naissances 2025 dans le fichier\n".replace(",", " "))
        print(md(pd.DataFrame(rows)) + "\n")


def tendance(s: Sexe) -> np.ndarray:
    return s.M[:, -3:].mean(axis=1) - s.M[:, -8:-5].mean(axis=1)


def section_tendance(S: dict[str, Sexe]) -> None:
    print("## D. Tendance : popularité 2023-2025 contre 2018-2020\n")
    print("`t = mean(M[2023..2025]) − mean(M[2018..2020])`, affiché `10^t` (× 1,5 = hausse de moitié). "
          "Familles d'au moins 20 naissances en 2025 (plancher des tendances). Entre parenthèses : `10^t`.\n")
    for x, s in S.items():
        t = tendance(s)
        base = s.v2025 >= 20
        rows = []
        for nom, m in [("**en hausse** (× 1,5 et plus)", t >= np.log10(1.5)),
                       ("**stable**", np.abs(t) < np.log10(1.5)),
                       ("**en baisse** (÷ 1,5 et plus)", t <= -np.log10(1.5))]:
            mm = m & base
            ordre = [i for i in np.argsort(-s.v2025, kind="stable") if mm[i]][:10]
            rows.append({"classe": nom, "familles": int(mm.sum()),
                         "les plus donnés en 2025": ", ".join(f"{s.nom(i)} ({10 ** t[i]:.1f})" for i in ordre)})
        print(f"### {SEXE[x].capitalize()}\n")
        print(md(pd.DataFrame(rows)) + "\n")


def profils(s: Sexe) -> dict[str, np.ndarray]:
    """Définitions retenues (docs/CHOIX.md §2)."""
    D = s.D
    ok = s.v2025 >= 20
    intemporel = ok & (D.min(axis=1) >= -0.5) & (D.max(axis=1) - D.min(axis=1) <= 1.3)
    avant, creux, now = D[:, :5].max(axis=1), D[:, 6:10].min(axis=1), s.W[:, -1]
    revenu = ok & (avant >= 0) & (now >= 0) & (avant - creux >= 1) & (now - creux >= 1)
    nouveau = ok & (s.V[:, :90].max(axis=1) < 20)
    return {"intemporel": intemporel, "revenu": revenu, "nouveau": nouveau}


def section_profils(S: dict[str, Sexe]) -> None:
    print("## E. Profils : « intemporel », « revenu », « nouveau »\n")
    print("Familles d'au moins 20 naissances en 2025. `D` = log10 de la popularité moyenne par décennie :\n")
    print("- **intemporel** : `min(D) ≥ −0,5` (jamais moins d'un tiers du prénom moyen de la décennie) et "
          "`max(D) − min(D) ≤ 1,3` (jamais plus d'un facteur 20 entre deux décennies) ;")
    print("- **revenu** : au-dessus du prénom moyen dans une décennie d'avant 1950 et en 2021-2025, et au "
          "moins 10 fois moins donné au creux de 1960-1999 (décennie la plus basse) que ces deux sommets ;")
    print("- **nouveau** : jamais 20 naissances une année avant 1990.\n")
    var = []
    for x, s in S.items():
        D, ok = s.D, s.v2025 >= 20
        avant, creux, now = D[:, :5].max(1), D[:, 6:10].min(1), s.W[:, -1]
        var.append({"sexe": SEXE[x],
                    "intemporel `min ≥ 0`, `écart ≤ 1`": int((ok & (D.min(1) >= 0) & (D.max(1) - D.min(1) <= 1)).sum()),
                    "intemporel retenu": int(profils(s)["intemporel"].sum()),
                    "revenu, facteur 4": int((ok & (avant >= 0) & (now >= 0) & (avant - creux >= np.log10(4))
                                              & (now - creux >= np.log10(4))).sum()),
                    "revenu retenu (facteur 10)": int(profils(s)["revenu"].sum()),
                    "nouveau depuis 1980": int((ok & (s.V[:, :80].max(1) < 20)).sum()),
                    "nouveau retenu (1990)": int(profils(s)["nouveau"].sum()),
                    "nouveau depuis 2000": int((ok & (s.V[:, :100].max(1) < 20)).sum())})
    print("Variantes, en nombre de familles :\n")
    print(md(pd.DataFrame(var)) + "\n")
    for x, s in S.items():
        rows = []
        for nom, m in profils(s).items():
            ordre = [i for i in np.argsort(-s.v2025, kind="stable") if m[i]]
            rows.append({"profil": nom, "familles": int(m.sum()),
                         "les plus donnés en 2025": ", ".join(s.nom(i) for i in ordre[:(40 if nom != "nouveau" else 16)])})
        print(f"### {SEXE[x].capitalize()}\n")
        print(md(pd.DataFrame(rows)) + "\n")


def section_generation(S: dict[str, Sexe]) -> None:
    print("## F. « Pas celui de ma génération » : le top 100 d'une décennie\n")
    print("Parmi les 100 familles les plus données en 2025, celles qui étaient déjà dans le top 100 "
          "(naissances cumulées) d'une décennie :\n")
    for x, s in S.items():
        top = np.argsort(-s.v2025, kind="stable")[:100]
        rows = []
        for k in range(5, 12):
            exclus = [i for i in top if s.rang_dec[i, k] <= 100]
            rows.append({"décennie": f"années {1900 + 10 * k}", "du top 100 2025 écartés": len(exclus),
                         "exemples": ", ".join(s.nom(i) for i in exclus[:10])})
        print(f"### {SEXE[x].capitalize()}\n")
        print(md(pd.DataFrame(rows)) + "\n")


def distances(W: np.ndarray, cibles: list[int], centree: bool) -> np.ndarray:
    """Une ligne par prénom aimé : distance RMS de chaque famille à ce prénom, sur W centré ou non."""
    X = W - W.mean(axis=1, keepdims=True) if centree else W
    return np.array([np.sqrt(((X - X[c]) ** 2).mean(axis=1)) for c in cibles])


def correlations(W: np.ndarray, cibles: list[int]) -> np.ndarray:
    Wc = W - W.mean(axis=1, keepdims=True)
    U = Wc / (np.sqrt((Wc ** 2).sum(axis=1)) + 1e-12)[:, None]
    return np.array([U @ U[c] for c in cibles])


def section_ressemblance(S: dict[str, Sexe]) -> None:
    print("## G. « J'aime… » : ressemblance avec une liste de prénoms\n")
    print("Calculée dans le navigateur sur les 25 fenêtres `W` du catalogue (familles présentes en 2025 "
          "ou de max annuel ≥ 20, sauf les prénoms aimés). Pour chaque prénom aimé `a` :\n")
    print("- **A, même courbe** : `d_a = rms(W − W_a)` (distance brute de la vue Similaires) ;")
    print("- **C, même rythme** : corrélation entre `W` et `W_a` (vue Similaires) ;")
    print("- **B', même histoire** : `d_a = rms(Wc − Wc_a)` avec `Wc = W − moyenne(W)` : la même forme, "
          "à un facteur près (le niveau est laissé au filtre des naissances).\n")
    print("Et pour combiner plusieurs prénoms aimés : **moyenne** des `d_a` (les voisins communs), "
          "**min** (le plus proche de l'un d'eux), ou **noyau** `score = Σ_a exp(−(d_a / 0,25)²)` "
          "(proche d'un prénom aimé, et d'autant mieux classé qu'il est proche de plusieurs). "
          "Colonne « 50-199 » : B' noyau, filtré sur 50 à 199 naissances en 2025.\n")
    for x, aimes in AIMES:
        s = S[x]
        if any(p not in s.idx for p in aimes):
            print(f"### {' + '.join(aimes)} ({SEXE[x]})\n\nAbsent du catalogue : "
                  f"{[p for p in aimes if p not in s.idx]}\n")
            continue
        cibles = [s.idx[p] for p in aimes]
        base = s.catalogue.copy()
        base[cibles] = False
        A = distances(s.W, cibles, False).mean(axis=0)
        C = -correlations(s.W, cibles).mean(axis=0)
        Bp = distances(s.W, cibles, True)
        noyau = -np.exp(-(Bp / SIGMA) ** 2).sum(axis=0)
        variantes = {"A moyenne": A, "C moyenne": C, "B' moyenne": Bp.mean(axis=0),
                     "B' min": Bp.min(axis=0), "**B' noyau** (retenu)": noyau}
        cols = {}
        for nom, sc in variantes.items():
            if len(aimes) == 1 and nom in ("B' min", "B' moyenne"):
                continue
            cols[nom] = [s.nom(i) for i in np.argsort(sc, kind="stable") if base[i]][:10]
        f = base & (s.v2025 >= 50) & (s.v2025 <= 199)
        cols["B' noyau, 50-199"] = [f"{s.nom(i)} ({int(s.v2025[i])})" for i in np.argsort(noyau, kind="stable") if f[i]][:10]
        dist = ""
        if len(cibles) > 1:
            Bc = distances(s.W, cibles, True)
            dist = " — B' entre eux : " + ", ".join(
                f"{aimes[a]}–{aimes[b]} {Bc[a, cibles[b]]:.2f}" for a in range(len(cibles)) for b in range(a + 1, len(cibles)))
        print(f"### {' + '.join(s.nom(c) for c in cibles)} ({SEXE[x]}){dist}\n")
        print(md(pd.DataFrame({"rang": range(1, 11), **cols})) + "\n")


def section_geo(S: dict[str, Sexe], dpt3: pd.DataFrame) -> dict:
    print("## H. Prénoms « d'un département » : sur-représentation 1990-2025\n")
    print("`q = (naissances de la famille dans le département ÷ en France) ÷ (naissances du sexe dans le "
          "département ÷ en France)`, sur 1990-2025 ; retenu : le département de `q` maximal, si `q ≥ 3` et "
          "au moins 50 naissances de la famille dans le département sur la période.\n")
    d = dpt3[dpt3["annee"] >= 1990]
    fam = d.groupby(["sexe", "prenom", "dpt"])["valeur"].sum().rename("v").reset_index()
    nat = d.groupby(["sexe", "prenom"])["valeur"].sum().rename("vn").reset_index()
    tot_d = d.groupby(["sexe", "dpt"])["valeur"].sum().rename("td").reset_index()
    tot_n = d.groupby("sexe")["valeur"].sum().rename("tn").reset_index()
    f = fam.merge(nat, on=["sexe", "prenom"]).merge(tot_d, on=["sexe", "dpt"]).merge(tot_n, on="sexe")
    f["q"] = (f["v"] / f["vn"]) / (f["td"] / f["tn"])
    rows = []
    for vmin in [30, 50, 100]:
        g = f[f["v"] >= vmin].sort_values(["sexe", "prenom", "q"], ascending=[True, True, False]).drop_duplicates(["sexe", "prenom"])
        for x in "12":
            rows.append({"naissances dans le dpt ≥": vmin, "sexe": SEXE[x],
                         **{f"q ≥ {k}": int(((g["sexe"] == x) & (g["q"] >= k)).sum()) for k in (2, 3, 5)}})
    print(md(pd.DataFrame(rows)) + "\n")
    best = f[f["v"] >= 50].sort_values(["sexe", "prenom", "q"], ascending=[True, True, False]).drop_duplicates(["sexe", "prenom"])
    best = best[best["q"] >= 3]
    print("Exemples (par naissances 1990-2025 dans le département ; entre parenthèses, `q`) :\n")
    rows = []
    for code in ["29", "22", "56", "35", "2A", "2B", "64", "66", "67", "974", "971", "75", "93", "13", "12", "23"]:
        b = best[best["dpt"] == code].sort_values("v", ascending=False)
        noms = [S[x].nom(S[x].idx[p]) if p in S[x].idx else p for x, p in zip(b["sexe"], b["prenom"])]
        rows.append({"dpt": code, "familles": len(b),
                     "en tête": ", ".join(f"{n} ({q:.0f})" for n, q in zip(noms[:8], b["q"][:8]))})
    print(md(pd.DataFrame(rows)) + "\n")
    rows = []
    for x, p in [("2", "NOLWENN"), ("1", "GUILHEM"), ("1", "ENZO"), ("1", "YANN"), ("2", "LOUISE"),
                 ("1", "GABRIEL"), ("1", "LISANDRU"), ("1", "ENEKO")]:
        b = f[(f["sexe"] == x) & (f["prenom"] == p) & (f["v"] >= 50)].sort_values("q", ascending=False).head(1)
        for _, r in b.iterrows():
            rows.append({"prénom": p, "sexe": SEXE[x], "département de q max": r["dpt"], "q": round(r["q"], 1),
                         "naissances 1990-2025 dans le dpt": int(r["v"]), "retenu": "oui" if r["q"] >= 3 else "non"})
    print("Prénoms tests :\n")
    print(md(pd.DataFrame(rows)) + "\n")
    return {(r.sexe, r.prenom): (r.dpt, r.q) for r in best.itertuples()}


def section_poids(S: dict[str, Sexe], geo: dict) -> None:
    print("## I. Poids du catalogue (un fichier par sexe)\n")
    print("Une ligne par famille du catalogue ; fenêtres en `round(10 × W)` (pas de 0,1 en log10, ≈ 26 %).\n")
    rows = []
    for x, s in S.items():
        ids = np.flatnonzero(s.catalogue)
        Wq = np.round(s.W * 10).astype(int)
        base = [[s.cles[i], int(s.v2025[i])] for i in ids]
        variantes = {
            "clé, naissances 2025": base,
            "+ 25 fenêtres": [b + [Wq[i].tolist()] for b, i in zip(base, ids)],
            "+ tendance, profil, décennies, département, nom du sexe s'il diffère (format retenu)":
                [b + [0, "r", 1234, geo.get((x, s.cles[i]), ("",))[0], Wq[i].tolist()]
                 + ([s.nom(i)] if s.nom(i) != s.cles[i] else []) for b, i in zip(base, ids)],
        }
        for nom, obj in variantes.items():
            brut, gz = gz_ko(obj)
            rows.append({"sexe": SEXE[x], "contenu": nom, "lignes": len(ids), "brut (ko)": round(brut),
                         "gz (ko)": round(gz, 1)})
    print(md(pd.DataFrame(rows)) + "\n")


def section_sonorite(S: dict[str, Sexe]) -> None:
    print("## J. Sonorité : terminaisons et longueurs (familles d'au moins 20 naissances en 2025)\n")
    for x, s in S.items():
        ids = np.flatnonzero(s.v2025 >= 20)
        noms = [normaliser(s.nom(i)).replace("-", "").replace(" ", "") for i in ids]
        v = s.v2025[ids]
        fins = pd.Series(v, index=[n[-2:] for n in noms]).groupby(level=0).agg(["size", "sum"]).sort_values("sum", ascending=False)
        lon = pd.Series(v, index=[len(n) for n in noms]).groupby(level=0).agg(["size", "sum"])
        court = sum(r["size"] for k, r in lon.iterrows() if k <= 4)
        moyen = sum(r["size"] for k, r in lon.iterrows() if 5 <= k <= 6)
        long_ = sum(r["size"] for k, r in lon.iterrows() if k >= 7)
        comp = sum(1 for i in ids if "-" in s.nom(i) or " " in s.nom(i))
        print(f"- **{SEXE[x].capitalize()}** ({len(ids)} familles) : terminaisons les plus données en 2025 "
              + ", ".join(f"-{k} ({int(r['size'])})" for k, r in fins.head(8).iterrows())
              + f" ; courts (≤ 4 lettres) {int(court)}, moyens (5-6) {int(moyen)}, longs (≥ 7) {int(long_)} ; composés {comp}.")
    print()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("parquet", type=Path)
    a = ap.parse_args()
    nat, dpt = lire_parquet(a.parquet)
    l2 = libelles(nat, cle_k2)
    nat2 = fusionner(nat, l2, ["sexe", "annee"])
    dpt2 = fusionner(dpt, l2, ["sexe", "annee", "dpt"])
    l3 = libelles(nat2, cle_k3)
    k3 = ajouter_indice(fusionner(nat2, l3, ["sexe", "annee"]), ["sexe", "annee"])
    dpt3 = fusionner(dpt2, l3, ["sexe", "annee", "dpt"])
    noms = noms_par_sexe(nat2, l3)
    S = {x: Sexe(k3, x, noms, l3) for x in ("1", "2")}
    print("# Sortie du script (30/11/2026)\n")
    section_noms(S, k3)
    section_catalogue(S)
    section_frequence(S)
    section_tendance(S)
    section_profils(S)
    section_generation(S)
    section_ressemblance(S)
    geo = section_geo(S, dpt3)
    section_poids(S, geo)
    section_sonorite(S)


if __name__ == "__main__":
    main()
