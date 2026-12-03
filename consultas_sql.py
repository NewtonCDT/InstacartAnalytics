import sqlite3
from pathlib import Path

ruta = Path(__file__).resolve().parent
conexion = sqlite3.connect(ruta / "instacart.db")

consultas = {
    "01 - Cantidad de productos por orden": """
        SELECT order_id,
               COUNT(*) AS cantidad_productos
        FROM order_products__prior
        GROUP BY order_id
        ORDER BY cantidad_productos DESC
        LIMIT 10;
    """,

    "02 - Frecuencia de compra por usuario": """
        SELECT user_id,
               COUNT(*) AS cantidad_ordenes,
               ROUND(AVG(days_since_prior_order), 2)
                   AS promedio_dias_entre_compras
        FROM orders
        WHERE eval_set = 'prior'
        GROUP BY user_id
        ORDER BY cantidad_ordenes DESC
        LIMIT 10;
    """,

    "03 - Productos mas comprados": """
        SELECT p.product_id,
               p.product_name,
               COUNT(*) AS cantidad_compras
        FROM order_products__prior AS op
        INNER JOIN products AS p
            ON op.product_id = p.product_id
        GROUP BY p.product_id, p.product_name
        ORDER BY cantidad_compras DESC
        LIMIT 10;
    """,

    "04 - Compras por departamento": """
        SELECT d.department_id,
               d.department,
               COUNT(op.product_id) AS cantidad_compras
        FROM departments AS d
        LEFT JOIN products AS p
            ON d.department_id = p.department_id
        LEFT JOIN order_products__prior AS op
            ON p.product_id = op.product_id
        GROUP BY d.department_id, d.department
        ORDER BY cantidad_compras DESC;
    """
}

try:
    for titulo, consulta in consultas.items():
        print("\n" + "=" * 75)
        print(titulo)
        print("=" * 75)

        resultado = conexion.execute(consulta)

        columnas = [col[0] for col in resultado.description]
        print(" | ".join(columnas))
        print("-" * 75)

        for fila in resultado:
            print(" | ".join(map(str, fila)))

    print("\nCONSULTAS SQL EJECUTADAS CORRECTAMENTE")

finally:
    conexion.close()
    