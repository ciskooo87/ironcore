from __future__ import annotations

import json
from pathlib import Path
from collections import defaultdict
import yaml
import pandas as pd

from .config import PipelineConfig


VIEW_TITLE = {
    "financeira": "Financeiro",
    "comercial": "Comercial",
    "operacional": "Operacional",
    "caixa_liquidez": "Caixa & Liquidez",
    "eficiencia_produtividade": "Eficiência / Produtividade",
}


def _read_view(path: Path) -> pd.DataFrame:
    return pd.read_parquet(path) if path.suffix == ".parquet" else pd.read_csv(path)


def extract_facts_pipeline(views_dir: str = "views", config: PipelineConfig | None = None, period: str | None = None) -> dict:
    config = config or PipelineConfig()
    benchmarks_path = Path("benchmarks.yml")
    benchmarks = yaml.safe_load(benchmarks_path.read_text()) if benchmarks_path.exists() else {}

    facts_out = config.facts_file
    idx = defaultdict(lambda: {"count": 0, "offsets": []})
    offset = 0
    history_missing = []

    view_files = list(Path(views_dir).glob("*.parquet")) + list(Path(views_dir).glob("*.csv"))
    with facts_out.open("w", encoding="utf-8") as f:
        for vf in sorted(view_files):
            view_key = vf.stem
            df = _read_view(vf).sort_values("period").reset_index(drop=True)
            metrics = [c for c in df.columns if c != "period"]
            for i, row in df.iterrows():
                if period and row["period"] != period:
                    continue
                for metric in metrics:
                    val = row[metric]
                    prev = df.loc[i - 1, metric] if i - 1 >= 0 else None
                    prev_y = None
                    same = df[df["period"] == f"{int(str(row['period'])[:4]) - 1}{str(row['period'])[4:]}"]
                    if not same.empty:
                        prev_y = same.iloc[0][metric]

                    delta_mom = None if pd.isna(val) or prev is None or pd.isna(prev) else float(val - prev)
                    delta_yoy = None if pd.isna(val) or prev_y is None or pd.isna(prev_y) else float(val - prev_y)
                    if delta_mom is None or delta_yoy is None:
                        history_missing.append({"view": view_key, "metric": metric, "period": row["period"]})

                    bench = benchmarks.get(view_key, {}).get(metric)
                    status = "neutral"
                    if bench is not None and pd.notna(val):
                        status = "below_expected" if float(val) < float(bench) else "above_expected"
                    elif delta_mom is not None and delta_mom < 0:
                        status = "risk"

                    fact = {
                        "entity": config.default_entity,
                        "period": row["period"],
                        "view": VIEW_TITLE.get(view_key, view_key),
                        "metric": metric,
                        "value": None if pd.isna(val) else float(val),
                        "delta_mom": delta_mom,
                        "delta_yoy": delta_yoy,
                        "benchmark": bench,
                        "status": status,
                        "evidence": {
                            "source_sheet": "derived_view",
                            "calculation": f"deterministic_{view_key}_{metric}",
                        },
                        "tags": ["alerta"] if status in ["below_expected", "risk"] else ["monitoramento"],
                    }
                    line = json.dumps(fact, ensure_ascii=False)
                    f.write(line + "\n")
                    idx[metric]["count"] += 1
                    idx[metric]["offsets"].append(offset)
                    offset += len(line) + 1

    index_payload = {"metrics": idx, "history_missing": history_missing}
    (config.artifacts_dir / "facts_index.json").write_text(json.dumps(index_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    if config.summary_views_file.exists():
        data = json.loads(config.summary_views_file.read_text(encoding="utf-8"))
        data["history_gaps"] = history_missing
        config.summary_views_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    return {"facts_file": str(facts_out), "count_metrics": len(idx)}
