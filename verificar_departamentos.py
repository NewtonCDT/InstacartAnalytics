import pandas as pd

productos = pd.read_csv("products.csv")
departamentos = pd.read_csv("departments.csv")

resultado = productos.merge(
    departamentos,
    on="department_id",
    how="inner",
    validate="many_to_one"
)

print(resultado[
    ["product_id", "product_name", "department_id", "department"]
].head(10))

print("\nTotal de productos:", len(productos))
print("Registros relacionados:", len(resultado))
print("Productos sin relacion:", len(productos) - len(resultado))
