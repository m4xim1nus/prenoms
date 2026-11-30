#!/usr/bin/env python3
"""Banc d'essai des clés de regroupement des graphies d'un même prénom.

Exploration du cycle Graphies (novembre 2026), PAS le pipeline : ce script
imprime, en Markdown, les tableaux de `docs/GRAPHIES.md` à partir du Parquet
de l'édition 2025 du fichier des prénoms Insee (niveau France entière). Il
n'écrit aucun fichier : rediriger la sortie à la main.

Usage :
    cd pipeline && uv run python explo/graphies_candidats.py data/raw/prenoms-2025.parquet [--json ../site/static/data/2025]

Une famille = les couples (prénom, sexe) **du même sexe** qui ont la même clé.
Clés candidates, de la plus stricte à la plus large (chacune contient la
précédente) :
    K0  aucune       le prénom tel que l'Insee l'écrit (état actuel du site)
    K1  accents      normaliser() de l'index : NFD, sans diacritiques, minuscules (LÉA = LEA)
    K2  ponctuation  K1 sans tiret, espace ni apostrophe (LÉO-PAUL = LÉOPAUL)
    K3  graphie      K2, puis h non initial supprimé, y → i, lettres doublées réduites
                     (MATHÉO = MATTÉO = MATÉO, KYLIAN = KILLIAN, CHLOÉ = CLOE, LYAM = LIAM)
    K4  sonorité     K3 précédé de ph → f, qu → k, ck → k, c → k sauf devant e/i/y
                     (RAPHAËL = RAFAEL, ISAAC = ISHAK = ISAK)
Le --json (facultatif) pointe sur la sortie du pipeline pour mesurer le poids
gz réel des seaux de séries qu'une courbe de famille devrait charger.
"""

import argparse
import gzip
import json
import re
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prenoms_pipeline.indice import ajouter_indice  # noqa: E402
from prenoms_pipeline.load import lire_parquet  # noqa: E402
from prenoms_pipeline.normalise import normaliser  # noqa: E402

ANNEES = list(range(1900, 2026))
SEXE = {"1": "garçons", "2": "filles"}
TESTS = [
    ("JÉRÔME", "1"), ("CLÉMENT", "1"), ("LÉA", "2"), ("MATHÉO", "1"), ("KYLIAN", "1"),
    ("CHLOÉ", "2"), ("MAËL", "1"), ("NOAH", "1"), ("RAPHAËL", "1"), ("ISAAC", "1"),
    ("ALYA", "2"), ("JEAN-CLAUDE", "1"), ("ANAÏS", "2"),
]
PLANCHER_ANNEES_NAT = 20   # annees/nat/{annee}.json ne garde que les effectifs ≥ 20 (SPEC §2)
PLANCHER_PIC_DEMI_VIE = 500
PIC_MAX_DEMI_VIE = 2015


# --------------------------------------------------------------------------
# Clés
# --------------------------------------------------------------------------

def k0(p):
    return p


def k1(p):
    return normaliser(p)


def k2(p):
    return re.sub(r"[^a-z]", "", normaliser(p))


def _graphie(s):
    if not s:
        return s
    s = s[0] + s[1:].replace("h", "")
    s = s.replace("y", "i")
    return re.sub(r"(.)\1+", r"\1", s)


def k3(p):
    return _graphie(k2(p))


def k4(p):
    s = k2(p)
    s = s.replace("ph", "f").replace("qu", "k").replace("ck", "k")
    s = re.sub(r"c(?![eiy])", "k", s)
    return _graphie(s)


CLES = {"K0": k0, "K1": k1, "K2": k2, "K3": k3, "K4": k4}
LIBELLE = {"K0": "aucune", "K1": "accents", "K2": "ponctuation", "K3": "graphie", "K4": "sonorité"}


def md_table(df, floatfmt="{:.2f}"):
    cols = list(df.columns)
    lines = ["| " + " | ".join(str(c) for c in cols) + " |",
             "|" + "|".join("---" for _ in cols) + "|"]
    for _, row in df.iterrows():
        cells = []
        for c in cols:
            v = row[c]
            if isinstance(v, (float, np.floating)):
                cells.append(f"{int(v)}" if float(v).is_integer() else floatfmt.format(v))
            elif isinstance(v, (int, np.integer)):
                cells.append(f"{int(v):,}".replace(",", " "))
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def fmt(n):
    return f"{int(n):,}".replace(",", " ")


def demi_vie(v):
    """Années entre le pic et la première année ≤ moitié du pic ; None si jamais."""
    i = int(v.argmax())
    apres = np.where(v[i:] <= v[i] / 2)[0]
    return (ANNEES[i], int(apres[0]) if len(apres) else None)


# --------------------------------------------------------------------------
# Données
# --------------------------------------------------------------------------

def charger(chemin):
    nat, dpt = lire_parquet(chemin)
    nat = ajouter_indice(nat, ["sexe", "annee"])
    val = nat.pivot_table(index=["sexe", "prenom"], columns="annee", values="valeur",
                          fill_value=0, aggfunc="first").reindex(columns=ANNEES, fill_value=0)
    ind = nat.pivot_table(index=["sexe", "prenom"], columns="annee", values="indice",
                          fill_value=0.0, aggfunc="first").reindex(columns=ANNEES, fill_value=0.0)
    cp = pd.DataFrame(index=val.index)
    cp["cumul"] = val.sum(axis=1)
    cp["v2025"] = val[2025]
    cp["pic"] = [str(ANNEES[i]) for i in val.values.argmax(axis=1)]
    for k, f in CLES.items():
        cp[k] = [f(p) for p in cp.index.get_level_values("prenom")]
    return nat, dpt, val, ind, cp


# --------------------------------------------------------------------------
# Sections
# --------------------------------------------------------------------------

def section_a(nat, val):
    print("## A. L'artefact des accents, année par année (France entière)\n")
    print("Part des naissances du fichier portant une graphie accentuée (au moins un "
          "diacritique), et quelques couples témoins. Une variation brutale d'une "
          "année sur l'autre ne peut pas venir des parents.\n")
    acc = nat["prenom"] != nat["prenom"].map(normaliser).str.upper()
    part = (nat.loc[acc].groupby("annee")["valeur"].sum() / nat.groupby("annee")["valeur"].sum() * 100)
    annees = [1900, 1920, 1940, 1950, 1960, 1970, 1980, 1990, 2000] + list(range(2004, 2016)) + [2018, 2020, 2022, 2025]
    print(md_table(pd.DataFrame({"année": annees, "% accentué": [round(part[a], 1) for a in annees]}), "{:.1f}"))
    print()
    temoins = [("CLÉMENT", "CLEMENT", "1"), ("LÉA", "LEA", "2"), ("JÉRÔME", "JEROME", "1"),
               ("THÉO", "THEO", "1"), ("CHLOÉ", "CHLOE", "2"), ("HÉLÈNE", "HELENE", "2")]
    cols = [1974, 1990, 2000, 2005, 2008, 2009, 2010, 2011, 2012, 2013, 2015, 2025]
    rows = []
    for a, s_, x in temoins:
        for p in (a, s_):
            r = {"graphie": f"{p} ({SEXE[x][0]})"}
            for c in cols:
                r[str(c)] = int(val.loc[(x, p), c]) if (x, p) in val.index else 0
            rows.append(r)
    print(md_table(pd.DataFrame(rows)))
    print()


def section_b(cp):
    print("## B. Couverture des clés (couples France entière, 1900-2025)\n")
    print("« Hors dominante » : naissances cumulées des graphies qui ne sont pas la plus "
          "donnée de leur famille, c'est-à-dire ce qui change sur une courbe quand on "
          "regroupe.\n")
    tot = cp["cumul"].sum()
    rows = []
    for k in CLES:
        g = cp.groupby(["sexe", k])["cumul"]
        n = g.size()
        s = g.agg(["sum", "max"])
        rows.append({
            "clé": f"{k} {LIBELLE[k]}",
            "familles": len(n),
            "familles ≥ 2 graphies": int((n > 1).sum()),
            "couples dans ces familles": int(n[n > 1].sum()),
            "graphies max": int(n.max()),
            "naissances hors dominante": fmt(s["sum"].sum() - s["max"].sum()),
            "% du fichier": round(100 * (s["sum"].sum() - s["max"].sum()) / tot, 2),
        })
    print(md_table(pd.DataFrame(rows)))
    print()
    print("Familles les plus nombreuses en K4, avec leurs cinq graphies les plus données :\n")
    g = cp.groupby(["sexe", "K4"])
    taille = g.size().sort_values(ascending=False).head(12)
    rows = []
    for (x, k), n in taille.items():
        m = cp[(cp.index.get_level_values("sexe") == x) & (cp["K4"] == k)].sort_values("cumul", ascending=False)
        rows.append({"famille": k, "sexe": SEXE[x], "graphies": n, "cumul": fmt(m["cumul"].sum()),
                     "premières graphies": ", ".join(m.index.get_level_values("prenom")[:5])})
    print(md_table(pd.DataFrame(rows)))
    print()


def section_c(cp):
    print("## C. Familles des prénoms tests\n")
    print("Toutes les graphies de la famille K4 (sonorité) du prénom test, avec la "
          "plus petite clé qui les rattache au test (K1 = déjà avec les accents seuls). "
          "Limité aux 10 plus données.\n")
    for p, x in TESTS:
        ref = cp.loc[(x, p)]
        m = cp[(cp.index.get_level_values("sexe") == x) & (cp["K4"] == ref["K4"])].copy()
        m = m.sort_values("cumul", ascending=False)
        recent = m.sort_values("v2025", ascending=False).index[0][1]
        print(f"### {p} ({SEXE[x]}) — {len(m)} graphies en K4, "
              f"dominante sur le siècle : {m.index[0][1]}, en 2025 : {recent}\n")
        rows = []
        for (_, q), r in m.head(10).iterrows():
            depuis = next(k for k in CLES if r[k] == ref[k])
            rows.append({"graphie": q, "cumul": fmt(r["cumul"]), "2025": fmt(r["v2025"]),
                         "pic": r["pic"], "part du cumul %": round(100 * r["cumul"] / m["cumul"].sum(), 1),
                         "rattachée dès": depuis})
        print(md_table(pd.DataFrame(rows), "{:.1f}"))
        tailles = " · ".join(f"{k} : {int((cp.xs(x, level='sexe')[k] == ref[k]).sum())}" for k in CLES)
        print(f"\nGraphies dans la famille selon la clé : {tailles}.\n")


def section_d(cp):
    print("## D. Faux amis possibles\n")
    print("Ce qu'une clé large réunit **au-delà des accents** : dans chaque famille K3 "
          "ou K4, on regroupe les graphies par clé K1 (accents seuls) et on garde les "
          "familles dont la **deuxième** sous-famille pèse ≥ 5 000 naissances. Ce sont "
          "les fusions qui se voient sur une courbe : variantes d'un même prénom, ou "
          "deux prénoms distincts confondus. Triées par le poids de la deuxième "
          "sous-famille.\n")
    for k in ["K3", "K4"]:
        rows = []
        for (x, kk), m in cp.groupby(["sexe", k]):
            sous = m.groupby("K1")["cumul"].sum().sort_values(ascending=False)
            if len(sous) < 2 or sous.iloc[1] < 5000:
                continue
            desc = []
            for k1v, c in sous.head(4).items():
                mm = m[m["K1"] == k1v].sort_values("cumul", ascending=False)
                (_, q), r = next(mm.iterrows())
                desc.append(f"{q} {fmt(c)} ({r['pic']})")
            rows.append({"sexe": SEXE[x], "2e": sous.iloc[1], "sous-familles K1 (cumul, pic de la graphie dominante)": " · ".join(desc)})
        df = pd.DataFrame(rows).sort_values("2e", ascending=False)
        n = len(df)
        df = df.drop(columns="2e").head(30)
        print(f"### {k} {LIBELLE[k]} — {n} familles\n")
        print(md_table(df))
        print()


def section_e(cp):
    print("## E. Le top 2025 par graphie et par famille (France entière)\n")
    print("Chaque famille est nommée par sa graphie la plus donnée en 2025 ; entre "
          "parenthèses, le nombre de graphies présentes en 2025 et le rang de la "
          "graphie dominante seule (K0).\n")
    for x in ["1", "2"]:
        c = cp.xs(x, level="sexe")
        c = c[c["v2025"] > 0]
        rang0 = c["v2025"].rank(ascending=False, method="min").astype(int)
        df = pd.DataFrame({"rang": range(1, 21)})
        for k in ["K0", "K1", "K3", "K4"]:
            g = c.groupby(k)
            fam = g["v2025"].sum().sort_values(ascending=False).head(20)
            noms = []
            for kk, v in fam.items():
                m = c[c[k] == kk].sort_values("v2025", ascending=False)
                dom = m.index[0]
                extra = "" if k == "K0" else f" ({len(m)}, K0 {rang0[dom]}ᵉ)"
                noms.append(f"{dom} {fmt(v)}{extra}")
            df[f"{k} {LIBELLE[k]}"] = noms
        print(f"### {SEXE[x].capitalize()}\n")
        print(md_table(df))
        print()


def section_f(nat, cp):
    print("## F. Popularité d'une famille\n")
    print("Deux formules candidates, pour le sexe et l'année :\n")
    print("- **F1 somme** : `indice_famille = Σ indice_graphie` = `(Σ valeur / T) × N`, "
          "avec `N` = nombre de **graphies** diffusées. Additive, calculable dans le "
          "navigateur depuis les séries existantes. Lecture : « 100 = cent fois la "
          "graphie moyenne ».")
    print("- **F2 recalculée** : `(Σ valeur / T) × N_fam`, avec `N_fam` = nombre de "
          "**familles** diffusées. Lecture : « cent fois la famille moyenne » ; "
          "demande un `N_fam` par (sexe, année, zone) et par clé, et ne se compare plus "
          "aux popularités des graphies seules.\n")
    rows = []
    for k in ["K1", "K3", "K4"]:
        for a in [1974, 2000, 2025]:
            y = nat[nat["annee"] == a]
            for x in ["1", "2"]:
                yy = y[y["sexe"] == x]
                n = len(yy)
                nf = yy["prenom"].map(CLES[k]).nunique()
                rows.append({"clé": k, "année": str(a), "sexe": SEXE[x], "N graphies": n,
                             "N familles": nf, "N_fam / N": round(nf / n, 3)})
    print(md_table(pd.DataFrame(rows), "{:.3f}"))
    print("\nF2 = F1 × `N_fam / N` : le rapport ne dépend que du sexe, de l'année et de "
          "la clé, pas du prénom. Exemples (K4) :\n")
    rows = []
    for p, x in [("MATHÉO", "1"), ("KYLIAN", "1"), ("ALYA", "2"), ("LÉA", "2"), ("GABRIEL", "1"), ("LOUISE", "2")]:
        k = cp.loc[(x, p), "K4"]
        for a in [2000, 2025]:
            yy = nat[(nat["annee"] == a) & (nat["sexe"] == x)]
            membres = yy[yy["prenom"].map(k4) == k]
            seule = yy.loc[yy["prenom"] == p, "indice"]
            nf = yy["prenom"].map(k4).nunique()
            f1 = membres["indice"].sum()
            rows.append({"prénom": p, "année": str(a), "indice graphie seule": float(seule.iloc[0]) if len(seule) else 0.0,
                         "F1 somme": round(f1, 2), "F2 recalculée": round(f1 * nf / len(yy), 2),
                         "graphies présentes": len(membres)})
    print(md_table(pd.DataFrame(rows)))
    print()


def section_g(val, cp):
    print("## G. Effet sur une mesure qui en dépend : la demi-vie\n")
    print(f"Demi-vie = années entre le pic et la première année à la moitié du pic ou "
          f"moins, pour les séries de pic ≥ {PLANCHER_PIC_DEMI_VIE} naissances culminant "
          f"au plus tard en {PIC_MAX_DEMI_VIE}. Mesure de la vidéo Fouloscopie (carte "
          f"d'identité d'un prénom, `BACKLOG.md` `[creuser]`).\n")
    rows = []
    courtes = {}
    for k in CLES:
        fam = val.groupby([cp.index.get_level_values("sexe"), cp[k].values]).sum()
        res = []
        for idx, v in zip(fam.index, fam.values):
            if v.max() < PLANCHER_PIC_DEMI_VIE:
                continue
            pic, hl = demi_vie(v)
            if pic > PIC_MAX_DEMI_VIE or hl is None:
                continue
            res.append((idx, pic, hl))
        hl = np.array([r[2] for r in res])
        rows.append({"clé": f"{k} {LIBELLE[k]}", "séries": len(res), "médiane (ans)": float(np.median(hl)),
                     "demi-vie ≤ 1 an": int((hl <= 1).sum()), "dont pic 2009-2011": int(sum(1 for r in res if r[2] <= 1 and 2009 <= r[1] <= 2011))})
        courtes[k] = res
    print(md_table(pd.DataFrame(rows), "{:.1f}"))
    print("\nLes demi-vies ≤ 1 an en K0, et ce qu'elles deviennent en K1 :\n")
    k1fam = {idx: (pic, hl) for idx, pic, hl in courtes["K1"]}
    rows = []
    for (x, p), pic, hl in sorted(courtes["K0"], key=lambda r: (r[1], r[0][1])):
        if hl > 1:
            continue
        r1 = k1fam.get((x, k1(p)))
        rows.append({"graphie": f"{p} ({SEXE[x][0]})", "pic": str(pic), "demi-vie K0": hl,
                     "pic K1": str(r1[0]) if r1 else "après 2015", "demi-vie K1": r1[1] if r1 else "—"})
    print(md_table(pd.DataFrame(rows)))
    print()


def section_h(nat, cp, json_dir):
    print("## H. Coût\n")
    print("**Index des familles** (familles ≥ 2 graphies seulement, `{sexe: [[graphie, …], …]}`, "
          "graphies triées par cumul) — un seul fichier national :\n")
    rows = []
    for k in ["K1", "K3", "K4"]:
        d = {}
        for (x, kk), m in cp.groupby(["sexe", k]):
            if len(m) > 1:
                d.setdefault(x, []).append(list(m.sort_values("cumul", ascending=False).index.get_level_values("prenom")))
        raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
        rows.append({"clé": k, "familles": sum(len(v) for v in d.values()),
                     "brut ko": round(len(raw) / 1024, 1), "gz ko": round(len(gzip.compress(raw, 9)) / 1024, 1)})
    print(md_table(pd.DataFrame(rows), "{:.1f}"))
    print()

    print("**Courbe d'une famille calculée dans le navigateur** : il faut charger le seau "
          "`series/nat` de chaque graphie (crc32 mod 256). Seaux distincts par famille "
          "≥ 2 graphies :\n")
    rows = []
    poids = {}
    if json_dir:
        for f in (Path(json_dir) / "series" / "nat").glob("*.json"):
            poids[f.stem] = len(gzip.compress(f.read_bytes(), 6)) / 1024
    for k in ["K1", "K3", "K4"]:
        seaux = []
        for _, m in cp.groupby(["sexe", k]):
            if len(m) > 1:
                seaux.append({f"{zlib.crc32(q.encode()) % 256:02x}" for q in m.index.get_level_values("prenom")})
        n = np.array([len(s) for s in seaux])
        r = {"clé": k, "médiane": float(np.median(n)), "p95": float(np.percentile(n, 95)), "max": int(n.max())}
        if poids:
            ko = np.array([sum(poids[s] for s in ss) for ss in seaux])
            r.update({"gz p95 ko": round(float(np.percentile(ko, 95)), 0), "gz max ko": round(float(ko.max()), 0)})
        rows.append(r)
    print(md_table(pd.DataFrame(rows), "{:.0f}"))
    if poids:
        print(f"\n(Seau `series/nat` : {np.median(list(poids.values())):.0f} ko gz en médiane ; "
              f"budget SPEC §2 pour l'ajout d'un prénom : 35 ko.)")
    print()

    print(f"**Top par famille avec les fichiers existants** : `annees/nat/{{annee}}.json` ne "
          f"garde que les graphies d'effectif ≥ {PLANCHER_ANNEES_NAT}. Ce qu'un top par "
          f"famille y perd en 2025 (les fichiers département gardent tout) :\n")
    rows = []
    y = nat[nat["annee"] == 2025]
    for k in ["K1", "K3", "K4"]:
        for x in ["1", "2"]:
            yy = y[y["sexe"] == x].assign(cle=lambda d: d["prenom"].map(CLES[k]))
            plein = yy.groupby("cle")["valeur"].sum()
            tronq = yy[yy["valeur"] >= PLANCHER_ANNEES_NAT].groupby("cle")["valeur"].sum()
            top = plein.sort_values(ascending=False).head(200)
            perte = (top - tronq.reindex(top.index).fillna(0)) / top * 100
            r_plein = top.rank(ascending=False, method="first")
            r_tronq = tronq.sort_values(ascending=False).rank(ascending=False, method="first").reindex(top.index)
            rows.append({"clé": k, "sexe": SEXE[x], "perte max % (top 200)": round(float(perte.max()), 1),
                         "familles du top 200 qui changent de rang": int((r_plein != r_tronq).sum()),
                         "dont dans le top 20": int((r_plein.head(20) != r_tronq.head(20)).sum())})
    print(md_table(pd.DataFrame(rows), "{:.1f}"))
    print("\n**Séries de familles précalculées** (national, familles ≥ 2 graphies, même "
          "forme que `series/nat` : `[[valeur, indice] | null] × 126` par sexe, seau = "
          "crc32(graphie dominante) mod 256) :\n")
    rows = []
    ind_nat = nat.pivot_table(index=["sexe", "prenom"], columns="annee", values="indice", aggfunc="first").reindex(columns=ANNEES)
    vv = nat.pivot_table(index=["sexe", "prenom"], columns="annee", values="valeur", aggfunc="first").reindex(columns=ANNEES)
    for k in ["K1", "K3", "K4"]:
        seaux = {}
        for (x, kk), m in cp.groupby(["sexe", k]):
            if len(m) < 2:
                continue
            dom = m.sort_values("cumul", ascending=False).index[0][1]
            v = vv.loc[m.index].sum(min_count=1).values
            i = ind_nat.loc[m.index].sum(min_count=1).values
            serie = [None if np.isnan(a) else [int(a), round(float(b), 2)] for a, b in zip(v, i)]
            seaux.setdefault(zlib.crc32(dom.encode()) % 256, {}).setdefault(dom, {})[x] = serie
        gz = [len(gzip.compress(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(), 6)) / 1024 for d in seaux.values()]
        rows.append({"clé": k, "fichiers": len(gz), "gz médiane ko": round(float(np.median(gz)), 1),
                     "gz max ko": round(float(max(gz)), 1), "gz total Mo": round(sum(gz) / 1024, 2)})
    print(md_table(pd.DataFrame(rows), "{:.1f}"))
    print("\n**Nombre de fichiers** (SPEC §2 : 16 613 aujourd'hui, test à 18 000, limite "
          "Cloudflare 20 000) : séries de familles précalculées en national = +256 ; "
          "fichiers année par famille en national = +126 ; séries de familles par "
          "département = +3 232, **au-delà de la limite**. En département, la famille "
          "se calcule donc dans le navigateur (fichiers année complets, séries dans au "
          "plus 32 seaux).\n")


def popularite_f2(df, cle, zone):
    """Popularité F2 des familles : V_f × N_fam / T par (sexe, année[, dpt]).

    Calculée depuis les effectifs (jamais depuis des popularités arrondies) ;
    une famille est diffusée une année si au moins une de ses graphies l'est.
    """
    g = df.assign(fam=df["prenom"].map(cle)).groupby(zone + ["fam"], sort=False)["valeur"].sum().reset_index()
    tot = g.groupby(zone)["valeur"].transform("sum")
    n = g.groupby(zone)["valeur"].transform("size")
    return g.assign(T=tot, N=n, indice=g["valeur"] * n / tot)


def section_i(nat, dpt):
    print("## I. Contrôles de la popularité F2 (décision de Max, 30/11/2026)\n")
    print("`indice_f = V_f × N_K / T`, avec `V_f` = somme des effectifs des graphies de "
          "la famille, `T` = somme de tous les effectifs (inchangé), `N_K` = nombre de "
          "familles diffusées pour la clé K, par sexe, année (et département). K0 = "
          "formule actuelle du site. Calcul en float64 depuis les effectifs.\n")
    Z = ["sexe", "annee"]
    res = {k: popularite_f2(nat, CLES[k], Z) for k in ["K0", "K2", "K3"]}
    k0i = res["K0"].set_index(Z + ["fam"])
    rows = []
    # C1 : moyenne 1 (Σ indice = N_K), C2 : T identique entre clés
    for k, r in res.items():
        s_ = r.groupby(Z).agg(somme=("indice", "sum"), N=("N", "first"), T=("T", "first"))
        rows.append({"contrôle": f"C1 {k} : Σ indice = N_K (le prénom moyen vaut 1)", "écart max": float((s_["somme"] - s_["N"]).abs().max())})
    t0 = res["K0"].groupby(Z)["T"].first()
    for k in ["K2", "K3"]:
        rows.append({"contrôle": f"C2 {k} : T identique à K0", "écart max": float((res[k].groupby(Z)["T"].first() - t0).abs().max())})
    # C3 : F2 = F1 × N_K / N_K0, F1 = Σ des popularités K0 des graphies
    n0 = res["K0"].groupby(Z)["N"].first()
    for k in ["K2", "K3"]:
        d = nat.assign(fam=nat["prenom"].map(CLES[k]))
        f1 = d.merge(res["K0"][Z + ["fam", "indice"]].rename(columns={"fam": "prenom", "indice": "i0"}), on=Z + ["prenom"])
        f1 = f1.groupby(Z + ["fam"])["i0"].sum()
        r = res[k].set_index(Z + ["fam"])
        nk = r["N"]
        ratio = nk / n0.reindex(nk.index.droplevel("fam")).values
        ecart = ((f1.reindex(r.index) * ratio.values - r["indice"]) / r["indice"]).abs().max()
        rows.append({"contrôle": f"C3 {k} : F2 = (Σ popularités K0) × N_K / N_K0, écart relatif", "écart max": float(ecart)})
    # C4 : emboîtement — K3 calculé depuis les familles K2 = K3 calculé depuis les graphies
    fam2 = res["K2"].rename(columns={"fam": "prenom"})[Z + ["prenom", "valeur"]]
    via2 = popularite_f2(fam2, _graphie, Z).set_index(Z + ["fam"])["indice"]
    direct = res["K3"].set_index(Z + ["fam"])["indice"]
    rows.append({"contrôle": "C4 K3 depuis K2 = K3 depuis les graphies (k3 = graphie(k2))", "écart max": float((via2.reindex(direct.index) - direct).abs().max())})
    # C5 : un prénom sans variante n'est que remis à l'échelle
    d = nat.assign(fam=nat["prenom"].map(k2))
    d = d[d.groupby(Z + ["fam"])["prenom"].transform("size") == 1]
    d = d.merge(res["K0"][Z + ["fam", "indice", "N"]].rename(columns={"fam": "prenom", "indice": "i0", "N": "n0"}), on=Z + ["prenom"])
    d = d.merge(res["K2"][Z + ["fam", "indice", "N"]].rename(columns={"indice": "i2", "N": "n2"}), on=Z + ["fam"])
    rows.append({"contrôle": f"C5 K2, famille d'une seule graphie : indice K0 × N_K2 / N_K0 ({fmt(len(d))} cas)",
                 "écart max": float((d["i0"] * d["n2"] / d["n0"] - d["i2"]).abs().max())})
    # C6 : département, K2
    rd = popularite_f2(dpt, k2, Z + ["dpt"])
    sd = rd.groupby(Z + ["dpt"]).agg(somme=("indice", "sum"), N=("N", "first"))
    rows.append({"contrôle": f"C6 K2 par département ({rd['dpt'].nunique()} dont Mayotte) : Σ indice = N_K", "écart max": float((sd["somme"] - sd["N"]).abs().max())})
    # C7 : arrondi — sommer des popularités arrondies au centième au lieu des effectifs
    d = nat.assign(fam=nat["prenom"].map(k3))
    ar = d.merge(res["K0"][Z + ["fam", "indice"]].rename(columns={"fam": "prenom", "indice": "i0"}), on=Z + ["prenom"])
    ar = ar.assign(i0r=ar["i0"].round(2)).groupby(Z + ["fam"])[["i0", "i0r"]].sum()
    rows.append({"contrôle": "C7 K3 : Σ popularités arrondies − Σ exactes (à éviter : partir des effectifs)", "écart max": float((ar["i0r"] - ar["i0"]).abs().max())})
    print(md_table(pd.DataFrame(rows), "{:.2e}"))
    print()

    print("**Points de contrôle du site** (SPEC §2) et leur valeur en F2 :\n")
    rd0 = popularite_f2(dpt, k0, Z + ["dpt"]).set_index(Z + ["dpt", "fam"])["indice"]
    rd2 = rd.set_index(Z + ["dpt", "fam"])["indice"]
    rd3 = popularite_f2(dpt, k3, Z + ["dpt"]).set_index(Z + ["dpt", "fam"])["indice"]
    rows = []
    for p, x, a, z in [("GABRIEL", "1", 2025, None), ("LOUISE", "2", 2025, None), ("MARIE", "2", 1950, None),
                       ("GABRIEL", "1", 2025, "75"), ("JÉRÔME", "1", 1974, None), ("MATHÉO", "1", 2025, None)]:
        if z is None:
            v = [res[k].set_index(Z + ["fam"])["indice"].get((x, a, CLES[k](p)), np.nan) for k in ["K0", "K2", "K3"]]
        else:
            v = [s_.get((x, a, z, f(p)), np.nan) for s_, f in [(rd0, k0), (rd2, k2), (rd3, k3)]]
        rows.append({"prénom": p, "sexe": SEXE[x], "année": str(a), "zone": z or "France",
                     "K0 (actuel)": round(v[0], 2), "K2 (défaut)": round(v[1], 2), "K3 (regroupé)": round(v[2], 2)})
    print(md_table(pd.DataFrame(rows)))
    print("\nJÉRÔME 1974 en K0 ne compte que la graphie accentuée (1 500 naissances) ; "
          "en K2 la famille réunit JEROME (13 050) et les autres.\n")

    print("**La marche de 2010 sur une courbe** : rapport K2 / K0 de la popularité, "
          "pour des prénoms sans variante d'accent ni de ponctuation :\n")
    ans = [2005, 2008, 2009, 2010, 2011, 2012, 2015, 2025]
    rows = []
    for p, x in [("ARTHUR", "1"), ("JULES", "1"), ("ALICE", "2"), ("JADE", "2")]:
        r = {"prénom": p}
        for a in ans:
            i_0 = k0i["indice"].get((x, a, p), np.nan)
            i_2 = res["K2"].set_index(Z + ["fam"])["indice"].get((x, a, k2(p)), np.nan)
            r[str(a)] = round(i_2 / i_0, 3)
        rows.append(r)
    print(md_table(pd.DataFrame(rows), "{:.3f}"))
    print()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("parquet")
    ap.add_argument("--json", help="sortie du pipeline (site/static/data/2025) pour les poids réels")
    a = ap.parse_args()
    nat, dpt, val, ind, cp = charger(a.parquet)
    print("# Sortie du script\n")
    print(f"{fmt(len(cp))} couples (prénom, sexe) France entière, {fmt(cp['cumul'].sum())} naissances 1900-2025.\n")
    section_a(nat, val)
    section_b(cp)
    section_c(cp)
    section_d(cp)
    section_e(cp)
    section_f(nat, cp)
    section_g(val, cp)
    section_h(nat, cp, a.json)
    section_i(nat, dpt)


if __name__ == "__main__":
    main()
