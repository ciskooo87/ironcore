"""
IronCore - Extrator de Fatos (Versão Melhorada)
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime
import re
import logging

logger = logging.getLogger(__name__)


class FactExtractor:
    """Extrator de fatos configuráveis dos dados"""
    
    def __init__(self):
        self.aggregation_functions = {
            'sum': np.sum,
            'mean': np.mean,
            'median': np.median,
            'min': np.min,
            'max': np.max,
            'count': len,
            'std': np.std,
        }
    
    def extract_facts(
        self,
        df: pd.DataFrame,
        fact_definitions: List[str],
        project_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Extrai fatos dos dados"""
        facts = {
            "timestamp": datetime.now().isoformat(),
            "row_count": len(df),
            "extracted_facts": {},
            "metadata": {
                "extraction_method": "configured",
                "fact_count": len(fact_definitions),
            }
        }
        
        # Log das colunas disponíveis
        logger.info(f"Available columns: {df.columns.tolist()}")
        
        for fact_def in fact_definitions:
            try:
                fact_value = self._extract_single_fact(df, fact_def, project_context)
                facts["extracted_facts"][fact_def] = fact_value
                logger.info(f"Extracted fact '{fact_def}': {fact_value.get('type', 'unknown')}")
            except Exception as e:
                logger.error(f"Error extracting fact '{fact_def}': {e}")
                facts["extracted_facts"][fact_def] = {
                    "error": str(e),
                    "value": None,
                    "type": "error"
                }
        
        logger.info(f"Extracted {len(facts['extracted_facts'])} facts")
        return facts
    
    def _extract_single_fact(
        self,
        df: pd.DataFrame,
        fact_definition: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Extrai um único fato"""
        fact_lower = fact_definition.lower()
        
        # Detectar tipo de fato e extrair
        if 'total' in fact_lower or 'soma' in fact_lower:
            return self._extract_total(df, fact_definition)
        
        elif 'média' in fact_lower or 'medio' in fact_lower or 'average' in fact_lower or 'ticket' in fact_lower:
            return self._extract_average(df, fact_definition)
        
        elif 'top' in fact_lower or 'ranking' in fact_lower or 'melhores' in fact_lower or 'mais vendidos' in fact_lower:
            return self._extract_ranking(df, fact_definition)
        
        elif 'taxa' in fact_lower or 'rate' in fact_lower or 'percentual' in fact_lower or 'distribuição' in fact_lower:
            return self._extract_distribution(df, fact_definition)
        
        elif 'crescimento' in fact_lower or 'growth' in fact_lower:
            return self._extract_growth(df, fact_definition)
        
        else:
            return self._extract_generic(df, fact_definition)
    
    def _extract_total(self, df: pd.DataFrame, fact_def: str) -> Dict[str, Any]:
        """Extrai totais/somas com agrupamento"""
        fact_lower = fact_def.lower()
        
        # Identificar se tem agrupamento (por região, por categoria, etc)
        group_by_col = None
        if 'por região' in fact_lower or 'region' in fact_lower:
            group_by_col = self._find_column(df, ['region', 'regiao'])
        elif 'por categoria' in fact_lower or 'category' in fact_lower:
            group_by_col = self._find_column(df, ['category', 'categoria'])
        elif 'por vendedor' in fact_lower or 'seller' in fact_lower:
            group_by_col = self._find_column(df, ['seller', 'vendedor'])
        elif 'por produto' in fact_lower or 'product' in fact_lower:
            group_by_col = self._find_column(df, ['product', 'produto'])
        
        # Identificar coluna de valor
        value_col = self._find_column(df, ['amount', 'valor', 'value', 'quantity', 'vendas'])
        
        if group_by_col and value_col and group_by_col in df.columns and value_col in df.columns:
            # Agrupar e somar
            grouped = df.groupby(group_by_col)[value_col].sum().to_dict()
            
            return {
                "value": grouped,
                "type": "aggregated_sum",
                "group_by": group_by_col,
                "value_column": value_col,
                "total": float(df[value_col].sum()),
                "unit": self._infer_unit(value_col),
            }
        elif value_col and value_col in df.columns:
            # Soma total
            total = df[value_col].sum()
            return {
                "value": float(total),
                "type": "sum",
                "column": value_col,
                "unit": self._infer_unit(value_col),
            }
        
        return {"value": None, "type": "error", "error": "Could not identify columns for total"}
    
    def _extract_average(self, df: pd.DataFrame, fact_def: str) -> Dict[str, Any]:
        """Extrai médias (ticket médio)"""
        # Para ticket médio, queremos amount / quantity ou amount / count
        amount_col = self._find_column(df, ['amount', 'valor', 'value'])
        quantity_col = self._find_column(df, ['quantity', 'vendas', 'qty'])
        
        if amount_col and quantity_col and amount_col in df.columns and quantity_col in df.columns:
            # Ticket médio = valor total / quantidade total
            total_amount = df[amount_col].sum()
            total_quantity = df[quantity_col].sum()
            
            if total_quantity > 0:
                avg_ticket = total_amount / total_quantity
                
                return {
                    "value": float(avg_ticket),
                    "type": "average_ticket",
                    "amount_column": amount_col,
                    "quantity_column": quantity_col,
                    "total_amount": float(total_amount),
                    "total_quantity": float(total_quantity),
                    "unit": self._infer_unit(amount_col),
                }
        
        # Se não encontrou as colunas, calcular média simples
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if numeric_cols:
            target_col = numeric_cols[0]
            avg = df[target_col].mean()
            
            return {
                "value": float(avg),
                "type": "mean",
                "column": target_col,
                "std": float(df[target_col].std()),
                "unit": self._infer_unit(target_col),
            }
        
        return {"value": None, "type": "error", "error": "No numeric columns found"}
    
    def _extract_ranking(self, df: pd.DataFrame, fact_def: str) -> Dict[str, Any]:
        """Extrai rankings/tops"""
        import re
        match = re.search(r'top\s*(\d+)', fact_def.lower())
        n = int(match.group(1)) if match else 5
        
        # Identificar coluna categórica e coluna de valor
        category_col = self._find_column(df, ['product', 'produto', 'category', 'categoria', 'seller', 'vendedor'])
        value_col = self._find_column(df, ['quantity', 'vendas', 'amount', 'valor'])
        
        if category_col and value_col and category_col in df.columns and value_col in df.columns:
            # Agrupar e somar, depois pegar top N
            ranking = df.groupby(category_col)[value_col].sum().sort_values(ascending=False).head(n)
            
            return {
                "value": ranking.to_dict(),
                "type": "ranking",
                "category_column": category_col,
                "value_column": value_col,
                "top_n": n,
                "unit": self._infer_unit(value_col),
            }
        
        return {"value": None, "type": "error", "error": "Could not create ranking"}
    
    def _extract_distribution(self, df: pd.DataFrame, fact_def: str) -> Dict[str, Any]:
        """Extrai distribuição/taxa"""
        fact_lower = fact_def.lower()
        
        # Identificar coluna de agrupamento
        group_col = None
        if 'categoria' in fact_lower or 'category' in fact_lower:
            group_col = self._find_column(df, ['category', 'categoria'])
        elif 'vendedor' in fact_lower or 'seller' in fact_lower:
            group_col = self._find_column(df, ['seller', 'vendedor'])
        elif 'região' in fact_lower or 'region' in fact_lower:
            group_col = self._find_column(df, ['region', 'regiao'])
        elif 'produto' in fact_lower or 'product' in fact_lower:
            group_col = self._find_column(df, ['product', 'produto'])
        
        # Identificar coluna de valor
        value_col = self._find_column(df, ['quantity', 'vendas', 'amount', 'valor'])
        
        if group_col and value_col and group_col in df.columns and value_col in df.columns:
            # Distribuição absoluta
            distribution = df.groupby(group_col)[value_col].sum().to_dict()
            
            # Distribuição percentual
            total = df[value_col].sum()
            distribution_pct = {k: round((v / total) * 100, 2) for k, v in distribution.items()}
            
            return {
                "value": distribution,
                "percentage": distribution_pct,
                "type": "distribution",
                "category_column": group_col,
                "value_column": value_col,
                "total": float(total),
            }
        
        return {"value": None, "type": "error", "error": "Could not extract distribution"}
    
    def _extract_growth(self, df: pd.DataFrame, fact_def: str) -> Dict[str, Any]:
        """Extrai crescimento/variação"""
        # Buscar coluna de data
        date_col = self._find_column(df, ['date', 'data', 'datetime'])
        value_col = self._find_column(df, ['amount', 'valor', 'quantity', 'vendas'])
        
        if date_col and value_col and date_col in df.columns and value_col in df.columns:
            # Converter para datetime se necessário
            try:
                df_sorted = df.copy()
                if not pd.api.types.is_datetime64_any_dtype(df_sorted[date_col]):
                    df_sorted[date_col] = pd.to_datetime(df_sorted[date_col])
                
                df_sorted = df_sorted.sort_values(date_col)
                
                # Calcular crescimento
                first_value = df_sorted[value_col].iloc[0]
                last_value = df_sorted[value_col].iloc[-1]
                growth = ((last_value - first_value) / first_value) * 100 if first_value != 0 else 0
                
                return {
                    "value": float(growth),
                    "type": "growth",
                    "unit": "%",
                    "column": value_col,
                    "first_value": float(first_value),
                    "last_value": float(last_value),
                    "period": {
                        "start": str(df_sorted[date_col].iloc[0]),
                        "end": str(df_sorted[date_col].iloc[-1]),
                    }
                }
            except Exception as e:
                logger.error(f"Error calculating growth: {e}")
        
        return {"value": None, "type": "error", "error": "Could not calculate growth"}
    
    def _extract_generic(self, df: pd.DataFrame, fact_def: str) -> Dict[str, Any]:
        """Extração genérica"""
        return {
            "value": {
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": df.columns.tolist(),
            },
            "type": "generic",
            "note": "Could not determine specific extraction method",
        }
    
    def _find_column(self, df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
        """Encontra coluna por lista de candidatos - VERSÃO MELHORADA"""
        # Normalizar nomes das colunas
        df_cols_lower = {col.lower(): col for col in df.columns}
        
        # Mapeamentos específicos comuns
        column_mappings = {
            'faturamento': ['faturamento_bruto_r', 'faturamento', 'receita', 'revenue'],
            'quantidade': ['quantidade', 'qtd', 'qty', 'vendas', 'quantity'],
            'produto': ['produto', 'product', 'item'],
            'familia': ['familia', 'category', 'categoria'],
            'valor': ['valor', 'value', 'amount', 'faturamento_bruto_r', 'preco', 'price', 'prreco_medio'],
            'data': ['mes_ano', 'data', 'date', 'datetime', 'mes', 'ano'],
            'margem': ['margem_bruta_r', 'margem_liquida_r', 'margem'],
        }
        
        # Primeiro tentar mapear por tipo
        for key, mappings in column_mappings.items():
            if any(c in candidates for c in mappings):
                for mapping in mappings:
                    if mapping in df_cols_lower:
                        return df_cols_lower[mapping]
        
        # Busca por candidatos
        for candidate in candidates:
            candidate_lower = candidate.lower()
            # Busca exata
            if candidate_lower in df_cols_lower:
                return df_cols_lower[candidate_lower]
            # Busca parcial
            for col_lower, col_original in df_cols_lower.items():
                if candidate_lower in col_lower or col_lower in candidate_lower:
                    return col_original
        
        return None

    
    def _infer_unit(self, column_name: str) -> str:
        """Infere unidade baseado no nome da coluna"""
        col_lower = column_name.lower()
        
        if 'valor' in col_lower or 'amount' in col_lower or 'price' in col_lower:
            return 'R$'
        elif 'quantidade' in col_lower or 'quantity' in col_lower or 'vendas' in col_lower:
            return 'units'
        elif 'percentual' in col_lower or 'taxa' in col_lower:
            return '%'
        
        return ''


