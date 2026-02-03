"""
IronCore - Pipeline de Processamento
"""
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
import json
import numpy as np

from core.processing.analyzer import DataAnalyzer
from core.processing.normalizer import DataNormalizer
from core.processing.fact_extractor import FactExtractor
from core.processing.validator import DataValidator

logger = logging.getLogger(__name__)


def convert_to_json_serializable(obj):
    """Converte tipos numpy para tipos Python nativos"""
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, pd.Timestamp):
        return obj.isoformat()
    elif isinstance(obj, dict):
        return {key: convert_to_json_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_to_json_serializable(item) for item in obj]
    return obj


class ProcessingPipeline:
    """Pipeline completo de processamento de dados"""
    
    def __init__(self):
        self.analyzer = DataAnalyzer()
        self.normalizer = DataNormalizer()
        self.fact_extractor = FactExtractor()
        self.validator = DataValidator()
    
    def process(
        self,
        df: pd.DataFrame,
        project_config: Dict[str, Any],
        save_path: Optional[Path] = None
    ) -> Dict[str, Any]:
        """Processa dados através do pipeline completo"""
        results = {
            "timestamp": datetime.now().isoformat(),
            "project_name": project_config.get("name", "Unknown"),
            "original_row_count": int(len(df)),
            "steps_completed": [],
            "errors": [],
        }
        
        try:
            # Passo 1: Análise inicial
            logger.info("Step 1: Analyzing data...")
            analysis = self.analyzer.analyze(df)
            # Converter para JSON serializável
            analysis = convert_to_json_serializable(analysis)
            results["analysis"] = analysis
            results["steps_completed"].append("analysis")
            
            # Passo 2: Normalização
            logger.info("Step 2: Normalizing data...")
            column_mapping = project_config.get("column_mapping")
            normalization_rules = project_config.get("normalization_rules")
            
            df_normalized = self.normalizer.normalize(
                df,
                column_mapping=column_mapping,
                rules=normalization_rules
            )
            results["normalized_row_count"] = int(len(df_normalized))
            results["steps_completed"].append("normalization")
            
            # Passo 3: Validação
            logger.info("Step 3: Validating data quality...")
            validation_rules = project_config.get("validation_rules")
            validation = self.validator.validate(df_normalized, validation_rules)
            # Converter para JSON serializável
            validation = convert_to_json_serializable(validation)
            results["validation"] = validation
            results["quality_score"] = float(validation["overall_quality_score"])
            results["steps_completed"].append("validation")
            
            # Passo 4: Extração de fatos
            logger.info("Step 4: Extracting facts...")
            facts_to_extract = project_config.get("facts_to_extract", [])
            
            if facts_to_extract:
                facts = self.fact_extractor.extract_facts(
                    df_normalized,
                    facts_to_extract,
                    project_context=project_config
                )
                # Converter para JSON serializável
                facts = convert_to_json_serializable(facts)
                results["facts"] = facts
                results["steps_completed"].append("fact_extraction")
            else:
                logger.warning("No facts configured for extraction")
                results["facts"] = None
            
            # Salvar dados processados
            if save_path:
                logger.info(f"Saving processed data to {save_path}")
                save_path.parent.mkdir(parents=True, exist_ok=True)
                df_normalized.to_csv(save_path, index=False)
                results["saved_path"] = str(save_path)
            
            results["status"] = "success"
            logger.info("Processing pipeline completed successfully")
            
        except Exception as e:
            logger.error(f"Error in processing pipeline: {e}", exc_info=True)
            results["status"] = "error"
            results["errors"].append(str(e))
        
        return results
    
    def process_incremental(
        self,
        new_df: pd.DataFrame,
        previous_results: Dict[str, Any],
        project_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Processa dados incrementalmente"""
        current_results = self.process(new_df, project_config)
        
        if previous_results and "facts" in previous_results:
            current_results["comparisons"] = self._compare_facts(
                previous_results["facts"],
                current_results.get("facts")
            )
        
        return current_results
    
    def _compare_facts(
        self,
        previous_facts: Dict[str, Any],
        current_facts: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compara fatos extraídos"""
        if not previous_facts or not current_facts:
            return {}
        
        comparisons = {}
        
        prev_extracted = previous_facts.get("extracted_facts", {})
        curr_extracted = current_facts.get("extracted_facts", {})
        
        for fact_name in curr_extracted.keys():
            if fact_name in prev_extracted:
                prev_value = prev_extracted[fact_name].get("value")
                curr_value = curr_extracted[fact_name].get("value")
                
                if isinstance(prev_value, (int, float)) and isinstance(curr_value, (int, float)):
                    change = curr_value - prev_value
                    change_pct = (change / prev_value * 100) if prev_value != 0 else 0
                    
                    comparisons[fact_name] = {
                        "previous": float(prev_value),
                        "current": float(curr_value),
                        "change": float(change),
                        "change_percentage": round(float(change_pct), 2),
                        "trend": "up" if change > 0 else "down" if change < 0 else "stable"
                    }
        
        return comparisons
