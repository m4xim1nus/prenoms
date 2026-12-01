"""Origine **du mot** d'un prénom, d'après le Wiktionnaire (cycle Carte d'identité, docs/CARTE.md §F).

Ce que c'est : la ou les langues que cite la section « Étymologie » de la page
du prénom dans le Wiktionnaire français, de la plus proche à la plus ancienne
(KEVIN : anglais, puis irlandais). Ce que ce n'est pas : l'origine des
personnes qui le portent ou le donnent (décision de Max, 01/12/2026).

Deux temps :

- `extraire` (lancé par `explo/origines_wiktionnaire.py` sur un instantané du
  wikitexte) : une ligne par titre, chaîne de langues, renvoi éventuel
  (« Féminin de Louis » prend l'origine de LOUIS), extrait du texte ; écrit
  `sources/origines.csv`, versionné, sous CC BY-SA 4.0 comme sa source ;
- `lire_origines` (lancé par le pipeline) : {prénom en casse Insee: chaîne}.

Chaîne = codes de langue séparés par `>`, du plus proche au plus ancien :
`en>ga` pour KEVIN, `grc>he` pour YANIS, `""` si le Wiktionnaire ne dit rien.
"""

import csv
import re
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "sources" / "origines.csv"

# --- langues : nom français → code (codes du Wiktionnaire, ISO 639 le plus souvent)

LANGUES: dict[str, str] = {
    "latin": "la", "bas latin": "la", "latin ecclésiastique": "la", "latin médiéval": "la", "latin tardif": "la",
    "grec ancien": "grc", "grec": "grc", "grec byzantin": "grc", "grec moderne": "el",
    "hébreu": "he", "hébreu ancien": "he", "araméen": "arc", "syriaque": "syc", "akkadien": "akk",
    "arabe": "ar", "persan": "fa", "turc": "tr", "ottoman": "ota", "sanskrit": "sa", "hindi": "hi",
    "berbère": "ber", "kabyle": "kab", "amazigh": "ber", "tamazight": "ber",
    "anglais": "en", "vieil anglais": "ang", "moyen anglais": "enm",
    "allemand": "de", "germanique": "gem", "francique": "frk", "vieux haut-allemand": "goh",
    "moyen haut-allemand": "gmh", "vieux norrois": "non", "norrois": "non", "scandinave": "non",
    "gotique": "got", "néerlandais": "nl", "flamand": "nl", "danois": "da", "suédois": "sv",
    "norvégien": "no", "islandais": "is", "frison": "fy", "alsacien": "gsw",
    "breton": "br", "gallois": "cy", "irlandais": "ga", "gaélique irlandais": "ga", "gaélique": "ga",
    "gaélique écossais": "gd", "écossais": "gd", "cornique": "kw", "celtique": "cel", "gaulois": "xtg",
    "vieil irlandais": "sga", "vieux breton": "obt",
    "italien": "it", "espagnol": "es", "portugais": "pt", "catalan": "ca", "occitan": "oc",
    "provençal": "oc", "ancien occitan": "pro", "corse": "co", "roumain": "ro", "basque": "eu",
    "ancien français": "fro", "moyen français": "frm", "vieux français": "fro",
    "russe": "ru", "polonais": "pl", "tchèque": "cs", "ukrainien": "uk", "serbe": "sr", "croate": "hr",
    "bulgare": "bg", "slovaque": "sk", "slovène": "sl", "slave": "sla", "vieux slave": "cu",
    "hongrois": "hu", "finnois": "fi", "estonien": "et", "lituanien": "lt", "letton": "lv",
    "arménien": "hy", "géorgien": "ka", "albanais": "sq",
    "japonais": "ja", "chinois": "zh", "coréen": "ko", "vietnamien": "vi",
    "hawaïen": "haw", "tahitien": "ty", "maori": "mi",
    "swahili": "sw", "wolof": "wo", "peul": "ff", "bambara": "bm", "yoruba": "yo", "lingala": "ln",
    "amharique": "am", "somali": "so", "malgache": "mg",
    "égyptien": "egy", "égyptien ancien": "egy", "copte": "cop", "étrusque": "ett",
    "indo-européen": "ine", "proto-indo-européen": "ine",
    "kurde": "ku", "ourdou": "ur", "tibétain": "bo", "biélorusse": "be", "bosniaque": "bs", "galicien": "gl",
    "picard": "pcd", "normand": "nrf", "lombard": "lng", "sumérien": "sux", "vieux perse": "peo",
    "soninké": "snk", "akan": "ak", "baoulé": "bci", "kikongo": "kg", "kono": "kno", "balante": "bjt",
    "dakota": "dak", "vieux gallois": "owl", "moyen breton": "xbm",
}

# Codes que le texte ou les modèles peuvent donner sous une autre forme.
ALIAS = {"hbo": "he", "fr-ancien": "fro", "gsw": "de", "obt": "br", "sga": "ga", "enm": "en", "gmh": "goh",
         "proto-germanique": "gem", "gaulois": "xtg", "owl": "cy", "xbm": "br", "proto-brittonique": "cel",
         "ine-pie": "ine", "peo": "fa", "normand": "nrf"}

# Groupes d'affichage et de filtre, par la langue la plus ancienne de la chaîne (docs/CARTE.md §F).
GROUPES: dict[str, set[str]] = {
    "hébreu": {"he", "arc", "syc", "akk"},
    "latin": {"la", "ett"},
    "grec": {"grc", "el", "cop", "egy"},
    "germanique": {"gem", "frk", "goh", "non", "de", "nl", "da", "sv", "no", "is", "fy", "got", "ang"},
    "celtique": {"cel", "xtg", "br", "ga", "gd", "cy", "kw"},
    "anglais": {"en"},
    "français": {"fro", "frm", "fr"},
    "italien": {"it"},
    "espagnol, portugais": {"es", "pt", "gl"},
    "langues de France": {"oc", "pro", "co", "ca", "eu", "pcd", "nrf"},
    "arabe": {"ar"},
    "persan, turc": {"fa", "tr", "ota", "ku"},
    "berbère": {"ber", "kab"},
    "slave": {"ru", "pl", "cs", "uk", "sr", "hr", "bg", "sk", "sl", "sla", "cu"},
}


# Nom rendu d'un code quand plusieurs noms y mènent (sinon le plus court).
CANON = {"ga": "irlandais", "ber": "berbère", "fro": "ancien français", "non": "norrois", "oc": "occitan",
         "gd": "gaélique écossais", "el": "grec moderne", "ine": "indo-européen", "egy": "égyptien ancien"}


CODES = set(LANGUES.values())


def groupe(code: str) -> str:
    """Groupe d'un code de langue, `autres` s'il n'est dans aucun, `""` pour une chaîne vide."""
    if not code:
        return ""
    return next((g for g, codes in GROUPES.items() if code in codes), "autres")


def casse(prenom: str) -> str:
    """JEAN-PIERRE → Jean-Pierre, comme `site/src/lib/casse.ts` (titre d'une page du Wiktionnaire)."""
    return re.sub(r"(^|[- '])(\w)", lambda m: m.group(1) + m.group(2).upper(), prenom.lower())


# --- lecture du wikitexte

SECTION_LANGUE = re.compile(r"^==\s*\{\{langue\|([a-z-]+)\}\}\s*==\s*$", re.M)
ETYMOLOGIE = re.compile(r"^===\s*\{\{S\|étymologie\}\}\s*===\s*$", re.M)
TITRE = re.compile(r"^={2,}[^=].*$", re.M)
MODELE_ETYL = re.compile(r"\{\{(?:étyl|étylp)\|([a-z-]+)\|")
NOMS = sorted(LANGUES, key=len, reverse=True)
MOT_LANGUE = re.compile(
    r"(?:\b[Dd]u|\b[Dd]e\s+l[’']|\b[Dd]e\s+la|\b[Ii]ssue?s?\s+du|\b[Ii]ssue?s?\s+de\s+l[’']|\b[Pp]ar\s+le|\b[Pp]ar\s+l[’']|\bprénom|\bmot|\bnom)\s*"
    r"(?:\[\[(?:[^\]|]*\|)?)?(" + "|".join(map(re.escape, NOMS)) + r")\b")
RENVOI = re.compile(
    r"^\s*:?\s*(?:\{\{[^}]*\}\}\s*)*(?:Féminin|Masculin|Diminutif|Variante|Forme|Hypocoristique|Graphie|"
    r"Contraction|Dérivé|Abréviation|Aphérèse|Équivalent)\b[^\[]{0,60}\[\[([^\]|#]+)", re.I)
PRENOM = re.compile(r"\{\{S\|prénom\|([a-z-]+)")


def sections(texte: str) -> list[tuple[str, str]]:
    """[(code langue, texte de la section)] dans l'ordre de la page."""
    m = list(SECTION_LANGUE.finditer(texte))
    return [(x.group(1), texte[x.end(): m[k + 1].start() if k + 1 < len(m) else len(texte)])
            for k, x in enumerate(m)]


def etymologie(section: str) -> str:
    """Texte de la (première) sous-section Étymologie d'une section de langue."""
    m = ETYMOLOGIE.search(section)
    if not m:
        return ""
    suite = TITRE.search(section, m.end())
    return section[m.end(): suite.start() if suite else len(section)].strip()


def _nom(code: str) -> str:
    c = ALIAS.get(code, code)
    return CANON.get(c) or next((n for n, k in sorted(LANGUES.items(), key=lambda t: len(t[0])) if k == c), code)


def _modele(m: re.Match) -> str:
    """Rendu texte d'un modèle du Wiktionnaire, pour les plus courants des étymologies de prénoms."""
    morceaux = m.group(1).split("|")
    nom, args = morceaux[0].strip(), morceaux[1:]
    positionnels = [a for a in args if "=" not in a]
    nommes = dict(a.split("=", 1) for a in args if "=" in a)
    if nom in ("étyl", "étylp") and positionnels:
        mot = nommes.get("mot") or (positionnels[2] if len(positionnels) > 2 else "")
        return (_nom(positionnels[0]) + (f" {mot}" if mot else "")).strip()
    if nom in ("lien", "w", "polytonique") and positionnels:
        return positionnels[0]
    if nom == "refnec" and positionnels:
        return positionnels[-1]
    if re.fullmatch(r"[a-z]{2,3}(-[a-z]+)?", nom) and ALIAS.get(nom, nom) in CODES:
        return _nom(nom)
    return ""


def nettoyer(texte: str) -> str:
    """Texte lisible d'une explication : modèles courants rendus (« De l’{{étyl|en|fr|mot=Kevin}} » →
    « De l’anglais Kevin »), les autres retirés, liens réduits à leur texte, sans balises."""
    t = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", texte, flags=re.S)
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    for _ in range(3):                                     # modèles imbriqués : de l'intérieur vers l'extérieur
        t = re.sub(r"\{\{([^{}]*)\}\}", _modele, t)
    t = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"''+|<[^>]+>", "", t)
    t = re.sub(r"^\s*:\s*", "", t, flags=re.M)
    t = re.sub(r"\(\s*\)", "", t)
    t = re.sub(r"\s+([,.])", r"\1", t)
    t = re.sub(r"[,;]+\.", ".", t)
    t = re.sub(r"\s+", " ", t).strip(" ,;")
    t = re.sub(r"^(?:\([^)]*\)\s*|Prénom\s*:\s*)+", "", t)    # « (Prénom) », « (Nom propre 1 et Prénom) »
    return t[:1].upper() + t[1:]


def citation(texte: str, maxi: int = 240) -> str:
    """Le début d'une explication nettoyée, coupé à la fin d'une phrase avant `maxi` caractères (ou avec « … »)."""
    t = nettoyer(texte)
    if len(t) <= maxi:
        return t
    coupe = t.rfind(". ", 0, maxi)
    return t[:coupe + 1] if coupe > 40 else t[:maxi].rsplit(" ", 1)[0] + "…"


PRENOM_LIGNE = re.compile(r"[Pp]rénom")
TOPONYME = re.compile(r"ville|toponyme|localité|\blieux?\b|cours d[’']eau|rivière|nom propre|nom de famille|"
                      r"patronyme|montagne|région|bataille|rebaptisée", re.I)
MODELE_NU = re.compile(r"\{\{([a-z]{2,3}(?:-[a-z]+)?)\}\}")


def explication(etym: str) -> str:
    """La ligne de l'étymologie qui parle du prénom : celle qui dit « prénom » s'il y en a une, sinon la
    première qui ne parle pas d'un lieu, d'un nom de famille ou d'un autre nom propre (MILAN, la ville ;
    SOFIA, rebaptisée en 1376 ; NOÉ, la noue), `""` si aucune (docs/CARTE.md §F)."""
    lignes = [l for l in re.split(r"\n\s*(?=:)", etym) if l.strip()]
    marquees = [l for l in lignes if PRENOM_LIGNE.search(l)]
    if marquees:
        return marquees[0]
    return next((l for l in lignes if not TOPONYME.search(l)), "")


def langues(etym: str, langue_section: str = "fr") -> list[str]:
    """Chaîne des langues citées par l'explication du prénom (`explication`), dans l'ordre du texte, sans
    doublon ni le français moderne.

    La langue de la section n'entre pas dans la chaîne : le Wiktionnaire a des pages de prénoms en
    islandais ou en slovène pour des prénoms qui n'en viennent pas (SALMA, docs/CARTE.md §F).
    """
    ligne = explication(etym)
    trouves: list[tuple[int, str]] = []
    for m in MODELE_ETYL.finditer(ligne):
        trouves.append((m.start(), ALIAS.get(m.group(1), m.group(1))))
    for m in MOT_LANGUE.finditer(ligne):
        trouves.append((m.start(1), LANGUES[m.group(1)]))
    for m in MODELE_NU.finditer(ligne):
        c = ALIAS.get(m.group(1), m.group(1))
        if c in CODES:
            trouves.append((m.start(), c))
    chaine: list[str] = []
    for _, c in sorted(trouves):
        if c != "fr" and c not in chaine:
            chaine.append(c)
    return chaine


def lire_page(texte: str | None) -> tuple[str, list[str], str, str]:
    """(section, langues, renvoi, citation) d'une page : section française seulement, ligne de l'explication
    du prénom (`explication`) ; la citation est vide si l'explication l'est ou ne dit presque rien."""
    if not texte:
        return "", [], "", ""
    for code, sec in sections(texte):
        if code != "fr":
            continue
        etym = etymologie(sec)
        ligne = explication(etym)
        if not ligne:
            return code, [], "", ""
        ch = langues(etym, code)
        r = RENVOI.search(ligne)
        renvoi = r.group(1).strip() if r and not ch else ""
        cit = citation(ligne)
        return code, ch, renvoi, cit if len(cit) >= 8 else ""
    return "", [], "", ""


def extraire(titres: list[str], pages: dict[str, str | None],
             redirections: dict[str, str]) -> list[dict[str, str]]:
    """Une ligne par titre : `prenom` (casse Insee), `langues`, `renvoi`, `section`, `page`, `extrait` (la
    citation que montre la carte).

    Un renvoi (« Féminin de Louis ») sans langue prend la chaîne de la page visée si elle est dans
    l'instantané, sur un seul saut.
    """
    def page(t: str) -> str | None:
        t2 = redirections.get(t, t)
        return pages.get(redirections.get(t2, t2))

    lus = {t: lire_page(page(t)) for t in set(titres) | set(pages)}
    lignes = []
    for t in titres:
        code, ch, renvoi, extrait = lus[t]
        if not ch and renvoi:
            cible = lus.get(renvoi) or lire_page(page(renvoi))
            ch = cible[1]
        lignes.append({"prenom": t.upper(), "langues": ">".join(ch), "renvoi": renvoi.upper() if renvoi else "",
                       "section": code, "page": "1" if page(t) else "0", "extrait": extrait})
    return lignes


def renvois_manquants(titres: list[str], pages: dict[str, str | None], redirections: dict[str, str]) -> list[str]:
    """Titres visés par un renvoi et absents de l'instantané (à télécharger en second passage)."""
    out = set()
    for t in titres:
        _, ch, renvoi, _ = lire_page(pages.get(redirections.get(t, t)))
        if not ch and renvoi and renvoi not in pages and redirections.get(renvoi, renvoi) not in pages:
            out.add(renvoi)
    return sorted(out)


ENTETE = ["prenom", "langues", "renvoi", "section", "page", "extrait"]


def ecrire_csv(lignes: list[dict[str, str]], chemin: Path, date: str) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", newline="", encoding="utf-8") as f:
        f.write(f"# Wiktionnaire français, API MediaWiki, instantané du {date}. Licence CC BY-SA 4.0 "
                "(https://creativecommons.org/licenses/by-sa/4.0/), contributeurs du Wiktionnaire. "
                "Produit par pipeline/explo/origines_wiktionnaire.py ; docs/CARTE.md §F.\n")
        w = csv.DictWriter(f, fieldnames=ENTETE, delimiter=";")
        w.writeheader()
        w.writerows(lignes)


def _lignes_csv(chemin: Path) -> list[dict[str, str]]:
    with chemin.open(encoding="utf-8") as f:
        return list(csv.DictReader([l for l in f if not l.startswith("#")], delimiter=";"))


def lire_origines(chemin: Path = CSV) -> dict[str, str]:
    """{prénom en casse Insee: citation de l'étymologie} pour les prénoms qui en ont une ; vide sans fichier."""
    if not chemin.exists():
        return {}
    return {r["prenom"]: r["extrait"] for r in _lignes_csv(chemin) if r["extrait"]}


def lire_chaines(chemin: Path = CSV) -> dict[str, str]:
    """{prénom en casse Insee: chaîne de langues} (banc d'essai, docs/CARTE.md §F)."""
    if not chemin.exists():
        return {}
    return {r["prenom"]: r["langues"] for r in _lignes_csv(chemin)}
