import pandas as pd

tablas = {
    "orders.csv": "order_id",
    "products.csv": "product_id",
    "aisles.csv": "aisle_id",
    "departments.csv": "department_id"
}

for archivo, clave in tablas.items():
    df = pd.read_csv(archivo, usecols=[clave])

    print(f"\nTABLA: {archivo}")
    print("Clave primaria:", clave)
    print("Total de registros:", len(df))
    print("Valores unicos:", df[clave].nunique())
    print("Valores duplicados:", df[clave].duplicated().sum())
    print("Valores nulos:", df[clave].isna().sum())
    print("-" * 50)
