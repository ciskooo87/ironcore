"""
Script de teste rápido da API
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
import json

BASE_URL = "http://localhost:8000/api/v1"


def test_health():
    """Testa health check"""
    try:
        response = requests.get("http://localhost:8000/health")
        print(f"Health Check: {response.status_code}")
        print(json.dumps(response.json(), indent=2))
        return response.status_code == 200
    except Exception as e:
        print(f"Erro no health check: {e}")
        return False


def test_create_project():
    """Testa criação de projeto"""
    project_data = {
        "name": "Projeto Teste",
        "description": "Projeto de teste do IronCore",
        "file_type": "csv",
        "update_frequency": "daily",
        "facts_to_extract": [
            "Total de vendas",
            "Ticket médio",
            "Taxa de conversão"
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/projects/", json=project_data)
        print(f"\nCreate Project: {response.status_code}")
        print(json.dumps(response.json(), indent=2))
        
        if response.status_code == 201:
            return response.json()['id']
        return None
    except Exception as e:
        print(f"Erro ao criar projeto: {e}")
        return None


def test_list_projects():
    """Testa listagem de projetos"""
    try:
        response = requests.get(f"{BASE_URL}/projects/")
        print(f"\nList Projects: {response.status_code}")
        print(json.dumps(response.json(), indent=2))
        return response.status_code == 200
    except Exception as e:
        print(f"Erro ao listar projetos: {e}")
        return False


def main():
    """Executa testes"""
    print("=" * 60)
    print("IRONCORE API - TESTES RÁPIDOS")
    print("=" * 60)
    
    # Health check
    if not test_health():
        print("\n✗ API não está respondendo!")
        print("Certifique-se de que a API está rodando em http://localhost:8000")
        return
    
    print("\n✓ API está funcionando!")
    
    # Criar projeto
    project_id = test_create_project()
    
    if project_id:
        print(f"\n✓ Projeto criado com ID: {project_id}")
    
    # Listar projetos
    if test_list_projects():
        print("\n✓ Listagem de projetos OK!")
    
    print("\n" + "=" * 60)
    print("TESTES CONCLUÍDOS")
    print("=" * 60)


if __name__ == "__main__":
    main()
