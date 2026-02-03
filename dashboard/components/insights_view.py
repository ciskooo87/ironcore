"""
IronCore - Página de Insights IA
"""
import streamlit as st
import requests
from datetime import datetime

def render_insights_page(project_id: int, api_url: str):
    """Renderiza página de insights de IA"""
    
    st.header("💡 Insights Gerados por IA")
    
    # Buscar análises do projeto
    try:
        response = requests.get(f"{api_url}/ai/project/{project_id}/analyses")
        
        if response.status_code == 200:
            data = response.json()
            analyses = data.get('analyses', [])
            
            if not analyses:
                st.info("📭 Nenhuma análise de IA encontrada ainda.")
                st.write("Execute uma análise de IA para visualizar insights aqui.")
                return
            
            # Seletor de análise
            analysis_options = {
                f"Análise {a['id']} - {a['analyzed_at'][:10]}": a['id'] 
                for a in analyses
            }
            
            selected_analysis_name = st.selectbox(
                "Selecione uma análise:",
                options=list(analysis_options.keys())
            )
            selected_analysis_id = analysis_options[selected_analysis_name]
            
            # Buscar detalhes da análise
            detail_response = requests.get(f"{api_url}/ai/analysis/{selected_analysis_id}")
            
            if detail_response.status_code == 200:
                analysis = detail_response.json()
                
                # Métricas da análise
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Insights", len(analysis.get('insights', [])))
                
                with col2:
                    confidence = analysis.get('confidence_score', 0) * 100
                    st.metric("Confiança", f"{confidence:.0f}%")
                
                with col3:
                    st.metric("Oportunidades", len(analysis.get('opportunities', [])))
                
                st.markdown("---")
                
                # Análise completa
                st.subheader("📄 Análise Completa")
                with st.expander("Ver análise completa", expanded=True):
                    st.markdown(analysis.get('ai_analysis', 'N/A'))
                
                st.markdown("---")
                
                # Insights
                insights = analysis.get('insights', [])
                if insights:
                    st.subheader("💡 Principais Insights")
                    for i, insight in enumerate(insights, 1):
                        st.markdown(f'''
                        <div class="insight-box">
                            <strong>{i}.</strong> {insight}
                        </div>
                        ''', unsafe_allow_html=True)
                
                # Oportunidades
                opportunities = analysis.get('opportunities', [])
                if opportunities:
                    st.markdown("---")
                    st.subheader("🎯 Oportunidades Identificadas")
                    for i, opp in enumerate(opportunities, 1):
                        st.markdown(f"**{i}.** {opp}")
                
                # Botão para gerar plano de ação
                st.markdown("---")
                if st.button("🚀 Gerar Plano de Ação com IA", type="primary"):
                    with st.spinner("Gerando plano de ação..."):
                        plan_response = requests.post(
                            f"{api_url}/ai/generate-action-plan/{selected_analysis_id}"
                        )
                        
                        if plan_response.status_code == 200:
                            result = plan_response.json()
                            st.success(f"✅ {result['total_actions']} ações geradas com sucesso!")
                            st.balloons()
                        else:
                            st.error("Erro ao gerar plano de ação")
            
        else:
            st.error("Erro ao carregar análises")
    
    except Exception as e:
        st.error(f"Erro ao conectar com a API: {e}")
