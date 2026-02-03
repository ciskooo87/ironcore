"""
Processa a base de faturamento completa
"""
import requests
import json
from pathlib import Path

BASE_URL = "http://localhost:8000/api/v1"
PROJECT_ID = 3

def print_section(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

print_section("PROCESSAMENTO BASE FATURAMENTO")

# 1. Upload
print_section("1. UPLOAD DO ARQUIVO")

file_path = Path("faturamento_x_produtos.xlsx")

if not file_path.exists():
    print("✗ Arquivo não encontrado!")
    exit(1)

with open(file_path, 'rb') as f:
    files = {'file': (file_path.name, f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
    data = {'project_id': PROJECT_ID}
    response = requests.post(f"{BASE_URL}/uploads/", files=files, data=data)

if response.status_code == 201:
    upload = response.json()
    upload_id = upload['id']
    print(f"✓ Upload ID: {upload_id}")
else:
    print(f"✗ Erro: {response.json()}")
    exit(1)

# 2. Processar
print_section("2. PROCESSANDO (pode demorar - 130k linhas)")

print("⏳ Processando...")
response = requests.post(f"{BASE_URL}/processing/upload/{upload_id}/process")

if response.status_code == 200:
    result = response.json()
    processed_id = result['processed_id']
    
    print(f"\n✓ Processamento concluído!")
    print(f"  Processed ID: {processed_id}")
    print(f"  Quality Score: {result['quality_score']}/100")
    print(f"  Fatos extraídos: {result['facts_count']}")
else:
    print(f"✗ Erro: {response.json()}")
    exit(1)

# 3. Ver fatos
print_section("3. FATOS EXTRAÍDOS")

response = requests.get(f"{BASE_URL}/processing/processed/{processed_id}/facts")

if response.status_code == 200:
    facts_data = response.json()
    extracted = facts_data.get('extracted_facts', {})
    
    print(f"\n📊 Total de fatos: {len(extracted)}\n")
    
    for i, (fact_name, fact_data) in enumerate(extracted.items(), 1):
        print(f"{i}. {fact_name}")
        
        if isinstance(fact_data, dict):
            fact_type = fact_data.get('type', 'unknown')
            value = fact_data.get('value')
            
            if fact_type == 'error':
                print(f"   ⚠️  Erro: {fact_data.get('error')}")
            elif isinstance(value, dict):
                print(f"   Tipo: {fact_type}")
                print(f"   Top 10:")
                for k, v in list(value.items())[:10]:
                    if isinstance(v, (int, float)):
                        print(f"     • {k}: {v:,.2f}")
                    else:
                        print(f"     • {k}: {v}")
                if len(value) > 10:
                    print(f"     ... e mais {len(value) - 10}")
            elif isinstance(value, (int, float)):
                unit = fact_data.get('unit', '')
                print(f"   Tipo: {fact_type}")
                print(f"   Valor: {value:,.2f} {unit}")
            else:
                print(f"   Tipo: {fact_type}")
                print(f"   Valor: {value}")
        print()

# 4. Resumo
print_section("RESUMO")

print(f"""
✓ Arquivo: faturamento_x_produtos.xlsx
✓ Linhas processadas: 130.391
✓ Projeto ID: {PROJECT_ID}
✓ Upload ID: {upload_id}
✓ Processed ID: {processed_id}
✓ Quality Score: {result['quality_score']}/100

📊 Acesse os detalhes:
  - Fatos: {BASE_URL}/processing/processed/{processed_id}/facts
  - Download: {BASE_URL}/processing/processed/{processed_id}/download
  - Projeto: {BASE_URL}/projects/{PROJECT_ID}
  - Docs: http://localhost:8000/docs
""")

print_section("PRÓXIMOS PASSOS")

print("""
🚀 Agora que temos os fatos extraídos, podemos:

1. Integrar com LLM para análise inteligente
2. Gerar insights automáticos
3. Criar planos de ação baseados nos dados
4. Dashboard de visualização
5. Alertas automáticos
""")
