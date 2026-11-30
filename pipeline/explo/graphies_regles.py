"""Affinage des règles K3 (docs/GRAPHIES.md §6) : compare la clé K3 de la v1.2.0
(h non initial, y → i, lettres doublées) à la clé K3 actuelle (`cle_k3`).

Imprime, en Markdown, les familles K2 que la nouvelle clé réunit et celles
qu'elle sépare, classées par les naissances (cumul 1900-2025, France
entière) de la deuxième sous-famille.

    cd pipeline && uv run python explo/graphies_regles.py data/raw/prenoms-2025.parquet
"""

import re
import sys
from pathlib import Path

from prenoms_pipeline.graphies import cle_k2, cle_k3
from prenoms_pipeline.load import lire_parquet


def k3_v120(k2: str) -> str:
    """Clé K3 de la v1.2.0, figée ici pour la comparaison."""
    if not k2:
        return k2
    s = k2[0] + k2[1:].replace("h", "")
    s = s.replace("y", "i")
    return re.sub(r"(.)\1+", r"\1", s)


def familles_k2(parquet: Path):
    nat, _ = lire_parquet(parquet)
    cum = nat.groupby(["sexe", "prenom"]).valeur.sum().reset_index()
    cum["k2"] = cum.prenom.map(cle_k2)
    fam = cum.groupby(["sexe", "k2"]).valeur.sum().reset_index()
    tete = cum.sort_values("valeur", ascending=False).groupby(["sexe", "k2"]).prenom.first()
    fam["tete"] = [tete[(s, k)] for s, k in zip(fam.sexe, fam.k2)]
    return fam


def ecarts(fam, grosse, fine):
    """Familles de la clé `grosse` qui contiennent plusieurs familles de la clé `fine`."""
    fam = fam.assign(a=fam.k2.map(grosse), b=fam.k2.map(fine))
    lignes = []
    for (sexe, _), d in fam.groupby(["sexe", "a"]):
        if d.b.nunique() < 2:
            continue
        sous = d.groupby("b").valeur.sum().sort_values(ascending=False)
        tetes = {b: d[d.b == b].sort_values("valeur", ascending=False).tete.iloc[0] for b in sous.index}
        texte = " / ".join(f"{tetes[b]} {v:,}".replace(",", " ") for b, v in list(sous.items())[:4])
        lignes.append((int(sous.iloc[1]), "garçons" if sexe == "1" else "filles", texte))
    return sorted(lignes, key=lambda r: -r[0])


def imprimer(titre, lignes, n=40):
    total = f"{sum(r[0] for r in lignes):,}".replace(",", " ")
    print(f"\n### {titre} : {len(lignes)} familles, {total} naissances (2ᵉ sous-famille)\n")
    print("| 2ᵉ sous-famille | sexe | familles réunies (cumul 1900-2025) |\n|---:|---|---|")
    for v, s, t in lignes[:n]:
        print(f"| {v:,} | {s} | {t} |".replace(",", " "))


def main():
    fam = familles_k2(Path(sys.argv[1]))
    print("## Sortie de explo/graphies_regles.py\n")
    print(f"Familles K3 v1.2.0 : {fam.groupby(['sexe', fam.k2.map(k3_v120)]).ngroups:,} ; "
          f"K3 actuelle : {fam.groupby(['sexe', fam.k2.map(cle_k3)]).ngroups:,}".replace(",", " "))
    imprimer("Réunies par la clé actuelle, séparées en v1.2.0", ecarts(fam, cle_k3, k3_v120), 60)
    imprimer("Réunies en v1.2.0, séparées par la clé actuelle", ecarts(fam, k3_v120, cle_k3), 30)


if __name__ == "__main__":
    main()
