import sqlite3
import pandas as pd
from pathlib import Path
import ast
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent

# Recuperar la consulta SQL del script anterior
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
)

conexion = sqlite3.connect(ruta / "instacart.db")

try:
    print("=" * 75)
    print("INSTACART | ANALISIS DE CALIDAD DE DATOS")
    print("=" * 75)

    # Análisis de duplicados sobre el conjunto completo
    duplicados = conexion.execute(
        f"""
        SELECT COALESCE(SUM(cantidad - 1), 0)
        FROM (
            SELECT user_id, product_id, COUNT(*) AS cantidad
            FROM ({consulta.strip().rstrip(';')})
            GROUP BY user_id, product_id
            HAVING COUNT(*) > 1
        )
        """
    ).fetchone()[0]

    total = 0
    faltantes = None
    tipos = None
    categorias = {}
    inconsistencias = 0

    for bloque in pd.read_sql_query(
        consulta,
        conexion,
        chunksize=100_000
    ):
        total += len(bloque)

        if faltantes is None:
            faltantes = bloque.isna().sum()
            tipos = bloque.dtypes.astype(str)
        else:
            faltantes += bloque.isna().sum()

        # Distribución de categorías
        for categoria, cantidad in (
            bloque["tramo_horario"].value_counts().items()
        ):
            categorias[categoria] = (
                categorias.get(categoria, 0) + cantidad
            )

        # Comprobación de rangos válidos
        invalidos = (
            ~bloque["frecuencia_compra_producto"].between(0, 1)
            | ~bloque["proporcion_fin_semana"].between(0, 1)
            | (bloque["pedidos_historicos"] <= 0)
            | (
                bloque["compras_historicas_producto"]
                > bloque["pedidos_historicos"]
            )
        )

        inconsistencias += int(invalidos.sum())

    resumen = pd.DataFrame({
        "tipo": tipos,
        "faltantes": faltantes,
        "porcentaje": (faltantes / total * 100).round(4)
    })

    print("\n01 - TIPOS DE DATOS Y VALORES FALTANTES")
    print(resumen.to_string())

    print("\n02 - DUPLICADOS")
    print(f"Registros duplicados: {duplicados:,}")

    print("\n03 - DISTRIBUCION DE CATEGORIAS")

    for categoria, cantidad in categorias.items():
        porcentaje = cantidad / total * 100
        print(f"{categoria}: {cantidad:,} ({porcentaje:.2f}%)")

    print("\n04 - CONSISTENCIA DE VARIABLES")
    print(f"Registros inconsistentes: {inconsistencias:,}")

    print("\n" + "=" * 75)
    print(f"Registros analizados: {total:,}")
    print(f"Tiempo: {time.perf_counter() - inicio:.2f} segundos")
    print("ANALISIS DE CALIDAD COMPLETADO")

finally:
    conexion.close()
    