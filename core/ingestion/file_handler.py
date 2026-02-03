"""
IronCore - Handler Principal de Arquivos
"""
import hashlib
import shutil
from pathlib import Path
from typing import Dict, Optional, Any, Tuple
import pandas as pd
import logging
from datetime import datetime

from config.settings import settings
from core.ingestion.parsers.csv_parser import CSVParser
from core.ingestion.parsers.excel_parser import ExcelParser
from core.ingestion.parsers.json_parser import JSONParser

logger = logging.getLogger(__name__)


class FileHandler:
    """Handler principal para upload e processamento de arquivos"""
    
    def __init__(self):
        self.csv_parser = CSVParser()
        self.excel_parser = ExcelParser()
        self.json_parser = JSONParser()
        
        self.parsers = {
            'csv': self.csv_parser,
            'xlsx': self.excel_parser,
            'xls': self.excel_parser,
            'json': self.json_parser,
        }
    
    def validate_file(self, file_path: Path) -> Tuple[bool, Optional[str]]:
        """Valida um arquivo"""
        if not file_path.exists():
            return False, "File does not exist"
        
        extension = file_path.suffix.lower().lstrip('.')
        if extension not in settings.ALLOWED_EXTENSIONS:
            return False, f"File type '{extension}' not allowed"
        
        file_size = file_path.stat().st_size
        max_size_bytes = self._parse_size(settings.MAX_UPLOAD_SIZE)
        
        if file_size > max_size_bytes:
            return False, f"File too large. Max size: {settings.MAX_UPLOAD_SIZE}"
        
        if file_size == 0:
            return False, "File is empty"
        
        return True, None
    
    def calculate_hash(self, file_path: Path) -> str:
        """Calcula hash SHA256 do arquivo"""
        sha256_hash = hashlib.sha256()
        
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        
        return sha256_hash.hexdigest()
    
    def save_upload(
        self,
        source_path: Path,
        project_name: str,
        original_filename: str
    ) -> Tuple[Path, Dict[str, Any]]:
        """Salva arquivo uploaded"""
        project_dir = settings.RAW_DATA_DIR / project_name
        project_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        extension = Path(original_filename).suffix
        new_filename = f"{timestamp}_{original_filename}"
        
        destination = project_dir / new_filename
        
        shutil.copy2(source_path, destination)
        
        file_hash = self.calculate_hash(destination)
        
        metadata = {
            "original_filename": original_filename,
            "saved_filename": new_filename,
            "file_path": str(destination),
            "file_size": destination.stat().st_size,
            "file_hash": file_hash,
            "uploaded_at": datetime.now().isoformat(),
        }
        
        logger.info(f"File saved: {destination}")
        return destination, metadata
    
    def parse_file(
        self,
        file_path: Path,
        file_type: Optional[str] = None,
        **kwargs
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Parse arquivo e extrai metadados"""
        if not file_type:
            file_type = file_path.suffix.lower().lstrip('.')
        
        parser = self.parsers.get(file_type)
        if not parser:
            raise ValueError(f"No parser available for file type: {file_type}")
        
        try:
            df = parser.parse(file_path, **kwargs)
            metadata = parser.get_metadata(df)
            
            logger.info(f"File parsed successfully: {file_path.name}")
            return df, metadata
            
        except Exception as e:
            logger.error(f"Error parsing file {file_path.name}: {e}")
            raise
    
    def preview_data(
        self,
        file_path: Path,
        n_rows: int = 10
    ) -> Dict[str, Any]:
        """Gera preview dos dados"""
        df, metadata = self.parse_file(file_path)
        
        preview = {
            "metadata": metadata,
            "head": df.head(n_rows).to_dict(orient='records'),
            "sample": df.sample(min(n_rows, len(df))).to_dict(orient='records') if len(df) > n_rows else [],
            "column_stats": self._get_column_stats(df),
        }
        
        return preview
    
    def _get_column_stats(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Estatísticas das colunas"""
        stats = {}
        
        for col in df.columns:
            col_stats = {
                "dtype": str(df[col].dtype),
                "null_count": int(df[col].isnull().sum()),
                "null_percentage": float(df[col].isnull().sum() / len(df) * 100),
                "unique_count": int(df[col].nunique()),
            }
            
            if pd.api.types.is_numeric_dtype(df[col]):
                col_stats.update({
                    "mean": float(df[col].mean()) if not df[col].isnull().all() else None,
                    "std": float(df[col].std()) if not df[col].isnull().all() else None,
                    "min": float(df[col].min()) if not df[col].isnull().all() else None,
                    "max": float(df[col].max()) if not df[col].isnull().all() else None,
                })
            
            stats[col] = col_stats
        
        return stats
    
    def _parse_size(self, size_str: str) -> int:
        """Converte string de tamanho para bytes"""
        units = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3, "TB": 1024**4}
        
        size_str = size_str.upper().strip()
        
        for unit, multiplier in units.items():
            if size_str.endswith(unit):
                number_str = size_str[:-len(unit)].strip()
                try:
                    number = float(number_str)
                    return int(number * multiplier)
                except ValueError:
                    logger.warning(f"Could not parse size: {size_str}")
                    return 100 * 1024 * 1024  # Default 100MB
        
        # Se não tem unidade, assume bytes
        try:
            return int(float(size_str))
        except ValueError:
            logger.warning(f"Could not parse size: {size_str}, using default 100MB")
            return 100 * 1024 * 1024  # Default 100MB
