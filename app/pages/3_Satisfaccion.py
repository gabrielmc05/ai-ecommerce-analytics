import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from src.data_loader import (
    cargar_pedidos, cargar_reviews_clean, cargar_reviews_ai,
    cargar_order_items, cargar_products_clean,
)

st.set_page_config(page_title="Satisfacción", layout="wide")
st.title("Satisfacción del Cliente")

pedidos = cargar_pedidos()
reviews = cargar_reviews_clean()
reviews_ai = cargar_reviews_ai()
order_items = cargar_order_items()
products_clean = cargar_products_clean()

# --- KPIs generales ---
col1, col2, col3 = st.columns(3)
col1.metric("Calificación promedio", f"{reviews['review_score'].mean():.2f} / 5")
col2.metric("Reseñas analizadas", f"{len(reviews):,}")
col3.metric("Reseñas con 1 estrella", f"{(reviews['review_score'] == 1).mean() * 100:.1f}%")

st.divider()

# --- Distribución de calificaciones ---
st.subheader("Distribución de calificaciones")
distribucion = reviews["review_score"].value_counts(normalize=True).sort_index() * 100
st.bar_chart(distribucion)

# --- Retraso vs calificación ---
st.subheader("Impacto de los retrasos en la calificación")
pedidos_review = pedidos[pedidos["entrega_tardia"].notna()][["order_id", "entrega_tardia"]].merge(
    reviews[["order_id", "review_score"]], on="order_id", how="inner"
)
pedidos_review["entrega_tardia"] = pedidos_review["entrega_tardia"].astype(bool)
comparacion = pedidos_review.groupby("entrega_tardia")["review_score"].mean()

col_a, col_b = st.columns(2)
col_a.metric("Calificación promedio: entrega a tiempo", f"{comparacion.get(False, float('nan')):.2f}")
col_b.metric("Calificación promedio: entrega tardía", f"{comparacion.get(True, float('nan')):.2f}")

# --- Categorías con menor satisfacción ---
st.subheader("Categorías con menor satisfacción")
min_reviews = st.sidebar.slider(
    "Mínimo de reseñas por categoría", min_value=10, max_value=500, value=100, step=10,
    help="Excluye categorías con pocas reseñas, cuyo promedio sería poco representativo.",
)

items_categoria = order_items[["order_id", "product_id"]].merge(
    products_clean[["product_id", "product_category_name_english"]], on="product_id", how="left"
).drop_duplicates(subset=["order_id", "product_category_name_english"])

categoria_reviews = items_categoria.merge(reviews[["order_id", "review_score"]], on="order_id", how="inner")
por_categoria = categoria_reviews.groupby("product_category_name_english").agg(
    total_reviews=("review_score", "count"),
    calificacion_promedio=("review_score", "mean"),
)
por_categoria = por_categoria[por_categoria["total_reviews"] >= min_reviews]
peores = por_categoria.sort_values("calificacion_promedio").head(10)

st.bar_chart(peores["calificacion_promedio"])
st.dataframe(peores.round(2), use_container_width=True)

st.divider()

# --- Análisis de reseñas con IA ---
st.header("Análisis de reseñas con IA")
st.caption(
    f"Clasificación con Gemini sobre una muestra de {len(reviews_ai)} reseñas con texto "
    "(limitada por la cuota del tier gratuito)."
)

col_c, col_d = st.columns(2)

with col_c:
    st.subheader("Sentimiento")
    st.bar_chart(reviews_ai["sentiment"].value_counts())

with col_d:
    st.subheader("Problemas detectados")
    issues = reviews_ai["issues"].str.split(", ").explode()
    issues = issues[issues != "none"]
    st.bar_chart(issues.value_counts())
    