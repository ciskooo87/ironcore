"""
IronCore - Parser de arquivos Excel
"""
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class ExcelParser:
    """Parser especializado para arquivos Excel (xlsx, xls)"""
    
    def parse(self, file_path: Path, sheet_name: Optional[str] = None, **kwargs) -> pd.DataFrame:
        """
        Parse arquivo Excel
        
        Args:
            file_path: Caminho do arquivo
            sheet_name: Nome da planilha (None = primeira planilha)
            **kwargs: Argumentos adicionais para pd.read_excel
            
        Returns:
            DataFrame com os dados
        """
        try:
            df = pd.read_excel(
                file_path,
                sheet_name=sheet_name or 0,
                **kwargs
            )
            logger.info(f"Excel parsed successfully. Sheet: {sheet_name or 'first'}")
            return df
        except Exception as e:
            logger.error(f"Error parsing Excel file: {e}")
            raise ValueError(f"Failed to parse Excel file: {e}")
    
    def get_sheet_names(self, file_path: Path) -> List[str]:
        """
        Lista nomes das planilhas no arquivo Excel
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            Lista de nomes das planilhas
        """
        try:
            xl_file = pd.ExcelFile(file_path)
            return xl_file.sheet_names
        except Exception as e:
            logger.error(f"Error reading Excel sheets: {e}")
            return []
    
    def parse_all_sheets(self, file_path: Path, **kwargs) -> Dict[str, pd.DataFrame]:
        """
        Parse todas as planilhas do arquivo
        
        Args:
            file_path: Caminho do arquivo
            **kwargs: Argumentos adicionais para pd.read_excel
            
        Returns:
            Dict com nome da planilha como chave e DataFrame como valor
        """
        try:
            all_sheets = pd.read_excel(
                file_path,
                sheet_name=None,
                **kwargs
            )
            logger.info(f"Parsed {len(all_sheets)} sheets from Excel file")
            return all_sheets
        except Exception as e:
            logger.error(f"Error parsing all Excel sheets: {e}")
            raise ValueError(f"Failed to parse Excel sheets: {e}")
    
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
