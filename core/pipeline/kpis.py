from __future__ import annotations

import logging
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def safe_div(a: pd.Series, b: pd.Series) -> pd.Series:
    return np.where((b.isna()) | (b == 0), np.nan, a / b)


def add_financial_kpis(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame({"period": df["period"]})
    mappings = {
        "Receita_Liquida": ["Receita Liquida", "Receita", "Vendas"],
        "EBITDA": ["EBITDA"],
        "Custos_Fixos": ["Custos Fixos"],
        "Custos_Variaveis": ["Custos Variaveis"],
        "Despesas_Operacionais": ["Despesas Operacionais"],
    }
    for dest, cands in mappings.items():
        col = next((c for c in cands if c in df.columns), None)
        if col:
            out[dest] = df[col]
        else:
            logger.info("MISSING_COLUMN: %s for financial KPI", dest)
            out[dest] = np.nan

    out["EBITDA_Margin"] = safe_div(out["EBITDA"], out["Receita_Liquida"])
    out["Fixed_Cost_Ratio"] = safe_div(out["Custos_Fixos"], out["Receita_Liquida"])
    return out


def add_commercial_kpis(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame({"period": df["period"]})
    for c in ["Vendas", "Pedidos", "Clientes", "Leads"]:
        out[c] = df[c] if c in df.columns else np.nan
    out["Ticket_Medio"] = safe_div(out["Vendas"], out["Pedidos"])
    out["Conversao"] = safe_div(out["Clientes"], out["Leads"])
    return out


def add_operational_kpis(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame({"period": df["period"]})
    out["Output"] = df["Output"] if "Output" in df.columns else np.nan
    out["Headcount"] = df["Headcount"] if "Headcount" in df.columns else np.nan
    out["Atrasos"] = df["Atrasos"] if "Atrasos" in df.columns else np.nan
    out["Capacidade"] = df["Capacidade"] if "Capacidade" in df.columns else np.nan
    out["Utilizacao"] = safe_div(df["Produzido"], out["Capacidade"]) if "Produzido" in df.columns else np.nan
    out["Produtividade"] = safe_div(out["Output"], out["Headcount"])
    return out


def add_cash_kpis(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame({"period": df["period"]})
    out["Caixa"] = df["Caixa"] if "Caixa" in df.columns else np.nan
    out["Burn_Rate"] = df["Burn Rate"] if "Burn Rate" in df.columns else np.nan
    out["Endividamento"] = df["Endividamento"] if "Endividamento" in df.columns else np.nan
    out["Runway"] = safe_div(out["Caixa"], out["Burn_Rate"])
    return out


def add_efficiency_kpis(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame({"period": df["period"]})
    out["Receita_por_Colaborador"] = safe_div(df["Receita Liquida"], df["Headcount"]) if {"Receita Liquida", "Headcount"}.issubset(df.columns) else np.nan
    out["Custo_por_Unidade"] = safe_div(df["Custos Variaveis"], df["Output"]) if {"Custos Variaveis", "Output"}.issubset(df.columns) else np.nan
    out["Lead_Time"] = df["Lead Time"] if "Lead Time" in df.columns else np.nan
    return out
