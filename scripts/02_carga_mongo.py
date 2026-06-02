# scripts/02_carga_mongo.py
# Carga del dataset IMSS limpio a MongoDB Local y Atlas

import pandas as pd
from pymongo import MongoClient, ASCENDING
from dotenv import load_dotenv
import os

# Cargar variables de entorno
load_dotenv()

# Configuración MongoDB
MONGO_LOCAL_URI = os.getenv("MONGO_LOCAL_URI")
MONGO_ATLAS_URI = os.getenv("MONGO_ATLAS_URI")

MONGO_LOCAL_DB = os.getenv("MONGO_LOCAL_DB")
MONGO_ATLAS_DB = os.getenv("MONGO_ATLAS_DB")

COLECCION = os.getenv("COLECCION")

CSV_PATH = "data/imss_asegurados_limpio.csv"


def conectar(uri, nombre):
    """Conectar a MongoDB"""

    try:
        client = MongoClient(
            uri,
            serverSelectionTimeoutMS=5000
        )

        client.admin.command("ping")

        print(f"Conexión exitosa a {nombre}")

        return client

    except Exception as e:
        print(f"Error al conectar a {nombre}:")
        print(e)
        raise


def csv_a_documentos(path):
    """Convertir CSV a documentos MongoDB"""

    print(f"\nLeyendo archivo: {path}")

    df = pd.read_csv(
        path,
        encoding="utf-8"
    )

    # Convertir fecha
    df["periodo"] = pd.to_datetime(
        df["periodo"],
        errors="coerce"
    )

    # Columnas numéricas
    columnas_enteras = [
        "total_asegurados",
        "permanentes_urbanos",
        "permanentes_campo",
        "eventuales_urbanos",
        "eventuales_campo",
        "anio",
        "mes"
    ]

    for col in columnas_enteras:

        if col in df.columns:

            df[col] = (
                pd.to_numeric(
                    df[col],
                    errors="coerce"
                )
                .fillna(0)
                .astype(int)
            )

    documentos = df.to_dict(
        orient="records"
    )

    print(
        f"{len(documentos):,} documentos preparados"
    )

    return documentos


def cargar_coleccion(
    client,
    nombre_db,
    nombre_coleccion,
    documentos
):
    """Cargar documentos a MongoDB"""

    db = client[nombre_db]
    coleccion = db[nombre_coleccion]

    print(
        f"\nLimpiando colección {nombre_coleccion}..."
    )

    eliminados = (
        coleccion.delete_many({})
        .deleted_count
    )

    print(
        f"Documentos eliminados: "
        f"{eliminados:,}"
    )

    print("\nInsertando documentos...")

    TAM_LOTE = 5000
    insertados = 0

    for i in range(
        0,
        len(documentos),
        TAM_LOTE
    ):

        lote = documentos[i:i + TAM_LOTE]

        resultado = coleccion.insert_many(
            lote,
            ordered=False
        )

        insertados += len(
            resultado.inserted_ids
        )

        print(
            f"Insertados "
            f"{insertados:,}"
            f"/{len(documentos):,}"
        )

    print("\nCreando índices...")

    coleccion.create_index(
        [("entidad", ASCENDING)],
        name="idx_entidad"
    )

    coleccion.create_index(
        [("anio", ASCENDING)],
        name="idx_anio"
    )

    coleccion.create_index(
        [("region", ASCENDING)],
        name="idx_region"
    )

    coleccion.create_index(
        [
            ("entidad", ASCENDING),
            ("anio", ASCENDING)
        ],
        name="idx_entidad_anio"
    )

    print(
        f"\nCarga completada:"
        f" {insertados:,} documentos"
    )

    print("\nÍndices creados:")

    for indice in coleccion.index_information():
        print(f" - {indice}")


if __name__ == "__main__":

    print("=" * 60)
    print("CARGA DE DATOS A MONGODB")
    print("=" * 60)

    # TODOS los documentos para MongoDB Local
    documentos_local = csv_a_documentos(
        CSV_PATH
    )

    # Solo una muestra para Atlas
    documentos_atlas = documentos_local[:100000]

    # ==================================================
    # MONGODB LOCAL
    # ==================================================

    print("\n" + "=" * 60)
    print("MONGODB LOCAL")
    print("=" * 60)

    client_local = conectar(
        MONGO_LOCAL_URI,
        "MongoDB Local"
    )

    cargar_coleccion(
        client_local,
        MONGO_LOCAL_DB,
        COLECCION,
        documentos_local
    )

    client_local.close()

    # ==================================================
    # MONGODB ATLAS
    # ==================================================

    print("\n" + "=" * 60)
    print("MONGODB ATLAS")
    print("=" * 60)

    client_atlas = conectar(
        MONGO_ATLAS_URI,
        "MongoDB Atlas"
    )

    cargar_coleccion(
        client_atlas,
        MONGO_ATLAS_DB,
        COLECCION,
        documentos_atlas
    )

    client_atlas.close()

    print("\n" + "=" * 60)
    print("PROCESO FINALIZADO")
    print("=" * 60)