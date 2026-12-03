import sqlite3
import joblib
import pandas as pd
from pathlib import Path
import time

inicio = time.perf_counter()

ruta = Path(__file__).resolve().parent
conexion = sqlite3.connect(ruta / "instacart.db")

conjuntos = ["train", "validation", "test"]
resultados = []

try:
    print("=" * 70)
    print("INSTACART | VALIDACION FINAL DEL DATASET")
    print("=" * 70)

    # Recuperar el pipeline almacenado
    pipeline = joblib.load(
        ruta / "pipeline_instacart.joblib"
    )

    predictores = list(
        pipeline.named_steps["preprocesamiento"]
        .get_feature_names_out()
    )

    binarias = [
        c for c in predictores
        if c.startswith("categoricas__")
    ]

    for conjunto in conjuntos:

        tabla = f"transformado_{conjunto}"

        print(f"\nValidando {conjunto}...", flush=True)

        columnas = [
            fila[1] for fila in conexion.execute(
                f"PRAGMA table_info({tabla})"
            )
        ]

        condicion_nulos = " OR ".join(
            f'"{c}" IS NULL' for c in columnas
        )

        condicion_binarias = " OR ".join(
            f'"{c}" NOT IN (0, 1)' for c in binarias
        )

        suma_binarias = " + ".join(
            f'"{c}"' for c in binarias
        )

        resumen = conexion.execute(f"""
            SELECT
                COUNT(*),
                COUNT(DISTINCT user_id),
                SUM(CASE WHEN {condicion_nulos}
                    THEN 1 ELSE 0 END),
                SUM(CASE WHEN recompra NOT IN (0, 1)
                    THEN 1 ELSE 0 END),
                SUM(CASE WHEN ({condicion_binarias})
                    OR ({suma_binarias}) != 1
                    THEN 1 ELSE 0 END)
            FROM {tabla}
        """).fetchone()

        duplicados = conexion.execute(f"""
            SELECT COALESCE(SUM(cantidad - 1), 0)
            FROM (
                SELECT user_id, product_id,
                       COUNT(*) AS cantidad
                FROM {tabla}
                GROUP BY user_id, product_id
                HAVING COUNT(*) > 1
            )
        """).fetchone()[0]

        usuarios = {
            fila[0] for fila in conexion.execute(
                f"SELECT DISTINCT user_id FROM {tabla}"
            )
        }

        asignados = {
            fila[0] for fila in conexion.execute(
                """
                SELECT user_id
                FROM particiones_usuarios
                WHERE conjunto = ?
                """,
                (conjunto,)
            )
        }

        assert usuarios == asignados
        assert set(columnas) == set(
            predictores + [
                "user_id", "product_id", "recompra"
            ]
        )

        resultados.append({
            "conjunto": conjunto,
            "registros": resumen[0],
            "usuarios": resumen[1],
            "predictores": len(predictores),
            "nulos": resumen[2],
            "objetivos_invalidos": resumen[3],
            "errores_onehot": resumen[4],
            "duplicados": duplicados
        })

        print("Validacion de estructura y usuarios: OK")

    resumen_final = pd.DataFrame(resultados)

    print("\n01 - DISTRIBUCION FINAL")
    print(resumen_final[
        ["conjunto", "registros", "usuarios", "predictores"]
    ].to_string(index=False))

    print("\n02 - CONTROL DE CALIDAD")
    print(resumen_final[
        ["conjunto", "nulos", "objetivos_invalidos",
         "errores_onehot", "duplicados"]
    ].to_string(index=False))

    assert resumen_final["registros"].sum() == 12_422_758
    assert resumen_final["usuarios"].sum() == 206_209
    assert len(predictores) == 11

    for columna in [
        "nulos",
        "objetivos_invalidos",
        "errores_onehot",
        "duplicados"
    ]:
        assert resumen_final[columna].sum() == 0

    print("\n03 - VALIDACIONES FINALES")
    print("Conservacion de registros: OK")
    print("Asignacion independiente de usuarios: OK")
    print("Variables predictoras: OK")
    print("Variable objetivo: OK")
    print("Codificacion One-Hot: OK")
    print("Ausencia de nulos y duplicados: OK")
    print("Recuperacion del pipeline: OK")

    print(f"\nTiempo: {time.perf_counter() - inicio:.2f} segundos")
    print("=" * 70)
    print("VALIDACION FINAL COMPLETADA")
    print("=" * 70)

finally:
    conexion.close()
    