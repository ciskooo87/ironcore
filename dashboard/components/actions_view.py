"""
IronCore - Página de Plano de Ação
"""
import streamlit as st
import requests
import pandas as pd

def render_actions_page(project_id: int, api_url: str):
    """Renderiza página de plano de ação"""
    
    st.header("📋 Plano de Ação")
    
    # Buscar projeto para pegar as action plans
    try:
        # Por enquanto, vamos simular com a estrutura que temos
        st.info("🚧 Funcionalidade em desenvolvimento")
        st.write("Esta página mostrará:")
        st.write("- Lista de todas as ações do projeto")
        st.write("- Filtros por prioridade, status, categoria")
        st.write("- Progresso de cada ação")
        st.write("- Timeline de execução")
        st.write("- Atribuições de responsáveis")
        
        # Mock de dados para demonstração
        st.markdown("---")
        st.subheader("📊 Visão das Ações (Demo)")
        
        mock_actions = pd.DataFrame({
            'Ação': [
                'Revisão de Preços dos Produtos',
                'Análise Detalhada da Margem Bruta',
                'Implementação de Estratégia de Vendas',
                'Treinamento de Equipe Comercial',
                'Análise Competitiva'
            ],
            'Prioridade': ['Alta', 'Média', 'Alta', 'Média', 'Média'],
            'Status': ['Pendente', 'Pendente', 'Em Progresso', 'Pendente', 'Pendente'],
            'Prazo': ['2026-03-04', '2026-03-04', '2026-03-04', '2026-03-04', '2026-03-04'],
            'Progresso': [0, 0, 30, 0, 0]
        })
        
        # Filtros
        col1, col2 = st.columns(2)
        with col1:
            priority_filter = st.multiselect(
                "Filtrar por prioridade:",
                ['Alta', 'Média', 'Baixa'],
                default=['Alta', 'Média', 'Baixa']
            )
        
        with col2:
            status_filter = st.multiselect(
                "Filtrar por status:",
                ['Pendente', 'Em Progresso', 'Concluída'],
                default=['Pendente', 'Em Progresso']
            )
        
        # Aplicar filtros
        filtered_df = mock_actions[
            (mock_actions['Prioridade'].isin(priority_filter)) &
            (mock_actions['Status'].isin(status_filter))
        ]
        
        # Exibir ações
        for idx, row in filtered_df.iterrows():
            priority_class = {
                'Alta': 'high-priority',
                'Média': 'medium-priority',
                'Baixa': 'low-priority'
            }
            
            st.markdown(f'''
            <div class="action-card {priority_class.get(row['Prioridade'], '')}">
                <h4>{row['Ação']}</h4>
                <p><strong>Prioridade:</strong> {row['Prioridade']} | 
                   <strong>Status:</strong> {row['Status']} | 
                   <strong>Prazo:</strong> {row['Prazo']}</p>
                <p><strong>Progresso:</strong> {row['Progresso']}%</p>
            </div>
            ''', unsafe_allow_html=True)
            
            st.progress(row['Progresso'] / 100)
    
    except Exception as e:
        st.error(f"Erro: {e}")
