# scripts/01_descarga_limpieza.py
# Descarga y limpieza del dataset IMSS desde datamx.io

import pandas as pd
import requests
import os
from dotenv import load_dotenv

# Cargar variables del archivo .env
load_dotenv()

# URL del dataset
URL_DATASET = os.getenv("DATASET_URL")

# Si no encuentra la variable en .env, usar esta URL
if not URL_DATASET:
    URL_DATASET = (
        "https://datamx.io/dataset/trabajadores-permanentes-y-eventuales-"
        "asegurados-en-el-imss-en-mexico-por-entidad-1997-2025/resource/"
        "382fbd94-4047-437d-9c59-54cd601dfa33"
    )

CSV_CRUDO = "data/imss_crudo.csv"
CSV_LIMPIO = "data/imss_asegurados_limpio.csv"


def descargar_dataset(url, destino):
    """Descarga el CSV desde datamx.io"""

    print("Descargando dataset desde datamx.io...")
    print(f"URL: {url}")

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(
        url,
        timeout=120,
        headers=headers
    )

    response.raise_for_status()

    os.makedirs(os.path.dirname(destino), exist_ok=True)

    with open(destino, "wb") as archivo:
        archivo.write(response.content)

    size_mb = os.path.getsize(destino) / (1024 * 1024)

    print(
        f"Dataset guardado en: {destino} "
        f"({size_mb:.2f} MB)"
    )


def explorar_dataset(path):
    """Carga y muestra información básica"""

    df = pd.read_csv(path)

    print("\n" + "=" * 60)
    print(
        f"Forma del dataset: "
        f"{df.shape[0]:,} filas x {df.shape[1]} columnas"
    )

    print("\nColumnas:")
    print(df.columns.tolist())

    print("\nPrimeras 3 filas:")
    print(df.head(3))

    print("\nTipos de datos:")
    print(df.dtypes)

    print("\nValores nulos:")
    print(df.isnull().sum())

    if "total_asegurados" in df.columns:
        print("\nEstadísticas de total_asegurados:")
        print(df["total_asegurados"].describe())

    return df


def limpiar_dataset(df):
    """Limpieza y normalización"""

    print(f"\nIniciando limpieza de {len(df):,} registros...")

    # Renombrar columnas del dataset actual
    df = df.rename(columns={
        "PERIODO": "periodo",
        "CVE_ENT": "entidad",
        "SEXO": "sexo",
        "SECTOR": "sector_1",
        "SUBSECTOR": "sector_2",
        "ACTIVIDAD": "sector_4",
        "TOTAL": "total_asegurados",
        "PERMANENTES_URBANOS": "permanentes_urbanos",
        "PERMANENTES_DEL_CAMPO": "permanentes_campo",
        "EVENTUALES_URBANOS": "eventuales_urbanos",
        "EVENTUALES_DEL_CAMPO": "eventuales_campo"
    })

    # Eliminar nulos
    antes = len(df)

    df = df.dropna(
        subset=[
            "periodo",
            "entidad",
            "sexo",
            "total_asegurados"
        ]
    )

    print(
        f"Filas eliminadas por nulos: "
        f"{antes - len(df)}"
    )

    # Convertir periodo a fecha
    df["periodo"] = pd.to_datetime(
        df["periodo"],
        format="%Y-%m",
        errors="coerce"
    )

    df["anio"] = df["periodo"].dt.year
    df["mes"] = df["periodo"].dt.month

    # Convertir código de entidad a nombre
    entidades = {
        1:"Aguascalientes",
        2:"Baja California",
        3:"Baja California Sur",
        4:"Campeche",
        5:"Coahuila",
        6:"Colima",
        7:"Chiapas",
        8:"Chihuahua",
        9:"Ciudad De Mexico",
        10:"Durango",
        11:"Guanajuato",
        12:"Guerrero",
        13:"Hidalgo",
        14:"Jalisco",
        15:"Estado De Mexico",
        16:"Michoacan",
        17:"Morelos",
        18:"Nayarit",
        19:"Nuevo Leon",
        20:"Oaxaca",
        21:"Puebla",
        22:"Queretaro",
        23:"Quintana Roo",
        24:"San Luis Potosi",
        25:"Sinaloa",
        26:"Sonora",
        27:"Tabasco",
        28:"Tamaulipas",
        29:"Tlaxcala",
        30:"Veracruz",
        31:"Yucatan",
        32:"Zacatecas"
    }

    df["entidad"] = df["entidad"].map(entidades)

    # Convertir sexo
    df["sexo"] = df["sexo"].replace({
        1: "Hombre",
        2: "Mujer"
    })

    # Convertir numéricos
    columnas_numericas = [
        "total_asegurados",
        "permanentes_urbanos",
        "permanentes_campo",
        "eventuales_urbanos",
        "eventuales_campo"
    ]

    for col in columnas_numericas:
        if col in df.columns:
            df[col] = (
                pd.to_numeric(
                    df[col],
                    errors="coerce"
                )
                .fillna(0)
                .astype(int)
            )

    # Filtrar registros válidos
    df = df[df["total_asegurados"] > 0]

    # Regiones
    norte = [
        "Baja California",
        "Baja California Sur",
        "Sonora",
        "Chihuahua",
        "Coahuila",
        "Nuevo Leon",
        "Tamaulipas",
        "Sinaloa",
        "Durango"
    ]

    centro = [
        "Jalisco",
        "Guanajuato",
        "Michoacan",
        "Queretaro",
        "Aguascalientes",
        "Colima",
        "Nayarit",
        "San Luis Potosi",
        "Zacatecas",
        "Hidalgo",
        "Ciudad De Mexico",
        "Estado De Mexico",
        "Morelos",
        "Tlaxcala",
        "Puebla"
    ]

    def asignar_region(entidad):
        if entidad in norte:
            return "Norte"
        elif entidad in centro:
            return "Centro"
        else:
            return "Sur-Sureste"

    df["region"] = df["entidad"].apply(
        asignar_region
    )

    print(
        f"Registros tras limpieza: "
        f"{len(df):,}"
    )

    print(
        f"Entidades únicas: "
        f"{df['entidad'].nunique()}"
    )

    print(
        f"Años disponibles: "
        f"{df['anio'].min()} - {df['anio'].max()}"
    )

    return df


if __name__ == "__main__":

    descargar_dataset(
        URL_DATASET,
        CSV_CRUDO
    )

    df = explorar_dataset(
        CSV_CRUDO
    )

    df_limpio = limpiar_dataset(
        df
    )

    os.makedirs(
        os.path.dirname(CSV_LIMPIO),
        exist_ok=True
    )

    df_limpio.to_csv(
        CSV_LIMPIO,
        index=False,
        encoding="utf-8"
    )

    print(
        f"\nDataset limpio guardado en:"
        f" {CSV_LIMPIO}"
    )

    print("\nDescarga y limpieza completadas.")