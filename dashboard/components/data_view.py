"""
IronCore - Página de Dados Brutos
"""
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

def render_data_page(project_id: int, api_url: str):
    """Renderiza página de dados brutos"""
    
    st.header("📈 Dados e Fatos Extraídos")
    
    try:
        # Buscar histórico de processamentos
        response = requests.get(f"{api_url}/processing/project/{project_id}/processed-history")
        
        if response.status_code == 200:
            data = response.json()
            history = data.get('history', [])
            
            if not history:
                st.info("📭 Nenhum dado processado encontrado")
                return
            
            # Seletor de processamento
            process_options = {
                f"Processamento {h['processed_id']} - {h['processed_at'][:10]} (Q: {h['quality_score']:.0f}%)": h['processed_id']
                for h in history
            }
            
            selected_name = st.selectbox(
                "Selecione um processamento:",
                options=list(process_options.keys())
            )
            selected_id = process_options[selected_name]
            
            # Buscar fatos extraídos
            facts_response = requests.get(f"{api_url}/processing/processed/{selected_id}/facts")
            
            if facts_response.status_code == 200:
                facts_data = facts_response.json()
                extracted = facts_data.get('extracted_facts', {})
                
                # Métricas
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Fatos Extraídos", len(extracted))
                
                with col2:
                    st.metric("Linhas Processadas", facts_data.get('row_count', 0))
                
                with col3:
                    quality = [h for h in history if h['processed_id'] == selected_id][0]['quality_score']
                    st.metric("Quality Score", f"{quality:.0f}%")
                
                st.markdown("---")
                
                # Fatos extraídos
                st.subheader("📊 Fatos Extraídos")
                
                for fact_name, fact_data in extracted.items():
                    with st.expander(f"📌 {fact_name}"):
                        if isinstance(fact_data, dict):
                            fact_type = fact_data.get('type', 'unknown')
                            value = fact_data.get('value')
                            
                            col1, col2 = st.columns([1, 3])
                            
                            with col1:
                                st.write(f"**Tipo:** {fact_type}")
                                if 'unit' in fact_data:
                                    st.write(f"**Unidade:** {fact_data['unit']}")
                            
                            with col2:
                                if isinstance(value, dict):
                                    # Criar DataFrame para visualização
                                    df = pd.DataFrame(list(value.items()), columns=['Item', 'Valor'])
                                    
                                    # Mostrar top 10
                                    st.dataframe(df.head(10), use_container_width=True)
                                    
                                    # Gráfico se for ranking ou distribuição
                                    if fact_type in ['ranking', 'distribution', 'aggregated_sum']:
                                        fig = px.bar(
                                            df.head(10),
                                            x='Item',
                                            y='Valor',
                                            title=fact_name
                                        )
                                        st.plotly_chart(fig, use_container_width=True)
                                
                                elif isinstance(value, (int, float)):
                                    st.metric("Valor", f"{value:,.2f}")
                                
                                else:
                                    st.write(value)
                
                # Botão de download
                st.markdown("---")
                if st.button("⬇️ Download Dados Processados"):
                    st.info("Funcionalidade de download será implementada em breve")
        
        else:
            st.error("Erro ao carregar dados")
    
    except Exception as e:
        st.error(f"Erro: {e}")
