"""Familles de graphies d'un même prénom (docs/GRAPHIES.md, décisions de Max du 30/11/2026).

Deux niveaux de regroupement, par clé calculée sur le prénom tel que l'Insee
l'écrit :

- **K2, toujours actif** (`cle_k2`) : sans diacritiques, minuscules, sans
  tiret, espace ni apostrophe. Corrige l'artefact des accents de la source
  (JEROME/JÉRÔME, CLEMENT/CLÉMENT en 2010-2012) et réunit LÉO-PAUL/LÉOPAUL.
  Tout le site travaille sur ces familles : le « prénom » d'un fichier est le
  libellé de sa famille K2.
- **K3, au choix** (`cle_k3`, interrupteur « regrouper les graphies ») : K2,
  puis règles de graphie (`graphie` : h, y → i, lettres doublées, ph → f,
  c dur → k, au → o, e final muet ; affinées par Max le 30/11/2026)
  (MATHÉO/MATTÉO/MATÉO, KYLIAN/KILLIAN, ANNA/HANNA, AURÈLE/OREL). Familles
  précalculées en national seulement (`graphies/nat/{seau}.json`).

Une famille porte le **libellé** de sa graphie la plus donnée depuis
ANNEE_LIBELLE (après l'artefact), deux sexes confondus pour qu'un prénom ait
le même nom chez les garçons et les filles ; à défaut de naissance depuis,
la plus donnée sur toute la période ; à égalité, l'ordre alphabétique.

Après fusion, l'effectif d'une famille est la somme des effectifs (arrondis)
de ses graphies, et la popularité se recalcule sur les familles (F2 :
`N` compte les familles diffusées, `ajouter_indice` après fusion). Le rang
d'une famille est sa position quand on trie par effectif décroissant puis
par meilleur rang Insee de ses graphies : il redonne exactement le rang
Insee là où rien n'a fusionné.
"""

import re

import pandas as pd

from .normalise import normaliser

ANNEE_LIBELLE = 2012
PONCTUATION = re.compile(r"[- ']")


def cle_k2(prenom: str) -> str:
    """Accents et ponctuation : LÉO-PAUL → leopaul, JÉRÔME → jerome."""
    return PONCTUATION.sub("", normaliser(prenom))


CH = "§"  # « ch » chuintant, mis à l'abri pendant que les h tombent


def graphie(cle: str) -> str:
    """Règles de graphie, appliquées dans l'ordre à une clé K2 (docs/GRAPHIES.md §6) :

    1. ph → f (RAPHAËL/RAFAEL, SOPHIA/SOFIA) ;
    2. « ch » dur → k : devant « ae » (MICHAEL/MICKAEL), en fin de mot
       (ERIC/ERICH), devant une consonne (CHLOÉ/KLOÉ, CHRISTEL/KRISTEL) ;
    3. sch, sh → ch (SACHA/SASHA, AICHA/AÏSHA) ; le « ch » restant est gardé ;
    4. tous les autres h tombent, initial compris (ANNA/HANNA, HUGO/UGO) ;
    5. qu, ck et c dur → k (KARINE/CARINE, FRANCK/FRANK, LUCAS/LUKAS) ;
    6. y → i (KYLIAN/KILIAN) ; au → o, sauf « eau » (LAURA/LORA ; MARCEAU ≠ MARCO) ;
    7. lettres doublées réduites (MATTÉO/MATÉO) ;
    8. e final muet après l, n, m, r (AURÈLE/AUREL/OREL, CYRILLE/CYRIL,
       RAYANE/RAYAN) ; pas après d (AMÉDÉE ≠ AHMED) ni s (JOSÉ ≠ JOSS).
    """
    if not cle:
        return cle
    s = cle.replace("ph", "f").replace("chae", "kae")
    s = re.sub(r"ch$", "k", s)
    s = s.replace("sch", "ch").replace("sh", "ch")
    s = re.sub(r"ch(?=[^aeiouyh])", "k", s)
    s = s.replace("ch", CH).replace("h", "")
    s = s.replace("qu", "k").replace("ck", "k")
    s = re.sub(rf"c(?=[aou]|[^aeiouy{CH}]|$)", "k", s)
    s = s.replace("y", "i")
    s = re.sub(r"(?<!e)au", "o", s)
    s = re.sub(r"(.)\1+", r"\1", s)
    s = re.sub(r"(?<=[lnmr])e$", "", s)
    return s.replace(CH, "ch")


def cle_k3(prenom: str) -> str:
    """Graphie : MATTHÉO → mateo, AURÈLE → orel. Ne dépend que de la clé K2 (les niveaux s'emboîtent)."""
    return graphie(cle_k2(prenom))


def libelles(df: pd.DataFrame, cle) -> dict[str, str]:
    """{prénom: libellé de sa famille} pour la fonction de clé `cle`, sur un tableau national."""
    cum = df.groupby("prenom")["valeur"].sum()
    rec = df[df["annee"] >= ANNEE_LIBELLE].groupby("prenom")["valeur"].sum().reindex(cum.index, fill_value=0)
    t = pd.DataFrame({"rec": rec, "cum": cum})
    t["cle"] = [cle(p) for p in t.index]
    t = t.reset_index().sort_values(["cle", "rec", "cum", "prenom"], ascending=[True, False, False, True],
                                    kind="stable")
    tete = t.drop_duplicates("cle").set_index("cle")["prenom"]
    return dict(zip(t["prenom"], t["cle"].map(tete)))


def noms_par_sexe(df: pd.DataFrame, libelle: dict[str, str]) -> dict[tuple[str, str], str]:
    """{(sexe, libellé): nom de la famille pour ce sexe}, sur un tableau national de familles K2.

    Le libellé est choisi deux sexes confondus (même clé pour JEAN et JEANNE) ; le nom affiché
    pour un sexe est sa graphie la plus donnée depuis ANNEE_LIBELLE **chez ce sexe** (à défaut sur
    toute la période ; à égalité, l'ordre alphabétique) : JEAN chez les garçons, JEANNE chez les
    filles (cycle Aide au choix, docs/CHOIX.md §2, question 1).
    """
    d = df.assign(famille=df["prenom"].map(libelle).fillna(df["prenom"]))
    cles = ["sexe", "famille", "prenom"]
    cum = d.groupby(cles)["valeur"].sum().rename("cum")
    rec = d[d["annee"] >= ANNEE_LIBELLE].groupby(cles)["valeur"].sum().rename("rec")
    t = pd.concat([cum, rec], axis=1).fillna(0).reset_index()
    t = t.sort_values(["sexe", "famille", "rec", "cum", "prenom"], ascending=[True, True, False, False, True],
                      kind="stable").drop_duplicates(["sexe", "famille"])
    return {(x, f): p for x, f, p in zip(t["sexe"], t["famille"], t["prenom"])}


def fusionner(df: pd.DataFrame, libelle: dict[str, str], zone: list[str]) -> pd.DataFrame:
    """Somme les graphies d'une même famille ; `zone` = ["sexe", "annee"] (+ ["dpt"]).

    Renvoie les mêmes colonnes que l'entrée (sans `indice`, à recalculer), `prenom` = libellé,
    `rang` = position par (valeur décroissante, meilleur rang Insee, libellé).
    """
    d = df.assign(prenom=df["prenom"].map(libelle).fillna(df["prenom"]))
    g = d.groupby(zone + ["prenom"], sort=False).agg(valeur=("valeur", "sum"), rang_min=("rang", "min")).reset_index()
    g = g.sort_values(zone + ["valeur", "rang_min", "prenom"],
                      ascending=[True] * len(zone) + [False, True, True], kind="stable")
    g["rang"] = g.groupby(zone, sort=False).cumcount() + 1
    colonnes = [c for c in df.columns if c != "indice"]
    return g[colonnes].reset_index(drop=True)


def familles(df: pd.DataFrame, libelle: dict[str, str]) -> dict[str, list[str]]:
    """{libellé: [membres]} des familles d'au moins deux membres, membres triés par cumul décroissant."""
    cum = df.groupby("prenom")["valeur"].sum().reset_index().sort_values(
        ["valeur", "prenom"], ascending=[False, True], kind="stable")
    out: dict[str, list[str]] = {}
    for p in cum["prenom"]:
        out.setdefault(libelle.get(p, p), []).append(p)
    return {k: v for k, v in sorted(out.items()) if len(v) > 1}
