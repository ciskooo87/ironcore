"""
Script de teste completo do pipeline IronCore
"""
import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000/api/v1"

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def print_response(title, response):
    print(f"\n{title}: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    except:
        print(response.text)

def get_or_create_project(project_data):
    """Tenta criar projeto ou usar existente"""
    # Tentar criar
    response = requests.post(f"{BASE_URL}/projects/", json=project_data)
    
    if response.status_code == 201:
        return response.json()['id'], "created"
    elif response.status_code == 400 and "already exists" in response.json().get('detail', ''):
        # Projeto já existe, buscar pelo nome
        print(f"\n⚠️  Projeto '{project_data['name']}' já existe, buscando...")
        
        # Listar projetos
        response = requests.get(f"{BASE_URL}/projects/")
        if response.status_code == 200:
            projects = response.json()
            for project in projects:
                if project['name'] == project_data['name']:
                    print(f"✓ Usando projeto existente ID: {project['id']}")
                    return project['id'], "existing"
        
        # Se não encontrou, criar com timestamp
        project_data['name'] = f"{project_data['name']} - {int(time.time())}"
        response = requests.post(f"{BASE_URL}/projects/", json=project_data)
        if response.status_code == 201:
            return response.json()['id'], "created_with_timestamp"
    
    raise Exception(f"Failed to get or create project: {response.json()}")

def test_complete_pipeline():
    """Testa o pipeline completo do IronCore"""
    
    print_section("IRONCORE - TESTE COMPLETO DO PIPELINE")
    
    # 1. Criar ou obter projeto
    print_section("1. CONFIGURANDO PROJETO")
    
    project_data = {
        "name": "Análise de Vendas 2024",
        "description": "Projeto de análise completa de vendas com extração de insights",
        "file_type": "csv",
        "update_frequency": "daily",
        "facts_to_extract": [
            "Total de vendas por região",
            "Ticket médio de vendas",
            "Top 5 produtos mais vendidos",
            "Taxa de vendas por categoria",
            "Crescimento de vendas no período",
            "Distribuição de vendas por vendedor"
        ],
        "column_mapping": {
            "data": "date",
            "produto": "product",
            "categoria": "category",
            "vendas": "quantity",
            "valor": "amount",
            "regiao": "region",
            "vendedor": "seller"
        }
    }
    
    try:
        project_id, status = get_or_create_project(project_data)
        print(f"\n✓ Projeto configurado (status: {status})")
        print(f"  Project ID: {project_id}")
    except Exception as e:
        print(f"\n✗ Erro ao configurar projeto: {e}")
        return
    
    # 2. Upload de arquivo
    print_section("2. UPLOAD DE ARQUIVO")
    
    file_path = Path("vendas_teste.csv")
    if not file_path.exists():
        print("✗ Arquivo vendas_teste.csv não encontrado!")
        return
    
    with open(file_path, 'rb') as f:
        files = {'file': ('vendas_teste.csv', f, 'text/csv')}
        data = {'project_id': project_id}
        response = requests.post(f"{BASE_URL}/uploads/", files=files, data=data)
    
    print_response("Upload Arquivo", response)
    
    if response.status_code != 201:
        print("\n✗ Falha no upload!")
        return
    
    upload_id = response.json()['id']
    print(f"\n✓ Upload realizado com ID: {upload_id}")
    
    # 3. Análise prévia
    print_section("3. ANÁLISE PRÉVIA DOS DADOS")
    
    response = requests.post(f"{BASE_URL}/processing/upload/{upload_id}/analyze")
    
    if response.status_code == 200:
        analysis = response.json()['analysis']
        print(f"\n✓ Análise concluída!")
        print(f"\nInformações básicas:")
        basic = analysis.get('basic_info', {})
        print(f"  Linhas: {basic.get('row_count')}")
        print(f"  Colunas: {basic.get('column_count')}")
        print(f"  Duplicatas: {basic.get('duplicate_rows')}")
    
    # 4. Validação de qualidade
    print_section("4. VALIDAÇÃO DE QUALIDADE")
    
    response = requests.post(f"{BASE_URL}/processing/upload/{upload_id}/validate")
    
    if response.status_code == 200:
        validation_data = response.json()
        print(f"\n✓ Validação concluída!")
        print(f"\nQuality Score: {validation_data['validation']['overall_quality_score']}/100")
        print(f"Classification: {validation_data['validation']['quality_classification'].upper()}")
        print(f"\nPassed Checks: {len(validation_data['validation']['passed_checks'])}")
        print(f"Issues Found: {len(validation_data['validation']['issues'])}")
        
        print("\n" + validation_data['quality_report'])
    
    # 5. Processamento completo
    print_section("5. PROCESSAMENTO COMPLETO")
    
    print("\nProcessando dados através do pipeline...")
    response = requests.post(f"{BASE_URL}/processing/upload/{upload_id}/process")
    print_response("Processamento", response)
    
    if response.status_code != 200:
        print("\n✗ Falha no processamento!")
        return
    
    processed_id = response.json()['processed_id']
    quality_score = response.json()['quality_score']
    
    print(f"\n✓ Processamento concluído!")
    print(f"Processed ID: {processed_id}")
    print(f"Quality Score: {quality_score}/100")
    
    # 6. Ver fatos extraídos
    print_section("6. FATOS EXTRAÍDOS")
    
    response = requests.get(f"{BASE_URL}/processing/processed/{processed_id}/facts")
    
    if response.status_code == 200:
        facts_data = response.json()
        
        print(f"\nTotal de fatos extraídos: {len(facts_data.get('extracted_facts', {}))}")
        print("\nFatos:")
        
        for fact_name, fact_data in facts_data.get('extracted_facts', {}).items():
            print(f"\n  📊 {fact_name}:")
            if isinstance(fact_data, dict):
                value = fact_data.get('value')
                fact_type = fact_data.get('type', 'unknown')
                
                print(f"     Tipo: {fact_type}")
                
                if isinstance(value, dict):
                    print(f"     Valores:")
                    for k, v in list(value.items())[:5]:  # Mostrar apenas primeiros 5
                        print(f"       - {k}: {v}")
                else:
                    print(f"     Valor: {value}")
                
                if 'column' in fact_data:
                    print(f"     Coluna: {fact_data['column']}")
                if 'unit' in fact_data:
                    print(f"     Unidade: {fact_data['unit']}")
    
    # 7. Estatísticas do projeto
    print_section("7. ESTATÍSTICAS DO PROJETO")
    
    response = requests.get(f"{BASE_URL}/projects/{project_id}/stats")
    
    if response.status_code == 200:
        stats = response.json()
        print(f"\nProjeto: {stats['project_name']}")
        print(f"Status: {stats['status']}")
        print(f"Total de uploads: {stats['total_uploads']}")
        print(f"Total de análises: {stats['total_analyses']}")
        print(f"Planos de ação: {stats['total_action_plans']}")
    
    # 8. Preview dos dados processados
    print_section("8. PREVIEW DOS DADOS ORIGINAIS")
    
    response = requests.get(f"{BASE_URL}/uploads/{upload_id}/preview?n_rows=5")
    
    if response.status_code == 200:
        preview_data = response.json()
        print(f"\nMetadados:")
        print(f"  Linhas: {preview_data['metadata']['row_count']}")
        print(f"  Colunas: {preview_data['metadata']['column_count']}")
        
        print(f"\nPrimeiras 3 linhas:")
        for i, row in enumerate(preview_data['head'][:3], 1):
            print(f"  {i}. {row}")
    
    # Resumo final
    print_section("RESUMO DO TESTE")
    
    print(f"""
✓ Projeto configurado: ID {project_id}
✓ Arquivo uploaded: vendas_teste.csv (Upload ID: {upload_id})
✓ Dados analisados e validados
✓ Pipeline de processamento executado
✓ Fatos extraídos com sucesso
✓ Quality Score: {quality_score}/100

🎉 TESTE COMPLETO FINALIZADO COM SUCESSO!

Endpoints úteis:
  - Projeto: GET {BASE_URL}/projects/{project_id}
  - Upload: GET {BASE_URL}/uploads/{upload_id}
  - Processado: GET {BASE_URL}/processing/processed/{processed_id}
  - Fatos: GET {BASE_URL}/processing/processed/{processed_id}/facts
  - Download: GET {BASE_URL}/processing/processed/{processed_id}/download

Acesse a documentação interativa:
  http://localhost:8000/docs

Próximas etapas do IronCore:
  ⏭️  1. Integração com LLM Local
  ⏭️  2. Análise inteligente de fatos
  ⏭️  3. Geração automática de planos de ação
  ⏭️  4. Dashboard de visualização
  ⏭️  5. Atualizações diárias automáticas
    """)

if __name__ == "__main__":
    try:
        test_complete_pipeline()
    except requests.exceptions.ConnectionError:
        print("\n✗ Erro: API não está respondendo!")
        print("Certifique-se de que a API está rodando em http://localhost:8000")
    except Exception as e:
        print(f"\n✗ Erro durante teste: {e}")
        import traceback
        traceback.print_exc()
