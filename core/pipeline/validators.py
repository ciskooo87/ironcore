from __future__ import annotations

import logging
import pandas as pd

logger = logging.getLogger(__name__)

PERIOD_CANDIDATES = ["period", "Periodo", "AnoMes", "year_month", "YearMonth"]


def normalize_period_column(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    alerts: list[str] = []
    period_col = next((c for c in PERIOD_CANDIDATES if c in df.columns), None)
    if not period_col:
        alerts.append("VALIDATION_FAIL: missing period column")
        logger.error("VALIDATION_FAIL missing period column")
        return df, alerts

    df = df.rename(columns={period_col: "period"})
    parsed = pd.to_datetime(df["period"], errors="coerce")
    if parsed.isna().any():
        alerts.append("VALIDATION_FAIL: unparseable period values")
        logger.warning("VALIDATION_FAIL unparseable period values")
    df["period"] = parsed.dt.strftime("%Y-%m")
    return df, alerts


def coerce_numeric(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str], list[str]]:
    alerts: list[str] = []
    numeric_cols: list[str] = []
    for col in df.columns:
        if col == "period":
            continue
        converted = pd.to_numeric(df[col], errors="coerce")
        ratio = converted.notna().mean() if len(df) else 0
        if ratio >= 0.8:
            df[col] = converted
            numeric_cols.append(col)
    if "Receita Liquida" in df.columns and (df["Receita Liquida"] < 0).any():
        alerts.append("VALIDATION_FAIL: negative revenue found")
        logger.warning("VALIDATION_FAIL negative revenue found")
    return df, numeric_cols, alerts
