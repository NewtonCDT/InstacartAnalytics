import sqlite3
import pandas as pd
from pathlib import Path
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent
conexion = sqlite3.connect(ruta / "instacart.db")

consulta = """
WITH ultimo_pedido AS (
    SELECT user_id,
           MAX(order_number) AS ultimo_order_number
    FROM orders
    WHERE eval_set = 'prior'
    GROUP BY user_id
),

historial AS (
    SELECT o.*
    FROM orders AS o
    INNER JOIN ultimo_pedido AS u
        ON o.user_id = u.user_id
    WHERE o.eval_set = 'prior'
      AND o.order_number < u.ultimo_order_number
),

productos_por_orden AS (
    SELECT h.order_id,
           COUNT(*) AS cantidad_productos
    FROM historial AS h
    INNER JOIN order_products__prior AS op
        ON h.order_id = op.order_id
    GROUP BY h.order_id
),

variables_usuario AS (
    SELECT
        h.user_id,

        CASE
            WHEN AVG(h.order_hour_of_day) < 6 THEN 'Madrugada'
            WHEN AVG(h.order_hour_of_day) < 12 THEN 'Manana'
            WHEN AVG(h.order_hour_of_day) < 18 THEN 'Tarde'
            ELSE 'Noche'
        END AS tramo_horario,

        AVG(CASE
            WHEN h.order_dow IN (0, 1) THEN 1.0
            ELSE 0.0
        END) AS proporcion_fin_semana,

        AVG(h.days_since_prior_order)
            AS promedio_dias_entre_pedidos,

        AVG(po.cantidad_productos)
            AS promedio_productos_por_pedido,

        COUNT(*) AS pedidos_historicos

    FROM historial AS h
    INNER JOIN productos_por_orden AS po
        ON h.order_id = po.order_id
    GROUP BY h.user_id
),

variables_producto AS (
    SELECT
        h.user_id,
        op.product_id,
        COUNT(*) AS compras_historicas_producto
    FROM historial AS h
    INNER JOIN order_products__prior AS op
        ON h.order_id = op.order_id
    GROUP BY h.user_id, op.product_id
),

productos_unicos AS (
    SELECT user_id,
           COUNT(*) AS productos_unicos_usuario
    FROM variables_producto
    GROUP BY user_id
)

SELECT
    vp.user_id,
    vp.product_id,
    vu.tramo_horario,
    vu.proporcion_fin_semana,
    vu.promedio_dias_entre_pedidos,
    vu.promedio_productos_por_pedido,
    vp.compras_historicas_producto,
    vu.pedidos_historicos,
    pu.productos_unicos_usuario,

    CAST(vp.compras_historicas_producto AS REAL)
        / vu.pedidos_historicos
        AS frecuencia_compra_producto

FROM variables_producto AS vp

INNER JOIN variables_usuario AS vu
    ON vp.user_id = vu.user_id

INNER JOIN productos_unicos AS pu
    ON vp.user_id = pu.user_id;
"""

try:
    print("=" * 75)
    print("INSTACART | INGENIERIA DE CARACTERISTICAS")
    print("=" * 75)

    total = 0
    bloques = 0
    muestra = None

    for bloque in pd.read_sql_query(
        consulta,
        conexion,
        chunksize=100_000
    ):
        total += len(bloque)
        bloques += 1

        if muestra is None:
            muestra = bloque.head(5).copy()

    print("\nMUESTRA DE VARIABLES DERIVADAS:")
    print(muestra.to_string(index=False))

    print("\nVARIABLES CREADAS:")

    for columna in muestra.columns[2:]:
        print(f"- {columna}")

    print("\n" + "=" * 75)
    print(f"Combinaciones usuario-producto: {total:,}")
    print(f"Variables derivadas: {len(muestra.columns) - 2}")
    print(f"Bloques procesados: {bloques}")
    print(f"Tiempo: {time.perf_counter() - inicio:.2f} segundos")
    print("INGENIERIA DE CARACTERISTICAS COMPLETADA")

finally:
    conexion.close()
    