"""
IronCore - Parser de arquivos JSON
"""
import pandas as pd
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class JSONParser:
    """Parser especializado para arquivos JSON"""
    
    def parse(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """
        Parse arquivo JSON
        
        Args:
            file_path: Caminho do arquivo
            **kwargs: Argumentos adicionais para pd.read_json
            
        Returns:
            DataFrame com os dados
        """
        try:
            # Tentar ler como JSON lines primeiro
            try:
                df = pd.read_json(file_path, lines=True, **kwargs)
                logger.info("JSON parsed as JSON Lines format")
                return df
            except:
                pass
            
            # Tentar ler como JSON normal
            df = pd.read_json(file_path, **kwargs)
            logger.info("JSON parsed successfully")
            return df
            
        except Exception as e:
            logger.error(f"Error parsing JSON file: {e}")
            raise ValueError(f"Failed to parse JSON file: {e}")
    
    def parse_raw(self, file_path: Path) -> Any:
        """
        Parse JSON e retorna estrutura raw (dict/list)
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            Estrutura Python (dict ou list)
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info("JSON loaded as raw structure")
            return data
        except Exception as e:
            logger.error(f"Error loading raw JSON: {e}")
            raise ValueError(f"Failed to load JSON: {e}")
    
    def normalize_nested(self, file_path: Path, record_path: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Normaliza JSON nested em DataFrame flat
        
        Args:
            file_path: Caminho do arquivo
            record_path: Caminho para os registros no JSON nested
            
        Returns:
            DataFrame normalizado
        """
        try:
            data = self.parse_raw(file_path)
            
            if record_path:
                df = pd.json_normalize(data, record_path=record_path)
            else:
                df = pd.json_normalize(data)
            
            logger.info("Nested JSON normalized to flat DataFrame")
            return df
            
        except Exception as e:
            logger.error(f"Error normalizing nested JSON: {e}")
            raise ValueError(f"Failed to normalize JSON: {e}")
    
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
