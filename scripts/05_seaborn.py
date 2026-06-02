# scripts/05_seaborn.py
# Visualizaciones estadísticas avanzadas con Seaborn - IMSS

import os
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

OUTPUT = "output/graficas"
os.makedirs(OUTPUT, exist_ok=True)

sns.set_theme(
    style="whitegrid",
    palette="Blues_d"
)

FUENTE = "Fuente: IMSS / datamx.io"


# ==================================================
# CARGAR DATOS DESDE MONGODB
# ==================================================

def obtener_df(filtro_anio=None):
    """
    Carga datos desde MongoDB Local
    """

    client = MongoClient(
        os.getenv("MONGO_LOCAL_URI")
    )

    db = client[
        os.getenv("MONGO_LOCAL_DB")
    ]

    col = db[
        os.getenv("COLECCION")
    ]

    query = {}

    if filtro_anio:
        query = {
            "anio": {
                "$gte": filtro_anio
            }
        }

    datos = list(
        col.find(
            query,
            {"_id": 0}
        )
    )

    client.close()

    return pd.DataFrame(datos)


# ==================================================
# GRAFICA 5
# HEATMAP
# ==================================================

def g5_heatmap(df):

    df_rec = df[
        df["anio"] >= 2014
    ]

    pivot = (
        df_rec.groupby(
            ["entidad", "anio"]
        )["total_asegurados"]
        .sum()
        .unstack()
    )

    pivot = pivot / 1_000_000

    fig, ax = plt.subplots(
        figsize=(12, 14)
    )

    sns.heatmap(
        pivot,
        annot=True,
        fmt=".1f",
        cmap="YlOrRd",
        linewidths=0.5,
        ax=ax,
        cbar_kws={
            "label": "Millones"
        }
    )

    ax.set_title(
        "Trabajadores Asegurados por Entidad y Año\n2014-2024",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Año")
    ax.set_ylabel("Entidad")

    fig.text(
        0.99,
        0.01,
        FUENTE,
        ha="right",
        fontsize=8
    )

    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT}/05_heatmap_entidad_anio.png",
        dpi=150,
        bbox_inches="tight"
    )

    print("05_heatmap_entidad_anio.png")

    plt.close()


# ==================================================
# GRAFICA 6
# BOXPLOT REGIONES
# ==================================================

def g6_boxplot_region(df):

    df_2024 = df[
        df["anio"] == 2024
    ].copy()

    df_2024["asegurados_miles"] = (
        df_2024["total_asegurados"] / 1000
    )

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    sns.boxplot(
        data=df_2024,
        x="region",
        y="asegurados_miles",
        ax=ax
    )

    ax.set_title(
        "Distribución de Asegurados por Región (2024)",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Región")
    ax.set_ylabel("Asegurados (miles)")

    fig.text(
        0.99,
        0.01,
        FUENTE,
        ha="right",
        fontsize=8
    )

    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT}/06_boxplot_region_2024.png",
        dpi=150,
        bbox_inches="tight"
    )

    print("06_boxplot_region_2024.png")

    plt.close()


# ==================================================
# GRAFICA 7
# SEXO Y REGION
# ==================================================

def g7_barplot_sexo_region(df):

    df_2024 = df[
        df["anio"] == 2024
    ]

    res = (
        df_2024.groupby(
            ["region", "sexo"]
        )["total_asegurados"]
        .sum()
        .reset_index()
    )

    res["asegurados_m"] = (
        res["total_asegurados"] / 1_000_000
    )

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    sns.barplot(
        data=res,
        x="region",
        y="asegurados_m",
        hue="sexo",
        ax=ax
    )

    ax.set_title(
        "Asegurados por Región y Sexo (2024)",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Región")
    ax.set_ylabel("Millones de asegurados")

    ax.legend(
        title="Sexo"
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
        f"{OUTPUT}/07_barplot_sexo_region_2024.png",
        dpi=150,
        bbox_inches="tight"
    )

    print("07_barplot_sexo_region_2024.png")

    plt.close()


# ==================================================
# GRAFICA 8
# EVOLUCION POR REGION
# ==================================================

def g8_lineplot_region(df):

    df_rec = df[
        df["anio"] >= 2010
    ]

    res = (
        df_rec.groupby(
            ["anio", "region"]
        )["total_asegurados"]
        .sum()
        .reset_index()
    )

    res["total_m"] = (
        res["total_asegurados"] / 1_000_000
    )

    fig, ax = plt.subplots(
        figsize=(13, 6)
    )

    sns.lineplot(
        data=res,
        x="anio",
        y="total_m",
        hue="region",
        marker="o",
        linewidth=2,
        ax=ax
    )

    ax.axvline(
        x=2020,
        linestyle="--"
    )

    ax.set_title(
        "Evolución de Asegurados por Región (2010-2024)",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Año")
    ax.set_ylabel("Millones de asegurados")

    ax.legend(
        title="Región"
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
        f"{OUTPUT}/08_lineplot_evolucion_region.png",
        dpi=150,
        bbox_inches="tight"
    )

    print("08_lineplot_evolucion_region.png")

    plt.close()


# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":

    print(
        "Cargando datos desde MongoDB..."
    )

    df = obtener_df(
        filtro_anio=2010
    )

    print(
        f"DataFrame cargado: {len(df):,} registros"
    )

    print(
        "Generando visualizaciones..."
    )

    g5_heatmap(df)
    g6_boxplot_region(df)
    g7_barplot_sexo_region(df)
    g8_lineplot_region(df)

    print(
        "\n4 gráficas Seaborn guardadas en:"
    )

    print(
        "output/graficas/"
    )