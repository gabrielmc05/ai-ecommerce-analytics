import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from src.ai_assistant import preguntar

st.set_page_config(page_title="Asistente IA", layout="wide")
st.title("AI Analytics Assistant")
st.caption(
    "Haz preguntas sobre ventas, logística y satisfacción. Este asistente no inventa cifras. "
    "Elige una función de análisis, Pandas calculará el resultado real y la IA lo explica."
)

with st.sidebar:
    st.header("Preguntas de ejemplo")
    st.markdown(
        "- ¿Qué categorías tienen más ventas?\n"
        "- ¿Qué estados presentan más retrasos?\n"
        "- ¿Existe relación entre retrasos y bajas calificaciones?\n"
        "- ¿Qué vendedores tienen peor desempeño logístico?"
    )

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for m in st.session_state.mensajes:
    with st.chat_message(m["rol"]):
        st.markdown(m["texto"])
        if m.get("llamadas"):
            with st.expander("Funciones de análisis ejecutadas"):
                st.json(m["llamadas"])

pregunta = st.chat_input("Escribe tu pregunta sobre los datos...")

if pregunta:
    st.session_state.mensajes.append({"rol": "user", "texto": pregunta})
    with st.chat_message("user"):
        st.markdown(pregunta)

    with st.chat_message("assistant"):
        with st.spinner("Analizando los datos..."):
            try:
                respuesta, llamadas = preguntar(pregunta)
            except Exception as e:
                respuesta = (
                    "No pude completar la consulta (posible límite de cuota de la API "
                    f"o error temporal). Detalle técnico: {type(e).__name__}"
                )
                llamadas = []
        st.markdown(respuesta)
        if llamadas:
            with st.expander("Funciones de análisis ejecutadas"):
                st.json(llamadas)

    st.session_state.mensajes.append(
        {"rol": "assistant", "texto": respuesta, "llamadas": llamadas}
    )