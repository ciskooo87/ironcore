import streamlit as st
import requests
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="IronCore",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

API_URL = "http://localhost:8000/api/v1"

# CSS MELHORADO (dark premium mas funcional)
st.markdown('''
<style>
    /* HIDE STREAMLIT */
    #MainMenu, footer, header, .stDeployButton {visibility: hidden;}
    
    /* DARK THEME */
    .stApp {
        background-color: #0E1117;
        color: #E6EDF3;
    }
    
    h1, h2, h3 {
        color: #E6EDF3 !important;
        font-weight: 700;
    }
    
    /* KPI CARD MELHORADO */
    .kpi-card {
        background: linear-gradient(135deg, #161B22 0%, #1C2128 100%);
        border: 1px solid #22262E;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        transition: transform 0.2s;
    }
    
    .kpi-card:hover {
        transform: translateY(-2px);
        border-color: #58A6FF;
    }
    
    .kpi-label {
        font-size: 0.75rem;
        text-transform: uppercase;
        color: #8B949E;
        letter-spacing: 0.05em;
        font-weight: 600;
    }
    
    .kpi-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #E6EDF3;
        margin: 0.5rem 0;
        line-height: 1;
    }
    
    .kpi-delta {
        font-size: 0.875rem;
        font-weight: 600;
    }
    
    .positive {color: #2EA043;}
    .negative {color: #DA3633;}
    
    /* PROJECT CARD */
    .project-card {
        background: #161B22;
        border: 1px solid #22262E;
        border-left: 4px solid #58A6FF;
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
        transition: all 0.2s;
    }
    
    .project-card:hover {
        border-left-color: #2EA043;
        background: #1C2128;
    }
    
    .project-card h3 {
        margin: 0 0 0.5rem 0;
        color: #E6EDF3;
    }
    
    /* INSIGHT CARD */
    .insight-card {
        background: #161B22;
        border: 1px solid #22262E;
        border-left: 3px solid #D29922;
        border-radius: 8px;
        padding: 1rem 1.5rem;
        margin: 0.75rem 0;
        color: #E6EDF3;
    }
    
    /* BADGES */
    .badge {
        display: inline-block;
        padding: 0.35rem 0.75rem;
        border-radius: 16px;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.03em;
    }
    
    .badge-success {
        background: linear-gradient(135deg, #2EA043 0%, #238636 100%);
        color: white;
    }
    
    .badge-warning {
        background: linear-gradient(135deg, #D29922 0%, #9E6A03 100%);
        color: white;
    }
    
    .badge-info {
        background: linear-gradient(135deg, #58A6FF 0%, #1F6FEB 100%);
        color: white;
    }
    
    /* SECTION DIVIDER */
    .section-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent 0%, #22262E 50%, transparent 100%);
        margin: 2rem 0;
    }
    
    /* EMPTY STATE */
    .empty-state {
        text-align: center;
        padding: 3rem;
        color: #8B949E;
    }
    
    .empty-state-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
        opacity: 0.5;
    }
</style>
''', unsafe_allow_html=True)

# SESSION STATE
if 'page' not in st.session_state:
    st.session_state.page = 'home'
if 'selected_project' not in st.session_state:
    st.session_state.selected_project = None

def go_to(page):
    st.session_state.page = page
    st.rerun()

# ==================== HEADER ====================
col1, col2, col3 = st.columns([1, 2, 1])

with col1:
    st.markdown("### ⚡ IRONCORE")

with col2:
    if st.session_state.page != 'home':
        nav_cols = st.columns(4)
        with nav_cols[0]:
            if st.button("🏠 Home", use_container_width=True):
                go_to('home')
        with nav_cols[1]:
            if st.button("📂 Projetos", use_container_width=True):
                go_to('projects')
        with nav_cols[2]:
            if st.button("📊 Dashboard", use_container_width=True):
                go_to('dashboard')
        with nav_cols[3]:
            if st.button("📤 Upload", use_container_width=True):
                go_to('upload')

with col3:
    try:
        r = requests.get(f"{API_URL}/health", timeout=2)
        st.markdown('<div style="text-align: right;"><span class="badge badge-success">● ONLINE</span></div>', unsafe_allow_html=True)
    except:
        st.markdown('<div style="text-align: right;"><span class="badge badge-warning">● OFFLINE</span></div>', unsafe_allow_html=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# ==================== PAGE: HOME ====================
if st.session_state.page == 'home':
    
    st.markdown('''
    <div style="text-align: center; padding: 3rem 0;">
        <h1 style="font-size: 3rem; margin-bottom: 1rem;">Análise Executiva de Dados</h1>
        <p style="font-size: 1.25rem; color: #8B949E;">Zero ruído. Máxima clareza. Powered by AI.</p>
    </div>
    ''', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown('''
        <div class="project-card">
            <h3>📊 Executive Snapshot</h3>
            <p style="color: #8B949E; margin: 0.5rem 0;">
                • KPIs principais à vista<br>
                • Status semântico claro<br>
                • Delta visual imediato
            </p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown('''
        <div class="project-card">
            <h3>🎯 Risk Board</h3>
            <p style="color: #8B949E; margin: 0.5rem 0;">
                • Riscos mapeados com IA<br>
                • Impacto + Confiança<br>
                • Drivers evidenciados
            </p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown('''
        <div class="project-card">
            <h3>✓ Action Priority</h3>
            <p style="color: #8B949E; margin: 0.5rem 0;">
                • Ações executáveis<br>
                • Owner + Timeline<br>
                • Impacto estimado
            </p>
        </div>
        ''', unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("➕ Criar Projeto", use_container_width=True, type="primary"):
            go_to('projects')
    
    with col2:
        if st.button("📊 Ver Dashboard", use_container_width=True):
            go_to('dashboard')
    
    with col3:
        if st.button("📤 Upload Dados", use_container_width=True):
            go_to('upload')

# ==================== PAGE: PROJECTS ====================
elif st.session_state.page == 'projects':
    
    st.title("📂 Gestão de Projetos")
    
    tab1, tab2 = st.tabs(["📋 Lista de Projetos", "➕ Criar Novo"])
    
    with tab1:
        try:
            response = requests.get(f"{API_URL}/projects/", timeout=5)
            
            if response.status_code == 200:
                projects = response.json()
                
                if not projects:
                    st.markdown('''
                    <div class="empty-state">
                        <div class="empty-state-icon">📭</div>
                        <h3>Nenhum projeto cadastrado</h3>
                        <p>Crie seu primeiro projeto na aba "Criar Novo"</p>
                    </div>
                    ''', unsafe_allow_html=True)
                else:
                    for p in projects:
                        col1, col2 = st.columns([4, 1])
                        
                        with col1:
                            st.markdown(f'''
                            <div class="project-card">
                                <h3>📊 {p['name']}</h3>
                                <p style="color: #8B949E; margin: 0.5rem 0;">{p['description']}</p>
                                <p style="color: #8B949E; font-size: 0.875rem; margin-top: 0.75rem;">
                                    <span class="badge badge-info">{p['file_type'].upper()}</span>
                                    <span style="margin: 0 0.5rem;">•</span>
                                    <span>{p['update_frequency']}</span>
                                    <span style="margin: 0 0.5rem;">•</span>
                                    <span>{p['status'].upper()}</span>
                                </p>
                            </div>
                            ''', unsafe_allow_html=True)
                        
                        with col2:
                            st.write("")
                            st.write("")
                            st.write("")
                            if st.button("Abrir →", key=f"open_{p['id']}", use_container_width=True):
                                st.session_state.selected_project = p['id']
                                go_to('dashboard')
        except:
            st.error("❌ Erro ao conectar com API")
    
    with tab2:
        st.subheader("Criar Novo Projeto")
        
        with st.form("new_project"):
            name = st.text_input("Nome do Projeto *", placeholder="Ex: Análise de Vendas Q1 2024")
            description = st.text_area("Descrição", placeholder="Objetivo e contexto do projeto...")
            
            col1, col2 = st.columns(2)
            
            with col1:
                file_type = st.selectbox("Tipo de Arquivo", ["csv", "xlsx", "json"])
            
            with col2:
                freq = st.selectbox("Frequência", ["daily", "weekly", "monthly", "on_demand"])
            
            submitted = st.form_submit_button("🚀 Criar Projeto", use_container_width=True, type="primary")
            
            if submitted and name:
                try:
                    data = {
                        "name": name,
                        "description": description,
                        "file_type": file_type,
                        "update_frequency": freq,
                        "facts_to_extract": ["Análise geral dos dados"]
                    }
                    
                    r = requests.post(f"{API_URL}/projects/", json=data, timeout=10)
                    
                    if r.status_code == 201:
                        st.success("✅ Projeto criado com sucesso!")
                        st.balloons()
                        st.info("👉 Próximo passo: Fazer upload de dados")
                    else:
                        st.error(f"❌ {r.json().get('detail', 'Erro desconhecido')}")
                except Exception as e:
                    st.error(f"❌ Erro: {e}")

# ==================== PAGE: DASHBOARD ====================
elif st.session_state.page == 'dashboard':
    
    try:
        r = requests.get(f"{API_URL}/projects/", timeout=5)
        
        if r.status_code == 200:
            projects = r.json()
            
            if not projects:
                st.markdown('''
                <div class="empty-state">
                    <div class="empty-state-icon">📂</div>
                    <h3>Nenhum projeto disponível</h3>
                    <p>Crie seu primeiro projeto para começar</p>
                </div>
                ''', unsafe_allow_html=True)
                
                if st.button("➕ Criar Projeto", type="primary"):
                    go_to('projects')
            else:
                # Seletor de projeto
                opts = {p['name']: p['id'] for p in projects}
                
                default_idx = 0
                if st.session_state.selected_project:
                    for idx, (name, pid) in enumerate(opts.items()):
                        if pid == st.session_state.selected_project:
                            default_idx = idx
                            break
                
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    selected_name = st.selectbox(
                        "📂 Selecione o Projeto:",
                        list(opts.keys()),
                        index=default_idx,
                        key="project_selector"
                    )
                    pid = opts[selected_name]
                    st.session_state.selected_project = pid
                
                with col2:
                    if st.button("🔄 Atualizar", use_container_width=True):
                        st.rerun()
                
                # Info do projeto
                proj_r = requests.get(f"{API_URL}/projects/{pid}", timeout=5)
                if proj_r.status_code == 200:
                    proj = proj_r.json()
                    st.markdown(f"## 📊 {proj['name']}")
                    st.caption(proj['description'])
                
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                
                # KPIs
                stats_r = requests.get(f"{API_URL}/projects/{pid}/stats", timeout=5)
                
                if stats_r.status_code == 200:
                    stats = stats_r.json()
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.markdown(f'''
                        <div class="kpi-card">
                            <div class="kpi-label">UPLOADS</div>
                            <div class="kpi-value">{stats.get('total_uploads', 0)}</div>
                        </div>
                        ''', unsafe_allow_html=True)
                    
                    with col2:
                        st.markdown(f'''
                        <div class="kpi-card">
                            <div class="kpi-label">ANÁLISES IA</div>
                            <div class="kpi-value">{stats.get('total_analyses', 0)}</div>
                        </div>
                        ''', unsafe_allow_html=True)
                    
                    with col3:
                        st.markdown(f'''
                        <div class="kpi-card">
                            <div class="kpi-label">PLANOS</div>
                            <div class="kpi-value">{stats.get('total_action_plans', 0)}</div>
                        </div>
                        ''', unsafe_allow_html=True)
                    
                    with col4:
                        st.markdown(f'''
                        <div class="kpi-card">
                            <div class="kpi-label">PENDENTES</div>
                            <div class="kpi-value">{stats.get('pending_actions', 0)}</div>
                        </div>
                        ''', unsafe_allow_html=True)
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                    # Insights
                    st.subheader("💡 Últimos Insights")
                    
                    analyses_r = requests.get(f"{API_URL}/ai/project/{pid}/analyses", timeout=5)
                    
                    if analyses_r.status_code == 200:
                        analyses = analyses_r.json().get('analyses', [])
                        
                        if analyses:
                            latest = analyses[0]
                            detail_r = requests.get(f"{API_URL}/ai/analysis/{latest['id']}", timeout=5)
                            
                            if detail_r.status_code == 200:
                                analysis = detail_r.json()
                                insights = analysis.get('insights', [])
                                
                                if insights:
                                    for insight in insights[:5]:
                                        st.markdown(f'''
                                        <div class="insight-card">
                                            💡 {insight}
                                        </div>
                                        ''', unsafe_allow_html=True)
                                else:
                                    st.info("✓ Análise concluída mas sem insights específicos")
                        else:
                            st.markdown('''
                            <div class="empty-state">
                                <div class="empty-state-icon">🤖</div>
                                <p>Nenhuma análise de IA para este projeto ainda</p>
                                <p style="font-size: 0.875rem;">Faça upload e processamento com IA ativado</p>
                            </div>
                            ''', unsafe_allow_html=True)
    except Exception as e:
        st.error(f"❌ Erro: {e}")

# ==================== PAGE: UPLOAD ====================
elif st.session_state.page == 'upload':
    
    st.title("📤 Upload e Processamento")
    
    try:
        r = requests.get(f"{API_URL}/projects/", timeout=5)
        
        if r.status_code == 200:
            projects = r.json()
            
            if not projects:
                st.warning("⚠️ Crie um projeto primeiro!")
                if st.button("➕ Criar Projeto"):
                    go_to('projects')
            else:
                opts = {p['name']: p['id'] for p in projects}
                selected_name = st.selectbox("📂 Selecione o Projeto:", list(opts.keys()))
                project_id = opts[selected_name]
                
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                
                uploaded_file = st.file_uploader(
                    "📁 Escolha o arquivo",
                    type=['csv', 'xlsx', 'json'],
                    help="Arraste e solte ou clique para selecionar"
                )
                
                if uploaded_file:
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.success(f"✓ {uploaded_file.name} ({uploaded_file.size / 1024:.1f} KB)")
                    
                    with col2:
                        analyze_ai = st.checkbox("🤖 Analisar com IA", value=True)
                    
                    if st.button("🚀 Upload e Processar", type="primary", use_container_width=True):
                        with st.spinner("⏳ Processando..."):
                            try:
                                # Upload
                                files = {'file': (uploaded_file.name, uploaded_file, uploaded_file.type)}
                                data = {'project_id': project_id}
                                
                                upload_r = requests.post(f"{API_URL}/uploads/", files=files, data=data, timeout=60)
                                
                                if upload_r.status_code == 201:
                                    upload_id = upload_r.json()['id']
                                    st.success("✅ Upload concluído")
                                    
                                    # Processar
                                    proc_r = requests.post(
                                        f"{API_URL}/processing/upload/{upload_id}/process",
                                        timeout=300
                                    )
                                    
                                    if proc_r.status_code == 200:
                                        result = proc_r.json()
                                        processed_id = result['processed_id']
                                        
                                        st.success("✅ Processamento concluído")
                                        
                                        col1, col2, col3 = st.columns(3)
                                        with col1:
                                            st.metric("Linhas", result['results_summary']['processed_rows'])
                                        with col2:
                                            st.metric("Qualidade", f"{result['quality_score']:.0f}/100")
                                        with col3:
                                            st.metric("Fatos", result['facts_count'])
                                        
                                        # IA
                                        if analyze_ai:
                                            st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                                            with st.spinner("🤖 Analisando com IA..."):
                                                ai_r = requests.post(
                                                    f"{API_URL}/ai/analyze/{processed_id}?model=llama3.1:8b",
                                                    timeout=300
                                                )
                                                
                                                if ai_r.status_code == 200:
                                                    st.success("✅ Análise IA concluída!")
                                                    st.balloons()
                                                else:
                                                    st.warning("⚠️ Processamento OK, mas erro na análise IA")
                                        else:
                                            st.balloons()
                                    else:
                                        st.error("❌ Erro no processamento")
                                else:
                                    st.error("❌ Erro no upload")
                            except Exception as e:
                                st.error(f"❌ Erro: {e}")
    except Exception as e:
        st.error(f"❌ Erro: {e}")
