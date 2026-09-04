#!/usr/bin/env python3
"""Banc d'essai du découpage des JSON et des planchers (phase 2).

Exploration, PAS le pipeline : ce script n'écrit aucun JSON du site. Il
mesure, sur les CSV de l'édition 2025 du fichier des prénoms Insee, le poids
gzip et le nombre de fichiers de plusieurs découpages candidats, pour que Max
choisisse (docs/SPEC.md). Sortie en Markdown, collée dans docs/DECOUPAGE.md.

Usage :
    python3 pipeline/explo/decoupage_json.py pipeline/data/raw

Le dossier doit contenir prenoms-2025-nat.csv, prenoms-2025-dpt.csv,
prenoms-2025-liste.csv et T35.csv.

Encodages mesurés (JSON compact, gzip niveau 6, poids en ko) :
    creux   {prenom: {sexe: [[annee, valeur, rang(, indice)], ...]}}
    dense   {prenom: {sexe: [[valeur, rang, indice] | null] * 126}}
    année   {sexe: [[prenom, valeur, rang, indice], ...]} trié par rang
"""

import argparse
import gzip
import json
import statistics
import sys
import unicodedata
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

MILLESIME = 2025
ANNEES = list(range(1900, MILLESIME + 1))
NB_ANNEES = len(ANNEES)
LIMITE_CLOUDFLARE = 20_000
DPT_TEMOINS = ["75", "59", "2A", "976"]
TEMOINS = [("MARIE", 2), ("JEAN", 1), ("MARTINE", 2), ("NATHALIE", 2),
           ("LOUISE", 2), ("GABRIEL", 1), ("SUZANNE", 2), ("CAMILLE", 2),
           ("CAMILLE", 1), ("PIERRE", 1)]
SEXE = {1: "garçons", 2: "filles"}


# --------------------------------------------------------------------------
# Outils
# --------------------------------------------------------------------------

def md_table(rows, cols):
    """Tableau Markdown depuis une liste de dicts."""
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        cells = []
        for c in cols:
            v = r.get(c, "")
            if isinstance(v, float):
                cells.append(f"{v:.1f}" if abs(v) < 100 else f"{v:.0f}")
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def ko_gz(texte):
    """Poids gzip (ko, une décimale) d'un texte JSON."""
    return len(gzip.compress(texte.encode("utf-8"), compresslevel=6)) / 1024


def stats_ko(tailles):
    t = sorted(tailles)
    return {"fichiers": len(t), "min ko": t[0], "médiane ko": statistics.median(t),
            "max ko": t[-1], "total ko": sum(t)}


def hash_seau(prenom, n):
    """Seau de hachage stable (crc32 du prénom tel qu'écrit par l'Insee)."""
    return zlib.crc32(prenom.encode("utf-8")) % n


def sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s)
                   if unicodedata.category(c) != "Mn").lower()


def ajouter_indice(df, cles):
    """indice = valeur / (T / N) par (sexe, periode[, dpt])."""
    g = df.groupby(cles)["valeur"]
    T = g.transform("sum")
    N = g.transform("size")
    df = df.copy()
    df["indice"] = (df["valeur"] / T * N).round(2)
    return df


def series_par_shard(df, cle_shard, avec_indice=True):
    """Construit le JSON creux de chaque shard et renvoie {shard: texte}.

    df doit contenir prenom, sexe, periode, valeur, rang(, indice) et une
    colonne `shard`. Une passe Python sur les lignes triées : assez rapide
    pour 4 M de lignes.
    """
    d = df.sort_values(["shard", "prenom", "sexe", "periode"])
    if avec_indice:
        pts = ("[" + d["periode"].astype(str) + "," + d["valeur"].astype(str) + ","
               + d["rang"].astype(str) + "," + d["indice"].astype(str) + "]")
    else:
        pts = ("[" + d["periode"].astype(str) + "," + d["valeur"].astype(str) + ","
               + d["rang"].astype(str) + "]")
    textes = {}
    cur_shard = cur_prenom = cur_sexe = None
    buf = []
    for shard, prenom, sexe, pt in zip(d["shard"].values, d["prenom"].values,
                                       d["sexe"].values, pts.values):
        if shard != cur_shard:
            if cur_shard is not None:
                buf.append("]}}")
                textes[cur_shard] = "".join(buf)
            buf = ["{", json.dumps(prenom, ensure_ascii=False), ':{"', str(sexe), '":[', pt]
            cur_shard, cur_prenom, cur_sexe = shard, prenom, sexe
            continue
        if prenom != cur_prenom:
            buf.append("]},")
            buf.append(json.dumps(prenom, ensure_ascii=False) + ':{"' + str(sexe) + '":[' + pt)
            cur_prenom, cur_sexe = prenom, sexe
        elif sexe != cur_sexe:
            buf.append('],"' + str(sexe) + '":[' + pt)
            cur_sexe = sexe
        else:
            buf.append("," + pt)
    if cur_shard is not None:
        buf.append("]}}")
        textes[cur_shard] = "".join(buf)
    return textes


def mesurer_shards(df, cle_shard, avec_indice=True):
    d = df.assign(shard=cle_shard)
    textes = series_par_shard(d, "shard", avec_indice)
    return {k: ko_gz(v) for k, v in textes.items()}


# --------------------------------------------------------------------------
# Sections
# --------------------------------------------------------------------------

def section_national(nat):
    print("## A. Séries nationales : stratégies de découpage\n")
    print("Encodage creux `[annee, valeur, rang, indice]` par (prénom, sexe). "
          "Requête typique : une courbe de 3 prénoms = jusqu'à 3 fichiers.\n")
    strategies = {
        "1 lettre": nat["prenom"].str[:1],
        "2 lettres": nat["prenom"].str[:2],
        "hash 64": nat["prenom"].map(lambda p: hash_seau(p, 64)),
        "hash 128": nat["prenom"].map(lambda p: hash_seau(p, 128)),
        "hash 256": nat["prenom"].map(lambda p: hash_seau(p, 256)),
        "hash 512": nat["prenom"].map(lambda p: hash_seau(p, 512)),
    }
    rows = []
    for nom, cle in strategies.items():
        tailles = mesurer_shards(nat, cle)
        s = stats_ko(list(tailles.values()))
        noms = nat.assign(shard=cle).groupby("shard")["prenom"].nunique()
        s.update({"stratégie": nom, "prénoms/fichier max": int(noms.max()),
                  "3 fichiers max ko": 3 * s["max ko"]})
        rows.append(s)
    print(md_table(rows, ["stratégie", "fichiers", "min ko", "médiane ko", "max ko",
                          "total ko", "prénoms/fichier max", "3 fichiers max ko"]))

    print("\n### Coût de l'encodage (hash 256, total des shards)\n")
    cle = strategies["hash 256"]
    rows = []
    t_sans = sum(mesurer_shards(nat, cle, avec_indice=False).values())
    t_avec = sum(mesurer_shards(nat, cle, avec_indice=True).values())
    # dense : 126 cases par (prénom, sexe), null quand absent
    d = nat.assign(shard=cle).sort_values(["shard", "prenom", "sexe", "periode"])
    tailles = []
    for shard, g in d.groupby("shard", sort=False):
        obj = {}
        for (p, s), gg in g.groupby(["prenom", "sexe"], sort=False):
            arr = [None] * NB_ANNEES
            for a, v, r, i in zip(gg["periode"], gg["valeur"], gg["rang"], gg["indice"]):
                arr[a - 1900] = [int(v), int(r), float(i)]
            obj.setdefault(p, {})[str(s)] = arr
        tailles.append(ko_gz(json.dumps(obj, ensure_ascii=False, separators=(",", ":"))))
    t_dense = sum(tailles)
    rows = [
        {"encodage": "creux `[annee, valeur, rang]` (indice recalculé côté navigateur depuis T/N)", "total ko": t_sans, "par rapport au creux avec indice": f"{t_sans / t_avec:.2f}"},
        {"encodage": "creux `[annee, valeur, rang, indice]`", "total ko": t_avec, "par rapport au creux avec indice": "1.00"},
        {"encodage": "dense 126 cases `[valeur, rang, indice] | null`", "total ko": t_dense, "par rapport au creux avec indice": f"{t_dense / t_avec:.2f}"},
    ]
    print(md_table(rows, ["encodage", "total ko", "par rapport au creux avec indice"]))
    print(f"\nLignes nationales : {len(nat)} ; prénoms : {nat['prenom'].nunique()} ; "
          f"couples (prénom, sexe) : {nat.groupby(['prenom', 'sexe']).ngroups}. "
          f"Part des couples présents toutes les années : "
          f"{(nat.groupby(['prenom', 'sexe']).size() == NB_ANNEES).mean() * 100:.1f} %.\n")


def section_departemental(dpt):
    print("## B. Séries départementales : stratégies de découpage\n")
    print("Même encodage creux. Requête typique : une courbe de 3 prénoms dans un "
          "département = jusqu'à 3 fichiers (ou 1 si les 3 prénoms tombent dans le "
          "même).\n")
    strategies = {
        "(dpt, 1 lettre)": dpt["dpt"] + "/" + dpt["prenom"].str[:1],
        "(dpt, hash 16)": dpt["dpt"] + "/" + dpt["prenom"].map(lambda p: str(hash_seau(p, 16))),
        "(dpt, hash 32)": dpt["dpt"] + "/" + dpt["prenom"].map(lambda p: str(hash_seau(p, 32))),
        "(dpt, hash 64)": dpt["dpt"] + "/" + dpt["prenom"].map(lambda p: str(hash_seau(p, 64))),
        "(hash 256) × 101 dpt": dpt["prenom"].map(lambda p: str(hash_seau(p, 256))),
    }
    rows = []
    for nom, cle in strategies.items():
        tailles = mesurer_shards(dpt, cle)
        s = stats_ko(list(tailles.values()))
        pire = max(tailles, key=tailles.get)
        s.update({"stratégie": nom, "pire fichier": pire, "3 fichiers max ko": 3 * s["max ko"]})
        rows.append(s)
    print(md_table(rows, ["stratégie", "fichiers", "min ko", "médiane ko", "max ko",
                          "total ko", "pire fichier", "3 fichiers max ko"]))
    par_dpt = dpt.groupby("dpt").size().sort_values()
    print(f"\nLignes départementales : {len(dpt)} ; prénoms : {dpt['prenom'].nunique()} ; "
          f"lignes par département : min {par_dpt.iloc[0]} ({par_dpt.index[0]}), "
          f"médiane {int(par_dpt.median())}, max {par_dpt.iloc[-1]} ({par_dpt.index[-1]}).")
    print("\nNote : dans « (hash 256) × 101 dpt », un fichier porte les 101 séries "
          "départementales d'un seau de prénoms ; la courbe d'un prénom dans un "
          "département charge donc tout le seau, mais changer de département ne "
          "recharge rien.\n")


def fichiers_annee(df, zone_col=None):
    """{ (zone, annee): (ko complet, ko tête rang<=100, nb prénoms) }."""
    res = {}
    cles = "periode" if zone_col is None else [zone_col, "periode"]
    for cle, g in df.groupby(cles):
        g = g.sort_values(["sexe", "rang"])
        obj = {str(s): [[p, int(v), int(r), float(i)] for p, v, r, i in
                        zip(gg["prenom"], gg["valeur"], gg["rang"], gg["indice"])]
               for s, gg in g.groupby("sexe")}
        tete = {s: [x for x in l if x[2] <= 100] for s, l in obj.items()}
        res[cle] = (ko_gz(json.dumps(obj, ensure_ascii=False, separators=(",", ":"))),
                    ko_gz(json.dumps(tete, ensure_ascii=False, separators=(",", ":"))),
                    len(g))
    return res


def section_annee(nat, dpt):
    print("## C. Fichiers « année » (zone, année) : top et tendances\n")
    print("`{sexe: [[prenom, valeur, rang, indice], ...]}` trié par rang Insee. Le "
          "top lit les `n` premières lignes ; les tendances chargent deux fichiers "
          "et les joignent dans le navigateur. « Tête » = rang ≤ 100 seulement.\n")
    rn = fichiers_annee(nat)
    rd = fichiers_annee(dpt, "dpt")
    rows = []
    for nom, res in [("France", rn), ("départements (tous)", rd)]:
        comp = [v[0] for v in res.values()]
        tete = [v[1] for v in res.values()]
        pire = max(res, key=lambda k: res[k][0])
        rows.append({"zone": nom, "fichiers": len(res), "complet médiane ko": statistics.median(comp),
                     "complet max ko": max(comp), "pire fichier": str(pire),
                     "tête médiane ko": statistics.median(tete), "tête max ko": max(tete),
                     "total complet ko": sum(comp), "total tête ko": sum(tete)})
    for d in DPT_TEMOINS:
        res = {k: v for k, v in rd.items() if k[0] == d}
        comp = [v[0] for v in res.values()]
        tete = [v[1] for v in res.values()]
        rows.append({"zone": f"dpt {d}", "fichiers": len(res), "complet médiane ko": statistics.median(comp),
                     "complet max ko": max(comp), "pire fichier": str(max(res, key=lambda k: res[k][0])),
                     "tête médiane ko": statistics.median(tete), "tête max ko": max(tete),
                     "total complet ko": sum(comp), "total tête ko": sum(tete)})
    print(md_table(rows, ["zone", "fichiers", "complet médiane ko", "complet max ko", "pire fichier",
                          "tête médiane ko", "tête max ko", "total complet ko", "total tête ko"]))
    print("\nFrance, quelques années (complet / tête, ko) : " + " ; ".join(
        f"{a} : {rn[a][0]:.0f} / {rn[a][1]:.1f}" for a in [1900, 1950, 2000, 2015, 2025]) + ".")
    print("\nTendances : une paire d'années = 2 fichiers complets, soit au pire "
          f"{2 * max(v[0] for v in rn.values()):.0f} ko gz en France et "
          f"{2 * max(v[0] for v in rd.values()):.0f} ko dans le pire département.")
    # Variante : si le plancher des tendances s'applique aux deux années, le
    # fichier « année » peut ne contenir que les prénoms au-dessus du plancher
    # (le top n'a besoin que des rangs ≤ 100, tous largement au-dessus).
    rows = []
    for nom, df, pl in [("France", nat, 20), ("France", nat, 50), ("dpt 75", dpt[dpt["dpt"] == "75"], 20),
                        ("dpt 75", dpt[dpt["dpt"] == "75"], 10)]:
        r = fichiers_annee(df[df["valeur"] >= pl])
        comp = [v[0] for v in r.values()]
        rows.append({"zone": nom, "prénoms gardés": f"effectif ≥ {pl}", "médiane ko": statistics.median(comp),
                     "max ko": max(comp), "prénoms 2025": r[2025][2] if 2025 in r else r[max(r)][2],
                     "2 fichiers max ko": 2 * max(comp)})
    print("\nVariante « fichier année réduit aux prénoms au-dessus du plancher » (utile "
          "seulement si le plancher s'applique aussi à l'année de début) :\n")
    print(md_table(rows, ["zone", "prénoms gardés", "médiane ko", "max ko", "prénoms 2025", "2 fichiers max ko"]))
    print()
    return rn, rd


def section_index(nat, liste):
    print("## D. Index d'autocomplétion\n")
    cum = nat.groupby(["prenom", "sexe"])["valeur"].sum().unstack(fill_value=0)
    entrees = [[p, int(r.get(1, 0)), int(r.get(2, 0))] for p, r in cum.iterrows()]
    variantes = {
        "complet `[prenom, cumul garçons, cumul filles]`": entrees,
        "complet + forme normalisée précalculée": [[p, sans_accents(p), a, b] for p, a, b in entrees],
        "sans cumul `[prenom, sexes]` (1, 2 ou 3)": [[p, (1 if a else 0) + (2 if b else 0)] for p, a, b in entrees],
        "liste Insee brute `[prenom, sexe]`": liste.values.tolist(),
    }
    rows = [{"variante": k, "entrées": len(v),
             "ko gz": ko_gz(json.dumps(v, ensure_ascii=False, separators=(",", ":")))}
            for k, v in variantes.items()]
    print(md_table(rows, ["variante", "entrées", "ko gz"]))
    par_lettre = defaultdict(list)
    for e in entrees:
        par_lettre[sans_accents(e[0])[:1]].append(e)
    t = [ko_gz(json.dumps(v, ensure_ascii=False, separators=(",", ":"))) for v in par_lettre.values()]
    s = stats_ko(t)
    print(f"\nDécoupé par première lettre (normalisée) : {s['fichiers']} fichiers, "
          f"médiane {s['médiane ko']:.1f} ko, max {s['max ko']:.1f} ko, total {s['total ko']:.0f} ko.")
    norm = cum.index.to_series().map(sans_accents)
    coll = norm.value_counts()
    print(f"\nFormes normalisées en collision (« lea » ↔ LÉA, LEA…) : "
          f"{(coll > 1).sum()} formes couvrent {coll[coll > 1].sum()} prénoms. "
          f"Exemples : " + ", ".join(
              "/".join(cum.index[norm == k]) for k in coll[coll > 1].index[:6]) + ".")
    couples_nat = set(zip(nat["prenom"], nat["sexe"]))
    couples_liste = set(zip(liste["prenom"], liste["sexe"]))
    print(f"\nPrénoms nationaux : {len(cum)} ; liste Insee : {liste['prenom'].nunique()} prénoms, "
          f"{len(liste)} couples (prénom, sexe) contre {len(couples_nat)} dans le fichier "
          f"national. Couples du national absents de la liste : {len(couples_nat - couples_liste)} ; "
          f"couples de la liste sans aucune série nationale : {len(couples_liste - couples_nat)} "
          "(donnés au moins 3 fois sur 1900-2025 cumulés, jamais 3 fois la même année). "
          "La liste Insee ne peut donc pas servir d'index : l'index se construit depuis "
          "le fichier national.\n")


def section_globaux(nat, dpt, t35):
    print("## E. Agrégats globaux (vue globale)\n")
    def obj_zone(df):
        g = df.groupby(["sexe", "periode"])["valeur"].agg(["sum", "size"])
        return {str(s): [[int(a), int(r["sum"]), int(r["size"])] for (ss, a), r in g.iterrows() if ss == s]
                for s in (1, 2)}
    nat_obj = obj_zone(nat)
    t35_obj = t35.groupby(["SEXE", "ANNEE_1901_2024"])["NBNAIS"].sum()
    nat_obj["etat_civil"] = {str(s): [[int(a), int(v)] for (ss, a), v in t35_obj.items() if ss == s] for s in (1, 2)}
    ko_nat = ko_gz(json.dumps(nat_obj, separators=(",", ":")))
    ko_dpt = [ko_gz(json.dumps(obj_zone(g), separators=(",", ":"))) for _, g in dpt.groupby("dpt")]
    print(f"`{{sexe: [[annee, T, N], ...]}}` par zone (+ état civil T35 pour la France) : "
          f"France {ko_nat:.1f} ko ; départements médiane {statistics.median(ko_dpt):.1f} ko, "
          f"max {max(ko_dpt):.1f} ko ; 102 fichiers, {ko_nat + sum(ko_dpt):.0f} ko au total.")
    print("\nCes fichiers contiennent T et N : ils suffiraient à recalculer l'indice "
          "dans le navigateur (section A, encodage sans indice).\n")


def section_planchers(nat, dpt, rn):
    print("## F. Planchers\n")
    print("### F.1 Tendances 2015 → 2025 : prénoms classables selon le plancher d'effectif à l'année de fin\n")
    def classables(df, planchers):
        a1 = df[df["periode"] == 2015].set_index(["prenom", "sexe"])
        a2 = df[df["periode"] == 2025].set_index(["prenom", "sexe"])
        j = a2.join(a1, lsuffix="_fin", rsuffix="_deb", how="inner")
        row = {"présents aux deux années": len(j)}
        for pl in planchers:
            row[f"≥ {pl} fin"] = int((j["valeur_fin"] >= pl).sum())
        for d, f in [(20, 50), (50, 50), (20, 20), (10, 20)]:
            row[f"≥ {d} début et ≥ {f} fin"] = int(((j["valeur_deb"] >= d) & (j["valeur_fin"] >= f)).sum())
        row["apparus entre les deux"] = len(a2) - len(j)
        return row, j
    rows = []
    r, j_fr = classables(nat, [20, 30, 50, 100])
    r["zone"] = "France"
    rows.append(r)
    js = {}
    for d in DPT_TEMOINS:
        r, js[d] = classables(dpt[dpt["dpt"] == d], [10, 20, 30, 50])
        r["zone"] = f"dpt {d}"
        rows.append(r)
    cols = ["zone", "présents aux deux années", "≥ 10 fin", "≥ 20 fin", "≥ 30 fin", "≥ 50 fin", "≥ 100 fin",
            "≥ 20 début et ≥ 50 fin", "≥ 50 début et ≥ 50 fin", "≥ 20 début et ≥ 20 fin", "≥ 10 début et ≥ 20 fin",
            "apparus entre les deux"]
    print(md_table(rows, cols))
    print("\nUn effectif de 5 à l'année de début correspond à 3 à 7 naissances : un "
          "prénom parti de 5 est indiscernable d'un prénom apparu. D'où la variante "
          "« plancher aux deux années » ci-dessous.\n")

    def top_hausses(j, plancher, n=5, plancher_deb=0):
        k = j[(j["valeur_fin"] >= plancher) & (j["valeur_deb"] >= plancher_deb)].copy()
        k["variation"] = k["indice_fin"] / k["indice_deb"]
        k = k.sort_values("variation", ascending=False).head(n).reset_index()
        return [{"prénom": f"{p} ({SEXE[s]})", "2015": int(a), "2025": int(b),
                 "indice 2015 → 2025": f"{i1:.1f} → {i2:.1f}", "variation": f"× {v:.1f}"}
                for p, s, a, b, i1, i2, v in zip(k["prenom"], k["sexe"], k["valeur_deb"], k["valeur_fin"],
                                                  k["indice_deb"], k["indice_fin"], k["variation"])]
    cols = ["prénom", "2015", "2025", "indice 2015 → 2025", "variation"]
    print("\n### F.2 À quoi ressemble le classement : 5 premières hausses 2015 → 2025\n")
    for titre, j, pl, pd_ in [("France, plancher 50 à l'année de fin (règle FONCTIONS.md)", j_fr, 50, 0),
                              ("France, plancher 20 au début et 50 à la fin", j_fr, 50, 20),
                              ("France, plancher 50 aux deux années", j_fr, 50, 50),
                              ("Paris (75), plancher 20 à l'année de fin (règle FONCTIONS.md)", js["75"], 20, 0),
                              ("Paris (75), plancher 20 aux deux années", js["75"], 20, 20),
                              ("Nord (59), plancher 20 aux deux années", js["59"], 20, 20),
                              ("Corse-du-Sud (2A), plancher 20 à l'année de fin", js["2A"], 20, 0),
                              ("Corse-du-Sud (2A), plancher 10 à l'année de fin", js["2A"], 10, 0),
                              ("Mayotte (976), plancher 20 à l'année de fin", js["976"], 20, 0)]:
        print(f"**{titre}**\n")
        t = top_hausses(j, pl, plancher_deb=pd_)
        print((md_table(t, cols) if t else "*(aucun prénom classable)*") + "\n")

    print("### F.3 Plancher d'affichage de l'indice (effectif < 20 → grisé)\n")
    rows = []
    for nom, df in [("France", nat)] + [(f"dpt {d}", dpt[dpt["dpt"] == d]) for d in DPT_TEMOINS]:
        rows.append({"zone": nom, "points": len(df), "points < 20 (%)": (df["valeur"] < 20).mean() * 100,
                     "points = 5 (%)": (df["valeur"] == 5).mean() * 100,
                     "points 2025 < 20 (%)": (df.loc[df["periode"] == 2025, "valeur"] < 20).mean() * 100})
    print(md_table(rows, ["zone", "points", "points < 20 (%)", "points = 5 (%)", "points 2025 < 20 (%)"]))
    print("\nPrénoms témoins, France : années présentes / années avec effectif < 20 / "
          "années absentes (« < 3 ») sur 126 :\n")
    rows = []
    for p, s in TEMOINS:
        g = nat[(nat["prenom"] == p) & (nat["sexe"] == s)]
        rows.append({"prénom": f"{p} ({SEXE[s]})", "présentes": len(g), "< 20": int((g["valeur"] < 20).sum()),
                     "absentes": NB_ANNEES - len(g)})
    print(md_table(rows, ["prénom", "présentes", "< 20", "absentes"]))
    print()


def section_compte(rn, rd):
    print("## G. Nombre de fichiers par scénario (limite Cloudflare Pages : "
          f"{LIMITE_CLOUDFLARE})\n")
    annee = len(rn) + len(rd)
    scenarios = [
        ("séries nat hash 256 + dpt (dpt, 1 lettre) + année (zone, année) + globaux + index", 256 + 101 * 26 + annee + 102 + 1),
        ("séries nat hash 256 + dpt (dpt, hash 32) + année (zone, année) + globaux + index", 256 + 101 * 32 + annee + 102 + 1),
        ("idem, fichiers année séparés tête + complet", 256 + 101 * 32 + 2 * annee + 102 + 1),
        ("idem, tendances précalculées fin = toute année, début ∈ {−5, −10, −25}", 256 + 101 * 32 + annee + 3 * annee + 102 + 1),
        ("idem, tendances précalculées fin = 2025 seulement, 3 fenêtres", 256 + 101 * 32 + annee + 3 * 102 + 102 + 1),
        ("séries nat hash 256 + dpt (hash 256 × 101 dpt) + année (zone, année) + globaux + index", 256 + 256 + annee + 102 + 1),
    ]
    rows = [{"scénario": s, "fichiers": n, "marge": LIMITE_CLOUDFLARE - n} for s, n in scenarios]
    print(md_table(rows, ["scénario", "fichiers", "marge"]))
    print("\nLes fichiers du site lui-même (HTML, JS, CSS, polices) s'ajoutent : "
          "quelques dizaines.\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("raw", type=Path, help="dossier des CSV Insee (pipeline/data/raw)")
    args = ap.parse_args()

    nat = pd.read_csv(args.raw / "prenoms-2025-nat.csv", sep=";", dtype={"prenom": str}, keep_default_na=False)
    dpt = pd.read_csv(args.raw / "prenoms-2025-dpt.csv", sep=";", dtype={"prenom": str, "dpt": str}, keep_default_na=False)
    liste = pd.read_csv(args.raw / "prenoms-2025-liste.csv", sep=";", dtype={"prenom": str}, keep_default_na=False)
    t35 = pd.read_csv(args.raw / "T35.csv", sep=";")
    t35 = t35[(t35["CHAMP2"] == "FM") & (t35["NAISS"] == "VIV")]

    nat = ajouter_indice(nat, ["sexe", "periode"])
    dpt = ajouter_indice(dpt, ["sexe", "periode", "dpt"])

    print("# Sortie de `pipeline/explo/decoupage_json.py`\n")
    print("Poids en ko gzip (niveau 6), JSON compact sans espaces. Indice arrondi à "
          "2 décimales. Fichiers nationaux : "
          f"{len(nat)} lignes ; départementaux : {len(dpt)} lignes.\n")
    section_national(nat)
    section_departemental(dpt)
    rn, rd = section_annee(nat, dpt)
    section_index(nat, liste)
    section_globaux(nat, dpt, t35)
    section_planchers(nat, dpt, rn)
    section_compte(rn, rd)


if __name__ == "__main__":
    sys.exit(main())
