# AI-Powered E-commerce Analytics Assistant

Este es un Dashboard de análisis de comercio electrónico y logística con datos obtenidos del dataset público
de Olist (Brasil). Esta solución integra **IA generativa como parte funcional del producto**, clasifica reseñas
de clientes en datos estructurados y permite hacer preguntas en lenguaje natural acerca de estos datos. Este modelo NO inventa cifras.


## ¿Qué problema resuelve?

Los equipos de operaciones de este tipo de empresas manejan grandes volúmenes de datos de pedidos, entregas y satisfacción, pero convertirlos en decisiones para el negocio es algo difícil. En este proyecto se tratan de responder preguntas como:

- ¿Qué regiones presentan más retrasos de entrega?
- ¿Qué categorías y vendedores generan más ingresos, y cuáles tienen peor desempeño logístico?
- ¿Cómo afectan los retrasos a la satisfacción del cliente?
- ¿Qué problemas mencionan los clientes en sus reseñas?

## Hallazgos principales

| Área | Resultado |
|---|---|
| Ventas | 98,666 pedidos válidos, R$ 13.59 M en ingresos, ticket promedio R$ 137.75 |
| Logística | 8.11% de entregas tardías, tiempo promedio de entrega de 12.1 días |
| Geografía | Los estados con mayor tasa de retraso (AL, MA, PI, CE, SE) están en el Norte/Nordeste, lejos del hub logístico del Sudeste |
| Satisfacción | Calificación promedio de 4.09/5. Pedidos a tiempo: 4.29 · pedidos tardíos: 2.57 |
| IA sobre reseñas | 97% de coincidencia entre el sentimiento predicho por el LLM y la polaridad del `review_score` (muestra de 300 reseñas) |

El hallazgo más importante en mi opinión: **un retraso en la entrega reduce la calificación promedio en casi 1.7 puntos**, por lo que la logística tiene un impacto directo y medible en la satisfacción de los compradores.

## Arquitectura

La capa de IA NO es la fuente de las métricas: los números siempre los calcula Pandas.

```
Dataset Olist (CSV)
      ↓
Limpieza y modelado (Pandas)  →  data/processed/
      ↓
Capa de análisis (src/analytics.py)  →  Dashboard Streamlit (KPIs, gráficos, filtros)

Reseñas de clientes
      ↓
Gemini (salida estructurada con esquema Pydantic)
      ↓
sentiment / issues / severity  →  data/processed/reviews_ai_analysis.csv

Pregunta del usuario (lenguaje natural)
      ↓
Gemini elige una función de análisis (function calling)
      ↓
Python/Pandas calcula el resultado real
      ↓
Gemini explica el resultado en lenguaje natural
```

## Stack tecnológico

Python · Pandas · NumPy · Matplotlib · Plotly · Jupyter · Streamlit · Google Gemini API (`google-genai`) · Pydantic · Tenacity · Git/GitHub

## Estructura del repo

```
ai-ecommerce-analytics/
├── app/
│   ├── Home.py                  # Página principal con KPIs
│   └── pages/
│       ├── 1_Ventas.py
│       ├── 2_Logistica.py
│       ├── 3_Satisfaccion.py
│       └── 4_Asistente_IA.py
├── src/
│   ├── data_loader.py           # Carga de datos con caché (st.cache_data)
│   ├── analytics.py             # Funciones de análisis que el asistente puede invocar
│   └── ai_assistant.py          # Cliente de Gemini + function calling
├── notebook/
│   ├── 01_exploracion_datos.ipynb   # Exploración, limpieza y modelado
│   ├── 02_analisis_kpis.ipynb       # KPIs de ventas, logística y satisfacción
│   ├── 03_ai_reviews.ipynb          # Clasificación de reseñas con IA
│   └── 04_ai_assistant.ipynb        # Prototipo del asistente
├── data/
│   ├── raw/                     # CSV originales de Olist (no versionados)
│   └── processed/               # Datos limpios generados (no versionados)
├── .env.example
├── requirements.txt
└── README.md
```

## Cómo reproducir el proyecto

### 1. Clonar e instalar

```powershell
git clone https://github.com/gabrielmc05/ai-ecommerce-analytics.git
cd ai-ecommerce-analytics
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Desarrollado con Python 3.14.7. En macOS/Linux, la activación es `source .venv/bin/activate`.

### 2. Descargar el dataset

Los datos no se incluyen en el repositorio por su tamaño. Se puede descargar el [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) desde Kaggle y coloca los 9 archivos CSV en `data/raw/`:

```
olist_customers_dataset.csv
olist_geolocation_dataset.csv
olist_order_items_dataset.csv
olist_order_payments_dataset.csv
olist_order_reviews_dataset.csv
olist_orders_dataset.csv
olist_products_dataset.csv
olist_sellers_dataset.csv
product_category_name_translation.csv
```

### 3. Configurar la API key de Gemini

Se puede obtener clave gratuita en [Google AI Studio](https://aistudio.google.com/apikey), copia `.env.example` como `.env` y pega tu clave:

```
GEMINI_API_KEY=tu_clave_aqui
```

El archivo `.env` está en `.gitignore` y nunca debe subirse al repositorio.

### 4. Generar los datos procesados

Así se ejecutan los notebooks en orden desde la carpeta `notebook/`:

1. `01_exploracion_datos.ipynb`: limpia los datos y genera `pedidos_completo.csv`, `products_clean.csv`, `reviews_clean.csv` y `geolocation_clean.csv` en `data/processed/`.
2. `02_analisis_kpis.ipynb`: KPIs de negocio (no genera archivos que use la app).
3. `03_ai_reviews.ipynb`: clasifica una muestra de 300 reseñas con Gemini y genera `reviews_ai_analysis.csv`. Con el tier gratuito (15 solicitudes por minuto) tarda cerca de 40 minutos.

La app requiere los archivos de los pasos 1 y 3.

### 5. Lanzar el dashboard

Desde la **raíz del proyecto**:

```powershell
streamlit run app/Home.py
```

## Decisiones de limpieza y modelado

- **Reseñas duplicadas:** `review_id` no es único (una misma reseña puede estar asociada a varios pedidos de una compra dividida, y algunos pedidos tienen más de una reseña). Se conservó la más reciente por `order_id`, pasando de 99,224 a 98,673 filas.
- **Geolocalización:** la tabla tiene ~1 M de filas con muchas repeticiones por código postal. Se agregó a una fila por prefijo postal (promedio de latitud/longitud).
- **Productos sin categoría:** 610 productos (1.42% de las líneas de pedido) se imputan como `unknown` en lugar de eliminarse, para no perder ventas reales.
- **Categorías sin traducción:** 2 categorías (13 productos) conservaron su nombre original en portugués.
- **Entregas tardías y valores nulos:** `entrega_tardia` se dejó nula cuando no hay fecha de entrega (2,965 pedidos). Comparar directamente un `NaN` con `< 0` lo convertiría silenciosamente en "a tiempo" y subestimaría la tasa de retrasos, por lo que la tasa se calcula solo sobre pedidos con fecha de entrega conocida.
- **Granularidad al unir tablas:** `order_items` y `payments` se agregaron a nivel de pedido *antes* de unirse a `orders`, para no duplicar filas ni inflar ingresos.
- **Inconsistencias aisladas documentadas:** 8 pedidos `delivered` sin fecha de entrega y 1 pedido `delivered` sin pago. Se excluyeron de los cálculos que dependen de esos campos.
- **Ingresos:** se calculan como la suma de los precios de producto (`price`), sin incluir el flete.

## Decisiones sobre la capa de IA

- **Modelo:** `gemini-3.1-flash-lite`.
- **Salida estructurada:** el esquema (Pydantic con `Literal`) fuerza un catálogo cerrado de valores para que los resultados de la IA sean consistentes:
  - `sentiment`: positive / neutral / negative
  - `issues`: delivery_delay, product_defect, wrong_item, packaging_damage, poor_quality, customer_service, none
  - `severity`: low / medium / high
- **Function calling en lugar de reglas por palabras clave:** el modelo solo decide qué función llamar y con qué parámetros. No calcula nada, de eso se encarga Pytohn/Pandas.
- **Instrucciones anti-alucinación:** el asistente debe usar siempre las funciones disponibles y admitir cuando una pregunta queda fuera de su conocimiento. 
- **Robustez ante límites de cuota:** pausa entre llamadas más reintentos con espera exponencial para errores 429 y 503.

## Limitaciones 

- El análisis de reseñas con IA se ejecutó sobre una **muestra de 300** de las ~40,000 reseñas con texto por los límites del tier gratuito. Escalarlo requeriría un plan de pago o procesamiento por lotes.
- Cada pregunta al asistente es independiente, no conserva el contexto de la conversación.
- El asistente cubre diez funciones de análisis; las preguntas fuera de ese catálogo se rechazan explícitamente.
- La calificación de una reseña pertenece al pedido, no al producto, por lo que en el análisis por categoría un pedido con productos de varias categorías cuenta para todas ellas.
- El dataset tiene cobertura irregular en los extremos (septiembre y diciembre de 2016, septiembre de 2018), con ventas casi nulas que no reflejan el negocio real.
- Los nombres de modelos de la API de Gemini cambian con frecuencia; la versión usada está fijada en `src/ai_assistant.py`.
- Prototipo con fines demostrativos: sin pruebas automatizadas ni despliegue.

## Posibles mejoras para implementar después

- Procesar el conjunto completo de reseñas y evaluar sistemáticamente la calidad de la clasificación.
- Añadir memoria de conversación al asistente y más funciones de análisis.
- Detección de anomalías y predicción de retrasos.
- Reemplazar los archivos CSV por una base de datos.
- Pruebas automatizadas de las funciones de análisis.
- Despliegue en la nube con autenticación.

## Fuente de datos y licencia

Datos: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), publicado en Kaggle por Olist. El dataset está anonimizado y se distribuye bajo licencia CC BY-NC-SA 4.0; consulta los términos vigentes en la página del dataset antes de reutilizarlo. Este proyecto tiene fines educativos y no procesa información personal real fuera de ese dataset público.
