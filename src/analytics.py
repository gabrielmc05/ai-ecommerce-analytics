import pandas as pd
from src.data_loader import (
    cargar_pedidos, cargar_order_items, cargar_products_clean, cargar_reviews_clean,
)


def ventas_por_categoria(top_n: int = 5) -> dict:
    """Devuelve las categorías de producto con mayores ingresos totales por ventas.

    Args:
        top_n: número de categorías a devolver, ordenadas de mayor a menor ingreso.
    """
    items = cargar_order_items().merge(
        cargar_products_clean()[["product_id", "product_category_name_english"]],
        on="product_id", how="left",
    )
    resultado = (
        items.groupby("product_category_name_english")["price"]
        .sum().sort_values(ascending=False).head(top_n)
    )
    return resultado.round(2).to_dict()


def tasa_retraso_por_estado(estado: str = None) -> dict:
    """Devuelve la tasa de entregas tardías (%) por estado de Brasil.

    Args:
        estado: código de 2 letras del estado brasileño (ej. "RJ", "SP").
                Si se omite, devuelve la tasa para todos los estados, ordenados de peor a mejor.
    """
    df = cargar_pedidos()
    df = df[df["entrega_tardia"].notna()].copy()
    df["entrega_tardia"] = df["entrega_tardia"].astype(bool)
    if estado:
        df = df[df["customer_state"] == estado.upper()]
        if len(df) == 0:
            return {"error": f"No hay datos para el estado {estado}"}
    agrupado = df.groupby("customer_state")["entrega_tardia"].mean() * 100
    return agrupado.round(2).sort_values(ascending=False).to_dict()


def relacion_retraso_calificacion() -> dict:
    """Compara la calificación promedio de reseñas entre pedidos entregados a tiempo y pedidos entregados con retraso.
    Útil para responder si existe relación entre retrasos logísticos y satisfacción del cliente.
    """
    pedidos = cargar_pedidos()
    df = pedidos[pedidos["entrega_tardia"].notna()][["order_id", "entrega_tardia"]].merge(
        cargar_reviews_clean()[["order_id", "review_score"]], on="order_id", how="inner"
    )
    df["entrega_tardia"] = df["entrega_tardia"].astype(bool)
    resultado = df.groupby("entrega_tardia")["review_score"].mean().round(2)
    return {
        "calificacion_promedio_a_tiempo": float(resultado.get(False)),
        "calificacion_promedio_tardio": float(resultado.get(True)),
    }


def desempeno_vendedores(top_n: int = 5, peor: bool = True) -> dict:
    """Devuelve los vendedores con mejor o peor tasa de entregas tardías (%).
    Solo considera vendedores con al menos 5 pedidos, para evitar resultados poco representativos.

    Args:
        top_n: número de vendedores a devolver.
        peor: si True, devuelve los vendedores con MAYOR tasa de retraso (peor desempeño).
              Si False, devuelve los de MENOR tasa de retraso (mejor desempeño).
    """
    pedidos = cargar_pedidos()
    pedidos = pedidos[pedidos["entrega_tardia"].notna()][["order_id", "entrega_tardia"]].copy()
    pedidos["entrega_tardia"] = pedidos["entrega_tardia"].astype(bool)
    items = cargar_order_items().merge(pedidos, on="order_id", how="inner")
    por_vendedor = items.groupby("seller_id")["entrega_tardia"].agg(["mean", "count"])
    por_vendedor = por_vendedor[por_vendedor["count"] >= 5]
    resultado = (por_vendedor["mean"] * 100).sort_values(ascending=not peor).head(top_n)
    return resultado.round(2).to_dict()