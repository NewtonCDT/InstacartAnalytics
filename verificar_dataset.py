
import csv

archivos = [
    "orders.csv",
    "order_products__prior.csv",
    "order_products__train.csv",
    "products.csv",
    "aisles.csv",
    "departments.csv"
]

for nombre in archivos:
    with open(nombre, encoding="utf-8") as archivo:
        lector = csv.reader(archivo)
        columnas = next(lector)
        total = sum(1 for fila in lector)

    print(f"{nombre}: {total} registros, {len(columnas)} columnas")
    print("Columnas:", ", ".join(columnas))
    print("-" * 60)