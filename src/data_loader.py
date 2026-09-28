import pandas as pd
import streamlit as st

@st.cache_data
def cargar_pedidos() -> pd.DataFrame:
    return pd.read_csv(
        "data/processed/pedidos_completo.csv",
        parse_dates=[
            "order_purchase_timestamp", "order_approved_at",
            "order_delivered_carrier_date", "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    )

@st.cache_data
def cargar_products_clean() -> pd.DataFrame:
    return pd.read_csv("data/processed/products_clean.csv")

@st.cache_data
def cargar_reviews_clean() -> pd.DataFrame:
    return pd.read_csv("data/processed/reviews_clean.csv")

@st.cache_data
def cargar_reviews_ai() -> pd.DataFrame:
    return pd.read_csv("data/processed/reviews_ai_analysis.csv")

@st.cache_data
def cargar_order_items() -> pd.DataFrame:
    return pd.read_csv("data/raw/olist_order_items_dataset.csv")

