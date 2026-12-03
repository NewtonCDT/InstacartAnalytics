import pandas as pd
import time

inicio = time.perf_counter()

archivos = [
    "order_products__prior.csv",
    "order_products__train.csv"
]

claves = ["order_id", "product_id"]

for archivo in archivos:
    df = pd.read_csv(archivo, usecols=claves)

    duplicados = df.duplicated(subset=claves).sum()
    nulos = df[claves].isna().any(axis=1).sum()

    print(f"\nTABLA: {archivo}")
    print("Clave compuesta:", claves)
    print("Total de registros:", len(df))
    print("Combinaciones unicas:", len(df) - duplicados)
    print("Combinaciones duplicadas:", duplicados)
    print("Registros con claves nulas:", nulos)
    print("-" * 50)

    del df

print(f"Tiempo de ejecucion: {time.perf_counter() - inicio:.2f} segundos")