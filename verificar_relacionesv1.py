import pandas as pd

productos = pd.read_csv("products.csv")
pasillos = pd.read_csv("aisles.csv")

resultado = productos.merge(
    pasillos,
    on="aisle_id",
    how="inner"
)

print(resultado[
    ["product_id", "product_name", "aisle_id", "aisle"]
].head(10))

print("\nTotal de productos:", len(productos))
print("Registros relacionados:", len(resultado))
