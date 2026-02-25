# IronCore - Pipeline Determinístico + Análise LLM Local

## Setup (Ubuntu VM)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Opcional `.env`:

```env
IRONCORE_DATA_DIR=data
IRONCORE_VIEWS_DIR=views
IRONCORE_ARTIFACTS_DIR=artifacts
IRONCORE_FACTS_FILE=facts.jsonl
IRONCORE_SUMMARY_FILE=summary_views.json
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
IRONCORE_ENTITY_DEFAULT=BRASFORMA
```

## Comandos Make

```bash
make setup
make pipeline
make ask q="o que devo decidir este mês?" file="data/sample_base.csv" period="2025-12"
make eval
```

## Pipeline obrigatório

1. `scripts/load_base.py` detecta Excel/CSV, normaliza período `YYYY-MM`, valida estrutura e gera `artifacts/base_profile.json`.
2. `scripts/build_views.py` calcula visões mínimas (Financeira, Comercial, Operacional, Caixa & Liquidez, Eficiência / Produtividade), grava `views/*.parquet` e `summary_views.json`.
3. `scripts/extract_facts.py` gera `facts.jsonl` com fatos atômicos (value, delta_mom, delta_yoy, benchmark, status, evidence) e índice `artifacts/facts_index.json`.
4. `scripts/ask.py` seleciona fatos relevantes por período/pergunta, chama Ollama, valida schema JSON e salva `analysis.json`.
5. `scripts/eval.py` executa regressão via `eval/questions.yml` e gera `eval/report.json`.

## Demo end-to-end

```bash
bash scripts/demo_run.sh
```

## Execução direta (DoD)

```bash
python scripts/load_base.py --file data/sample_base.csv
python scripts/build_views.py --file data/sample_base.csv
python scripts/extract_facts.py --views-dir views
python scripts/ask.py --file data/sample_base.csv --period 2025-12 --q "o que devo decidir este mês?"
python scripts/eval.py
```

## API mínima

- `POST /api/v1/pipeline/run` body: `{ "file_path": "data/sample_base.csv", "entity": "BRASFORMA" }`
- `POST /api/v1/ai/ask` body: `{ "question": "Quais os riscos?", "period": "2025-12" }`

## Suposições pragmáticas

- Quando benchmark não é fornecido, `benchmark=null` e status usa heurística por delta_mom.
- `source_sheet` em fatos fica como `derived_view` quando origem exata não é inferível.
- Runway e outros KPIs dependem das colunas disponíveis; ausência não quebra o pipeline e aparece em `missing_metrics`.
