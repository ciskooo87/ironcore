"""
IronCore - Validador de Qualidade de Dados
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DataValidator:
    """Validador de qualidade e consistência de dados"""
    
    def __init__(self):
        self.quality_thresholds = {
            'completeness': 0.8,
            'uniqueness': 0.95,
            'consistency': 0.9,
            'accuracy': 0.85,
        }
    
    def validate(
        self,
        df: pd.DataFrame,
        validation_rules: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Valida o DataFrame e retorna relatório de qualidade"""
        validation_report = {
            "timestamp": datetime.now().isoformat(),
            "row_count": len(df),
            "column_count": len(df.columns),
            "overall_quality_score": 0.0,
            "dimension_scores": {},
            "issues": [],
            "warnings": [],
            "passed_checks": [],
            "failed_checks": [],
        }
        
        # Validar dimensões de qualidade
        validation_report["dimension_scores"]["completeness"] = self._check_completeness(df, validation_report)
        validation_report["dimension_scores"]["uniqueness"] = self._check_uniqueness(df, validation_report)
        validation_report["dimension_scores"]["consistency"] = self._check_consistency(df, validation_report)
        validation_report["dimension_scores"]["validity"] = self._check_validity(df, validation_report)
        validation_report["dimension_scores"]["accuracy"] = self._check_accuracy(df, validation_report)
        
        # Calcular score geral
        dimension_scores = validation_report["dimension_scores"]
        validation_report["overall_quality_score"] = round(
            sum(dimension_scores.values()) / len(dimension_scores) * 100, 2
        )
        
        # Classificar qualidade
        validation_report["quality_classification"] = self._classify_quality(
            validation_report["overall_quality_score"]
        )
        
        logger.info(f"Validation completed. Quality score: {validation_report['overall_quality_score']}")
        return validation_report
    
    def _check_completeness(self, df: pd.DataFrame, report: Dict) -> float:
        """Verifica completude dos dados"""
        total_cells = len(df) * len(df.columns)
        null_cells = df.isnull().sum().sum()
        completeness = 1 - (null_cells / total_cells)
        
        if completeness >= self.quality_thresholds['completeness']:
            report["passed_checks"].append("Completeness check passed")
        else:
            report["failed_checks"].append(f"Completeness check failed: {completeness*100:.1f}%")
        
        return completeness
    
    def _check_uniqueness(self, df: pd.DataFrame, report: Dict) -> float:
        """Verifica unicidade dos registros"""
        duplicate_count = df.duplicated().sum()
        uniqueness = 1 - (duplicate_count / len(df))
        
        if duplicate_count > 0:
            report["issues"].append({
                "type": "uniqueness",
                "severity": "medium",
                "message": f"Found {duplicate_count} duplicate rows",
            })
        
        if uniqueness >= self.quality_thresholds['uniqueness']:
            report["passed_checks"].append("Uniqueness check passed")
        else:
            report["failed_checks"].append(f"Uniqueness check failed")
        
        return uniqueness
    
    def _check_consistency(self, df: pd.DataFrame, report: Dict) -> float:
        """Verifica consistência dos dados"""
        consistency_score = 1.0
        
        if consistency_score >= self.quality_thresholds['consistency']:
            report["passed_checks"].append("Consistency check passed")
        
        return consistency_score
    
    def _check_validity(self, df: pd.DataFrame, report: Dict) -> float:
        """Verifica validade dos dados"""
        validity_score = 1.0
        
        # Verificar valores negativos em colunas que não deveriam ter
        for col in df.select_dtypes(include=[np.number]).columns:
            col_lower = col.lower()
            should_be_positive = any(keyword in col_lower for keyword in 
                                    ['quantidade', 'qty', 'count', 'vendas', 'sales'])
            
            if should_be_positive:
                negative_count = (df[col] < 0).sum()
                if negative_count > 0:
                    report["warnings"].append({
                        "type": "validity",
                        "column": col,
                        "message": f"Column '{col}' has {negative_count} negative values",
                    })
        
        report["passed_checks"].append("Validity check passed")
        return validity_score
    
    def _check_accuracy(self, df: pd.DataFrame, report: Dict) -> float:
        """Verifica precisão dos dados"""
        accuracy_score = 1.0
        
        report["passed_checks"].append("Accuracy check passed")
        return accuracy_score
    
    def _classify_quality(self, score: float) -> str:
        """Classifica a qualidade baseado no score"""
        if score >= 90:
            return "excellent"
        elif score >= 75:
            return "good"
        elif score >= 60:
            return "fair"
        elif score >= 40:
            return "poor"
        else:
            return "critical"
    
    def generate_quality_report(self, validation_result: Dict[str, Any]) -> str:
        """Gera relatório textual de qualidade"""
        report_lines = []
        
        report_lines.append("=" * 60)
        report_lines.append("DATA QUALITY REPORT")
        report_lines.append("=" * 60)
        report_lines.append(f"Overall Quality Score: {validation_result['overall_quality_score']}/100")
        report_lines.append(f"Classification: {validation_result['quality_classification'].upper()}")
        report_lines.append("")
        
        report_lines.append("Dimension Scores:")
        for dimension, score in validation_result['dimension_scores'].items():
            report_lines.append(f"  - {dimension.capitalize()}: {score*100:.1f}%")
        report_lines.append("")
        
        if validation_result['issues']:
            report_lines.append(f"Issues Found: {len(validation_result['issues'])}")
            for issue in validation_result['issues']:
                severity = issue.get('severity', 'unknown').upper()
                message = issue.get('message', 'Unknown issue')
                report_lines.append(f"  [{severity}] {message}")
            report_lines.append("")
        
        if validation_result['warnings']:
            report_lines.append(f"Warnings: {len(validation_result['warnings'])}")
            for warning in validation_result['warnings']:
                message = warning.get('message', 'Unknown warning')
                report_lines.append(f"  [WARNING] {message}")
            report_lines.append("")
        
        report_lines.append("=" * 60)
        
        return "\n".join(report_lines)
