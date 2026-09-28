import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from src.data_loader import cargar_pedidos

st.set_page_config(page_title="Logística", layout="wide")
st.title("Análisis Logístico")

pedidos = cargar_pedidos()
pedidos_con_entrega = pedidos[pedidos["entrega_tardia"].notna()].copy()
pedidos_con_entrega["entrega_tardia"] = pedidos_con_entrega["entrega_tardia"].astype(bool)

# --- Filtro: mínimo de pedidos por estado ---
st.sidebar.header("Filtros")
min_pedidos = st.sidebar.slider(
    "Mínimo de pedidos por estado",
    min_value=0, max_value=1000, value=100, step=50,
    help="Excluye estados con muy pocos pedidos, cuyas tasas serían poco representativas.",
)

# --- KPIs globales ---
pedidos_validos = pedidos[pedidos["valor_flete"].notna()]
col1, col2, col3, col4 = st.columns(4)
col1.metric("Tasa de entregas tardías", f"{pedidos_con_entrega['entrega_tardia'].mean() * 100:.1f}%")
col2.metric("Tiempo promedio de entrega", f"{pedidos_con_entrega['tiempo_entrega_dias'].mean():.1f} días")
col3.metric("Flete promedio por pedido", f"R$ {pedidos_validos['valor_flete'].mean():,.2f}")
col4.metric("Flete / valor del pedido (mediana)", f"{(pedidos_validos['valor_flete'] / pedidos_validos['valor_productos']).median() * 100:.1f}%")

st.divider()

# --- Desempeño por estado ---
por_estado = pedidos_con_entrega.groupby("customer_state").agg(
    total_pedidos=("order_id", "count"),
    tasa_tardia=("entrega_tardia", "mean"),
    tiempo_promedio_dias=("tiempo_entrega_dias", "mean"),
)
por_estado = por_estado[por_estado["total_pedidos"] >= min_pedidos]
por_estado["tasa_tardia"] = por_estado["tasa_tardia"] * 100

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Tasa de entregas tardías por estado (%)")
    st.bar_chart(por_estado["tasa_tardia"].sort_values(ascending=False))

with col_b:
    st.subheader("Tiempo promedio de entrega por estado (días)")
    st.bar_chart(por_estado["tiempo_promedio_dias"].sort_values(ascending=False))

# --- Tabla detallada ---
st.subheader("Detalle por estado")
st.dataframe(
    por_estado.sort_values("tasa_tardia", ascending=False).round(1),
    use_container_width=True,
)