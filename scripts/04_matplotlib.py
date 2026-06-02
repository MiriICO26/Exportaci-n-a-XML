# scripts/04_matplotlib.py
# Visualizaciones con Matplotlib - IMSS

import matplotlib.pyplot as plt
import os
import importlib.util
from dotenv import load_dotenv

# ==================================================
# CARGAR 03_pipelines.py
# ==================================================

ruta_pipeline = os.path.join(
    os.path.dirname(__file__),
    "03_pipelines.py"
)

spec = importlib.util.spec_from_file_location(
    "pipelines",
    ruta_pipeline
)

pipelines = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipelines)

conectar_local = pipelines.conectar_local
p1_por_entidad = pipelines.p1_por_entidad
p2_evolucion_temporal = pipelines.p2_evolucion_temporal
p3_por_sexo = pipelines.p3_por_sexo
p4_tipo_trabajador = pipelines.p4_tipo_trabajador
p5_por_region = pipelines.p5_por_region

# ==================================================
# CONFIGURACIÓN
# ==================================================

load_dotenv()

OUTPUT = "output/graficas"
os.makedirs(OUTPUT, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans"
})

FUENTE = "Fuente: IMSS / datamx.io"

# ==================================================
# GRÁFICA 1
# ==================================================

def g1_top_entidades(col):

    datos = p1_por_entidad(col, anio=2024)

    entidades = [d["_id"] for d in datos[:15]]
    totales = [d["total"] / 1000000 for d in datos[:15]]

    fig, ax = plt.subplots(figsize=(12, 8))

    barras = ax.barh(entidades, totales)

    ax.set_title(
        "Trabajadores Asegurados por Entidad (2024)"
    )

    ax.set_xlabel(
        "Millones de trabajadores"
    )

    ax.bar_label(
        barras,
        fmt="%.1f"
    )

    ax.invert_yaxis()

    fig.text(
        0.99,
        0.01,
        FUENTE,
        ha="right",
        fontsize=8
    )

    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT}/01_top_entidades_2024.png",
        dpi=150
    )

    print("01_top_entidades_2024.png")

    plt.close()

# ==================================================
# GRÁFICA 2
# ==================================================

def g2_evolucion(col):

    datos = p2_evolucion_temporal(col)

    datos = [
        d for d in datos
        if d["anio"] >= 2010
    ]

    x = [
        f"{d['anio']}-{d['mes']:02d}"
        for d in datos
    ]

    y = [
        d["total"] / 1000000
        for d in datos
    ]

    fig, ax = plt.subplots(
        figsize=(14, 5)
    )

    ax.plot(x, y)

    ax.set_title(
        "Evolución Nacional de Asegurados"
    )

    ax.set_ylabel(
        "Millones de trabajadores"
    )

    posiciones = list(
        range(0, len(x), 12)
    )

    ax.set_xticks(posiciones)

    ax.set_xticklabels(
        [x[i] for i in posiciones],
        rotation=45
    )

    fig.text(
        0.99,
        0.01,
        FUENTE,
        ha="right",
        fontsize=8
    )

    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT}/02_evolucion_temporal.png",
        dpi=150
    )

    print("02_evolucion_temporal.png")

    plt.close()

# ==================================================
# GRÁFICA 3
# ==================================================

def g3_por_sexo(col):

    datos = p3_por_sexo(col)

    etiquetas = [
        str(d["_id"])
        for d in datos
    ]

    valores = [
        d["total"]
        for d in datos
    ]

    fig, ax = plt.subplots(
        figsize=(7, 7)
    )

    ax.pie(
        valores,
        labels=etiquetas,
        autopct="%1.1f%%"
    )

    ax.set_title(
        "Distribución por Sexo"
    )

    fig.text(
        0.99,
        0.01,
        FUENTE,
        ha="right",
        fontsize=8
    )

    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT}/03_por_sexo.png",
        dpi=150
    )

    print("03_por_sexo.png")

    plt.close()

# ==================================================
# GRÁFICA 4
# ==================================================

def g4_tipo_trabajador(col):

    datos = p4_tipo_trabajador(
        col,
        anio=2024
    )[0]

    categorias = [
        "Permanentes\nUrbanos",
        "Permanentes\nCampo",
        "Eventuales\nUrbanos",
        "Eventuales\nCampo"
    ]

    valores = [
        datos["permanentes_urbanos"] / 1000000,
        datos["permanentes_campo"] / 1000000,
        datos["eventuales_urbanos"] / 1000000,
        datos["eventuales_campo"] / 1000000
    ]

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    barras = ax.bar(
        categorias,
        valores
    )

    ax.set_title(
        "Tipo de Trabajador (2024)"
    )

    ax.set_ylabel(
        "Millones de trabajadores"
    )

    ax.bar_label(
        barras,
        fmt="%.1f"
    )

    fig.text(
        0.99,
        0.01,
        FUENTE,
        ha="right",
        fontsize=8
    )

    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT}/04_tipo_trabajador.png",
        dpi=150
    )

    print("04_tipo_trabajador.png")

    plt.close()

# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":

    print(
        "Generando visualizaciones..."
    )

    col = conectar_local()

    g1_top_entidades(col)
    g2_evolucion(col)
    g3_por_sexo(col)
    g4_tipo_trabajador(col)

    print(
        "\nGráficas guardadas en:"
    )

    print(
        "output/graficas/"
    )