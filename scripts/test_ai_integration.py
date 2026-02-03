"""
Testa integração completa com AI
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000/api/v1"

def print_section(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

print_section("TESTE DE INTEGRAÇÃO AI - IRONCORE")

# 1. Testar conexão LLM
print_section("1. TESTANDO CONEXÃO COM LLM")

response = requests.get(f"{BASE_URL}/ai/test-llm?model=llama3.1:8b")
result = response.json()

print(f"Status: {result['status']}")
print(f"Message: {result['message']}")

if result['status'] != 'connected':
    print("\n✗ LLM não está disponível!")
    print(f"Sugestão: {result.get('suggestion', 'N/A')}")
    exit(1)

print(f"\n✓ LLM conectado!")
print(f"Modelos disponíveis: {', '.join(result.get('available_models', []))}")

# 2. Usar o processed_id da análise anterior
PROCESSED_ID = 4  # Do teste anterior com faturamento

print_section("2. ANALISANDO COM IA")

print(f"\nAnalisando dados processados (ID: {PROCESSED_ID})...")
print("⏳ Isso pode demorar 30-60 segundos (LLM está processando)...")

response = requests.post(f"{BASE_URL}/ai/analyze/{PROCESSED_ID}?model=llama3.1:8b")

if response.status_code == 200:
    result = response.json()
    analysis_id = result['analysis_id']
    
    print(f"\n✓ Análise concluída!")
    print(f"Analysis ID: {analysis_id}")
    print(f"Modelo usado: {result['model_used']}")
    
    analysis = result['analysis']
    
    print(f"\n📝 RESUMO:")
    print(f"  {analysis['summary']}")
    
    print(f"\n💡 INSIGHTS ({len(analysis['insights'])}):")
    for i, insight in enumerate(analysis['insights'][:5], 1):
        print(f"  {i}. {insight}")
    
    if analysis['anomalies']:
        print(f"\n⚠️  ANOMALIAS ({len(analysis['anomalies'])}):")
        for i, anomaly in enumerate(analysis['anomalies'][:3], 1):
            print(f"  {i}. {anomaly}")
    
    print(f"\n🎯 RECOMENDAÇÕES ({len(analysis['recommendations'])}):")
    for i, rec in enumerate(analysis['recommendations'][:5], 1):
        print(f"  {i}. {rec}")
    
else:
    print(f"\n✗ Erro na análise: {response.json()}")
    exit(1)

# 3. Gerar plano de ação
print_section("3. GERANDO PLANO DE AÇÃO")

print(f"\nGerando ações baseadas na análise...")
print("⏳ LLM está gerando plano de ação...")

response = requests.post(f"{BASE_URL}/ai/generate-action-plan/{analysis_id}")

if response.status_code == 200:
    result = response.json()
    
    print(f"\n✓ Plano de ação gerado!")
    print(f"Total de ações: {result['total_actions']}")
    
    print(f"\n📋 AÇÕES PRIORITÁRIAS:")
    for i, action in enumerate(result['actions'][:10], 1):
        priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}
        emoji = priority_emoji.get(action['priority'], "⚪")
        
        print(f"\n  {i}. {emoji} {action['title']}")
        print(f"     Prioridade: {action['priority'].upper()}")
        print(f"     Categoria: {action['category']}")
        print(f"     Prazo: {action['due_date'][:10]}")

else:
    print(f"\n✗ Erro ao gerar plano: {response.json()}")

# Resumo final
print_section("RESUMO DO TESTE AI")

print(f"""
✓ LLM integrado e funcionando
✓ Análise com IA concluída (ID: {analysis_id})
✓ {result['total_actions']} ações geradas automaticamente

🎉 INTEGRAÇÃO AI COMPLETA E FUNCIONANDO!

📊 Próximos passos:
  1. Dashboard para visualizar análises
  2. Sistema de tracking de ações
  3. Alertas automáticos
  4. Comparações temporais com IA
  5. Fine-tuning do modelo para seu domínio

🔗 Acesse:
  - Análise: {BASE_URL}/ai/analysis/{analysis_id}
  - Docs: http://localhost:8000/docs
""")

