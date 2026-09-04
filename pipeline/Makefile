# Pipeline Prénoms — `make data` produit ../site/static/data/$(MILLESIME)/
MILLESIME ?= 2025
RAW := data/raw
OUT := ../site/static/data/$(MILLESIME)
UV := uv run --quiet prenoms-pipeline

.PHONY: data download build check test clean

data: download build check

download:
	$(UV) download --millesime $(MILLESIME) --raw $(RAW)

build:
	$(UV) build --millesime $(MILLESIME) --raw $(RAW) --out $(OUT)

check:
	$(UV) check --out $(OUT)

test:
	uv run --quiet pytest

clean:
	rm -rf $(OUT)
