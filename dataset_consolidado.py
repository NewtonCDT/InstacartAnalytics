import sqlite3
import pandas as pd
from pathlib import Path
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent
conexion = sqlite3.connect(ruta / "instacart.db")

# Consulta de integración de las cinco tablas
consulta = """
WITH productos_por_orden AS (
    SELECT order_id,
           COUNT(*) AS cantidad_productos
    FROM order_products__prior
    GROUP BY order_id
)

SELECT
    o.order_id,
    o.user_id,
    p.product_id,
    p.product_name,
    d.department,
    a.aisle,
    o.order_dow,
    o.order_hour_of_day,
    c.cantidad_productos,
    o.order_number,
    o.days_since_prior_order,
    op.reordered

FROM order_products__prior AS op

INNER JOIN orders AS o
    ON op.order_id = o.order_id

INNER JOIN products AS p
    ON op.product_id = p.product_id

INNER JOIN departments AS d
    ON p.department_id = d.department_id

INNER JOIN aisles AS a
    ON p.aisle_id = a.aisle_id

INNER JOIN productos_por_orden AS c
    ON op.order_id = c.order_id;
"""

try:
    print("=" * 75)
    print("INSTACART | DATASET CONSOLIDADO")
    print("=" * 75)

    total = 0
    cantidad_bloques = 0
    primer_bloque = None

    # Carga de resultados SQL en DataFrames por bloques
    for bloque in pd.read_sql_query(
        consulta,
        conexion,
        chunksize=100_000
    ):
        total += len(bloque)
        cantidad_bloques += 1

        if primer_bloque is None:
            primer_bloque = bloque.head(5).copy()

    print("\nMUESTRA DEL DATAFRAME:")
    print(primer_bloque.to_string(index=False))

    print("\nCOLUMNAS DEL DATASET:")
    for columna in primer_bloque.columns:
        print(f"- {columna}")

    print("\n" + "=" * 75)
    print(f"Registros consolidados: {total:,}")
    print(f"Columnas: {len(primer_bloque.columns)}")
    print(f"Bloques procesados: {cantidad_bloques}")
    print(f"Tiempo: {time.perf_counter() - inicio:.2f} segundos")

    if total == 32_434_489:
        print("Validacion de registros: OK")
    else:
        print("ADVERTENCIA: Diferencia de registros")

finally:
    conexion.close()
    