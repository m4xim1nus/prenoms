"""Tests sur la sortie réelle du pipeline (règle dure PLAN §4.4, SPEC §3). Sautés si `make data` n'a pas tourné."""

import hashlib
import json
from pathlib import Path

import pytest

from prenoms_pipeline import check
from prenoms_pipeline.hashing import SEAUX_DPT, SEAUX_NAT, nom_seau, seau
from prenoms_pipeline.normalise import lettre_index

pytestmark = pytest.mark.donnees

ANNEES = list(range(1900, 2026))
NB_ANNEES = 126
RATIO_DPT_NAT = (0.70, 1.00)   # mesuré 0,73-0,98 (docs/SOURCES.md)


def serie(lire, prenom, sexe, dpt=None):
    if dpt is None:
        obj = lire(f"series/nat/{nom_seau(seau(prenom, SEAUX_NAT), SEAUX_NAT)}.json")
    else:
        obj = lire(f"series/dpt/{dpt}/{nom_seau(seau(prenom, SEAUX_DPT), SEAUX_DPT)}.json")
    return obj[prenom][sexe]


# ---- points de contrôle de l'indice (SPEC §2) ------------------------------
# Popularité F2 sur les familles K2 (docs/GRAPHIES.md §I, 30/11/2026) ; avant le cycle Graphies :
# GABRIEL 2025 = 102,98, Paris 17,82, LOUISE 2025 = 80,09, MARIE 1950 = 105,68.

@pytest.mark.parametrize("prenom, sexe, annee, dpt, attendu", [
    ("GABRIEL", "1", 2025, None, 92.83),
    ("GABRIEL", "1", 2025, "75", 17.01),
    ("LOUISE", "2", 2025, None, 70.59),
    ("MARIE", "2", 1950, None, 102.89),
    ("JÉRÔME", "1", 1974, None, 82.33),    # famille JÉRÔME + JEROME + … (8,69 pour JÉRÔME seul)
])
def test_points_de_controle(lire, prenom, sexe, annee, dpt, attendu):
    assert serie(lire, prenom, sexe, dpt)[annee - 1900][2] == attendu


# ---- budgets et compte de fichiers ------------------------------------------

def test_budgets(sortie):
    ok, lignes = check.verifier(sortie)
    assert ok, "\n" + check.rapport(lignes)


def test_compte_de_fichiers(sortie):
    fichiers = [p for p in sortie.rglob("*") if p.is_file()]
    assert all(p.suffix == ".json" for p in fichiers)
    assert len(fichiers) <= check.MAX_FICHIERS
    assert len(list((sortie / "series/nat").glob("*.json"))) == SEAUX_NAT
    assert len(list((sortie / "series/dpt").glob("*/*.json"))) == 101 * SEAUX_DPT
    assert len(list((sortie / "jumeaux/nat").glob("*.json"))) == SEAUX_NAT
    assert len(list((sortie / "graphies/nat").glob("*.json"))) == SEAUX_NAT
    assert len(list((sortie / "annees/nat").glob("*.json"))) == NB_ANNEES
    assert len(list((sortie / "graphies/annees").glob("*.json"))) == NB_ANNEES
    assert sorted(p.name for p in (sortie / "choix").glob("*.json")) == ["1.json", "2.json"]
    assert sorted(p.name for p in (sortie / "carte").glob("*.json")) == ["1.json", "2.json"]
    assert len(list((sortie / "global/dpt").glob("*.json"))) == 101
    assert sorted(p.stem for p in (sortie / "index").glob("*.json")) == list("abcdefghijklmnopqrstuvwxyz")


# ---- séries -----------------------------------------------------------------

def _series_nat(sortie):
    for chemin in sorted((sortie / "series/nat").glob("*.json")):
        yield chemin.stem, json.loads(chemin.read_text(encoding="utf-8"))


def test_series_nat_forme(sortie):
    couples = 0
    for s, obj in _series_nat(sortie):
        for prenom, sexes in obj.items():
            assert nom_seau(seau(prenom, SEAUX_NAT), SEAUX_NAT) == s, prenom
            assert sexes and set(sexes) <= {"1", "2"}
            for arr in sexes.values():
                couples += 1
                assert len(arr) == NB_ANNEES
                assert any(pt is not None for pt in arr)
                for pt in arr:
                    if pt is not None:
                        v, r, i = pt
                        assert v >= 5 and v % 5 == 0 and r >= 1 and i > 0
    assert couples > 45_000      # 52 340 graphies Insee, 45 996 familles K2 (cycle Graphies)


def test_series_dpt_echantillon(sortie):
    for dpt in ("75", "2A", "976", "01"):
        for chemin in (sortie / "series/dpt" / dpt).glob("*.json"):
            obj = json.loads(chemin.read_text(encoding="utf-8"))
            for prenom, sexes in obj.items():
                assert nom_seau(seau(prenom, SEAUX_DPT), SEAUX_DPT) == chemin.stem
                for arr in sexes.values():
                    assert len(arr) == NB_ANNEES
                    assert all(pt is None or (pt[0] >= 5 and pt[0] % 5 == 0) for pt in arr)
                    if dpt == "976":
                        assert arr[:2012 - 1900] == [None] * (2012 - 1900), prenom


def test_texte_json_sans_zero_ni_espace(sortie):
    texte = (sortie / "series/nat/7b.json").read_text(encoding="utf-8")
    assert "null" in texte and ": " not in texte and ", " not in texte
    assert "[0," not in texte
    assert "LOUISE" in texte and "\\u" not in texte   # UTF-8 brut, pas d'échappement


def test_series_vs_parquet(lire, parquet):
    nat, _ = parquet
    for prenom, sexe in (("LOUISE", "2"), ("NA", "2"), ("JEAN-PIERRE", "1"), ("CAMILLE", "1")):
        g = nat[(nat["prenom"] == prenom) & (nat["sexe"] == sexe)]
        attendu = [None] * NB_ANNEES
        for a, v, r, i in zip(g["annee"], g["valeur"], g["rang"], g["indice"]):
            attendu[a - 1900] = [int(v), int(r), float(i)]
        assert serie(lire, prenom, sexe) == attendu, prenom


# ---- prénoms jumeaux (docs/JUMEAUX.md) ---------------------------------------

def _jumeaux(sortie):
    for chemin in sorted((sortie / "jumeaux/nat").glob("*.json")):
        yield chemin.stem, json.loads(chemin.read_text(encoding="utf-8"))


def _couples_series(sortie):
    return {(p, x) for _, obj in _series_nat(sortie) for p, sexes in obj.items() for x in sexes}


def test_jumeaux_forme_et_sans_orphelin(sortie):
    """Chaque couple (prénom, sexe) national a ses deux listes de 10 ; chaque voisin est un couple du même sexe."""
    couples = _couples_series(sortie)
    vus = set()
    for s, obj in _jumeaux(sortie):
        for prenom, sexes in obj.items():
            assert nom_seau(seau(prenom, SEAUX_NAT), SEAUX_NAT) == s, prenom
            for x, listes in sexes.items():
                vus.add((prenom, x))
                assert list(listes) == ["courbe", "rythme"]
                for l in listes.values():
                    assert len(l) == 10 and len(set(l)) == 10 and prenom not in l, (prenom, x)
                    assert all((v, x) in couples for v in l), (prenom, x, l)
    assert vus == couples


@pytest.mark.parametrize("prenom, sexe, courbe, rythme", [
    ("JEAN", "1", ["PIERRE", "FRANÇOIS"], ["ROBERT", "ROLLAND"]),
    ("GABRIEL", "1", ["VICTOR", "ANTOINE"], ["AUGUSTIN", "LÉANDRE"]),
    ("LOUISE", "2", ["ALICE", "JULIETTE"], ["GABRIELLE", "CÉLESTINE"]),   # LÉONIE avant la fusion K2
    ("NATHALIE", "2", ["FLORENCE", "VALÉRIE"], ["VALÉRIE", "CHRISTÈLE"]),
    ("CAMILLE", "2", ["MATHILDE", "CHARLOTTE"], ["ANAÏS", "JUSTINE"]),
])
def test_jumeaux_points_de_controle(lire, prenom, sexe, courbe, rythme):
    """Têtes de liste de docs/JUMEAUX.md section A (candidats A et C), recalculées sur les familles K2."""
    j = lire(f"jumeaux/nat/{nom_seau(seau(prenom, SEAUX_NAT), SEAUX_NAT)}.json")[prenom][sexe]
    assert j["courbe"][:2] == courbe and j["rythme"][:2] == rythme


def test_jumeaux_asymetrie_documentee(sortie):
    """Les listes ne sont pas symétriques : q voisin de p n'implique pas p voisin de q (un gros prénom
    est le voisin de beaucoup de petits). Réciprocité mesurée le 06/09/2026 : 29 % (courbe), 26 % (rythme)."""
    listes = {(p, x): l for _, obj in _jumeaux(sortie) for p, sexes in obj.items() for x, l in sexes.items()}
    for nom in ("courbe", "rythme"):
        total = reciproques = 0
        for (p, x), l in listes.items():
            for q in l[nom]:
                total += 1
                reciproques += p in listes[(q, x)][nom]
        taux = reciproques / total
        assert RECIPROCITE[nom][0] <= taux <= RECIPROCITE[nom][1], (nom, taux)


RECIPROCITE = {"courbe": (0.20, 0.40), "rythme": (0.15, 0.35)}   # mesuré 0,291 et 0,255 (édition 2025)


# ---- fichiers « année » ----------------------------------------------------

def _annees(sortie, motif):
    for chemin in sorted(sortie.glob(motif)):
        yield chemin, json.loads(chemin.read_text(encoding="utf-8"))


def test_annees_nat_tries_par_rang_et_plancher(sortie):
    for chemin, obj in _annees(sortie, "annees/nat/*.json"):
        assert set(obj) == {"1", "2"}, chemin
        for lignes in obj.values():
            rangs = [l[2] for l in lignes]
            valeurs = [l[1] for l in lignes]
            assert rangs == sorted(rangs) and rangs[0] == 1
            assert all(a >= b for a, b in zip(valeurs, valeurs[1:])), chemin
            assert min(valeurs) >= 20
            assert len({l[0] for l in lignes}) == len(lignes)


def test_annees_dpt_echantillon(sortie):
    for chemin, obj in _annees(sortie, "annees/dpt/75/*.json"):
        for lignes in obj.values():
            rangs = [l[2] for l in lignes]
            assert rangs == list(range(1, len(rangs) + 1)), chemin   # tous les prénoms : 1..n
    mayotte = sorted(int(p.stem) for p in (sortie / "annees/dpt/976").glob("*.json"))
    assert mayotte == list(range(2012, 2026))


def test_top_2025_coherent_avec_le_parquet(lire, parquet):
    nat, _ = parquet
    obj = lire("annees/nat/2025.json")
    for sexe in ("1", "2"):
        g = nat[(nat["sexe"] == sexe) & (nat["annee"] == 2025)].sort_values("rang")
        assert [l[0] for l in obj[sexe][:20]] == g["prenom"].head(20).tolist()
    assert obj["1"][0][0] == "GABRIEL" and obj["1"][0][2] == 1
    assert obj["1"][1][0] == "LÉO"            # LÉO + LEO passe NOAH (3ᵉ en graphies Insee)


def test_rang_insee_garde_hors_fusion(lire, parquet_brut):
    """Règle dure 4 : entre deux familles d'une seule graphie, l'ordre du top est celui du rang Insee."""
    from prenoms_pipeline.graphies import cle_k2
    nat, _ = parquet_brut
    for annee in (1950, 2025):
        obj = lire(f"annees/nat/{annee}.json")
        for sexe in ("1", "2"):
            g = nat[(nat["sexe"] == sexe) & (nat["annee"] == annee)]
            cle = g["prenom"].map(cle_k2)
            seules = g[cle.map(cle.value_counts()) == 1].set_index("prenom")["rang"]
            rangs_insee = [seules[l[0]] for l in obj[sexe] if l[0] in seules]
            assert rangs_insee == sorted(rangs_insee), (annee, sexe)


# ---- index ------------------------------------------------------------------

def test_index_sans_orphelin(sortie):
    index = {}
    for chemin in (sortie / "index").glob("*.json"):
        for prenom, g, f, *_ in json.loads(chemin.read_text(encoding="utf-8")):
            assert lettre_index(prenom) == chemin.stem
            assert prenom not in index
            index[prenom] = (g, f)
    series = {}
    for _, obj in _series_nat(sortie):
        for prenom, sexes in obj.items():
            series[prenom] = tuple(sum(pt[0] for pt in sexes.get(x, []) if pt) for x in ("1", "2"))
    assert set(index) == set(series)            # aucun orphelin dans les deux sens
    assert index == series                      # cumuls = sommes des séries
    assert "NA" in index and index["LOUISE"][1] > index["LOUISE"][0]


def test_index_trie_par_cumul(lire):
    l = lire("index/m.json")
    totaux = [g + f for _, g, f, *_ in l]
    assert totaux == sorted(totaux, reverse=True)
    assert l[0][0] == "MARIE"


# ---- global et sommes nat / dpt ---------------------------------------------

def test_global_nat(lire, parquet):
    nat, _ = parquet
    g = lire("global/nat.json")
    assert set(g) == {"1", "2", "etat_civil", "graphies_regroupees", "signatures"}
    for sexe in ("1", "2"):
        assert [l[0] for l in g[sexe]] == ANNEES
        s = nat[nat["sexe"] == sexe].groupby("annee")["valeur"].agg(["sum", "size"])
        assert [l[1] for l in g[sexe]] == s["sum"].tolist()
        assert [l[2] for l in g[sexe]] == s["size"].tolist()
    ec = g["etat_civil"]
    assert [l[0] for l in ec["1"]] == list(range(1901, 2025))
    assert ec["1"][0] == [1901, 468125]


def test_global_orthographes(lire):
    """Invariants des agrégats K3 : mêmes T que les orthographes, N_K3 ≤ N_K2, hors dominante entre 0 et T."""
    g = lire("global/nat.json")
    for x in ("1", "2"):
        assert [l[0] for l in g["graphies_regroupees"][x]] == ANNEES
        for (a, t, n), (a3, t3, n3, h) in zip(g[x], g["graphies_regroupees"][x]):
            assert a == a3 and t == t3, (x, a)
            assert 0 < n3 <= n, (x, a)
            assert 0 <= h <= t, (x, a)
            assert h % 5 == 0                      # différence de multiples de 5


def test_sommes_dpt_vs_nat(sortie, lire):
    """Le seuil de 3 s'applique par département : la somme dpt reste sous la nationale, dans une fourchette mesurée."""
    nat = lire("global/nat.json")
    somme = {}
    for chemin in (sortie / "global/dpt").glob("*.json"):
        for sexe, lignes in json.loads(chemin.read_text(encoding="utf-8")).items():
            for a, t, _ in lignes:
                somme[(sexe, a)] = somme.get((sexe, a), 0) + t
    ratios = {}
    for sexe in ("1", "2"):
        for a, t, _ in nat[sexe]:
            ratios[(sexe, a)] = somme[(sexe, a)] / t
    assert RATIO_DPT_NAT[0] <= min(ratios.values()) and max(ratios.values()) <= RATIO_DPT_NAT[1], (
        min(ratios.items(), key=lambda kv: kv[1]), max(ratios.items(), key=lambda kv: kv[1]))


# ---- graphies (docs/GRAPHIES.md) ---------------------------------------------

def test_fusion_k2_sommes(lire, parquet_brut):
    """Une famille K2 = somme des graphies Insee de même clé ; la graphie fusionnée n'existe plus."""
    nat, _ = parquet_brut
    brut = nat[(nat["sexe"] == "1") & (nat["annee"] == 1974) & nat["prenom"].isin(
        ["JÉRÔME", "JEROME", "JÉROME", "JERÔME", "JÉRÖME"])]["valeur"].sum()
    assert serie(lire, "JÉRÔME", "1")[1974 - 1900][0] == brut == 14760
    assert "JEROME" not in lire(f"series/nat/{nom_seau(seau('JEROME', SEAUX_NAT), SEAUX_NAT)}.json")
    assert "LEOPAUL" not in lire(f"series/nat/{nom_seau(seau('LEOPAUL', SEAUX_NAT), SEAUX_NAT)}.json")


def test_popularite_moyenne_vaut_un(sortie, lire):
    """F2 : la somme des popularités d'un sexe et d'une année vaut N (familles diffusées), au centième près."""
    g = lire("global/nat.json")
    n = {(x, a): nb for x in ("1", "2") for a, _, nb in g[x]}
    somme: dict = {}
    for _, obj in _series_nat(sortie):
        for sexes in obj.values():
            for x, arr in sexes.items():
                for a in (1950, 2011, 2025):
                    if arr[a - 1900]:
                        somme[(x, a)] = somme.get((x, a), 0) + arr[a - 1900][2]
    for (x, a), s in somme.items():
        assert abs(s - n[(x, a)]) <= 0.005 * n[(x, a)] + 1, (x, a, s, n[(x, a)])


def _graphies(sortie):
    for chemin in sorted((sortie / "graphies/nat").glob("*.json")):
        yield chemin.stem, json.loads(chemin.read_text(encoding="utf-8"))


def test_graphies_regroupees(sortie, lire):
    """Familles K3 : membres = familles K2 existantes, une seule famille par membre, série = somme des membres,
    popularité = valeur × N_K3 / T (global « graphies_regroupees »), étiquette K3 dans l'index."""
    from prenoms_pipeline.graphies import cle_k3
    g = lire("global/nat.json")["graphies_regroupees"]
    tn = {(x, a): (t, n) for x in ("1", "2") for a, t, n, _ in g[x]}
    membre_de = {}
    familles = 0
    for s, obj in _graphies(sortie):
        for lib, sexes in obj.items():
            familles += 1
            assert nom_seau(seau(lib, SEAUX_NAT), SEAUX_NAT) == s
            for x, bloc in sexes.items():
                for m, vals in bloc["graphies"]:
                    assert cle_k3(m) == cle_k3(lib), (lib, m)
                    assert membre_de.setdefault(m, lib) == lib
                    assert [pt[0] if pt else None for pt in serie(lire, m, x)] == vals, (lib, m, x)
                for k, pt in enumerate(bloc["serie"]):
                    total = sum(v[k] or 0 for _, v in bloc["graphies"])
                    assert (pt[0] if pt else 0) == total, (lib, x, k)
                    if pt:
                        t, n = tn[(x, 1900 + k)]
                        assert abs(pt[2] - pt[0] * n / t) <= 0.005 + 1e-9, (lib, x, k)   # arrondi au centième
    assert familles > 6500       # 7 039 familles K3 d'au moins deux familles K2 (9 084 en graphies Insee, GRAPHIES.md §B)
    index = {r[0]: r for c in (sortie / "index").glob("*.json") for r in json.loads(c.read_text(encoding="utf-8"))}
    assert {p: r[3] for p, r in index.items() if len(r) == 4} == membre_de
    assert index["MATTÉO"][3] == "MATHÉO" and index["KILLIAN"][3] == "KYLIAN"


def test_graphies_annees(sortie, lire):
    """Fichiers « année » des familles K3 : classés par rang calculé, plancher, popularité F2 = valeur × N_K3 / T,
    cohérents avec `graphies/nat` (famille) et `series/nat` (prénom seul), nombre d'orthographes cohérent avec l'index.
    Chaque ligne porte le nom de la famille **pour ce sexe** (cycle Aide au choix) : une graphie du même sexe,
    la clé K3 se retrouve par l'index."""
    g = lire("global/nat.json")["graphies_regroupees"]
    index = {r[0]: r for c in (sortie / "index").glob("*.json") for r in json.loads(c.read_text(encoding="utf-8"))}
    familles = {r[3] for r in index.values() if len(r) == 4}

    def nb_orthographes(lib, x):
        par = lire(f"graphies/nat/{nom_seau(seau(lib, SEAUX_NAT), SEAUX_NAT)}.json").get(lib, {})
        return len(par[x]["graphies"]) if x in par else 1

    for a in (1950, 2011, 2025):
        fichier = lire(f"graphies/annees/{a}.json")
        for x in ("1", "2"):
            lignes = fichier[x]
            t, n = next((t, n) for an, t, n, *_ in g[x] if an == a)
            assert [l[2] for l in lignes] == list(range(1, len(lignes) + 1)), (a, x)
            assert all(lignes[i][1] >= lignes[i + 1][1] for i in range(len(lignes) - 1))
            assert lignes[-1][1] >= 20
            for nom, valeur, rang, indice, *_ in lignes:
                assert abs(indice - valeur * n / t) <= 0.005 + 1e-9, (a, x, nom)
            for nom, valeur, rang, indice, *reste in lignes[:60:7] + lignes[-10:]:
                lib = index[nom][3] if len(index[nom]) == 4 else nom
                k = nb_orthographes(lib, x) if lib in familles else 1
                assert reste == ([k] if k > 1 else []), (a, x, nom)
                if lib in familles:
                    obj = lire(f"graphies/nat/{nom_seau(seau(lib, SEAUX_NAT), SEAUX_NAT)}.json")
                    assert obj[lib][x]["serie"][a - 1900] == [valeur, rang, indice], (a, x, nom)
                    assert nom in [m for m, _ in obj[lib][x]["graphies"]], (a, x, nom)   # une graphie du sexe
                else:                                   # famille d'un seul membre : mêmes effectifs qu'en séparé
                    assert serie(lire, nom, x)[a - 1900][0] == valeur, (a, x, nom)
    assert sum(1 for l in lire("graphies/annees/2025.json")["1"] if len(l) == 5) > 20
    noms_2025 = {x: {l[0] for l in lire("graphies/annees/2025.json")[x]} for x in ("1", "2")}
    assert {"GABRIELLE", "VALENTINE", "MAËLLE"} <= noms_2025["2"] and "GABRIEL" not in noms_2025["2"]
    assert "JEAN" in noms_2025["1"] and "JEANNE" not in noms_2025["1"]


# ---- catalogue de la vue Idées (docs/CHOIX.md) ------------------------------

def test_choix(sortie, lire):
    """Forme, tri, catalogue, cohérence avec `graphies/nat` et `series/nat`, points de contrôle du banc d'essai."""
    for x in ("1", "2"):
        c = lire(f"choix/{x}.json")
        assert c["debut"] == 1901 and c["pas"] == 5
        lignes = c["lignes"]
        assert 4500 < len(lignes) < 5500
        assert [(-l[1], l[0]) for l in lignes] == sorted((-l[1], l[0]) for l in lignes)
        assert len({l[0] for l in lignes}) == len(lignes)
        for cle, v, t, prof, bits, dpt, nb, W, *nom in lignes:
            assert len(W) == 25 and all(isinstance(w, int) for w in W)
            assert (t is None) == (v < 20) and set(prof) <= set("irnd") and (v >= 20 or prof == "")
            assert "d" not in prof or (50 <= v <= 999 and t >= 30)       # en décollage : × 2 en cinq ans
            assert 0 <= bits < 1 << 13 and (dpt == "" or dpt in lire("meta.json")["departements"])
            assert len(nom) <= 1 and nom != [cle] and nb >= 1
        for cle, v, *_ in lignes[:400:23]:              # naissances 2025 = celles de la famille (ou du prénom seul)
            par = lire(f"graphies/nat/{nom_seau(seau(cle, SEAUX_NAT), SEAUX_NAT)}.json").get(cle)
            pt = par[x]["serie"][-1] if par else serie(lire, cle, x)[-1]
            assert (pt[0] if pt else 0) == v, (x, cle)
    g = {l[0]: l for l in lire("choix/1.json")["lignes"]}
    f = {l[0]: l for l in lire("choix/2.json")["lignes"]}
    assert g["JEANNE"][8:] == ["JEAN"] and "i" in g["JEANNE"][3]   # JEAN, intemporel
    assert f["GABRIEL"][8:] == ["GABRIELLE"] and g["MATHÉO"][6] >= 5
    assert "i" in g["PAUL"][3] and "r" in g["JULES"][3] and "r" in f["LOUISE"][3] and "n" in g["NOAH"][3]
    assert f["NOLWENN"][5] == "29" and g["GUILHEM"][5] == "66" and g["ENEKO"][5] == "64"
    assert g["LOUIS"][5] == "" and g["GABRIEL"][3] == ""
    assert g["GABRIEL"][4] >> 9 & 1 and not g["NOAH"][4] >> 9 & 1      # top 100 des années 1990 : oui, non
    assert g["MATHÉO"][1] > 1500                                       # famille : MATHÉO + MATTÉO + MATÉO…
    assert "d" in g["ISAÏAH"][3] and "d" in f["ALBANE"][3] and "d" not in g["GABRIEL"][3]


def test_signatures(lire):
    """Part du top 10 et prénoms nouveaux (docs/CARTE.md §H) : bornes, points de contrôle du banc."""
    g = lire("global/nat.json")
    for x in ("1", "2"):
        sig = {r[0]: r for r in g["signatures"][x]}
        T = {r[0]: r[1] for r in g[x]}
        assert sorted(sig) == ANNEES and sig[1900][2] == 0
        assert all(0 < r[1] <= T[a] and 0 <= r[3] <= T[a] and r[3] >= 5 * r[2] for a, r in sig.items())
    s1, s2 = {r[0]: r for r in g["signatures"]["1"]}, {r[0]: r for r in g["signatures"]["2"]}
    assert round(100 * s1[1950][1] / g["1"][50][1], 1) == 43.9 and s1[2010][2] == 446
    assert round(100 * s2[2025][1] / g["2"][125][1], 1) == 8.7


def test_carte(lire):
    """Cartes d'identité (docs/CARTE.md §5) : forme, cohérence avec le catalogue d'Idées, points de contrôle."""
    meta = lire("meta.json")
    for x in ("1", "2"):
        cartes = lire(f"carte/{x}.json")["lignes"]
        idees = {l[0]: l for l in lire(f"choix/{x}.json")["lignes"]}
        assert 2500 < len(cartes) < 4000 and set(cartes) <= set(idees)
        for cle, (pic, vpic, mo, de, et, ep, gen, dpts, orig, prof, t) in cartes.items():
            assert 1900 <= pic <= 2025 and vpic >= 0 and (mo is None or mo > 0) and (de is None or de > 0)
            assert et in ("", "f", "d") and (et != "f" or mo + de <= 15)
            assert ep is None or (len(ep) == 3 and ep[0] < ep[1] < ep[2])
            assert gen[0] > 0 and 1900 <= gen[1] <= gen[2] <= gen[3] <= 2025
            assert len(dpts) <= 3 and all(c in meta["departements"] and q >= 3 for c, q in dpts)
            assert [q for _, q in dpts] == sorted((q for _, q in dpts), reverse=True)
            assert prof == idees[cle][3] and t == idees[cle][2] and isinstance(orig, str)
    g = lire("carte/1.json")["lignes"]
    f = lire("carte/2.json")["lignes"]
    assert g["KEVIN"][:5] == [1992, 13375, 6, 6, "f"] and g["KEVIN"][8] == "De l’anglais Kevin."
    assert f["NATHALIE"][0] == 1967 and f["NATHALIE"][4] == "f" and f["NATHALIE"][6][2] == 1969
    assert g["JEANNE"][4] == "d" and g["JULES"][5] == [1900, 1976, 2013] and g["JULES"][3] is None
    assert [c for c, _ in f["NOLWENN"][7]] == ["29", "22", "56"] and f["NOLWENN"][8] == ""


def test_annees_nat_orthographes(lire):
    """Fichiers « année » séparés : le 5ᵉ élément = nombre d'orthographes de la famille K3 (index), par sexe."""
    index = {}
    for c in "abcdefghijklmnopqrstuvwxyz_":
        try:
            index.update({r[0]: r for r in lire(f"index/{c}.json")})
        except FileNotFoundError:
            pass
    lignes = lire("annees/nat/2025.json")["2"]
    assert sum(1 for l in lignes if len(l) == 5) > 100
    for p, *_, reste in [(l[0], *l[1:4], l[4:]) for l in lignes[:200:9]]:
        lib = index[p][3] if len(index[p]) == 4 else None
        if not lib:
            assert reste == [], p
            continue
        par = lire(f"graphies/nat/{nom_seau(seau(lib, SEAUX_NAT), SEAUX_NAT)}.json")[lib]
        k = len(par["2"]["graphies"]) if "2" in par else 1
        assert reste == ([k] if k > 1 else []), p


# ---- meta -------------------------------------------------------------------

def test_meta(meta):
    assert meta["millesime"] == 2025 and meta["annee_min"] == 1900 and meta["annee_max"] == 2025
    assert len(meta["departements"]) == 101 and meta["departements"]["976"] == "Mayotte"
    assert meta["sources"]["parquet"]["sha256"] and meta["sources"]["t35"]["sha256"]
    assert meta["planchers"]["tendances"] == {"nat": [20, 50], "dpt": [10, 20]}
    assert meta["jumeaux"] == {"voisins": 10, "listes": ["courbe", "rythme"], "effectif_absent": 2}
    assert meta["choix"]["plancher_catalogue"] == 20 and meta["choix"]["q_min"] == 3
    assert meta["choix"]["decollage"] == 2 and meta["carte"]["feu_de_paille"] == 15 and meta["carte"]["plancher"] == 20
    assert "Insee" in meta["attribution"] and "Licence Ouverte" in meta["licence"]


# ---- déterminisme (lent : rejoue le build) ----------------------------------

@pytest.mark.lent
def test_build_deterministe(sortie, tmp_path):
    from prenoms_pipeline.build import build_all
    from tests.conftest import RAW
    build_all(2025, RAW, tmp_path / "out")
    def empreintes(racine: Path):
        return {p.relative_to(racine).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in racine.rglob("*.json")}
    assert empreintes(tmp_path / "out") == empreintes(sortie)
