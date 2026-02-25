from __future__ import annotations

import json
import logging
from pathlib import Path
import pandas as pd

from .config import PipelineConfig
from .validators import normalize_period_column, coerce_numeric

logger = logging.getLogger(__name__)


def _load_excel(path: Path) -> dict[str, pd.DataFrame]:
    xls = pd.ExcelFile(path)
    return {sheet: pd.read_excel(path, sheet_name=sheet) for sheet in xls.sheet_names}


def _load_csv(path: Path) -> dict[str, pd.DataFrame]:
    return {"consolidated": pd.read_csv(path)}


def load_base_file(file_path: str, config: PipelineConfig | None = None) -> dict[str, pd.DataFrame]:
    config = config or PipelineConfig()
    config.ensure_dirs()

    path = Path(file_path)
    if path.suffix.lower() in [".xlsx", ".xls"]:
        sheets = _load_excel(path)
    elif path.suffix.lower() == ".csv":
        sheets = _load_csv(path)
    else:
        raise ValueError(f"Unsupported file type: {path.suffix}")

    profile = {
        "source_file": str(path),
        "sheets": {},
        "available_periods": [],
        "quality_alerts": [],
    }

    normalized: dict[str, pd.DataFrame] = {}
    periods = set()
    for name, df in sheets.items():
        df.columns = [str(c).strip() for c in df.columns]
        df, alerts1 = normalize_period_column(df)
        df, numeric_fields, alerts2 = coerce_numeric(df)
        if "period" not in df.columns:
            logger.warning("VALIDATION_FAIL: sheet %s skipped due to missing period", name)
            continue
        df = df[df["period"].notna()].copy()
        periods.update(df["period"].dropna().unique().tolist())
        normalized[name] = df

        profile["sheets"][name] = {
            "columns": df.columns.tolist(),
            "row_count": len(df),
            "numeric_fields": numeric_fields,
        }
        profile["quality_alerts"].extend([f"{name}: {a}" for a in alerts1 + alerts2])

    profile["available_periods"] = sorted(periods)

    base_profile = config.artifacts_dir / "base_profile.json"
    base_profile.write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
    return normalized
