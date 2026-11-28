
import streamlit as st

st.set_page_config(
    page_title="OpenFactory BR",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 OpenFactory BR")
st.caption("Industrial Management Platform | v0.1")

st.header("Análise de Demanda e Capacidade")

st.sidebar.header("Parâmetros de Produção")

machines = st.sidebar.number_input(
    "Quantidade de máquinas", min_value=1, value=5
)

hours = st.sidebar.number_input(
    "Horas disponíveis por dia",
    min_value=1.0, max_value=24.0, value=8.0
)

days = st.sidebar.number_input(
    "Dias úteis por mês",
    min_value=1, max_value=31, value=22
)

rate = st.sidebar.number_input(
    "Peças por hora por máquina",
    min_value=0.1, value=10.0
)

efficiency = st.sidebar.slider(
    "Eficiência operacional (%)", 1, 100, 85
)

demand = st.sidebar.number_input(
    "Demanda mensal (peças)",
    min_value=0, value=8000
)

nominal = machines * hours * days * rate
capacity = nominal * efficiency / 100
occupation = demand / capacity * 100
balance = capacity - demand

col1, col2, col3 = st.columns(3)

col1.metric(
    "Capacidade nominal",
    f"{nominal:,.0f} peças"
)

col2.metric(
    "Capacidade efetiva",
    f"{capacity:,.0f} peças"
)

col3.metric(
    "Ocupação",
    f"{occupation:.1f}%"
)

st.subheader("Demanda x Capacidade")

st.bar_chart({
    "Peças": {
        "Demanda": demand,
        "Capacidade": capacity
    }
})

st.subheader("Diagnóstico Operacional")

if balance < 0:
    st.error(
        f"Déficit de capacidade: {-balance:,.0f} peças/mês"
    )
    st.write(
        "Avaliar aumento de eficiência, horas disponíveis "
        "ou recursos produtivos."
    )
elif balance == 0:
    st.warning("Capacidade totalmente comprometida.")
else:
    st.success(
        f"Capacidade excedente: {balance:,.0f} peças/mês"
    )

st.divider()

st.caption(
    "Modelo simplificado para máquinas equivalentes. "
    "OpenFactory BR | Open Source | MIT License"
)
