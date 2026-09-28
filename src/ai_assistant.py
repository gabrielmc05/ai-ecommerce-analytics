import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.analytics import (
    ventas_por_categoria, tasa_retraso_por_estado,
    relacion_retraso_calificacion, desempeno_vendedores,
)

load_dotenv()
_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

MODELO = "gemini-3.1-flash-lite"

SYSTEM_INSTRUCTION = """Eres un asistente de análisis de datos para un e-commerce brasileño (Olist).

Tu trabajo es responder preguntas sobre ventas, logística y satisfacción del cliente.

Reglas importantes:
- SIEMPRE usa las funciones disponibles para obtener datos reales antes de responder. NUNCA inventes cifras, porcentajes o nombres de categorías/estados/vendedores.
- Si una pregunta no se puede responder con las funciones disponibles, dilo claramente en vez de inventar una respuesta.
- Responde de forma clara y concisa, en español, interpretando los números para el usuario (no solo repitas el diccionario crudo).
"""

HERRAMIENTAS = [
    ventas_por_categoria, tasa_retraso_por_estado,
    relacion_retraso_calificacion, desempeno_vendedores,
]


def preguntar(pregunta: str):
    """Devuelve (respuesta_en_texto, lista_de_funciones_ejecutadas)."""
    response = _client.models.generate_content(
        model=MODELO,
        contents=pregunta,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=HERRAMIENTAS,
        ),
    )

    llamadas = []
    for content in (response.automatic_function_calling_history or []):
        for part in (content.parts or []):
            if getattr(part, "function_call", None):
                llamadas.append({
                    "funcion": part.function_call.name,
                    "argumentos": dict(part.function_call.args or {}),
                })
    return response.text, llamadas