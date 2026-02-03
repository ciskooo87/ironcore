"""
IronCore - Construtor de Prompts para LLM
"""
from typing import Dict, List, Any, Optional
import json


class PromptBuilder:
    """Construtor de prompts otimizados para análise de dados"""
    
    def get_system_prompt(self) -> str:
        """Retorna o prompt de sistema base"""
        return '''Você é um analista de dados especializado em análise de negócios e geração de insights acionáveis.

Suas responsabilidades:
1. Analisar dados de faturamento, vendas e performance
2. Identificar padrões, tendências e anomalias
3. Gerar insights claros e objetivos
4. Propor ações práticas e priorizadas
5. Comunicar de forma direta e profissional

Diretrizes:
- Seja objetivo e direto
- Base suas conclusões nos dados fornecidos
- Identifique problemas E oportunidades
- Priorize ações por impacto
- Use linguagem de negócios clara
'''
    
    def build_analysis_prompt(
        self,
        facts: Dict[str, Any],
        project_context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Constrói prompt para análise de fatos"""
        
        # Extrair fatos principais
        extracted_facts = facts.get('extracted_facts', {})
        
        # Formatar fatos de forma legível
        facts_text = self._format_facts(extracted_facts)
        
        # Adicionar contexto do projeto se disponível
        context_text = ""
        if project_context:
            context_text = f"\n\nContexto do Projeto:\n- Nome: {project_context.get('name', 'N/A')}\n- Descrição: {project_context.get('description', 'N/A')}"
        
        prompt = f'''Analise os seguintes dados de negócio:{context_text}

DADOS EXTRAÍDOS:
{facts_text}

Por favor, forneça uma análise estruturada incluindo:

1. RESUMO EXECUTIVO (2-3 linhas principais)

2. INSIGHTS PRINCIPAIS (3-5 insights mais importantes)
   - Use formato: "Insight: [descrição]"

3. ANOMALIAS E ALERTAS (se houver)
   - Use formato: "Alerta: [descrição]"

4. OPORTUNIDADES IDENTIFICADAS

5. RECOMENDAÇÕES (ações específicas e priorizadas)
   - Use formato de lista com prioridade

Seja conciso, objetivo e focado em ações.
'''
        
        return prompt
    
    def build_action_plan_prompt(
        self,
        analysis: Dict[str, Any],
        facts: Dict[str, Any]
    ) -> str:
        """Constrói prompt para geração de plano de ação"""
        
        summary = analysis.get('summary', '')
        insights = analysis.get('insights', [])
        recommendations = analysis.get('recommendations', [])
        
        prompt = f'''Com base na seguinte análise de dados, gere um plano de ação detalhado:

RESUMO DA ANÁLISE:
{summary}

PRINCIPAIS INSIGHTS:
{chr(10).join(f"- {insight}" for insight in insights[:5])}

RECOMENDAÇÕES INICIAIS:
{chr(10).join(f"- {rec}" for rec in recommendations[:5])}

GERE UM PLANO DE AÇÃO com as seguintes características:

1. Liste 5-10 ações específicas e executáveis
2. Para cada ação, indique:
   - Descrição clara e objetiva
   - Prioridade (Alta/Média/Baixa)
   - Impacto esperado
   - Área responsável sugerida

3. Ordene por prioridade e impacto

4. Seja específico e acionável (evite generalidades)

Formato:
- [PRIORIDADE] Ação: [descrição] | Impacto: [alto/médio/baixo] | Área: [sugerida]

Comece agora:
'''
        
        return prompt
    
    def _format_facts(self, facts: Dict[str, Any]) -> str:
        """Formata fatos para apresentação legível"""
        
        formatted_lines = []
        
        for fact_name, fact_data in facts.items():
            if not isinstance(fact_data, dict):
                continue
            
            fact_type = fact_data.get('type', 'unknown')
            value = fact_data.get('value')
            
            # Formatação baseada no tipo
            if fact_type == 'error':
                continue  # Pular erros
            
            elif fact_type in ['sum', 'mean', 'average_ticket']:
                unit = fact_data.get('unit', '')
                if isinstance(value, (int, float)):
                    formatted_lines.append(f"• {fact_name}: {value:,.2f} {unit}")
            
            elif fact_type in ['ranking', 'aggregated_sum', 'distribution']:
                if isinstance(value, dict):
                    formatted_lines.append(f"\n• {fact_name}:")
                    top_items = list(value.items())[:10]
                    for key, val in top_items:
                        if isinstance(val, (int, float)):
                            formatted_lines.append(f"  - {key}: {val:,.2f}")
                        else:
                            formatted_lines.append(f"  - {key}: {val}")
                    if len(value) > 10:
                        formatted_lines.append(f"  ... e mais {len(value) - 10} itens")
            
            elif fact_type == 'growth':
                formatted_lines.append(f"• {fact_name}: {value}% {fact_data.get('column', '')}")
            
            else:
                # Formato genérico
                if isinstance(value, (int, float)):
                    formatted_lines.append(f"• {fact_name}: {value:,.2f}")
                elif isinstance(value, dict) and len(value) < 20:
                    formatted_lines.append(f"\n• {fact_name}:")
                    for k, v in list(value.items())[:10]:
                        formatted_lines.append(f"  - {k}: {v}")
        
        return '\n'.join(formatted_lines)
    
    def build_comparison_prompt(
        self,
        current_facts: Dict[str, Any],
        previous_facts: Dict[str, Any]
    ) -> str:
        """Constrói prompt para análise comparativa"""
        
        prompt = f'''Compare os seguintes períodos e identifique mudanças significativas:

PERÍODO ATUAL:
{self._format_facts(current_facts.get('extracted_facts', {}))}

PERÍODO ANTERIOR:
{self._format_facts(previous_facts.get('extracted_facts', {}))}

Identifique:
1. Principais mudanças (positivas e negativas)
2. Tendências emergentes
3. Áreas que necessitam atenção
4. Oportunidades de melhoria

Seja específico e quantifique quando possível.
'''
        
        return prompt
    
    def build_deep_dive_prompt(
        self,
        fact_name: str,
        fact_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Constrói prompt para análise profunda de um fato específico"""
        
        prompt = f'''Faça uma análise detalhada do seguinte indicador:

INDICADOR: {fact_name}

DADOS:
{json.dumps(fact_data, indent=2, ensure_ascii=False)}

Forneça:
1. Interpretação do que este indicador significa para o negócio
2. Benchmarks ou valores esperados (se aplicável)
3. Possíveis causas para os valores observados
4. Recomendações específicas para este indicador
5. KPIs relacionados que devem ser monitorados

Seja técnico mas acessível.
'''
        
        return prompt
