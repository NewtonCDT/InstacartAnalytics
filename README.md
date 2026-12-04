# InstacartAnalytics

Proyecto de análisis relacional, ingeniería de características
y preparación de datos para la predicción de recompra de
productos en un contexto logístico-comercial.

## 1. Objetivo

Construir un dataset preparado para modelamiento predictivo,
integrando información histórica de compras mediante SQL
y Python, generando variables derivadas y aplicando técnicas
de transformación y prevención de data leakage.

## 2. Tecnologías utilizadas

- Python
- Pandas
- NumPy
- SQLite
- Matplotlib
- Scikit-learn
- Joblib
- Git y GitHub
- Visual Studio Code

## 3. Fuente de datos

Instacart Market Basket Analysis.

Tablas principales:

| Tabla | Registros |
|---|---:|
| ORDERS | 3.421.083 |
| ORDER_PRODUCTS__PRIOR | 32.434.489 |
| PRODUCTS | 49.688 |
| AISLES | 134 |
| DEPARTMENTS | 21 |
| Total | 35.905.415 |

Los archivos originales CSV y la base de datos SQLite
se mantienen fuera del repositorio.

## 4. Esquema relacional

![Esquema relacional](esquema_relacional.png)

## 5. Flujo de procesamiento

1. Exploración y validación del dataset.
2. Construcción del esquema relacional.
3. Creación de la base de datos SQLite.
4. Extracción e integración mediante SQL.
5. Ingeniería de características.
6. Análisis de calidad de datos.
7. Construcción de la variable objetivo.
8. Separación de conjuntos por usuario.
9. Imputación y codificación categórica.
10. Validación final.

## 6. Resultados

| Indicador | Resultado |
|---|---:|
| Registros consolidados | 32.434.489 |
| Registros predictivos | 12.422.758 |
| Usuarios | 206.209 |
| Variables derivadas | 8 |
| Predictores transformados | 11 |
| Registros duplicados finales | 0 |
| Valores nulos finales | 0 |
| Usuarios compartidos entre conjuntos | 0 |

### Distribución de conjuntos

| Conjunto | Registros | Porcentaje |
|---|---:|---:|
| Entrenamiento | 8.683.754 | 69,90 % |
| Validación | 1.862.156 | 14,99 % |
| Prueba | 1.876.848 | 15,11 % |

## 7. Instalación de dependencias

```bash
python -m pip install pandas numpy matplotlib scikit-learn joblib
```

## 8. Secuencia de ejecución

Colocar los archivos CSV originales en el directorio
del proyecto antes de ejecutar los scripts.

```bash
python verificar_dataset.py
python analizar_tipos.py
python esquema_relacional.py
python crear_base_datos.py
python consultas_sql.py
python dataset_consolidado.py
python ingenieria_caracteristicas.py
python analisis_calidad_datos.py
python variable_objetivo.py
python separacion_dataset.py
python pipeline_transformacion.py
python validacion_final.py
```

## 9. Prevención de data leakage

Las características se calculan utilizando únicamente
los pedidos anteriores al último pedido histórico
reservado como objetivo de cada usuario.

La separación se realiza por usuario mediante una
semilla aleatoria de 42. El pipeline se ajusta
exclusivamente con el conjunto de entrenamiento.

## 10. Alcance y limitaciones

- El proyecto comprende la preparación de datos,
  no el entrenamiento de un modelo predictivo.
- La variable objetivo presenta un desbalance de clases.
- La imputación se incorpora como medida preventiva.
- La separación por usuario no representa una
  división cronológica global.
- La correspondencia de los días 0 y 1 con el fin
  de semana constituye un supuesto metodológico.
- El tramo horario se determina mediante la hora
  promedio histórica de compra.

## 11. Control de versiones

| Commit | Etapa |
|---|---|
| 0cdec60 | Exploración y validación relacional |
| db4ff34 | SQLite e integración SQL |
| 96ff1fe | Ingeniería de características y pipeline |

## 12. Desarrollo

Felipe Herrera S | Newton Labs | 2026

Proyecto académico desarrollado en el marco del
Diplomado en Inteligencia Artificial Aplicada a 
Entornos Industriales y Logísticos Inteligentes.

Durante el desarrollo utilicé herramientas de 
Inteligencia Artificial como apoyo en corrección
y mejoramiento de codigo y resolución de errores.

Los scripts fueron ejecutados localmente y sus
resultados fueron verificados.
