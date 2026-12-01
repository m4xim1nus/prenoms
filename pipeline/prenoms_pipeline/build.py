"""Construction des JSON du site depuis le Parquet Insee (docs/SPEC.md §2).

Chaque famille de fichiers est produite par une fonction pure qui renvoie
`{chemin relatif: objet}` ; `build_all` enchaîne les familles et écrit les
fichiers (JSON compact, UTF-8, clés = prénoms en forme Insee, absence = null).
La sortie est déterministe : ordre trié partout, aucune date d'exécution.
Les séries et fichiers « année » départementaux sont construits et écrits
département par département pour ne pas tenir 4 M de points en mémoire.
Les prénoms jumeaux (`jumeaux/nat/{seau}.json`, cycle Jumeaux) sont calculés
par `jumeaux.py` sur le national seulement.

Cycle Graphies (docs/GRAPHIES.md §4) : dès la lecture, les graphies d'une
même famille K2 (accents et ponctuation) sont fusionnées, en France comme en
département, et la popularité se calcule sur ces familles ; « prénom » désigne
partout le libellé de la famille. Les familles K3 (interrupteur « regrouper
les graphies ») sont précalculées en national dans `graphies/nat/{seau}.json`, et leurs fichiers « année » (top, tendances) dans
`graphies/annees/{annee}.json`.

Cycle Aide au choix (docs/CHOIX.md) : une famille K3 porte un nom par sexe
(`graphies.noms_par_sexe`, JEAN et JEANNE pour une même famille), repris
dans `graphies/annees` ; le catalogue de la vue Idées est `choix/{sexe}.json`
(`choix.py`).

Cycle Carte d'identité (docs/CARTE.md) : une carte par famille du catalogue,
`carte/{sexe}.json` (`carte.py`, origines du mot lues dans
`sources/origines.csv`, `origines.py`) ; `global/nat.json` gagne `signatures`
(part du top 10, prénoms nouveaux par an).
"""

import json
import shutil
import sys
import time
from pathlib import Path

import pandas as pd

from . import carte, choix
from .origines import lire_origines
from .departements import DEPARTEMENTS
from .graphies import ANNEE_LIBELLE, cle_k2, cle_k3, familles, fusionner, libelles, noms_par_sexe
from .hashing import SEAUX_DPT, SEAUX_NAT, nom_seau, seau
from .indice import ajouter_indice
from .jumeaux import EFFECTIF_ABSENT, LISTES as LISTES_JUMEAUX, NB_VOISINS, construire_jumeaux
from .load import T35_CHAMP, lire_parquet, lire_t35
from .normalise import LETTRE_AUTRE, LETTRES, lettre_index
from .sources import ANNEE_MIN, ATTRIBUTION, LICENCE, SOURCES, annees, chemin_source

SEXES = ("1", "2")
PLANCHER_ANNEES_NAT = 20          # les fichiers « année » nationaux ne gardent que valeur ≥ 20
PLANCHER_INDICE = 20              # sous cet effectif, la popularité est « indicative » (affichage)
PLANCHERS_TENDANCES = {"nat": [20, 50], "dpt": [10, 20]}
LISTES = {"nat": [20, 50, 200], "dpt": [10, 20, 100]}


# --------------------------------------------------------------------------
# Familles de fichiers (fonctions pures)
# --------------------------------------------------------------------------

def construire_series(df: pd.DataFrame, n_seaux: int, annees_: list[int]) -> dict[str, dict]:
    """{nom_seau: {prenom: {sexe: [[valeur, rang, indice] | None] × années}}} ; tous les seaux existent."""
    a0, nb = annees_[0], len(annees_)
    seaux = {p: seau(p, n_seaux) for p in df["prenom"].unique()}
    d = df.assign(seau=df["prenom"].map(seaux)).sort_values(
        ["seau", "prenom", "sexe", "annee"], kind="stable")
    out: dict[str, dict] = {nom_seau(i, n_seaux): {} for i in range(n_seaux)}
    prec = None
    arr: list = []
    for s, p, x, a, v, r, i in zip(d["seau"].values, d["prenom"].values, d["sexe"].values,
                                   d["annee"].values, d["valeur"].values, d["rang"].values,
                                   d["indice"].values):
        cle = (s, p, x)
        if cle != prec:
            arr = [None] * nb
            out[nom_seau(int(s), n_seaux)].setdefault(p, {})[x] = arr
            prec = cle
        arr[int(a) - a0] = [int(v), int(r), float(i)]
    return out


def construire_annees(df: pd.DataFrame, plancher: int = 0) -> dict[int, dict]:
    """{annee: {sexe: [[prenom, valeur, rang, indice], …] trié par rang}} ; valeur ≥ plancher."""
    d = df[df["valeur"] >= plancher].sort_values(["annee", "sexe", "rang"], kind="stable")
    out: dict[int, dict] = {}
    for a, x, p, v, r, i in zip(d["annee"].values, d["sexe"].values, d["prenom"].values,
                                d["valeur"].values, d["rang"].values, d["indice"].values):
        out.setdefault(int(a), {}).setdefault(x, []).append([p, int(v), int(r), float(i)])
    return out


def nombre_orthographes(graphies: dict[str, dict]) -> dict[tuple[str, str], int]:
    """{(sexe, libellé K3): nombre d'orthographes de la famille chez ce sexe}, depuis `construire_graphies`.

    Le même nombre que le panneau « Les orthographes de… » (membres du même sexe, toutes années).
    """
    return {(x, lib): len(d["graphies"])
            for seau_ in graphies.values() for lib, par in seau_.items() for x, d in par.items()}


def ajouter_orthographes(annees: dict[int, dict], nb: dict[tuple[str, str], int], famille=None) -> dict[int, dict]:
    """5ᵉ élément des lignes « année » : le nombre d'orthographes de la famille K3 du prénom, s'il y en a au moins deux.

    `famille` : prénom → libellé K3 (`membre_de.get` pour les fichiers séparés) ; par défaut le prénom
    lui-même (fichiers des familles K3).
    """
    for sexes in annees.values():
        for x, lignes in sexes.items():
            for ligne in lignes:
                lib = famille(ligne[0]) if famille else ligne[0]
                n = nb.get((x, lib), 1)
                if n > 1:
                    ligne.append(n)
    return annees


def construire_annees_k3(k3: pd.DataFrame, nb: dict[tuple[str, str], int], plancher: int = 0,
                         noms: dict[tuple[str, str], str] | None = None) -> dict[int, dict]:
    """Comme `construire_annees`, sur les familles K3 (`k3` de `construire_graphies`, rang et popularité F2).

    Une ligne dont la famille réunit au moins deux orthographes chez ce sexe porte ce nombre en
    5ᵉ élément (`nombre_orthographes`, comme le panneau des orthographes). Le 1er élément est le nom de
    la famille pour ce sexe (`noms`, cycle Aide au choix : GABRIELLE chez les filles, pas le libellé
    GABRIEL) ; à défaut, le libellé.
    """
    annees = ajouter_orthographes(construire_annees(k3, plancher), nb)
    for sexes in annees.values():
        for x, lignes in sexes.items():
            for ligne in lignes:
                ligne[0] = (noms or {}).get((x, ligne[0]), ligne[0])
    return annees


def construire_index(nat: pd.DataFrame, famille_k3: dict[str, str] | None = None) -> dict[str, list]:
    """{lettre: [[prenom, cumul garçons, cumul filles(, famille K3)], …]} trié par cumul total décroissant, puis prénom.

    Le 4e élément, présent seulement si le prénom appartient à une famille K3 d'au moins deux
    membres, est le libellé de cette famille (clé de `graphies/nat`).
    """
    famille_k3 = famille_k3 or {}
    cum = nat.groupby(["prenom", "sexe"])["valeur"].sum().unstack(fill_value=0)
    for x in SEXES:
        if x not in cum.columns:
            cum[x] = 0
    cum["total"] = cum["1"] + cum["2"]
    cum = cum.reset_index().sort_values(["total", "prenom"], ascending=[False, True], kind="stable")
    out: dict[str, list] = {}
    for p, g, f in zip(cum["prenom"].values, cum["1"].values, cum["2"].values):
        ligne = [p, int(g), int(f)]
        if p in famille_k3:
            ligne.append(famille_k3[p])
        out.setdefault(lettre_index(p), []).append(ligne)
    return out


def construire_global(df: pd.DataFrame) -> dict[str, list]:
    """{sexe: [[annee, T, N], …]} ; T = somme des valeurs, N = prénoms diffusés."""
    g = df.groupby(["sexe", "annee"])["valeur"].agg(["sum", "size"]).reset_index()
    return {x: [[int(a), int(t), int(n)] for a, t, n in
                zip(gg["annee"], gg["sum"], gg["size"])]
            for x, gg in g.groupby("sexe") if x in SEXES}


def construire_global_k3(nat: pd.DataFrame, libelle_k3: dict[str, str]) -> dict[str, list]:
    """{sexe: [[annee, T, N_K3, H], …]} sur les familles K3 (`nat` = orthographes K2).

    `N_K3` = familles diffusées ; `H` = naissances données sous une autre orthographe que la plus
    donnée de leur famille l'année même (T − Σ des dominantes), entier arrondi comme les effectifs.
    La part hors dominante est 100 × H / T ; `N_K2 − N_K3` = orthographes en plus dans les familles.
    """
    d = nat.assign(famille=nat["prenom"].map(libelle_k3).fillna(nat["prenom"]))
    f = d.groupby(["sexe", "annee", "famille"], sort=False)["valeur"].agg(["sum", "max"]).reset_index()
    g = f.groupby(["sexe", "annee"]).agg(T=("sum", "sum"), dom=("max", "sum"), N=("sum", "size")).reset_index()
    return {x: [[int(a), int(t), int(n), int(t - m)] for a, t, n, m in
                zip(gg["annee"], gg["T"], gg["N"], gg["dom"])]
            for x, gg in g.groupby("sexe") if x in SEXES}


def construire_signatures(nat: pd.DataFrame) -> dict[str, list]:
    """{sexe: [[annee, top 10, nouveaux, naissances sous un nouveau], …]} sur les familles K2 nationales.

    `top 10` = naissances des dix prénoms les plus donnés de l'année ; `nouveaux` = prénoms diffusés pour
    la première fois cette année-là pour ce sexe (0 la première année du fichier, qui n'a pas d'avant) ;
    la part du top 10 se lit `top 10 / T` avec le T de `global` (docs/CARTE.md §H).
    """
    out = {}
    for x, d in nat.groupby("sexe", sort=True):
        if x not in SEXES:
            continue
        top = (d.sort_values(["annee", "valeur", "prenom"], ascending=[True, False, True], kind="stable")
               .groupby("annee").head(10).groupby("annee")["valeur"].sum())
        prem = d.groupby("prenom")["annee"].transform("min")
        premiere = int(d["annee"].min())
        nouv = d[(d["annee"] == prem) & (d["annee"] > premiere)].groupby("annee")["valeur"].agg(["size", "sum"])
        out[x] = [[int(a), int(top[a]), int(nouv["size"].get(a, 0)), int(nouv["sum"].get(a, 0))]
                  for a in sorted(top.index)]
    return out


def construire_graphies(nat: pd.DataFrame, libelle_k3: dict[str, str], n_seaux: int,
                        annees_: list[int]) -> tuple[dict[str, dict], dict[str, str], pd.DataFrame]:
    """Familles K3 d'au moins deux membres, national (`nat` = familles K2 avec indice).

    Renvoie ({nom_seau: {libellé K3: {sexe: {"serie": [[valeur, rang, indice] | None] × années,
    "graphies": [[membre, [valeur | None] × années], …]}}}}, {membre: libellé K3}, tableau K3 avec indice).
    `serie` suit la convention de `series/nat`, avec rang et popularité (F2) calculés sur les familles K3 ;
    `graphies` donne l'effectif de chaque membre du même sexe, triés par cumul décroissant puis nom.
    """
    a0, nb = annees_[0], len(annees_)
    k3 = ajouter_indice(fusionner(nat, libelle_k3, ["sexe", "annee"]), ["sexe", "annee"])
    fam = familles(nat, libelle_k3)
    membre_de = {m: lib for lib, ms in fam.items() for m in ms}
    series = construire_series(k3[k3["prenom"].isin(fam)], 1, annees_)["00"]
    cum = nat.groupby(["prenom", "sexe"])["valeur"].sum()
    vals: dict[tuple[str, str], list] = {}
    for p, x, a, v in zip(nat["prenom"].values, nat["sexe"].values, nat["annee"].values, nat["valeur"].values):
        if p in membre_de:
            vals.setdefault((p, x), [None] * nb)[int(a) - a0] = int(v)
    out: dict[str, dict] = {nom_seau(i, n_seaux): {} for i in range(n_seaux)}
    for lib in sorted(fam):
        bloc = {}
        for x, serie in sorted(series[lib].items()):
            ms = sorted((m for m in fam[lib] if (m, x) in vals), key=lambda m: (-int(cum[(m, x)]), m))
            bloc[x] = {"serie": serie, "graphies": [[m, vals[(m, x)]] for m in ms]}
        out[nom_seau(seau(lib, n_seaux), n_seaux)][lib] = bloc
    return out, membre_de, k3


def construire_etat_civil(t35: pd.DataFrame) -> dict[str, list]:
    return {x: [[int(a), int(n)] for a, n in zip(g["annee"], g["naissances"])]
            for x, g in t35.groupby("sexe")}


def construire_meta(millesime: int) -> dict:
    src = SOURCES[millesime]
    return {
        "millesime": millesime,
        "annee_min": ANNEE_MIN,
        "annee_max": millesime,
        "attribution": ATTRIBUTION.format(millesime=millesime),
        "licence": LICENCE,
        "arrondi": "Effectifs arrondis au multiple de 5 (minimum 5) ; seuil de diffusion : 3 naissances.",
        "sources": {k: {c: v[c] for c in ("fichier", "url", "page", "sha256", "date_recuperation")}
                    for k, v in src.items()},
        "etat_civil": {"champ": T35_CHAMP, "description": "T35, naissances vivantes, métropole"},
        "departements": DEPARTEMENTS,
        "seaux": {"nat": SEAUX_NAT, "dpt": SEAUX_DPT},
        "planchers": {"indice": PLANCHER_INDICE, "tendances": PLANCHERS_TENDANCES,
                      "annees_nat": PLANCHER_ANNEES_NAT},
        "listes": LISTES,
        "jumeaux": {"voisins": NB_VOISINS, "listes": list(LISTES_JUMEAUX),
                    "effectif_absent": EFFECTIF_ABSENT},
        "graphies": {"defaut": "accents et ponctuation (K2)", "regroupees": "graphie (K3), national",
                     "annee_libelle": ANNEE_LIBELLE},
        "choix": {"plancher_catalogue": choix.PLANCHER_CATALOGUE, "plancher_tendance": choix.PLANCHER_TENDANCE,
                  "pas": choix.PAS, "top_decennie": choix.TOP_DECENNIE, "annee_dpt": choix.ANNEE_DPT,
                  "q_min": choix.Q_MIN, "v_dpt_min": choix.V_DPT_MIN, "annee_nouveau": choix.ANNEE_NOUVEAU,
                  "decollage": choix.DECOLLAGE, "decollage_naissances": [choix.DECOLLAGE_MIN, choix.DECOLLAGE_MAX],
                  "decollage_avant": choix.DECOLLAGE_AVANT},
        "carte": {"plancher": carte.PLANCHER_CARTE, "lissage": carte.LISSAGE, "lissage_epoques": carte.LISSAGE_EPOQUES,
                  "plancher_etiquette": carte.PLANCHER_ETIQUETTE, "feu_de_paille": carte.FEU_DE_PAILLE,
                  "durable": carte.DURABLE, "creux": carte.CREUX, "nb_dpt": carte.NB_DPT,
                  "origines": "Wiktionnaire français, CC BY-SA 4.0 (sources/origines.csv)"},
    }


# --------------------------------------------------------------------------
# Écriture
# --------------------------------------------------------------------------

def ecrire(out: Path, rel: str, obj) -> None:
    chemin = out / rel
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def _log(msg: str, t0: float) -> None:
    print(f"[{time.time() - t0:6.1f} s] {msg}", file=sys.stderr)


def build_all(millesime: int, raw: Path, out: Path) -> None:
    t0 = time.time()
    if millesime not in SOURCES:
        raise SystemExit(f"millésime {millesime} inconnu de sources.py")
    ans = annees(millesime)
    nat, dpt = lire_parquet(chemin_source(millesime, "parquet", raw))
    t35 = lire_t35(chemin_source(millesime, "t35", raw))
    _log(f"lu : {len(nat)} lignes nationales, {len(dpt)} départementales", t0)
    libelle_k2 = libelles(nat, cle_k2)
    nat = fusionner(nat, libelle_k2, ["sexe", "annee"])
    dpt = fusionner(dpt, libelle_k2, ["sexe", "annee", "dpt"])
    _log(f"graphies fusionnées (K2) : {nat['prenom'].nunique()} familles", t0)
    nat = ajouter_indice(nat, ["sexe", "annee"])
    dpt = ajouter_indice(dpt, ["sexe", "annee", "dpt"])
    _log("indices calculés", t0)

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    ecrire(out, "meta.json", construire_meta(millesime))
    for s, obj in construire_series(nat, SEAUX_NAT, ans).items():
        ecrire(out, f"series/nat/{s}.json", obj)
    _log("séries nationales", t0)
    for s, obj in construire_jumeaux(nat, SEAUX_NAT, ans).items():
        ecrire(out, f"jumeaux/nat/{s}.json", obj)
    _log("prénoms jumeaux nationaux", t0)
    libelle_k3 = libelles(nat, cle_k3)
    graphies, membre_de, k3 = construire_graphies(nat, libelle_k3, SEAUX_NAT, ans)
    for s, obj in graphies.items():
        ecrire(out, f"graphies/nat/{s}.json", obj)
    nb = nombre_orthographes(graphies)
    noms = noms_par_sexe(nat, libelle_k3)
    for a, obj in construire_annees_k3(k3, nb, PLANCHER_ANNEES_NAT, noms).items():
        ecrire(out, f"graphies/annees/{a}.json", obj)
    _log("familles de graphies (K3) nationales", t0)
    catalogue = choix.construire_choix(k3, dpt, libelle_k3, noms, ans, nb)
    for x, obj in catalogue.items():
        ecrire(out, f"choix/{x}.json", obj)
    _log("catalogue de la vue Idées", t0)
    for x, obj in carte.construire_carte(k3, dpt, libelle_k3, noms, ans, lire_origines(), catalogue).items():
        ecrire(out, f"carte/{x}.json", obj)
    _log("cartes d'identité", t0)
    for a, obj in ajouter_orthographes(construire_annees(nat, PLANCHER_ANNEES_NAT), nb, membre_de.get).items():
        ecrire(out, f"annees/nat/{a}.json", obj)
    for lettre, obj in construire_index(nat, membre_de).items():
        ecrire(out, f"index/{lettre}.json", obj)
    g = construire_global(nat)
    g["etat_civil"] = construire_etat_civil(t35)
    g["graphies_regroupees"] = construire_global_k3(nat, libelle_k3)
    g["signatures"] = construire_signatures(nat)
    ecrire(out, "global/nat.json", g)
    _log("années, index et global nationaux", t0)

    codes = sorted(dpt["dpt"].unique())
    inconnus = set(codes) - set(DEPARTEMENTS)
    if inconnus:
        raise SystemExit(f"codes département inconnus de departements.py : {sorted(inconnus)}")
    for code, d in dpt.groupby("dpt", sort=True):
        for s, obj in construire_series(d, SEAUX_DPT, ans).items():
            ecrire(out, f"series/dpt/{code}/{s}.json", obj)
        for a, obj in construire_annees(d).items():
            ecrire(out, f"annees/dpt/{code}/{a}.json", obj)
        ecrire(out, f"global/dpt/{code}.json", construire_global(d))
    _log(f"{len(codes)} départements", t0)
    nb = sum(1 for _ in out.rglob("*.json"))
    _log(f"terminé : {nb} fichiers dans {out}", t0)
