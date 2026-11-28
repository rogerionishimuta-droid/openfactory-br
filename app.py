import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

st.set_page_config(
    page_title="OpenFactory BR",
    page_icon="🏭",
    layout="wide"
)

lang = st.sidebar.selectbox(
    "Idioma / Language",
    ["Português", "English"]
)

def tr(pt, en):
    return pt if lang == "Português" else en

def fmt(n, decimals=0):
    s = f"{n:,.{decimals}f}"
    if lang == "Português":
        return s.replace(",", "_").replace(".", ",").replace("_", ".")
    return s

st.title("🏭 OpenFactory BR")
st.caption("Industrial Intelligence Platform | v0.2")

pages = [
    tr("Dashboard Executivo", "Executive Dashboard"),
    tr("Capacidade Produtiva", "Production Capacity"),
    tr("Controle de Produção", "Production Control"),
    tr("Calculadora OEE", "OEE Calculator"),
    tr("Gestão de Estoques", "Inventory Management"),
    tr("Simulação de Cenários", "Scenario Simulation"),
    tr("Relatórios", "Reports")
]

menu = st.sidebar.radio(
    tr("Módulos", "Modules"), pages
)

st.sidebar.divider()
st.sidebar.caption(
    tr("Dados iniciais fictícios", "Initial sample data")
)

if "lines" not in st.session_state:
    st.session_state.lines = pd.DataFrame({
        "Line": ["L1", "L2", "L3"],
        "Machines": [5, 5, 5],
        "Hours": [8.0, 8.0, 8.0],
        "Days": [22, 22, 22],
        "Rate": [10.0, 10.0, 10.0],
        "Efficiency": [85.0, 90.0, 95.0],
        "Demand": [8000, 9000, 7000]
    })

if "production" not in st.session_state:
    st.session_state.production = pd.DataFrame({
        "Line": ["L1", "L2", "L3"],
        "Planned": [8000, 9000, 7000],
        "Actual": [7500, 8100, 7000]
    })

if "inventory" not in st.session_state:
    st.session_state.inventory = pd.DataFrame({
        "SKU": ["A001", "A002", "A003", "A004"],
        "Stock": [1000, 500, 200, 100],
        "UnitCost": [25.0, 15.0, 10.0, 5.0],
        "MonthlyUse": [400, 200, 100, 50]
    })

def capacity():
    df = st.session_state.lines.copy()
    df["Nominal"] = (
        df["Machines"] * df["Hours"] *
        df["Days"] * df["Rate"]
    )
    df["Capacity"] = (
        df["Nominal"] * df["Efficiency"] / 100
    )
    df["Balance"] = df["Capacity"] - df["Demand"]
    df["Load"] = (
        df["Demand"] /
        df["Capacity"].replace(0, float("nan")) * 100
    )
    return df

def production():
    df = st.session_state.production.copy()
    df["Variance"] = df["Actual"] - df["Planned"]
    df["Achievement"] = (
        df["Actual"] /
        df["Planned"].replace(0, float("nan")) * 100
    )
    return df

def inventory():
    df = st.session_state.inventory.copy()
    df["Value"] = df["Stock"] * df["UnitCost"]
    df["AnnualUseValue"] = (
        df["MonthlyUse"] * df["UnitCost"] * 12
    )
    df["CoverageDays"] = (
        df["Stock"] /
        df["MonthlyUse"].replace(0, float("nan")) * 30
    )
    df = df.sort_values(
        "AnnualUseValue", ascending=False
    )
    total = df["AnnualUseValue"].sum()
    if total > 0:
        share = df["AnnualUseValue"] / total
        previous = share.cumsum() - share
        df["ABC"] = previous.apply(
            lambda x: "A" if x < 0.8 else
            ("B" if x < 0.95 else "C")
        )
    else:
        df["ABC"] = "-"
    return df

def number_column(label, maximum=None):
    return st.column_config.NumberColumn(
        label, min_value=0,
        max_value=maximum, required=True
    )

def labels(df):
    names = {
        "Line": "Linha",
        "Machines": "Máquinas",
        "Hours": "Horas/dia",
        "Days": "Dias úteis",
        "Rate": "Peças/hora",
        "Efficiency": "Eficiência (%)",
        "Demand": "Demanda",
        "Nominal": "Capacidade nominal",
        "Capacity": "Capacidade efetiva",
        "Balance": "Saldo",
        "Load": "Ocupação (%)",
        "Planned": "Planejado",
        "Actual": "Realizado",
        "Variance": "Desvio",
        "Achievement": "Atingimento (%)",
        "Stock": "Estoque",
        "UnitCost": "Custo unitário",
        "MonthlyUse": "Consumo mensal",
        "Value": "Valor em estoque",
        "AnnualUseValue": "Consumo anual em valor",
        "CoverageDays": "Cobertura em dias"
    }
    return df.rename(columns=names) if lang == "Português" else df

if menu == pages[0]:
    st.header(pages[0])
    df = capacity()
    cap = df["Capacity"].sum()
    dem = df["Demand"].sum()
    load = dem / cap * 100 if cap > 0 else None

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(tr("Capacidade", "Capacity"), fmt(cap))
    c2.metric(tr("Demanda", "Demand"), fmt(dem))
    c3.metric(
        tr("Ocupação", "Load"),
        fmt(load, 1) + "%" if load is not None else "N/A"
    )
    c4.metric(tr("Saldo", "Balance"), fmt(cap-dem))

    st.subheader(
        tr("Demanda x Capacidade", "Demand vs Capacity")
    )

    chart = px.bar(
        df, x="Line",
        y=["Demand", "Capacity"],
        barmode="group",
        labels={
            "Line": tr("Linha", "Line"),
            "value": tr("Peças/mês", "Units/month"),
            "variable": tr("Indicador", "Metric")
        }
    )
    st.plotly_chart(chart, use_container_width=True)

    overloaded = df[df["Balance"] < 0]
    if not overloaded.empty:
        st.warning(
            tr("Linhas com sobrecarga: ",
               "Overloaded lines: ") +
            ", ".join(overloaded["Line"])
        )
    else:
        st.success(
            tr("Capacidade suficiente por linha.",
               "Sufficient capacity per line.")
        )

    st.dataframe(labels(df), hide_index=True)

elif menu == pages[1]:
    st.header(pages[1])
    st.info(
        tr("Edite os parâmetros de cada linha.",
           "Edit the parameters for each line.")
    )

    edited = st.data_editor(
        st.session_state.lines,
        num_rows="dynamic",
        hide_index=True,
        column_config={
            "Line": st.column_config.TextColumn(
                tr("Linha", "Line"), required=True
            ),
            "Machines": number_column(tr("Máquinas", "Machines")),
            "Hours": number_column(tr("Horas/dia", "Hours/day"), 24),
            "Days": number_column(tr("Dias úteis", "Days"), 31),
            "Rate": number_column(tr("Peças/hora", "Units/hour")),
            "Efficiency": number_column(tr("Eficiência %", "Efficiency %"), 100),
            "Demand": number_column(tr("Demanda", "Demand"))
        },
        key="capacity_editor"
    )

    if st.button(tr("Aplicar alterações", "Apply changes")):
        if edited.isna().any().any() or edited["Line"].duplicated().any():
            st.error(tr("Verifique os dados e nomes das linhas.", "Check data and line names."))
        else:
            st.session_state.lines = edited.copy()
            st.success(tr("Dados atualizados.", "Data updated."))

    st.dataframe(labels(capacity()), hide_index=True)

elif menu == pages[2]:
    st.header(pages[2])

    edited = st.data_editor(
        st.session_state.production,
        num_rows="dynamic",
        hide_index=True,
        column_config={
            "Line": st.column_config.TextColumn(
                tr("Linha", "Line"), required=True
            ),
            "Planned": number_column(tr("Planejado", "Planned")),
            "Actual": number_column(tr("Realizado", "Actual"))
        },
        key="production_editor"
    )

    if st.button(tr("Aplicar alterações", "Apply changes")):
        if edited.isna().any().any():
            st.error(tr("Preencha todos os campos.", "Complete all fields."))
        else:
            st.session_state.production = edited.copy()

    df = production()
    planned = df["Planned"].sum()
    actual = df["Actual"].sum()
    achievement = actual / planned * 100 if planned > 0 else None

    c1, c2, c3 = st.columns(3)
    c1.metric(tr("Planejado", "Planned"), fmt(planned))
    c2.metric(tr("Realizado", "Actual"), fmt(actual))
    c3.metric(
        tr("Atingimento", "Achievement"),
        fmt(achievement, 1) + "%" if achievement is not None else "N/A"
    )

    st.plotly_chart(
        px.bar(df, x="Line", y=["Planned", "Actual"],
               barmode="group"),
        use_container_width=True
    )
    st.dataframe(labels(df), hide_index=True)

elif menu == pages[3]:
    st.header(pages[3])

    availability = st.slider(
        tr("Disponibilidade (%)", "Availability (%)"),
        0, 100, 90
    )
    performance = st.slider(
        tr("Performance (%)", "Performance (%)"),
        0, 100, 95
    )
    quality = st.slider(
        tr("Qualidade (%)", "Quality (%)"),
        0, 100, 99
    )

    oee = availability * performance * quality / 10000

    st.metric("OEE", fmt(oee, 2) + "%")
    st.progress(oee / 100)

    st.session_state.oee = pd.DataFrame({
        "Availability": [availability],
        "Performance": [performance],
        "Quality": [quality],
        "OEE": [oee]
    })

    st.caption("OEE = Availability × Performance × Quality")

elif menu == pages[4]:
    st.header(pages[4])

    edited = st.data_editor(
        st.session_state.inventory,
        num_rows="dynamic",
        hide_index=True,
        column_config={
            "SKU": st.column_config.TextColumn(
                "SKU", required=True
            ),
            "Stock": number_column(tr("Estoque", "Stock")),
            "UnitCost": number_column(tr("Custo unitário", "Unit cost")),
            "MonthlyUse": number_column(tr("Consumo mensal", "Monthly use"))
        },
        key="inventory_editor"
    )

    if st.button(tr("Aplicar alterações", "Apply changes")):
        if edited.isna().any().any() or edited["SKU"].duplicated().any():
            st.error(tr("Verifique os dados e SKUs.", "Check data and SKUs."))
        else:
            st.session_state.inventory = edited.copy()

    df = inventory()
    st.metric(
        tr("Capital imobilizado", "Inventory value"),
        "R$ " + fmt(df["Value"].sum(), 2)
    )

    st.subheader(tr("Curva ABC", "ABC Analysis"))

    st.plotly_chart(
        px.bar(df, x="SKU", y="AnnualUseValue", color="ABC"),
        use_container_width=True
    )

    st.dataframe(labels(df), hide_index=True)
    st.caption(
        tr("ABC por valor de consumo anual. Cobertura baseada em meses de 30 dias.",
           "ABC based on annual consumption value. Coverage uses 30-day months.")
    )

elif menu == pages[5]:
    st.header(pages[5])

    demand_change = st.slider(
        tr("Variação da demanda (%)", "Demand change (%)"),
        -50, 100, 10
    )

    efficiency_change = st.slider(
        tr("Variação da eficiência (p.p.)", "Efficiency change (pp)"),
        -30, 30, 5
    )

    df = capacity()
    df["ScenarioDemand"] = df["Demand"] * (1 + demand_change/100)
    df["ScenarioEfficiency"] = (
        df["Efficiency"] + efficiency_change
    ).clip(0, 100)
    df["ScenarioCapacity"] = (
        df["Nominal"] * df["ScenarioEfficiency"] / 100
    )
    df["ScenarioBalance"] = (
        df["ScenarioCapacity"] - df["ScenarioDemand"]
    )

    cap = df["ScenarioCapacity"].sum()
    dem = df["ScenarioDemand"].sum()

    c1, c2, c3 = st.columns(3)
    c1.metric(tr("Nova capacidade", "New capacity"), fmt(cap))
    c2.metric(tr("Nova demanda", "New demand"), fmt(dem))
    c3.metric(tr("Novo saldo", "New balance"), fmt(cap-dem))

    st.plotly_chart(
        px.bar(
            df, x="Line",
            y=["ScenarioDemand", "ScenarioCapacity"],
            barmode="group"
        ),
        use_container_width=True
    )

    st.dataframe(df, hide_index=True)
    st.session_state.scenario = df

elif menu == pages[6]:
    st.header(pages[6])

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        labels(capacity()).to_excel(
            writer, sheet_name="Capacity", index=False
        )
        labels(production()).to_excel(
            writer, sheet_name="Production", index=False
        )
        labels(inventory()).to_excel(
            writer, sheet_name="Inventory", index=False
        )
        if "oee" in st.session_state:
            st.session_state.oee.to_excel(
                writer, sheet_name="OEE", index=False
            )
        if "scenario" in st.session_state:
            st.session_state.scenario.to_excel(
                writer, sheet_name="Scenario", index=False
            )

    st.download_button(
        tr("Baixar relatório Excel", "Download Excel report"),
        data=output.getvalue(),
        file_name="OpenFactory_BR_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

st.divider()
st.caption(
    "OpenFactory BR | v0.2 | Open Source | MIT License"
)
st.caption(
    tr("Protótipo demonstrativo. Dados mantidos durante a sessão.",
       "Demonstration prototype. Data retained during the session.")
)
