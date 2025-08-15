import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuração Inicial da Página ---
st.set_page_config(
    page_title="💼 Salários em Dados - Dashboard Interativo",
    page_icon="📊",
    layout="wide"
)

# --- Funções Auxiliares ---
@st.cache_data
def carregar_dados():
    """Carrega os dados do repositório e retorna um DataFrame."""
    url = "https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/refs/heads/main/dados-imersao-final.csv"
    return pd.read_csv(url)

def filtrar_dados(df, filtros):
    """Filtra o DataFrame com base nos parâmetros de filtro."""
    return df[
        (df['ano'].isin(filtros['anos'])) &
        (df['senioridade'].isin(filtros['senioridade'])) &
        (df['contrato'].isin(filtros['contrato'])) &
        (df['tamanho_empresa'].isin(filtros['tamanho_empresa']))
    ]

def kpi_card(col, label, value, prefix=""):
    """Cria um card de métrica (KPI)."""
    col.metric(label, f"{prefix}{value:,.0f}" if isinstance(value, (int, float)) else str(value))

# --- Carregamento de Dados ---
df = carregar_dados()

# --- Barra Lateral ---
st.sidebar.header("🔍 Filtros")
filtros = {
    "anos": st.sidebar.multiselect("Ano", sorted(df['ano'].unique()), default=sorted(df['ano'].unique())),
    "senioridade": st.sidebar.multiselect("Senioridade", sorted(df['senioridade'].unique()), default=sorted(df['senioridade'].unique())),
    "contrato": st.sidebar.multiselect("Tipo de Contrato", sorted(df['contrato'].unique()), default=sorted(df['contrato'].unique())),
    "tamanho_empresa": st.sidebar.multiselect("Tamanho da Empresa", sorted(df['tamanho_empresa'].unique()), default=sorted(df['tamanho_empresa'].unique())),
}

# --- Filtragem ---
df_filtrado = filtrar_dados(df, filtros)

# --- Título e Descrição ---
st.title("📈 Dashboard de Análise de Salários na Área de Dados")
st.markdown("Explore tendências salariais com filtros dinâmicos e visualizações interativas.")

# --- KPIs ---
st.subheader("📊 Métricas Gerais (Salário Anual em USD)")
col1, col2, col3, col4 = st.columns(4)

if not df_filtrado.empty:
    kpi_card(col1, "Salário médio", df_filtrado['usd'].mean(), prefix="$")
    kpi_card(col2, "Salário máximo", df_filtrado['usd'].max(), prefix="$")
    kpi_card(col3, "Total de registros", df_filtrado.shape[0])
    kpi_card(col4, "Cargo mais frequente", df_filtrado['cargo'].mode()[0])
else:
    st.warning("Nenhum dado encontrado com os filtros selecionados.")

st.markdown("---")

# --- Visualizações ---
st.subheader("📉 Análises Visuais")

col_graf1, col_graf2 = st.columns(2)

# Top 10 cargos por salário médio
with col_graf1:
    if not df_filtrado.empty:
        top_cargos = df_filtrado.groupby('cargo')['usd'].mean().nlargest(10).sort_values().reset_index()
        fig = px.bar(
            top_cargos,
            x='usd',
            y='cargo',
            orientation='h',
            title="Top 10 Cargos por Salário Médio",
            labels={'usd': 'Média salarial (USD)', 'cargo': ''}
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Nenhum dado para o gráfico de cargos.")

# Distribuição de salários
with col_graf2:
    if not df_filtrado.empty:
        fig = px.histogram(
            df_filtrado,
            x='usd',
            nbins=30,
            title="Distribuição de Salários Anuais",
            labels={'usd': 'Faixa Salarial (USD)'}
        )
        st.plotly_chart(fig, use_container_width=True)

col_graf3, col_graf4 = st.columns(2)

# Proporção de tipos de trabalho
with col_graf3:
    if not df_filtrado.empty:
        remoto_contagem = df_filtrado['remoto'].value_counts().reset_index()
        remoto_contagem.columns = ['Tipo de Trabalho', 'Quantidade']
        fig = px.pie(
            remoto_contagem,
            names='Tipo de Trabalho',
            values='Quantidade',
            hole=0.5,
            title="Proporção de Trabalho Remoto/Presencial"
        )
        st.plotly_chart(fig, use_container_width=True)

# Salário médio de Data Scientist por país
with col_graf4:
    if not df_filtrado.empty:
        df_ds = df_filtrado[df_filtrado['cargo'] == 'Data Scientist']
        media_pais = df_ds.groupby('residencia_iso3')['usd'].mean().reset_index()
        fig = px.choropleth(
            media_pais,
            locations='residencia_iso3',
            color='usd',
            color_continuous_scale='rdylgn',
            title="Salário Médio de Data Scientist por País"
        )
        st.plotly_chart(fig, use_container_width=True)

# --- Tabela de Dados ---
st.subheader("📜 Dados Detalhados")
st.dataframe(df_filtrado)