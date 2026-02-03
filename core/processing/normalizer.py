"""
IronCore - Normalizador de Dados
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime
import re
import logging

logger = logging.getLogger(__name__)


class DataNormalizer:
    """Normalizador de dados para limpeza e padronização"""
    
    def __init__(self):
        self.date_formats = [
            '%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y',
            '%Y-%m-%d %H:%M:%S', '%d/%m/%Y %H:%M:%S',
            '%Y/%m/%d', '%d-%m-%Y'
        ]
    
    def normalize(
        self,
        df: pd.DataFrame,
        column_mapping: Optional[Dict[str, str]] = None,
        rules: Optional[Dict[str, Any]] = None
    ) -> pd.DataFrame:
        """
        Normaliza o DataFrame
        
        Args:
            df: DataFrame a normalizar
            column_mapping: Mapeamento de nomes de colunas
            rules: Regras específicas de normalização
            
        Returns:
            DataFrame normalizado
        """
        df_normalized = df.copy()
        
        # Aplicar mapeamento de colunas
        if column_mapping:
            df_normalized = self._apply_column_mapping(df_normalized, column_mapping)
        
        # Limpeza básica
        df_normalized = self._basic_cleaning(df_normalized)
        
        # Normalização por tipo
        df_normalized = self._normalize_by_type(df_normalized)
        
        # Aplicar regras específicas
        if rules:
            df_normalized = self._apply_custom_rules(df_normalized, rules)
        
        logger.info(f"Normalization completed: {len(df)} rows processed")
        return df_normalized
    
    def _apply_column_mapping(
        self,
        df: pd.DataFrame,
        mapping: Dict[str, str]
    ) -> pd.DataFrame:
        """Aplica mapeamento de nomes de colunas"""
        rename_dict = {k: v for k, v in mapping.items() if k in df.columns}
        return df.rename(columns=rename_dict)
    
    def _basic_cleaning(self, df: pd.DataFrame) -> pd.DataFrame:
        """Limpeza básica dos dados"""
        df_clean = df.copy()
        
        # Remover espaços em branco extras em colunas de texto
        for col in df_clean.select_dtypes(include=['object']).columns:
            df_clean[col] = df_clean[col].apply(
                lambda x: x.strip() if isinstance(x, str) else x
            )
        
        # Remover linhas completamente vazias
        df_clean = df_clean.dropna(how='all')
        
        # Normalizar nomes de colunas (remover espaços, caracteres especiais)
        df_clean.columns = [self._normalize_column_name(col) for col in df_clean.columns]
        
        logger.info(f"Basic cleaning: removed {len(df) - len(df_clean)} empty rows")
        return df_clean
    
    def _normalize_column_name(self, name: str) -> str:
        """Normaliza nome de coluna"""
        # Converter para minúsculas
        name = name.lower()
        # Remover acentos
        name = self._remove_accents(name)
        # Substituir espaços e caracteres especiais por underscore
        name = re.sub(r'[^a-z0-9]+', '_', name)
        # Remover underscores no início e fim
        name = name.strip('_')
        return name
    
    def _remove_accents(self, text: str) -> str:
        """Remove acentos de texto"""
        import unicodedata
        return ''.join(
            c for c in unicodedata.normalize('NFD', text)
            if unicodedata.category(c) != 'Mn'
        )
    
    def _normalize_by_type(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normaliza colunas baseado no tipo detectado"""
        df_norm = df.copy()
        
        for col in df_norm.columns:
            # Tentar converter para numérico
            if self._should_be_numeric(df_norm[col]):
                df_norm[col] = self._normalize_numeric(df_norm[col])
            
            # Tentar converter para data
            elif self._should_be_date(df_norm[col]):
                df_norm[col] = self._normalize_date(df_norm[col])
            
            # Normalizar texto
            elif df_norm[col].dtype == 'object':
                df_norm[col] = self._normalize_text(df_norm[col])
        
        return df_norm
    
    def _should_be_numeric(self, series: pd.Series) -> bool:
        """Verifica se a coluna deve ser numérica"""
        if pd.api.types.is_numeric_dtype(series):
            return False  # Já é numérico
        
        # Tentar converter e ver quantos valores são válidos
        try:
            converted = pd.to_numeric(series, errors='coerce')
            valid_ratio = converted.notna().sum() / len(series.dropna())
            return valid_ratio > 0.8
        except:
            return False
    
    def _should_be_date(self, series: pd.Series) -> bool:
        """Verifica se a coluna deve ser data"""
        if pd.api.types.is_datetime64_any_dtype(series):
            return False  # Já é data
        
        # Amostra para teste
        sample = series.dropna().head(100)
        if len(sample) == 0:
            return False
        
        # Tentar converter
        for date_format in self.date_formats:
            try:
                pd.to_datetime(sample, format=date_format, errors='coerce')
                converted = pd.to_datetime(sample, format=date_format, errors='coerce')
                valid_ratio = converted.notna().sum() / len(sample)
                if valid_ratio > 0.8:
                    return True
            except:
                continue
        
        return False
    
    def _normalize_numeric(self, series: pd.Series) -> pd.Series:
        """Normaliza coluna numérica"""
        # Remover caracteres não numéricos comuns
        if series.dtype == 'object':
            series = series.astype(str).str.replace(r'[R\$\s,]', '', regex=True)
            series = series.str.replace('.', '', regex=False)
            series = series.str.replace(',', '.', regex=False)
        
        # Converter para numérico
        return pd.to_numeric(series, errors='coerce')
    
    def _normalize_date(self, series: pd.Series) -> pd.Series:
        """Normaliza coluna de data"""
        # Tentar cada formato
        for date_format in self.date_formats:
            try:
                converted = pd.to_datetime(series, format=date_format, errors='coerce')
                if converted.notna().sum() / len(series.dropna()) > 0.8:
                    return converted
            except:
                continue
        
        # Se nenhum formato funcionou, usar inferência automática
        return pd.to_datetime(series, errors='coerce', infer_datetime_format=True)
    
    def _normalize_text(self, series: pd.Series) -> pd.Series:
        """Normaliza coluna de texto"""
        # Converter para string
        series = series.astype(str)
        
        # Remover espaços extras
        series = series.str.strip()
        
        # Padronizar capitalização em categorias (se poucos valores únicos)
        if series.nunique() / len(series) < 0.05:
            series = series.str.title()
        
        # Substituir valores vazios
        series = series.replace(['', 'nan', 'None', 'null'], np.nan)
        
        return series
    
    def _apply_custom_rules(
        self,
        df: pd.DataFrame,
        rules: Dict[str, Any]
    ) -> pd.DataFrame:
        """Aplica regras customizadas de normalização"""
        df_custom = df.copy()
        
        # Regra: remover duplicatas
        if rules.get('remove_duplicates', False):
            df_custom = df_custom.drop_duplicates()
            logger.info(f"Removed {len(df) - len(df_custom)} duplicate rows")
        
        # Regra: preencher nulos
        if 'fill_nulls' in rules:
            for col, value in rules['fill_nulls'].items():
                if col in df_custom.columns:
                    df_custom[col] = df_custom[col].fillna(value)
        
        # Regra: remover colunas
        if 'drop_columns' in rules:
            cols_to_drop = [c for c in rules['drop_columns'] if c in df_custom.columns]
            df_custom = df_custom.drop(columns=cols_to_drop)
        
        # Regra: filtrar linhas
        if 'filter_rows' in rules:
            for condition in rules['filter_rows']:
                col = condition['column']
                operator = condition['operator']
                value = condition['value']
                
                if col in df_custom.columns:
                    if operator == '==':
                        df_custom = df_custom[df_custom[col] == value]
                    elif operator == '!=':
                        df_custom = df_custom[df_custom[col] != value]
                    elif operator == '>':
                        df_custom = df_custom[df_custom[col] > value]
                    elif operator == '<':
                        df_custom = df_custom[df_custom[col] < value]
        
        return df_custom
    
    def suggest_normalization_rules(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Sugere regras de normalização baseado na análise dos dados"""
        suggestions = {
            "column_mappings": {},
            "type_conversions": {},
            "cleanup_actions": [],
        }
        
        # Sugerir conversões de tipo
        for col in df.columns:
            if self._should_be_numeric(df[col]):
                suggestions["type_conversions"][col] = "numeric"
            elif self._should_be_date(df[col]):
                suggestions["type_conversions"][col] = "datetime"
        
        # Sugerir limpeza
        if df.duplicated().sum() > 0:
            suggestions["cleanup_actions"].append({
                "action": "remove_duplicates",
                "reason": f"Found {df.duplicated().sum()} duplicate rows"
            })
        
        # Sugerir preenchimento de nulos
        null_cols = df.columns[df.isnull().any()].tolist()
        if null_cols:
            suggestions["cleanup_actions"].append({
                "action": "handle_nulls",
                "columns": null_cols,
                "reason": "Columns have null values"
            })
        
        return suggestions
