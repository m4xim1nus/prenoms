#!/usr/bin/env bash
# Build complet, exécuté par Cloudflare Pages à chaque push (docs/archive/PHASE5.md §2) :
# sources Insee (sha256 vérifié) → JSON → site statique dans site/build/.
# Reproductible en local : `bash build.sh` (≈ 2 min ; uv et Node 22 requis,
# uv télécharge lui-même Python 3.12 s'il manque, d'après pipeline/.python-version).
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v uv >/dev/null; then
  echo "== Installation de uv"
  python3 -m pip install --quiet --user uv
  export PATH="$HOME/.local/bin:$PATH"
fi
uv --version
node --version

echo "== Pipeline"
cd pipeline
MILLESIME=$(uv run --quiet python -c "from prenoms_pipeline.sources import SOURCES; print(max(SOURCES))")
uv run --quiet prenoms-pipeline download --millesime "$MILLESIME" --raw data/raw
uv run --quiet prenoms-pipeline build --millesime "$MILLESIME" --raw data/raw --out "../site/static/data/$MILLESIME"
uv run --quiet prenoms-pipeline check --out "../site/static/data/$MILLESIME"
cd ..

echo "== Site"
cd site
npm ci --no-audit --no-fund
npm run build
echo "Fichiers dans site/build/ : $(find build -type f | wc -l)"
test -f build/index.html && test -f build/404.html && test -f build/_headers
