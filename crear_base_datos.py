import sqlite3
import pandas as pd
from pathlib import Path
import time

inicio = time.perf_counter()

# Directorio del proyecto
ruta = Path(__file__).resolve().parent
base_datos = ruta / "instacart.db"

# Conexión a SQLite
conexion = sqlite3.connect(base_datos)
conexion.execute("PRAGMA foreign_keys = ON")

# Definición de la estructura relacional
estructura = """
DROP TABLE IF EXISTS order_products__prior;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS aisles;
DROP TABLE IF EXISTS departments;

CREATE TABLE aisles (
    aisle_id INTEGER PRIMARY KEY,
    aisle TEXT
);

CREATE TABLE departments (
    department_id INTEGER PRIMARY KEY,
    department TEXT
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    user_id INTEGER,
    eval_set TEXT,
    order_number INTEGER,
    order_dow INTEGER,
    order_hour_of_day INTEGER,
    days_since_prior_order REAL
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT,
    aisle_id INTEGER,
    department_id INTEGER,
    FOREIGN KEY (aisle_id) REFERENCES aisles(aisle_id),
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

CREATE TABLE order_products__prior (
    order_id INTEGER,
    product_id INTEGER,
    add_to_cart_order INTEGER,
    reordered INTEGER,
    PRIMARY KEY (order_id, product_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
"""

try:
    conexion.executescript(estructura)

    # Orden de importación según las dependencias
    tablas = [
        "aisles",
        "departments",
        "orders",
        "products",
        "order_products__prior"
    ]

    print("=" * 65)
    print("INSTACART | CREACION DE BASE DE DATOS SQLITE")
    print("=" * 65)

    for tabla in tablas:
        print(f"\nImportando {tabla}...", flush=True)

        registros = 0

        for bloque in pd.read_csv(
            ruta / f"{tabla}.csv",
            chunksize=100_000
        ):
            bloque.to_sql(
                tabla,
                conexion,
                if_exists="append",
                index=False
            )

            registros += len(bloque)

        total = conexion.execute(
            f"SELECT COUNT(*) FROM {tabla}"
        ).fetchone()[0]

        print(f"Registros leidos:      {registros:,}")
        print(f"Registros importados:  {total:,}")

        if registros != total:
            raise ValueError(f"Diferencia de registros en {tabla}")

        print("Estado: OK")

    conexion.commit()

    print("\n" + "=" * 65)
    print("BASE DE DATOS CREADA CORRECTAMENTE")
    print("=" * 65)
    print(f"Archivo: {base_datos.name}")
    print(f"Tamano: {base_datos.stat().st_size / 1024**2:,.2f} MB")

except Exception as error:
    print(f"\nERROR: {error}")
    raise

finally:
    conexion.close()

    tiempo = time.perf_counter() - inicio
    print(f"Tiempo total: {tiempo:.2f} segundos")