import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent
conexion = sqlite3.connect(ruta / "instacart.db")

try:
    print("=" * 75)
    print("INSTACART | SEPARACION DEL DATASET")
    print("=" * 75)

    # Obtener usuarios únicos
    usuarios = pd.read_sql_query("""
        SELECT DISTINCT user_id
        FROM dataset_predictivo
        ORDER BY user_id;
    """, conexion)["user_id"].to_numpy(copy=True)

    # Mezcla aleatoria reproducible
    generador = np.random.default_rng(42)
    generador.shuffle(usuarios)

    total_usuarios = len(usuarios)

    limite_train = int(total_usuarios * 0.70)
    limite_val = int(total_usuarios * 0.85)

    # Separación por usuario
    train = usuarios[:limite_train]
    val = usuarios[limite_train:limite_val]
    test = usuarios[limite_val:]

    # Validar ausencia de usuarios compartidos
    assert not set(train) & set(val)
    assert not set(train) & set(test)
    assert not set(val) & set(test)

    # Registrar la asignación de cada usuario
    particiones = pd.concat([
        pd.DataFrame({
            "user_id": train,
            "conjunto": "train"
        }),
        pd.DataFrame({
            "user_id": val,
            "conjunto": "validation"
        }),
        pd.DataFrame({
            "user_id": test,
            "conjunto": "test"
        })
    ], ignore_index=True)

    particiones.to_sql(
        "particiones_usuarios",
        conexion,
        if_exists="replace",
        index=False
    )

    conexion.execute("""
        CREATE UNIQUE INDEX idx_particiones_usuario
        ON particiones_usuarios(user_id);
    """)

    conexion.commit()

    # Distribución de los conjuntos
    resumen = pd.read_sql_query("""
        SELECT
            p.conjunto,
            COUNT(DISTINCT d.user_id) AS usuarios,
            COUNT(*) AS registros,
            SUM(d.recompra) AS recompras,
            ROUND(AVG(d.recompra) * 100, 2)
                AS porcentaje_recompra
        FROM dataset_predictivo AS d
        INNER JOIN particiones_usuarios AS p
            ON d.user_id = p.user_id
        GROUP BY p.conjunto;
    """, conexion)

    total_registros = int(resumen["registros"].sum())

    resumen["porcentaje_registros"] = (
        resumen["registros"] / total_registros * 100
    ).round(2)

    print("\n01 - DISTRIBUCION DE LOS CONJUNTOS")
    print(resumen.to_string(index=False))

    # Separar predictores y variable objetivo
    muestra = pd.read_sql_query("""
        SELECT *
        FROM dataset_predictivo
        LIMIT 5;
    """, conexion)

    X = muestra.drop(
        columns=["user_id", "product_id", "recompra"]
    )

    y = muestra["recompra"]

    print("\n02 - VARIABLES PREDICTORAS (X)")
    for columna in X.columns:
        print(f"- {columna}")

    print("\n03 - VARIABLE OBJETIVO (y)")
    print(y.name)

    print("\n04 - VALIDACIONES")
    print(f"Total usuarios: {total_usuarios:,}")
    print(f"Total registros: {total_registros:,}")
    print(f"Variables predictoras: {X.shape[1]}")
    print("Usuarios compartidos entre conjuntos: 0")
    print("Semilla aleatoria: 42")

    assert total_registros == 12_422_758
    assert resumen["usuarios"].sum() == total_usuarios

    print("Validacion de registros: OK")
    print(f"Tiempo: {time.perf_counter() - inicio:.2f} segundos")
    print("SEPARACION DEL DATASET COMPLETADA")

finally:
    conexion.close()
