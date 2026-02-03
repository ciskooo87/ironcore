"""
IronCore - Analisador com IA
"""
from typing import Dict, List, Any, Optional
import logging
import json
from core.ai.llm_interface import LLMInterface
from core.ai.prompt_builder import PromptBuilder

logger = logging.getLogger(__name__)


class AIAnalyzer:
    """Analisador inteligente usando LLM"""
    
    def __init__(self, model: str = "llama2"):
        self.llm = LLMInterface(provider="ollama", model=model)
        self.prompt_builder = PromptBuilder()
    
    def analyze_facts(
        self,
        facts: Dict[str, Any],
        project_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Analisa fatos extraídos e gera insights com IA
        
        Args:
            facts: Fatos extraídos do processamento
            project_context: Contexto do projeto
            
        Returns:
            Dict com análise completa
        """
        logger.info("Starting AI analysis of facts")
        
        # Construir prompt
        prompt = self.prompt_builder.build_analysis_prompt(facts, project_context)
        
        # Gerar análise
        analysis_text = self.llm.generate(
            prompt=prompt,
            system_prompt=self.prompt_builder.get_system_prompt(),
            temperature=0.7,
            max_tokens=2000
        )
        
        # Estruturar resposta
        analysis = {
            "raw_analysis": analysis_text,
            "insights": self._extract_insights(analysis_text),
            "anomalies": self._extract_anomalies(analysis_text),
            "recommendations": self._extract_recommendations(analysis_text),
            "summary": self._extract_summary(analysis_text),
        }
        
        logger.info("AI analysis completed")
        return analysis
    
    def _extract_insights(self, text: str) -> List[str]:
        """Extrai insights do texto"""
        insights = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['insight:', 'importante:', 'destaca-se:', 'observa-se:']):
                insights.append(line.replace('Insight:', '').replace('insight:', '').strip())
        
        return insights if insights else [text[:200]]  # Fallback
    
    def _extract_anomalies(self, text: str) -> List[str]:
        """Extrai anomalias identificadas"""
        anomalies = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['anomalia:', 'problema:', 'atenção:', 'alerta:']):
                anomalies.append(line)
        
        return anomalies
    
    def _extract_recommendations(self, text: str) -> List[str]:
        """Extrai recomendações"""
        recommendations = []
        lines = text.split('\n')
        
        in_recommendations = False
        for line in lines:
            line = line.strip()
            
            if any(keyword in line.lower() for keyword in ['recomendações:', 'recomenda-se:', 'sugestões:']):
                in_recommendations = True
                continue
            
            if in_recommendations and line.startswith('-'):
                recommendations.append(line.lstrip('- '))
        
        return recommendations
    
    def _extract_summary(self, text: str) -> str:
        """Extrai resumo executivo"""
        lines = text.split('\n')
        
        # Pegar primeiras 3-5 linhas como resumo
        summary_lines = []
        for line in lines[:5]:
            line = line.strip()
            if line and not line.startswith('#'):
                summary_lines.append(line)
        
        return ' '.join(summary_lines)
    
    def generate_action_plan(
        self,
        analysis: Dict[str, Any],
        facts: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Gera plano de ação baseado na análise
        
        Args:
            analysis: Análise gerada
            facts: Fatos originais
            
        Returns:
            Lista de ações sugeridas
        """
        logger.info("Generating action plan with AI")
        
        # Construir prompt para plano de ação
        prompt = self.prompt_builder.build_action_plan_prompt(analysis, facts)
        
        # Gerar plano
        plan_text = self.llm.generate(
            prompt=prompt,
            system_prompt=self.prompt_builder.get_system_prompt(),
            temperature=0.7,
            max_tokens=1500
        )
        
        # Parsear plano
        actions = self._parse_action_plan(plan_text)
        
        logger.info(f"Generated {len(actions)} actions")
        return actions
    
    def _parse_action_plan(self, text: str) -> List[Dict[str, Any]]:
        """Parse texto do plano de ação em estrutura"""
        actions = []
        lines = text.split('\n')
        
        current_action = None
        
        for line in lines:
            line = line.strip()
            
            # Nova ação
            if line.startswith('-') or line.startswith('•') or (line and line[0].isdigit() and '.' in line[:3]):
                if current_action:
                    actions.append(current_action)
                
                # Extrair prioridade
                priority = "medium"
                if any(word in line.lower() for word in ['urgente', 'crítico', 'imediato']):
                    priority = "high"
                elif any(word in line.lower() for word in ['baixa', 'eventual', 'longo prazo']):
                    priority = "low"
                
                current_action = {
                    "title": line.lstrip('-•0123456789. ').strip(),
                    "description": "",
                    "priority": priority,
                    "category": "operacional",
                    "estimated_impact": "medium"
                }
            
            elif current_action and line:
                current_action["description"] += " " + line
        
        if current_action:
            actions.append(current_action)
        
        return actions
