# ⚡ IronCore

**Plataforma Inteligente de Análise de Dados com IA**

Transforme dados em insights acionáveis com o poder da IA Local.

---

## 🎯 Características

### 📊 **Executive Snapshot**
- KPIs principais à vista
- Status semântico claro
- Delta visual imediato

### 🤖 **Análise com IA**
- LLM local (Ollama) para análise inteligente
- Insights automáticos
- Detecção de anomalias
- Geração de planos de ação

### 📂 **Gestão de Projetos**
- Múltiplos projetos simultâneos
- Configuração de fatos customizados
- Histórico completo

### 📤 **Upload e Processamento**
- Suporte CSV, Excel, JSON
- Validação de qualidade (5 dimensões)
- Pipeline automatizado

---

## 🚀 Quick Start

### Pré-requisitos

- Python 3.10+
- Ollama instalado ([ollama.ai](https://ollama.ai))
- Modelo LLM baixado (llama3.1 ou mistral)

### Instalação

\\\ash
# 1. Clone o repositório
git clone <seu-repo>
cd ironcore

# 2. Crie ambiente virtual
python -m venv venv

# 3. Ative o ambiente
# Windows:
.\venv\Scripts\Activate
# Linux/Mac:
source venv/bin/activate

# 4. Instale dependências
pip install -r requirements.txt

# 5. Inicialize o banco de dados
python scripts/init_db.py

# 6. Baixe modelo LLM
ollama pull llama3.1:8b
\\\

### Executar

**Terminal 1 - API:**
\\\ash
python -m uvicorn api.main:app --reload
\\\

**Terminal 2 - Dashboard:**
\\\ash
streamlit run dashboard/app.py
\\\

Acesse: **http://localhost:8501**

---

## 📁 Estrutura do Projeto

\\\
ironcore/
├── api/                    # API REST (FastAPI)
│   ├── routes/            # Endpoints
│   └── dependencies.py    # Dependências
├── core/                   # Lógica de negócio
│   ├── ingestion/         # Upload e parsing
│   ├── processing/        # Processamento de dados
│   └── ai/                # Integração IA
├── database/              # Modelos e schemas
├── dashboard/             # Interface Streamlit
├── scripts/               # Utilitários
└── data/                  # Dados (gitignored)
\\\

---

## 🔌 API Endpoints

### Projetos
- \POST /api/v1/projects/\ - Criar projeto
- \GET /api/v1/projects/\ - Listar projetos
- \GET /api/v1/projects/{id}/stats\ - Estatísticas

### Upload
- \POST /api/v1/uploads/\ - Upload arquivo
- \GET /api/v1/uploads/{id}/preview\ - Preview

### Processamento
- \POST /api/v1/processing/upload/{id}/process\ - Processar
- \GET /api/v1/processing/processed/{id}/facts\ - Fatos extraídos

### IA
- \POST /api/v1/ai/analyze/{processed_id}\ - Analisar com IA
- \POST /api/v1/ai/generate-action-plan/{analysis_id}\ - Gerar plano
- \GET /api/v1/ai/project/{project_id}/analyses\ - Histórico

**Documentação completa:** http://localhost:8000/docs

---

## 🧪 Testes

\\\ash
# Testar pipeline completo
python scripts/test_pipeline.py

# Testar integração IA
python scripts/test_ai_integration.py

# Processar dados reais
python scripts/process_faturamento.py
\\\

---

## 📊 Exemplo de Uso

### 1. Criar Projeto
\\\python
POST /api/v1/projects/
{
  "name": "Análise de Vendas Q1",
  "description": "Análise trimestral",
  "file_type": "csv",
  "update_frequency": "monthly"
}
\\\

### 2. Upload e Processar
- Upload via dashboard ou API
- Processamento automático
- Validação de qualidade

### 3. Análise IA
- Análise automática com LLM
- Extração de insights
- Geração de plano de ação

---

## 🎨 Tecnologias

- **Backend:** FastAPI, SQLAlchemy
- **Frontend:** Streamlit
- **IA:** Ollama (Llama 3.1 / Mistral)
- **Processamento:** Pandas, Plotly
- **Banco:** SQLite

---

## 📝 Roadmap

- [ ] Dashboard executivo completo
- [ ] Múltiplos usuários
- [ ] Alertas por email
- [ ] Comparações temporais
- [ ] Export PDF/PowerPoint
- [ ] Integração ERP/CRM
- [ ] Mobile app

---

## 👥 Contribuindo

Contribuições são bem-vindas! Abra issues e PRs.

---

## 📄 Licença

MIT License - veja LICENSE para detalhes

---

## 🤝 Suporte

- **Documentação:** http://localhost:8000/docs
- **Issues:** GitHub Issues
- **Email:** suporte@ironcore.com

---

**Desenvolvido com ⚡ por [Seu Nome/Empresa]**
