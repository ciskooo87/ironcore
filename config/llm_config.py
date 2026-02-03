"""
IronCore - Configurações do LLM Local
"""
from config.settings import settings


class LLMConfig:
    """Configurações para o modelo LLM local fine-tuned"""
    
    # Modelo
    MODEL_PATH = settings.LLM_MODEL_PATH
    DEVICE = settings.LLM_DEVICE
    
    # Parâmetros de geração
    MAX_TOKENS = settings.LLM_MAX_TOKENS
    TEMPERATURE = settings.LLM_TEMPERATURE
    TOP_P = 0.9
    TOP_K = 50
    REPETITION_PENALTY = 1.1
    
    # Prompts de sistema
    SYSTEM_PROMPT = '''Você é o IronCore AI, um assistente especializado em análise de dados e planejamento de ações.
Sua função é:
1. Analisar fatos extraídos de dados de projetos
2. Identificar padrões, anomalias e insights importantes
3. Gerar planos de ação detalhados e práticos
4. Priorizar ações por impacto e urgência
5. Fornecer recomendações baseadas em dados

Sempre seja:
- Objetivo e direto
- Baseado em dados
- Prático e acionável
- Claro sobre prioridades
'''
    
    # Templates de prompts
    ANALYSIS_PROMPT_TEMPLATE = '''Com base nos seguintes fatos extraídos do projeto "{project_name}":

{facts}

Por favor:
1. Analise os dados apresentados
2. Identifique padrões, tendências e anomalias
3. Liste os principais insights encontrados
4. Avalie riscos e oportunidades

Forneça sua análise de forma estruturada.
'''
    
    ACTION_PLAN_PROMPT_TEMPLATE = '''Com base na seguinte análise do projeto "{project_name}":

{analysis}

Gere um plano de ação detalhado que inclua:
1. Ações prioritárias (alto impacto, urgentes)
2. Ações secundárias (importante mas não urgente)
3. Ações de longo prazo (estratégicas)

Para cada ação, especifique:
- Descrição clara da ação
- Justificativa baseada nos dados
- Prazo sugerido
- Responsável sugerido (se aplicável)
- Recursos necessários
- Métricas de sucesso

Formate como JSON estruturado.
'''


llm_config = LLMConfig()
