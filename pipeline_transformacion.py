import sqlite3
import pandas as pd
import numpy as np
import joblib
import time

from pathlib import Path
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent
conexion = sqlite3.connect(ruta / "instacart.db")

# Variables predictoras numéricas
numericas = [
    "proporcion_fin_semana",
    "promedio_dias_entre_pedidos",
    "promedio_productos_por_pedido",
    "compras_historicas_producto",
    "pedidos_historicos",
    "productos_unicos_usuario",
    "frecuencia_compra_producto"
]

# Variable predictora categórica
categoricas = ["tramo_horario"]

predictoras = numericas + categoricas

# Pipeline numérico
pipeline_numerico = Pipeline([
    ("imputacion", SimpleImputer(strategy="median"))
])

# Pipeline categórico
pipeline_categorico = Pipeline([
    ("imputacion", SimpleImputer(strategy="most_frequent")),
    ("codificacion", OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=False
    ))
])

# Integración de transformaciones
preprocesador = ColumnTransformer([
    ("numericas", pipeline_numerico, numericas),
    ("categoricas", pipeline_categorico, categoricas)
])

pipeline = Pipeline([
    ("preprocesamiento", preprocesador)
])

# Consulta de registros según conjunto
consulta = """
SELECT d.*
FROM dataset_predictivo AS d
INNER JOIN particiones_usuarios AS p
    ON d.user_id = p.user_id
WHERE p.conjunto = ?
"""

try:
    print("=" * 75)
    print("INSTACART | PIPELINE DE TRANSFORMACION")
    print("=" * 75)

    # Ajuste exclusivo con entrenamiento
    print("\n01 - AJUSTE DEL PIPELINE", flush=True)

    columnas = ", ".join(
        f"d.{columna}" for columna in predictoras
    )

    X_train = pd.read_sql_query(
        f"""
        SELECT {columnas}
        FROM dataset_predictivo AS d
        INNER JOIN particiones_usuarios AS p
            ON d.user_id = p.user_id
        WHERE p.conjunto = 'train'
        """,
        conexion
    )

    print(f"Registros de ajuste: {len(X_train):,}")

    pipeline.fit(X_train)

    del X_train

    print("Ajuste realizado exclusivamente con train")

    nombres = pipeline.named_steps[
        "preprocesamiento"
    ].get_feature_names_out()

    print("\n02 - VARIABLES TRANSFORMADAS")

    for nombre in nombres:
        print(f"- {nombre}")

    # Transformación de los tres conjuntos
    print("\n03 - TRANSFORMACION DE CONJUNTOS")

    resultados = []

    for conjunto in ["train", "validation", "test"]:

        print(f"\nProcesando {conjunto}...", flush=True)

        tabla = f"transformado_{conjunto}"

        conexion.execute(
            f"DROP TABLE IF EXISTS {tabla}"
        )

        total = 0
        faltantes = 0

        for bloque in pd.read_sql_query(
            consulta,
            conexion,
            params=(conjunto,),
            chunksize=100_000
        ):

            # Separación de predictores y objetivo
            X = bloque[predictoras]
            y = bloque["recompra"]

            # Aplicar transformaciones ya ajustadas
            X_transformado = pipeline.transform(X)

            faltantes += int(
                np.isnan(X_transformado).sum()
            )

            resultado = pd.DataFrame(
                X_transformado,
                columns=nombres
            )

            # Conservar identificadores y objetivo
            resultado["user_id"] = bloque[
                "user_id"
            ].to_numpy()

            resultado["product_id"] = bloque[
                "product_id"
            ].to_numpy()

            resultado["recompra"] = y.to_numpy()

            resultado.to_sql(
                tabla,
                conexion,
                if_exists="append",
                index=False
            )

            total += len(resultado)

        resultados.append({
            "conjunto": conjunto,
            "registros": total,
            "predictores": len(nombres),
            "faltantes": faltantes
        })

        print(f"Registros transformados: {total:,}")
        print(f"Valores faltantes: {faltantes:,}")

    # Guardar pipeline ajustado
    joblib.dump(
        pipeline,
        ruta / "pipeline_instacart.joblib"
    )

    resumen = pd.DataFrame(resultados)

    print("\n04 - RESUMEN FINAL")
    print(resumen.to_string(index=False))

    assert resumen["registros"].sum() == 12_422_758
    assert resumen["faltantes"].sum() == 0

    print("\n05 - VALIDACIONES")
    print("Ajuste exclusivo con entrenamiento: OK")
    print("Conservacion de registros: OK")
    print("Ausencia de valores faltantes: OK")
    print("Pipeline almacenado: OK")

    print("\nMUESTRA DE DATOS TRANSFORMADOS:")

    muestra = pd.read_sql_query("""
        SELECT *
        FROM transformado_train
        LIMIT 5;
    """, conexion)

    print(muestra.to_string(index=False))

    print(f"\nTiempo: {time.perf_counter() - inicio:.2f} segundos")
    print("PIPELINE DE TRANSFORMACION COMPLETADO")

finally:
    conexion.close()
    