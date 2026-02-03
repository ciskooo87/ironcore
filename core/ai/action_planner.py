"""
IronCore - Gerador de Planos de Ação
"""
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class ActionPlanner:
    """Gerador inteligente de planos de ação"""
    
    def create_action_plan(
        self,
        ai_actions: List[Dict[str, Any]],
        project_id: int,
        analysis_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Cria plano de ação estruturado"""
        
        structured_actions = []
        
        for action in ai_actions:
            structured_action = {
                "project_id": project_id,
                "analysis_id": analysis_id,
                "title": action.get("title", "Ação sem título")[:255],
                "description": action.get("description", "")[:1000],
                "priority": self._normalize_priority(action.get("priority", "medium")),
                "category": action.get("category", "operacional"),
                "due_date": self._calculate_due_date(action.get("priority", "medium")),
                "status": "pending",
                "progress": 0,
                "resources_needed": action.get("resources", []),
                "success_metrics": action.get("metrics", []),
            }
            
            structured_actions.append(structured_action)
        
        return structured_actions
    
    def _normalize_priority(self, priority: str) -> str:
        """Normaliza valores de prioridade"""
        priority_lower = priority.lower()
        
        if any(word in priority_lower for word in ['alta', 'high', 'urgente', 'crítico']):
            return "high"
        elif any(word in priority_lower for word in ['baixa', 'low']):
            return "low"
        else:
            return "medium"
    
    def _calculate_due_date(self, priority: str) -> datetime:
        """Calcula data de vencimento"""
        today = datetime.now()
        
        if priority == "high":
            return today + timedelta(days=7)
        elif priority == "medium":
            return today + timedelta(days=30)
        else:
            return today + timedelta(days=90)
    
    def prioritize_actions(
        self,
        actions: List[Dict[str, Any]],
        criteria: Optional[Dict[str, float]] = None
    ) -> List[Dict[str, Any]]:
        """Prioriza ações"""
        
        if not criteria:
            criteria = {"impact": 0.6, "urgency": 0.4}
        
        for action in actions:
            priority = action.get("priority", "medium")
            priority_scores = {"high": 3, "medium": 2, "low": 1}
            base_score = priority_scores.get(priority, 2)
            
            category_weights = {
                "financeiro": 1.3,
                "operacional": 1.1,
                "estratégico": 1.2,
                "marketing": 1.0,
            }
            
            category = action.get("category", "operacional")
            category_weight = category_weights.get(category, 1.0)
            
            action["_priority_score"] = base_score * category_weight
        
        sorted_actions = sorted(
            actions,
            key=lambda x: x.get("_priority_score", 0),
            reverse=True
        )
        
        return sorted_actions
