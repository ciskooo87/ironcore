.PHONY: setup pipeline ask eval

setup:
	python -m venv .venv || true
	. .venv/bin/activate && pip install -r requirements.txt

pipeline:
	python scripts/load_base.py --file data/sample_base.csv
	python scripts/build_views.py --file data/sample_base.csv
	python scripts/extract_facts.py --views-dir views

ask:
	python scripts/ask.py --q "$(q)" --file "$(file)" --period "$(period)"

eval:
	python scripts/eval.py
