# IronCore - Guia de Início Rápido

## 🚀 Setup Inicial

### 1. Ativar ambiente virtual
```powershell
.\venv\Scripts\Activate
```

### 2. Copiar configurações
```powershell
Copy-Item .env.example .env
```

### 3. Inicializar banco de dados
```powershell
python scripts/init_db.py
```

Ou use o script auxiliar:
```powershell
.\scripts\run.ps1 init-db
```

## 🎯 Executar a API

### Método 1: Direto
```powershell
python -m uvicorn api.main:app --reload
```

### Método 2: Via script
```powershell
.\scripts\run.ps1 api
```

A API estará disponível em: **http://localhost:8000**

Documentação interativa: **http://localhost:8000/docs**

## 📊 Testar a API

Com a API rodando, abra outro terminal e execute:
```powershell
python scripts/test_api.py
```

Ou:
```powershell
.\scripts\run.ps1 test
```

## 🔧 Uso Básico

### 1. Criar um projeto
```bash
POST http://localhost:8000/api/v1/projects/

{
  "name": "Meu Primeiro Projeto",
  "description": "Análise de vendas",
  "file_type": "csv",
  "update_frequency": "daily",
  "facts_to_extract": [
    "Total de vendas",
    "Ticket médio"
  ]
}
```

### 2. Upload de arquivo
```bash
POST http://localhost:8000/api/v1/uploads/

Form Data:
- file: [seu arquivo.csv]
- project_id: 1
```

### 3. Processar arquivo
```bash
POST http://localhost:8000/api/v1/uploads/{upload_id}/process
```

### 4. Ver preview
```bash
GET http://localhost:8000/api/v1/uploads/{upload_id}/preview
```

## 📁 Estrutura de Dados

Seus dados ficam organizados em:

- **data/raw/** - Arquivos originais
- **data/processed/** - Dados processados
- **data/results/** - Resultados de análises

## 🧹 Limpeza

Para limpar arquivos temporários:
```powershell
.\scripts\run.ps1 clean
```

## 📖 Próximos Passos

1. ✅ Camada de Ingestão (COMPLETA)
2. ⏭️ Camada de Processamento (próxima)
3. ⏭️ Integração com LLM
4. ⏭️ Dashboard

## 🆘 Problemas Comuns

### Porta 8000 já em uso
```powershell
# Encontrar processo
netstat -ano | findstr :8000

# Matar processo
taskkill /PID [número_do_processo] /F
```

### Erro de import

Certifique-se de estar com o venv ativado e na pasta raiz do projeto.

## 📚 Documentação

- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
