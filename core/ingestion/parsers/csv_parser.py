"""
IronCore - Parser de arquivos CSV
"""
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class CSVParser:
    """Parser especializado para arquivos CSV"""
    
    def __init__(self):
        self.supported_encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
    
    def parse(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """
        Parse arquivo CSV
        
        Args:
            file_path: Caminho do arquivo
            **kwargs: Argumentos adicionais para pd.read_csv
            
        Returns:
            DataFrame com os dados
        """
        # Tentar diferentes encodings
        for encoding in self.supported_encodings:
            try:
                df = pd.read_csv(
                    file_path,
                    encoding=encoding,
                    **kwargs
                )
                logger.info(f"CSV parsed successfully with encoding: {encoding}")
                return df
            except UnicodeDecodeError:
                continue
            except Exception as e:
                logger.error(f"Error parsing CSV with encoding {encoding}: {e}")
                continue
        
        raise ValueError(f"Failed to parse CSV file with any supported encoding")
    
    def get_metadata(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Extrai metadados do DataFrame
        
        Args:
            df: DataFrame
            
        Returns:
            Dict com metadados
        """
        return {
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": df.columns.tolist(),
            "data_types": df.dtypes.astype(str).to_dict(),
            "null_counts": df.isnull().sum().to_dict(),
            "memory_usage": int(df.memory_usage(deep=True).sum()),
        }
    
    def detect_delimiter(self, file_path: Path, sample_size: int = 1000) -> str:
        """
        Detecta o delimitador do CSV
        
        Args:
            file_path: Caminho do arquivo
            sample_size: Número de bytes para amostra
            
        Returns:
            Delimitador detectado
        """
        common_delimiters = [',', ';', '\t', '|']
        
        with open(file_path, 'r', encoding='utf-8') as f:
            sample = f.read(sample_size)
        
        # Conta ocorrências de cada delimitador
        delimiter_counts = {delim: sample.count(delim) for delim in common_delimiters}
        
        # Retorna o mais comum
        return max(delimiter_counts, key=delimiter_counts.get)
