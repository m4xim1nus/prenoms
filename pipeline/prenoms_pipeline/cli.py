"""Ligne de commande : prenoms-pipeline download | build | check (voir le Makefile)."""

import argparse
import sys
from pathlib import Path

from . import build, check, sources

RAW = Path("data/raw")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="prenoms-pipeline", description=__doc__)
    sub = ap.add_subparsers(dest="commande", required=True)
    d = sub.add_parser("download", help="télécharge et vérifie les sources (sha256)")
    d.add_argument("--millesime", type=int, default=max(sources.SOURCES))
    d.add_argument("--raw", type=Path, default=RAW)
    d.add_argument("--copie-depuis", type=Path, default=None,
                   help="dossier local où prendre les fichiers au lieu de les télécharger")
    b = sub.add_parser("build", help="Parquet → JSON du site")
    b.add_argument("--millesime", type=int, default=max(sources.SOURCES))
    b.add_argument("--raw", type=Path, default=RAW)
    b.add_argument("--out", type=Path, default=None, help="défaut : ../site/static/data/{millesime}")
    c = sub.add_parser("check", help="rapport de poids et de nombre de fichiers")
    c.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)

    if args.commande == "download":
        sources.download(args.millesime, args.raw, args.copie_depuis)
    elif args.commande == "build":
        out = args.out or Path("../site/static/data") / str(args.millesime)
        build.build_all(args.millesime, args.raw, out)
    elif args.commande == "check":
        ok, lignes = check.verifier(args.out)
        print(check.rapport(lignes))
        print("\nBudgets respectés." if ok else "\nBUDGET DÉPASSÉ.", file=sys.stderr)
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
