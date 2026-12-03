import pandas as pd

archivos = [
    "orders.csv",
    "order_products__prior.csv",
    "order_products__train.csv",
    "products.csv",
    "aisles.csv",
    "departments.csv"
]

for archivo in archivos:
    df = pd.read_csv(archivo, nrows=1000)

    print(f"\nARCHIVO: {archivo}")
    print(df.dtypes)
    print("-" * 50)
    