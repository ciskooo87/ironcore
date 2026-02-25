from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import pandas as pd
import yaml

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


def _normalize_period_value(value: object) -> str | None:
    if value is None or pd.isna(value):
        return None
    text = str(value).strip()
    if len(text) == 6 and text.isdigit():
        return f"{text[:4]}-{text[4:]}"
    parsed = pd.to_datetime(text, errors="coerce")
    if pd.isna(parsed):
        return None
    return parsed.strftime("%Y-%m")


def _month_diff(a: pd.Period, b: pd.Period) -> int:
    return (a.year - b.year) * 12 + (a.month - b.month)


def extract_facts_pipeline(views_dir: str = "views", config: PipelineConfig | None = None, period: str | None = None) -> dict:
    config = config or PipelineConfig()
    benchmarks_path = Path("benchmarks.yml")
    benchmarks = yaml.safe_load(benchmarks_path.read_text()) if benchmarks_path.exists() else {}

    facts_out = config.facts_file
    idx = defaultdict(lambda: {"count": 0, "offsets": []})
    offset = 0

    expected_missing = []
    real_gaps = []

    view_files = list(Path(views_dir).glob("*.parquet")) + list(Path(views_dir).glob("*.csv"))
    with facts_out.open("w", encoding="utf-8") as f:
        for vf in sorted(view_files):
            view_key = vf.stem
            df = _read_view(vf).copy()
            df["period"] = df["period"].apply(_normalize_period_value)
            df = df[df["period"].notna()].copy()
            df["period_period"] = pd.PeriodIndex(df["period"], freq="M")
            df = df.sort_values("period_period").reset_index(drop=True)
            metrics = [c for c in df.columns if c not in ["period", "period_period"]]

            # Detect real month-sequence gaps in the view timeline
            timeline = df["period_period"].tolist()
            for i in range(1, len(timeline)):
                diff = _month_diff(timeline[i], timeline[i - 1])
                if diff > 1:
                    real_gaps.append(
                        {
                            "view": view_key,
                            "gap_start": str(timeline[i - 1]),
                            "gap_end": str(timeline[i]),
                            "missing_months": diff - 1,
                        }
                    )

            yoy_lookup = {pp: i for i, pp in enumerate(df["period_period"].tolist())}

            for i, row in df.iterrows():
                if period and row["period"] != period:
                    continue

                curr_period = row["period_period"]
                prev_period = curr_period - 1
                yoy_period = curr_period - 12
                has_prev = prev_period in yoy_lookup
                has_yoy = yoy_period in yoy_lookup

                for metric in metrics:
                    val = row[metric]

                    prev_val = df.loc[yoy_lookup[prev_period], metric] if has_prev else None
                    yoy_val = df.loc[yoy_lookup[yoy_period], metric] if has_yoy else None

                    delta_mom = None if pd.isna(val) or prev_val is None or pd.isna(prev_val) else float(val - prev_val)
                    delta_yoy = None if pd.isna(val) or yoy_val is None or pd.isna(yoy_val) else float(val - yoy_val)

                    if delta_mom is None and not has_prev:
                        expected_missing.append(
                            {
                                "type": "mom_no_previous_month",
                                "view": view_key,
                                "metric": metric,
                                "period": row["period"],
                            }
                        )
                    if delta_yoy is None and not has_yoy:
                        expected_missing.append(
                            {
                                "type": "yoy_no_previous_year_month",
                                "view": view_key,
                                "metric": metric,
                                "period": row["period"],
                            }
                        )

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

    index_payload = {
        "metrics": idx,
        "expected_missing": expected_missing,
        "history_missing": real_gaps,
    }
    (config.artifacts_dir / "facts_index.json").write_text(
        json.dumps(index_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    if config.summary_views_file.exists():
        data = json.loads(config.summary_views_file.read_text(encoding="utf-8"))
        data["history_gaps"] = real_gaps
        data["expected_missing_deltas"] = expected_missing
        config.summary_views_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    return {"facts_file": str(facts_out), "count_metrics": len(idx)}
