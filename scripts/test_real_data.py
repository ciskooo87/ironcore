"""
Script de teste com base real - faturamento_x_produtos.xlsx
"""
import requests
import json
import time
from pathlib import Path
import pandas as pd

BASE_URL = "http://localhost:8000/api/v1"

def print_section(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def analyze_excel_file(file_path):
    """Analisa o arquivo Excel para entender sua estrutura"""
    print_section("ANÁLISE PRÉVIA DO ARQUIVO")
    
    try:
        # Ler Excel
        df = pd.read_excel(file_path)
        
        print(f"\n📊 Estrutura do arquivo:")
        print(f"  Linhas: {len(df)}")
        print(f"  Colunas: {len(df.columns)}")
        
        print(f"\n📋 Colunas encontradas:")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i}. {col} ({df[col].dtype})")
        
        print(f"\n📈 Primeiras 3 linhas:")
        print(df.head(3).to_string())
        
        print(f"\n📊 Estatísticas básicas:")
        print(f"  Valores nulos: {df.isnull().sum().sum()}")
        print(f"  Duplicatas: {df.duplicated().sum()}")
        
        # Identificar colunas numéricas
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        print(f"\n💰 Colunas numéricas: {numeric_cols}")
        
        # Identificar colunas categóricas
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        print(f"\n📑 Colunas categóricas: {categorical_cols}")
        
        return df.columns.tolist()
        
    except Exception as e:
        print(f"\n✗ Erro ao analisar arquivo: {e}")
        return None

def suggest_facts(columns):
    """Sugere fatos para extrair baseado nas colunas"""
    print_section("SUGESTÃO DE FATOS A EXTRAIR")
    
    suggested_facts = []
    
    # Identificar padrões comuns
    has_product = any('produto' in col.lower() for col in columns)
    has_value = any('valor' in col.lower() or 'faturamento' in col.lower() for col in columns)
    has_quantity = any('quantidade' in col.lower() or 'qtd' in col.lower() for col in columns)
    has_date = any('data' in col.lower() or 'mes' in col.lower() or 'ano' in col.lower() for col in columns)
    has_category = any('categoria' in col.lower() or 'tipo' in col.lower() for col in columns)
    has_region = any('regiao' in col.lower() or 'estado' in col.lower() or 'cidade' in col.lower() for col in columns)
    
    if has_value:
        suggested_facts.append("Faturamento total")
        if has_product:
            suggested_facts.append("Faturamento por produto")
        if has_category:
            suggested_facts.append("Faturamento por categoria")
        if has_region:
            suggested_facts.append("Faturamento por região")
    
    if has_quantity:
        suggested_facts.append("Quantidade total vendida")
        if has_product:
            suggested_facts.append("Top 10 produtos mais vendidos")
    
    if has_value and has_quantity:
        suggested_facts.append("Ticket médio")
    
    if has_date and has_value:
        suggested_facts.append("Crescimento no período")
    
    if has_product:
        suggested_facts.append("Distribuição de vendas por produto")
    
    print("\n💡 Fatos sugeridos:")
    for i, fact in enumerate(suggested_facts, 1):
        print(f"  {i}. {fact}")
    
    return suggested_facts

def test_real_data():
    """Testa o pipeline com dados reais"""
    
    print_section("IRONCORE - TESTE COM DADOS REAIS")
    print("  Arquivo: faturamento_x_produtos.xlsx")
    
    file_path = Path("faturamento_x_produtos.xlsx")
    
    if not file_path.exists():
        print(f"\n✗ Arquivo não encontrado: {file_path}")
        return
    
    # 1. Analisar arquivo
    columns = analyze_excel_file(file_path)
    
    if not columns:
        return
    
    # 2. Sugerir fatos
    suggested_facts = suggest_facts(columns)
    
    # 3. Criar projeto
    print_section("CRIANDO PROJETO")
    
    project_data = {
        "name": f"Análise Faturamento x Produtos - {int(time.time())}",
        "description": "Análise de faturamento e produtos com dados reais",
        "file_type": "xlsx",
        "update_frequency": "daily",
        "facts_to_extract": suggested_facts[:10],  # Limitar a 10 fatos
    }
    
    try:
        response = requests.post(f"{BASE_URL}/projects/", json=project_data)
        
        if response.status_code == 201:
            project = response.json()
            project_id = project['id']
            print(f"\n✓ Projeto criado com ID: {project_id}")
        else:
            print(f"\n✗ Erro ao criar projeto: {response.json()}")
            return
    except Exception as e:
        print(f"\n✗ Erro: {e}")
        return
    
    # 4. Upload do arquivo
    print_section("UPLOAD DO ARQUIVO")
    
    with open(file_path, 'rb') as f:
        files = {'file': (file_path.name, f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
        data = {'project_id': project_id}
        response = requests.post(f"{BASE_URL}/uploads/", files=files, data=data)
    
    if response.status_code == 201:
        upload = response.json()
        upload_id = upload['id']
        print(f"\n✓ Upload realizado com ID: {upload_id}")
    else:
        print(f"\n✗ Erro no upload: {response.json()}")
        return
    
    # 5. Validar qualidade
    print_section("VALIDAÇÃO DE QUALIDADE")
    
    response = requests.post(f"{BASE_URL}/processing/upload/{upload_id}/validate")
    
    if response.status_code == 200:
        validation = response.json()['validation']
        print(f"\n✓ Quality Score: {validation['overall_quality_score']}/100")
        print(f"  Classification: {validation['quality_classification'].upper()}")
        print(f"\n  Passed: {len(validation['passed_checks'])} checks")
        print(f"  Issues: {len(validation['issues'])}")
        print(f"  Warnings: {len(validation['warnings'])}")
        
        if validation['issues']:
            print(f"\n⚠️  Issues encontrados:")
            for issue in validation['issues'][:5]:
                print(f"  - [{issue.get('severity', 'UNKNOWN')}] {issue.get('message', 'N/A')}")
    
    # 6. Processar
    print_section("PROCESSAMENTO COMPLETO")
    
    print("\n⏳ Processando dados...")
    response = requests.post(f"{BASE_URL}/processing/upload/{upload_id}/process")
    
    if response.status_code == 200:
        result = response.json()
        processed_id = result['processed_id']
        
        print(f"\n✓ Processamento concluído!")
        print(f"  Processed ID: {processed_id}")
        print(f"  Quality Score: {result['quality_score']}/100")
        print(f"  Fatos extraídos: {result['facts_count']}")
        
        summary = result.get('results_summary', {})
        print(f"\n  📊 Resumo:")
        print(f"    Linhas originais: {summary.get('original_rows')}")
        print(f"    Linhas processadas: {summary.get('processed_rows')}")
        print(f"    Etapas: {', '.join(summary.get('steps_completed', []))}")
    else:
        print(f"\n✗ Erro no processamento: {response.json()}")
        return
    
    # 7. Ver fatos extraídos
    print_section("FATOS EXTRAÍDOS")
    
    response = requests.get(f"{BASE_URL}/processing/processed/{processed_id}/facts")
    
    if response.status_code == 200:
        facts_data = response.json()
        extracted = facts_data.get('extracted_facts', {})
        
        print(f"\n📊 Total de fatos extraídos: {len(extracted)}")
        
        for i, (fact_name, fact_data) in enumerate(extracted.items(), 1):
            print(f"\n  {i}. {fact_name}")
            
            if isinstance(fact_data, dict):
                fact_type = fact_data.get('type', 'unknown')
                value = fact_data.get('value')
                
                print(f"     Tipo: {fact_type}")
                
                if isinstance(value, dict):
                    print(f"     Valores (top 5):")
                    for k, v in list(value.items())[:5]:
                        print(f"       • {k}: {v}")
                    if len(value) > 5:
                        print(f"       ... e mais {len(value) - 5}")
                elif isinstance(value, (int, float)):
                    unit = fact_data.get('unit', '')
                    print(f"     Valor: {value:,.2f} {unit}")
                else:
                    print(f"     Valor: {value}")
                
                if 'error' in fact_data:
                    print(f"     ⚠️ Erro: {fact_data['error']}")
    
    # Resumo final
    print_section("RESUMO FINAL")
    
    print(f"""
✓ Arquivo processado: faturamento_x_produtos.xlsx
✓ Projeto ID: {project_id}
✓ Upload ID: {upload_id}
✓ Processed ID: {processed_id}
✓ Quality Score: {result['quality_score']}/100
✓ Fatos extraídos: {result['facts_count']}

🎯 Acesse os resultados:
  - Projeto: {BASE_URL}/projects/{project_id}
  - Fatos: {BASE_URL}/processing/processed/{processed_id}/facts
  - Download: {BASE_URL}/processing/processed/{processed_id}/download
  - Docs: http://localhost:8000/docs

🚀 Próximas etapas:
  - Análise com LLM dos fatos extraídos
  - Geração automática de planos de ação
  - Dashboard de visualização
    """)

if __name__ == "__main__":
    try:
        test_real_data()
    except requests.exceptions.ConnectionError:
        print("\n✗ Erro: API não está respondendo!")
        print("Inicie a API com: python -m uvicorn api.main:app --reload")
    except Exception as e:
        print(f"\n✗ Erro: {e}")
        import traceback
        traceback.print_exc()
