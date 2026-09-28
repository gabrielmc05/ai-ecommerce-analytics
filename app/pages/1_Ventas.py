import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from src.data_loader import cargar_pedidos, cargar_order_items, cargar_products_clean

st.set_page_config(page_title="Ventas", layout="wide")
st.title("Análisis de Ventas")

pedidos = cargar_pedidos()
order_items = cargar_order_items()
products_clean = cargar_products_clean()

pedidos_validos = pedidos[pedidos["valor_productos"].notna()].copy()

# --- Filtro interactivo por rango de fechas ---
st.sidebar.header("Filtros")
fecha_min = pedidos_validos["order_purchase_timestamp"].min().date()
fecha_max = pedidos_validos["order_purchase_timestamp"].max().date()
rango_fechas = st.sidebar.date_input(
    "Rango de fechas de compra",
    value=(fecha_min, fecha_max),
    min_value=fecha_min,
    max_value=fecha_max,
)

if len(rango_fechas) == 2:
    inicio, fin = rango_fechas
    pedidos_validos = pedidos_validos[
        (pedidos_validos["order_purchase_timestamp"].dt.date >= inicio) &
        (pedidos_validos["order_purchase_timestamp"].dt.date <= fin)
    ]

# --- Evolución mensual ---
st.subheader("Evolución de ingresos por mes")
pedidos_validos["mes"] = pedidos_validos["order_purchase_timestamp"].dt.to_period("M").astype(str)
ingresos_por_mes = pedidos_validos.groupby("mes")["valor_productos"].sum()
st.line_chart(ingresos_por_mes)

# --- Top categorías ---
st.subheader("Top 10 categorías por ingresos")
items_con_categoria = order_items.merge(
    products_clean[["product_id", "product_category_name_english"]],
    on="product_id", how="left"
)

top_categorias = (
    items_con_categoria.groupby("product_category_name_english")["price"]
    .sum().sort_values(ascending=False).head(10)
)
st.bar_chart(top_categorias)

# --- Métodos de pago ---
st.subheader("Distribución de métodos de pago")
metodos_pago = pedidos_validos["metodos_pago"].str.split(", ").explode().value_counts()
st.bar_chart(metodos_pago)



