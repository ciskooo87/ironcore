from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

from .config import PipelineConfig
from .io_loaders import load_base_file
from .kpis import (
    add_financial_kpis,
    add_commercial_kpis,
    add_operational_kpis,
    add_cash_kpis,
    add_efficiency_kpis,
)


def _save_view(df: pd.DataFrame, path_base: Path) -> str:
    try:
        df.to_parquet(path_base.with_suffix(".parquet"), index=False)
        return str(path_base.with_suffix(".parquet"))
    except Exception:
        df.to_csv(path_base.with_suffix(".csv"), index=False)
        return str(path_base.with_suffix(".csv"))


def build_views_pipeline(file_path: str, config: PipelineConfig | None = None) -> dict:
    config = config or PipelineConfig()
    config.ensure_dirs()
    sheets = load_base_file(file_path, config=config)

    dre = sheets.get("DRE", next(iter(sheets.values())))
    vendas = sheets.get("Vendas", dre)
    oper = sheets.get("Operações", sheets.get("Operacoes", dre))
    caixa = sheets.get("Caixa", dre)

    views = {
        "financeira": add_financial_kpis(dre),
        "comercial": add_commercial_kpis(vendas),
        "operacional": add_operational_kpis(oper),
        "caixa_liquidez": add_cash_kpis(caixa),
        "eficiencia_produtividade": add_efficiency_kpis(dre if dre is not None else oper),
    }

    summary = {
        "period_analyzed": None,
        "views": {},
        "missing_metrics": {},
        "quality_flags": [],
        "history_gaps": [],
    }

    all_periods = []
    for name, vdf in views.items():
        vdf = vdf.sort_values("period").reset_index(drop=True)
        views[name] = vdf
        _save_view(vdf, config.views_dir / name)
        all_periods.extend(vdf["period"].dropna().tolist())
        metrics = [c for c in vdf.columns if c != "period"]
        missing = [m for m in metrics if vdf[m].isna().all()]
        summary["views"][name] = {
            "metrics": metrics,
            "stats": {
                m: {
                    "min": None if vdf[m].dropna().empty else float(vdf[m].min()),
                    "max": None if vdf[m].dropna().empty else float(vdf[m].max()),
                    "avg": None if vdf[m].dropna().empty else float(vdf[m].mean()),
                    "last": None if vdf[m].dropna().empty else float(vdf[m].dropna().iloc[-1]),
                }
                for m in metrics
            },
        }
        summary["missing_metrics"][name] = missing

    summary["period_analyzed"] = sorted(all_periods)[-1] if all_periods else None
    config.summary_views_file.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary
