import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data_loader import cargar_pedidos

st.set_page_config(page_title="E-commerce Analytics", layout="wide")

st.title("AI-Powered E-commerce Analytics Assistant")
st.markdown("Dashboard de análisis de ventas, logística y satisfacción — dataset Olist (Brasil)")

pedidos = cargar_pedidos()
pedidos_validos = pedidos[pedidos["valor_productos"].notna()]
pedidos_con_entrega = pedidos[pedidos["entrega_tardia"].notna()]

col1, col2, col3, col4 = st.columns(4)

col1.metric("Pedidos totales", f"{len(pedidos_validos):,}")
col2.metric("Ingresos totales", f"R$ {pedidos_validos['valor_productos'].sum():,.0f}")
col3.metric("Ticket promedio", f"R$ {pedidos_validos['valor_productos'].mean():,.2f}")
col4.metric(
    "Tasa de entregas tardías",
    f"{pedidos_con_entrega['entrega_tardia'].mean() * 100:.1f}%"
)

st.divider()
st.markdown("Usa el menú de la izquierda para explorar **Ventas**, **Logística**, **Satisfacción** y el **Asistente de IA**.")