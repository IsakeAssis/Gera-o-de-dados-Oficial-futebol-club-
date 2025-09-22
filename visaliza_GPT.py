# visualizador_pix.py
import json
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# =========================================
# CARREGAR DADOS
# =========================================
with open("TesteParaVariancia.json", "r", encoding="utf-8") as f:
    dados = json.load(f)

contas_df = pd.DataFrame(dados["contas_bancarias"])
trans_df = pd.DataFrame(dados["historico_pix"])

# Converter data para datetime
trans_df["data_operacao"] = pd.to_datetime(trans_df["data_operacao"])

# =========================================
# INTERFACE STREAMLIT
# =========================================
st.set_page_config(page_title="Analisador de Transações PIX", layout="wide")

st.title("📊 Analisador de Transações PIX")
st.markdown("Selecione uma conta para visualizar o comportamento transacional.")

# Lista de contas para selecionar
conta_escolhida = st.selectbox(
    "Escolha uma conta",
    contas_df["id_conta"]
)

# Filtrar transações dessa conta
trans_conta = trans_df[trans_df["id_conta"] == conta_escolhida].copy()
conta_info = contas_df[contas_df["id_conta"] == conta_escolhida].iloc[0]

# =========================================
# INFORMAÇÕES GERAIS
# =========================================
st.subheader("📌 Informações da Conta")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("👤 Titular", conta_info['nome_titular'])
    st.metric("🏦 Banco", conta_info['banco'])
with col2:
    st.metric("📍 Localização", conta_info['localizacao'])
    st.metric("💳 Canal Preferido", conta_info['canal_preferido'])
with col3:
    st.metric("💰 Saldo Inicial", f"R$ {conta_info['saldo_inicial']:.2f}")
    st.metric("🕒 Horários Pref.", ", ".join(map(str, conta_info['horarios_preferidos'])))


# =========================================
# ESTATÍSTICAS GERAIS
# =========================================
st.subheader("📈 Estatísticas da Conta")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Nº Transações", len(trans_conta))
with col2:
    st.metric("Valor Médio", f"R$ {trans_conta['valor'].mean():.2f}")
with col3:
    st.metric("Máximo Valor", f"R$ {trans_conta['valor'].max():.2f}")

# =========================================
# GRÁFICOS DE ANÁLISE
# =========================================
st.subheader("📊 Visualizações")

colA, colB = st.columns(2)

# Gráfico 1: Série temporal com anomalias
with colA:
    fig1, ax1 = plt.subplots(figsize=(5, 3))
    normal = trans_conta[~trans_conta["flag_suspeita"]]
    anomalias = trans_conta[trans_conta["flag_suspeita"]]

    ax1.plot(normal["data_operacao"], normal["valor"], 'o', alpha=0.5, label="Normal")
    ax1.plot(anomalias["data_operacao"], anomalias["valor"], 'ro', label="Suspeita", markersize=6)
    ax1.set_title("Série Temporal")
    ax1.set_xlabel("Data")
    ax1.set_ylabel("Valor (R$)")
    ax1.legend()
    st.pyplot(fig1)

# Gráfico 2: Histograma de valores
with colB:
    fig2, ax2 = plt.subplots(figsize=(5, 3))
    ax2.hist(trans_conta["valor"], bins=20, alpha=0.7, color="blue")
    ax2.set_title("Distribuição dos Valores")
    ax2.set_xlabel("Valor (R$)")
    ax2.set_ylabel("Frequência")
    st.pyplot(fig2)

colC, colD = st.columns(2)

# Gráfico 3: Horários das transações
with colC:
    trans_conta["hora"] = trans_conta["data_operacao"].dt.hour
    fig3, ax3 = plt.subplots(figsize=(5, 3))
    ax3.hist(trans_conta["hora"], bins=24, alpha=0.7, color="green", rwidth=0.8)
    ax3.set_xticks(range(24))
    ax3.set_title("Horários das Transações")
    ax3.set_xlabel("Hora do Dia")
    ax3.set_ylabel("Nº Transações")
    st.pyplot(fig3)

# Gráfico 4: Locais de origem
with colD:
    fig4, ax4 = plt.subplots(figsize=(5, 3))
    trans_conta["local_origem"].value_counts().head(10).plot(kind="bar", ax=ax4, color="orange")
    ax4.set_title("Locais Mais Usados")
    ax4.set_ylabel("Nº Transações")
    st.pyplot(fig4)

# Gráfico 5: Canais usados
st.subheader("📡 Canais Utilizados")
fig5, ax5 = plt.subplots(figsize=(5, 3))
trans_conta["canal"].value_counts().plot(kind="pie", autopct='%1.1f%%', ax=ax5, colors=["#4CAF50", "#2196F3"])
ax5.set_ylabel("")
ax5.set_title("Distribuição de Canais")
st.pyplot(fig5)



# Tira flag suspeitas, pos vamaos implementar as transações fraudulentas uma a uma, para garantir a eficiencia da LLM 
# =========================================
# TABELA DE TRANSAÇÕES SUSPEITAS
# =========================================
st.subheader("⚠️ Transações Suspeitas")
st.dataframe(anomalias.sort_values("data_operacao"))
