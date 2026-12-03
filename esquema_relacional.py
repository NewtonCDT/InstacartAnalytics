import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pathlib import Path

# Configuración del lienzo
fig, ax = plt.subplots(figsize=(16, 10))
ax.set_xlim(0, 16)
ax.set_ylim(0, 10)
ax.axis("off")

# Función para representar tablas
def tabla(x, y, ancho, nombre, campos):
    alto = 0.65 + len(campos) * 0.43

    ax.add_patch(Rectangle(
        (x, y - alto), ancho, alto,
        facecolor="white",
        edgecolor="#334155",
        linewidth=1.5
    ))

    ax.add_patch(Rectangle(
        (x, y - 0.65), ancho, 0.65,
        facecolor="#334155"
    ))

    ax.text(
        x + ancho / 2, y - 0.325, nombre,
        ha="center", va="center",
        color="white", fontsize=12,
        fontweight="bold"
    )

    for i, campo in enumerate(campos):
        ax.text(
            x + 0.15, y - 0.88 - i * 0.43,
            campo, fontsize=10, va="center"
        )


# Función para representar relaciones
def relacion(x1, y1, x2, y2, c1, c2):
    ax.plot(
        [x1, x2], [y1, y2],
        color="#475569", linewidth=1.5
    )

    ax.text(
        x1 + (x2 - x1) * 0.12,
        y1 + (y2 - y1) * 0.12 + 0.12,
        c1, fontsize=11, fontweight="bold"
    )

    ax.text(
        x1 + (x2 - x1) * 0.88,
        y1 + (y2 - y1) * 0.88 + 0.12,
        c2, fontsize=11, fontweight="bold"
    )


# Tabla ORDERS
tabla(0.5, 8.8, 4.5, "ORDERS", [
    "PK  order_id",
    "      user_id",
    "      eval_set",
    "      order_number",
    "      order_dow",
    "      order_hour_of_day",
    "      days_since_prior_order"
])

# Tabla ORDER_PRODUCTS__PRIOR
tabla(5.8, 8.8, 4.4, "ORDER_PRODUCTS__PRIOR", [
    "PK/FK  order_id",
    "PK/FK  product_id",
    "           add_to_cart_order",
    "           reordered"
])

# Tabla PRODUCTS
tabla(11, 8.8, 4.5, "PRODUCTS", [
    "PK  product_id",
    "      product_name",
    "FK  aisle_id",
    "FK  department_id"
])

# Tabla AISLES
tabla(9.1, 4.5, 3, "AISLES", [
    "PK  aisle_id",
    "      aisle"
])

# Tabla DEPARTMENTS
tabla(12.8, 4.5, 3, "DEPARTMENTS", [
    "PK  department_id",
    "      department"
])

# Relaciones entre tablas
relacion(5, 7.6, 5.8, 7.6, "1", "N")
relacion(10.2, 7.6, 11, 7.6, "N", "1")
relacion(12, 6.43, 10.6, 4.5, "N", "1")
relacion(14, 6.43, 14.3, 4.5, "N", "1")

# Título y leyenda
ax.text(
    8, 9.6,
    "INSTACART | ESQUEMA RELACIONAL",
    ha="center", fontsize=20,
    fontweight="bold", color="#334155"
)

ax.text(
    8, 1.8,
    "PK: Clave primaria    |    FK: Clave foránea    |    1:N: Uno a muchos",
    ha="center", fontsize=11
)

ax.text(
    8, 1.3,
    "ORDER_PRODUCTS__PRIOR: clave primaria compuesta (order_id, product_id)",
    ha="center", fontsize=10
)

ax.text(
    8, 0.6,
    "InstacartAnalytics | Newton Labs",
    ha="center", fontsize=10,
    color="#64748b"
)

# Exportación de imagen
ruta = Path(__file__).resolve().parent / "esquema_relacional.png"

plt.savefig(
    ruta,
    dpi=300,
    bbox_inches="tight",
    facecolor="white"
)

print("Esquema relacional generado correctamente.")
print(f"Archivo: {ruta}")

plt.show()
