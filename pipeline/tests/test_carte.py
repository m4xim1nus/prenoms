"""Carte d'identité (docs/CARTE.md) et origines du mot, sur des cas calculables à la main."""

import numpy as np
import pandas as pd

from prenoms_pipeline.build import construire_signatures
from prenoms_pipeline.carte import demi_vies, epoques, generation, lisser
from prenoms_pipeline.choix import decollage
from prenoms_pipeline.origines import casse, citation, extraire, groupe, langues, lire_page


def test_lisser_bords_tronques():
    X = np.array([[0, 0, 10, 0, 0]])
    assert lisser(X, 3).tolist() == [[0.0, 10 / 3, 10 / 3, 10 / 3, 0.0]]
    assert lisser(np.array([[3, 6]]), 5).tolist() == [[4.5, 4.5]]


def test_demi_vies():
    #            0  1  2  3   4  5  6  7
    Ps = np.array([[1, 2, 6, 10, 8, 6, 4, 1],     # pic en 3 ; sous 5 en 1 (avant) et en 6 (après)
                   [10, 9, 8, 7, 6, 6, 6, 6]])    # pic au bord, jamais sous 5 : bornes −1 et n
    k, avant, apres = demi_vies(Ps)
    assert k.tolist() == [3, 0] and avant.tolist() == [1, -1] and apres.tolist() == [6, 8]


def test_epoques():
    a = np.array([5.0, 4, 0.3, 0.2, 0.3, 3, 6])  # deux sommets ≥ 1 séparés par un creux 20 fois plus bas
    b = np.array([5.0, 4, 1, 0.8, 1, 3, 6])      # creux seulement 6 fois plus bas
    c = np.array([0.5, 0.4, 0.01, 0.01, 0.6, 0.5, 0.4])  # sommets sous le prénom moyen
    assert epoques(np.stack([a, b, c])) == [(0, 3, 6), None, None]


def test_generation():
    V = np.array([[10, 0, 0, 10, 20]])
    assert generation(V, [2000, 2001, 2002, 2003, 2004]).tolist() == [[40, 2000, 2003, 2004]]


def test_decollage():
    annees = 8
    V = np.full((4, annees), 20.0)
    V[:, -1] = [100, 100, 30, 100]
    V[3, -8:-5] = 5                                    # pas là cinq ans plus tôt : nouveau-venu
    t = np.log10(np.array([2.5, 1.8, 2.5, 2.5]))
    assert decollage(V, t).tolist() == [True, False, False, False]


def test_signatures():
    nat = pd.DataFrame([
        ("1", "A", 2000, 50), ("1", "B", 2000, 10),
        ("1", "A", 2001, 40), ("1", "B", 2001, 10), ("1", "C", 2001, 5),
    ], columns=["sexe", "prenom", "annee", "valeur"])
    assert construire_signatures(nat) == {"1": [[2000, 60, 0, 0], [2001, 55, 1, 5]]}


# --- origines du mot

PAGE = """== {{langue|fr}} ==
=== {{S|étymologie}} ===
: {{date|lang=fr}} De l’{{étyl|en|fr|mot=Kevin}}, lui-même du [[gaélique irlandais]] ''Caoimhín''.

=== {{S|prénom|fr|genre=m}} ===
'''Kevin''' {{m}}
"""

FEMININ = """== {{langue|fr}} ==
=== {{S|étymologie}} ===
: {{date|lang=fr}} Féminin de ''[[Louis]]''.

=== {{S|prénom|fr|genre=f}} ===
"""

LOUIS = """== {{langue|fr}} ==
=== {{S|étymologie}} ===
: Du [[francique]] ''Hlodowig'', par le [[latin]] ''Ludovicus''.
"""

DEUX = """== {{langue|fr}} ==
=== {{S|étymologie}} ===
: {{laé|fr|prénom|1}} De l’{{étylp|es|fr|Inés}}.
: {{laé|fr|prénom|2}} De l’{{étylp|ar|fr|إيناس}}.
"""

ANGLAIS = """== {{langue|en}} ==
=== {{S|étymologie}} ===
: Diminutif irlandais de ''[[William]]'', du [[vieux haut-allemand]] ''Willahelm''.

=== {{S|prénom|en|genre=m}} ===
"""


def test_chaine_de_langues():
    assert lire_page(PAGE)[1] == ["en", "ga"]
    assert lire_page(DEUX)[1] == ["es"]                     # seule la première explication compte
    assert lire_page(ANGLAIS) == ("", [], "", "")          # section française seulement
    assert lire_page("== {{langue|fr}} ==\n=== {{S|étymologie}} ===\n: {{ébauche-étym|fr}}\n")[1] == []
    assert lire_page(None) == ("", [], "", "")


def test_la_ligne_du_prenom():
    noe = (": ''(Nom propre 1)'' Du {{étyl|la|fr|Noe}}.\n: ''(Nom propre 2)'' Du {{étyl|gaulois|fr}} {{cf|noe}}.")
    leon = (": {{term|toponyme}} Du {{étylp|br|fr|mot=Leon}}.\n"
            ": ''([[#Prénom|Prénom]])'' Du {{étyl|la|fr|mot=Leo|sens=lion}}.")
    sofia = ": Du {{étylp|bg|fr|София}}. La ville a été rebaptisée ainsi en 1376."
    raphael = ": Via le {{étyl|la|fr|mot=Raphael}}, de l’{{hbo}} {{lien|רפאל|hbo}}."
    assert langues(noe) == [] and langues(leon) == ["la"] and langues(sofia) == []
    assert langues(raphael) == ["la", "he"]


def test_le_francais_moderne_ne_compte_pas():
    etym = ": Du grec [[Γιάννης]], correspondant au prénom [[français]] ''Jean'', de l’[[hébreu]] ''Yohanan''."
    assert langues(etym, "fr") == ["grc", "he"]


def test_renvoi_un_saut():
    lignes = extraire(["Louise", "Kevin", "Inconnu"], {"Louise": FEMININ, "Louis": LOUIS, "Kevin": PAGE,
                                                       "Inconnu": None}, {})
    par = {l["prenom"]: l for l in lignes}
    assert par["LOUISE"]["langues"] == "frk>la" and par["LOUISE"]["renvoi"] == "LOUIS"
    assert par["KEVIN"]["langues"] == "en>ga"
    assert par["KEVIN"]["extrait"] == "De l’anglais Kevin, lui-même du gaélique irlandais Caoimhín."
    assert par["LOUISE"]["extrait"] == "Féminin de Louis."
    assert par["INCONNU"]["page"] == "0" and par["INCONNU"]["langues"] == ""


def test_groupes_et_casse():
    assert groupe("he") == "hébreu" and groupe("frk") == "germanique" and groupe("ga") == "celtique"
    assert groupe("haw") == "autres" and groupe("") == ""
    assert casse("JEAN-PIERRE") == "Jean-Pierre" and casse("INÈS") == "Inès"


def test_citation():
    assert citation(": Via le {{étyl|la|fr|mot=Raphael}}, de l’{{hbo}} {{lien|רפאל|hbo}}.") == \
        "Via le latin Raphael, de l’hébreu רפאל."
    assert citation(": {{refnec|lang=fr|À rapprocher de l’italien ''[[Matteo]]''.}}") == \
        "À rapprocher de l’italien Matteo."
    long = ": " + "Une phrase assez longue pour couper. " * 10
    assert citation(long, 80) == "Une phrase assez longue pour couper. Une phrase assez longue pour couper."
