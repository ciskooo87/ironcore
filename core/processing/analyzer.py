"""
IronCore - Analisador de Dados
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DataAnalyzer:
    """Analisador de dados para detectar padrões e características"""
    
    def __init__(self):
        self.numeric_threshold = 0.8  # 80% para considerar coluna numérica
        self.date_threshold = 0.8     # 80% para considerar coluna de data
    
    def analyze(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Análise completa do DataFrame
        
        Args:
            df: DataFrame a analisar
            
        Returns:
            Dict com análise completa
        """
        analysis = {
            "basic_info": self._get_basic_info(df),
            "column_types": self._detect_column_types(df),
            "data_quality": self._assess_data_quality(df),
            "statistics": self._calculate_statistics(df),
            "patterns": self._detect_patterns(df),
            "anomalies": self._detect_anomalies(df),
        }
        
        logger.info(f"Analysis completed for dataframe with {len(df)} rows")
        return analysis
    
    def _get_basic_info(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Informações básicas do DataFrame"""
        return {
            "row_count": len(df),
            "column_count": len(df.columns),
            "memory_usage_mb": df.memory_usage(deep=True).sum() / 1024**2,
            "duplicate_rows": df.duplicated().sum(),
            "total_null_values": df.isnull().sum().sum(),
        }
    
    def _detect_column_types(self, df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """
        Detecta o tipo semântico de cada coluna
        (não apenas o dtype do pandas, mas o tipo real dos dados)
        """
        column_types = {}
        
        for col in df.columns:
            col_info = {
                "pandas_dtype": str(df[col].dtype),
                "semantic_type": self._infer_semantic_type(df[col]),
                "unique_count": int(df[col].nunique()),
                "unique_ratio": float(df[col].nunique() / len(df)),
                "null_count": int(df[col].isnull().sum()),
                "null_percentage": float(df[col].isnull().sum() / len(df) * 100),
            }
            
            # Adicionar estatísticas específicas do tipo
            if pd.api.types.is_numeric_dtype(df[col]):
                col_info["numeric_stats"] = self._get_numeric_stats(df[col])
            elif pd.api.types.is_string_dtype(df[col]) or df[col].dtype == 'object':
                col_info["text_stats"] = self._get_text_stats(df[col])
            
            column_types[col] = col_info
        
        return column_types
    
    def _infer_semantic_type(self, series: pd.Series) -> str:
        """Infere o tipo semântico da coluna"""
        # Remover nulos para análise
        non_null = series.dropna()
        
        if len(non_null) == 0:
            return "empty"
        
        # Tentar detectar data
        if self._is_date_column(non_null):
            return "datetime"
        
        # Numérico
        if pd.api.types.is_numeric_dtype(series):
            # Verificar se é ID (sequencial, único)
            if series.nunique() == len(series) and series.is_monotonic_increasing:
                return "id"
            # Verificar se é inteiro e pequeno (pode ser categoria)
            if pd.api.types.is_integer_dtype(series) and series.nunique() < 20:
                return "categorical_numeric"
            # Verificar se é booleano (0/1)
            if set(series.unique()).issubset({0, 1, np.nan}):
                return "boolean_numeric"
            return "numeric"
        
        # Texto
        if pd.api.types.is_string_dtype(series) or series.dtype == 'object':
            # Verificar se é categoria (poucos valores únicos)
            unique_ratio = series.nunique() / len(series)
            if unique_ratio < 0.05:  # Menos de 5% de valores únicos
                return "categorical_text"
            # Verificar comprimento médio
            avg_length = series.astype(str).str.len().mean()
            if avg_length > 100:
                return "long_text"
            return "text"
        
        return "unknown"
    
    def _is_date_column(self, series: pd.Series) -> bool:
        """Verifica se a coluna contém datas"""
        try:
            # Tentar converter para datetime
            pd.to_datetime(series, errors='coerce')
            # Se mais de 80% foram convertidas com sucesso, é data
            converted = pd.to_datetime(series, errors='coerce')
            success_rate = converted.notna().sum() / len(series)
            return success_rate > self.date_threshold
        except:
            return False
    
    def _get_numeric_stats(self, series: pd.Series) -> Dict[str, float]:
        """Estatísticas para colunas numéricas"""
        return {
            "mean": float(series.mean()),
            "median": float(series.median()),
            "std": float(series.std()),
            "min": float(series.min()),
            "max": float(series.max()),
            "q25": float(series.quantile(0.25)),
            "q75": float(series.quantile(0.75)),
            "skewness": float(series.skew()),
            "kurtosis": float(series.kurtosis()),
        }
    
    def _get_text_stats(self, series: pd.Series) -> Dict[str, Any]:
        """Estatísticas para colunas de texto"""
        non_null = series.dropna().astype(str)
        
        return {
            "avg_length": float(non_null.str.len().mean()),
            "min_length": int(non_null.str.len().min()),
            "max_length": int(non_null.str.len().max()),
            "avg_words": float(non_null.str.split().str.len().mean()),
            "most_common": non_null.value_counts().head(5).to_dict(),
        }
    
    def _assess_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Avalia a qualidade geral dos dados"""
        total_cells = len(df) * len(df.columns)
        null_cells = df.isnull().sum().sum()
        
        quality_score = (1 - (null_cells / total_cells)) * 100
        
        # Penalizar por duplicatas
        duplicate_penalty = (df.duplicated().sum() / len(df)) * 10
        quality_score = max(0, quality_score - duplicate_penalty)
        
        issues = []
        
        # Identificar problemas
        if null_cells / total_cells > 0.1:
            issues.append("high_null_percentage")
        
        if df.duplicated().sum() / len(df) > 0.05:
            issues.append("high_duplicate_percentage")
        
        # Colunas com alta cardinalidade
        for col in df.columns:
            if df[col].nunique() / len(df) > 0.95 and df[col].dtype == 'object':
                issues.append(f"high_cardinality_{col}")
        
        return {
            "quality_score": round(quality_score, 2),
            "completeness": round((1 - null_cells / total_cells) * 100, 2),
            "uniqueness": round((1 - df.duplicated().sum() / len(df)) * 100, 2),
            "issues": issues,
            "recommendations": self._generate_recommendations(df, issues),
        }
    
    def _calculate_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calcula estatísticas gerais"""
        stats = {
            "numeric_columns": [],
            "text_columns": [],
            "date_columns": [],
            "categorical_columns": [],
        }
        
        for col in df.columns:
            col_type = self._infer_semantic_type(df[col])
            
            if col_type in ["numeric", "categorical_numeric", "boolean_numeric"]:
                stats["numeric_columns"].append(col)
            elif col_type in ["text", "long_text"]:
                stats["text_columns"].append(col)
            elif col_type == "datetime":
                stats["date_columns"].append(col)
            elif col_type in ["categorical_text", "categorical_numeric"]:
                stats["categorical_columns"].append(col)
        
        return stats
    
    def _detect_patterns(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detecta padrões nos dados"""
        patterns = []
        
        # Padrão: colunas fortemente correlacionadas
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 1:
            corr_matrix = df[numeric_cols].corr()
            # Encontrar correlações fortes (> 0.8)
            for i in range(len(corr_matrix.columns)):
                for j in range(i+1, len(corr_matrix.columns)):
                    corr_value = corr_matrix.iloc[i, j]
                    if abs(corr_value) > 0.8:
                        patterns.append({
                            "type": "high_correlation",
                            "columns": [corr_matrix.columns[i], corr_matrix.columns[j]],
                            "value": float(corr_value),
                        })
        
        # Padrão: séries temporais
        for col in df.columns:
            if self._is_date_column(df[col].dropna()):
                patterns.append({
                    "type": "time_series",
                    "column": col,
                })
        
        return patterns
    
    def _detect_anomalies(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detecta anomalias nos dados"""
        anomalies = []
        
        # Anomalias em colunas numéricas usando IQR
        for col in df.select_dtypes(include=[np.number]).columns:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
            
            if len(outliers) > 0:
                anomalies.append({
                    "type": "outliers",
                    "column": col,
                    "count": len(outliers),
                    "percentage": round(len(outliers) / len(df) * 100, 2),
                    "bounds": {
                        "lower": float(lower_bound),
                        "upper": float(upper_bound),
                    }
                })
        
        return anomalies
    
    def _generate_recommendations(self, df: pd.DataFrame, issues: List[str]) -> List[str]:
        """Gera recomendações baseadas nos problemas encontrados"""
        recommendations = []
        
        if "high_null_percentage" in issues:
            recommendations.append("Consider filling or removing rows with high null values")
        
        if "high_duplicate_percentage" in issues:
            recommendations.append("Review and remove duplicate rows")
        
        for issue in issues:
            if issue.startswith("high_cardinality_"):
                col = issue.replace("high_cardinality_", "")
                recommendations.append(f"Column '{col}' has very high cardinality - consider if it should be an ID")
        
        return recommendations
