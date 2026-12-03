
import pandas as pd
import time

inicio = time.perf_counter()

print("Cargando ordenes...")
ordenes = pd.read_csv("orders.csv")

print("Cargando productos historicos...")
historico = pd.read_csv("order_products__prior.csv")

print("Ejecutando INNER JOIN...")

resultado = historico.merge(
    ordenes,
    on="order_id",
    how="inner",
    validate="many_to_one"
)

print("\nPrimeros registros:")
print(resultado.head())

print("\nRegistros originales:", len(historico))
print("Registros relacionados:", len(resultado))
print("Registros sin relacion:", len(historico) - len(resultado))

fin = time.perf_counter()

print(f"Tiempo de ejecucion: {fin - inicio:.2f} segundos")

