"""
Teste específico para base de faturamento
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

# Criar projeto com fatos específicos para essa base
project_data = {
    "name": "Faturamento x Produtos - Análise Detalhada",
    "description": "Análise de 130k linhas de faturamento",
    "file_type": "xlsx",
    "update_frequency": "daily",
    "facts_to_extract": [
        "Total de faturamento bruto",
        "Faturamento por família",
        "Top 20 produtos por faturamento",
        "Quantidade total vendida",
        "Margem bruta total",
        "Margem líquida total",
        "Distribuição por família",
        "Crescimento mensal de faturamento",
        "Produtos com maior margem",
        "Ticket médio por família"
    ],
    "column_mapping": {
        "QUANTIDADE": "quantidade",
        "PRREÇO MÉDIO": "preco_medio",
        "CUSTO  R$": "custo",
        "MARGEM BRUTA %": "margem_bruta_pct",
        "FATURAMENTO BRUTO R$": "faturamento",
        "MARGEM BRUTA R$": "margem_bruta",
        "MARGEM LÍQUIDA %": "margem_liquida_pct",
        "MARGEM LÍQUIDA R$": "margem_liquida",
        "GRUPO DE LINHA": "grupo",
        "FAMÍLIA": "familia",
        "PRODUTO": "produto",
        "MÊS / ANO": "data"
    }
}

print("Criando projeto...")
response = requests.post(f"{BASE_URL}/projects/", json=project_data)
print(f"Status: {response.status_code}")
print(json.dumps(response.json(), indent=2))

if response.status_code == 201:
    project_id = response.json()['id']
    print(f"\n✓ Projeto criado: {project_id}")
    print(f"\nAgora faça upload do arquivo via Swagger:")
    print(f"http://localhost:8000/docs")
    print(f"project_id: {project_id}")
