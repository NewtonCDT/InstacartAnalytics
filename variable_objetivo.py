import sqlite3
import pandas as pd
from pathlib import Path
import ast
import time

inicio = time.perf_counter()
ruta = Path(__file__).resolve().parent

# Recuperar la consulta de variables derivadas
codigo = ast.parse(
    (ruta / "ingenieria_caracteristicas.py").read_text(
        encoding="utf-8"
    )
)

consulta = next(
    ast.literal_eval(nodo.value)
    for nodo in codigo.body
    if isinstance(nodo, ast.Assign)
    and any(
        isinstance(t, ast.Name) and t.id == "consulta"
        for t in nodo.targets
    )
).strip().rstrip(";")

conexion = sqlite3.connect(ruta / "instacart.db")

try:
    print("=" * 75)
    print("INSTACART | CONSTRUCCION DE VARIABLE OBJETIVO")
    print("=" * 75)

    # Reconstruir el dataset predictivo
    conexion.execute(
        "DROP TABLE IF EXISTS dataset_predictivo"
    )

    conexion.execute(f"""
        CREATE TABLE dataset_predictivo AS

        WITH caracteristicas AS (
            {consulta}
        ),

        ultimo_pedido AS (
            SELECT user_id,
                   MAX(order_number) AS ultimo_order_number
            FROM orders
            WHERE eval_set = 'prior'
            GROUP BY user_id
        ),

        productos_objetivo AS (
            SELECT o.user_id,
                   op.product_id
            FROM orders AS o

            INNER JOIN ultimo_pedido AS u
                ON o.user_id = u.user_id
                AND o.order_number = u.ultimo_order_number

            INNER JOIN order_products__prior AS op
                ON o.order_id = op.order_id

            WHERE o.eval_set = 'prior'
        )

        SELECT
            c.*,

            CASE
                WHEN po.product_id IS NOT NULL THEN 1
                ELSE 0
            END AS recompra

        FROM caracteristicas AS c

        LEFT JOIN productos_objetivo AS po
            ON c.user_id = po.user_id
            AND c.product_id = po.product_id;
    """)

    conexion.commit()

    # Muestra del dataset predictivo
    muestra = pd.read_sql_query("""
        SELECT *
        FROM dataset_predictivo
        LIMIT 10;
    """, conexion)

    print("\n01 - MUESTRA DEL DATASET PREDICTIVO")
    print(muestra.to_string(index=False))

    # Distribución de la variable objetivo
    distribucion = pd.read_sql_query("""
        SELECT recompra,
               COUNT(*) AS cantidad
        FROM dataset_predictivo
        GROUP BY recompra
        ORDER BY recompra;
    """, conexion)

    total = int(distribucion["cantidad"].sum())

    distribucion["porcentaje"] = (
        distribucion["cantidad"] / total * 100
    ).round(2)

    print("\n02 - DISTRIBUCION DE LA VARIABLE OBJETIVO")
    print(distribucion.to_string(index=False))

    print("\n03 - VALIDACION FINAL")
    print(f"Registros: {total:,}")
    print(f"Columnas: {len(muestra.columns)}")

    if total == 12_422_758:
        print("Validacion de registros: OK")
    else:
        print("ADVERTENCIA: Diferencia de registros")

    print(f"Tiempo: {time.perf_counter() - inicio:.2f} segundos")
    print("VARIABLE OBJETIVO GENERADA CORRECTAMENTE")

finally:
    conexion.close()
    