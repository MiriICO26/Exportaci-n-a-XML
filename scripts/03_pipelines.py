# scripts/03_pipelines.py
# Aggregation Pipelines del IMSS ejecutados desde Python con pymongo

from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

# =====================================================
# CONEXIONES
# =====================================================

def conectar_local():
    client = MongoClient(os.getenv("MONGO_LOCAL_URI"))
    db = client[os.getenv("MONGO_LOCAL_DB")]
    return db[os.getenv("COLECCION")]


def conectar_atlas():
    client = MongoClient(os.getenv("MONGO_ATLAS_URI"))
    db = client[os.getenv("MONGO_ATLAS_DB")]
    return db[os.getenv("COLECCION")]


# =====================================================
# PIPELINE 1
# Top entidades por asegurados
# =====================================================

def p1_por_entidad(col, anio=2024):

    return list(col.aggregate([
        {
            "$match": {
                "anio": anio
            }
        },
        {
            "$group": {
                "_id": "$entidad",
                "total": {
                    "$sum": "$total_asegurados"
                }
            }
        },
        {
            "$sort": {
                "total": -1
            }
        }
    ]))


# =====================================================
# PIPELINE 2
# Evolución temporal nacional
# =====================================================

def p2_evolucion_temporal(col):

    return list(col.aggregate([
        {
            "$group": {
                "_id": {
                    "anio": "$anio",
                    "mes": "$mes"
                },
                "total": {
                    "$sum": "$total_asegurados"
                }
            }
        },
        {
            "$sort": {
                "_id.anio": 1,
                "_id.mes": 1
            }
        },
        {
            "$project": {
                "_id": 0,
                "anio": "$_id.anio",
                "mes": "$_id.mes",
                "total": 1
            }
        }
    ]))


# =====================================================
# PIPELINE 3
# Distribución por sexo
# =====================================================

def p3_por_sexo(col):

    return list(col.aggregate([
        {
            "$group": {
                "_id": "$sexo",
                "total": {
                    "$sum": "$total_asegurados"
                },
                "promedio": {
                    "$avg": "$total_asegurados"
                }
            }
        },
        {
            "$sort": {
                "total": -1
            }
        }
    ]))


# =====================================================
# PIPELINE 4
# Tipos de trabajador
# =====================================================

def p4_tipo_trabajador(col, anio=2024):

    return list(col.aggregate([
        {
            "$match": {
                "anio": anio
            }
        },
        {
            "$group": {
                "_id": None,
                "permanentes_urbanos": {
                    "$sum": "$permanentes_urbanos"
                },
                "permanentes_campo": {
                    "$sum": "$permanentes_campo"
                },
                "eventuales_urbanos": {
                    "$sum": "$eventuales_urbanos"
                },
                "eventuales_campo": {
                    "$sum": "$eventuales_campo"
                },
                "total": {
                    "$sum": "$total_asegurados"
                }
            }
        }
    ]))


# =====================================================
# PIPELINE 5
# Asegurados por región
# =====================================================

def p5_por_region(col, anio=2024):

    return list(col.aggregate([
        {
            "$match": {
                "anio": anio
            }
        },
        {
            "$group": {
                "_id": "$region",
                "total": {
                    "$sum": "$total_asegurados"
                }
            }
        },
        {
            "$sort": {
                "total": -1
            }
        }
    ]))


# =====================================================
# PIPELINE 6
# Crecimiento 2015 vs 2024
# =====================================================

def p6_top_crecimiento(col):

    return list(col.aggregate([
        {
            "$match": {
                "anio": {
                    "$in": [2015, 2024]
                }
            }
        },
        {
            "$group": {
                "_id": {
                    "entidad": "$entidad",
                    "anio": "$anio"
                },
                "total": {
                    "$sum": "$total_asegurados"
                }
            }
        },
        {
            "$sort": {
                "_id.entidad": 1,
                "_id.anio": 1
            }
        },
        {
            "$group": {
                "_id": "$_id.entidad",
                "datos": {
                    "$push": "$total"
                }
            }
        },
        {
            "$project": {
                "crecimiento_abs": {
                    "$cond": [
                        {
                            "$eq": [
                                {"$size": "$datos"},
                                2
                            ]
                        },
                        {
                            "$subtract": [
                                {"$arrayElemAt": ["$datos", 1]},
                                {"$arrayElemAt": ["$datos", 0]}
                            ]
                        },
                        0
                    ]
                }
            }
        },
        {
            "$sort": {
                "crecimiento_abs": -1
            }
        },
        {
            "$limit": 10
        }
    ]))


# =====================================================
# MAIN
# =====================================================

if __name__ == "__main__":

    print("=" * 60)
    print("PIPELINES DE AGREGACIÓN IMSS")
    print("=" * 60)

    col = conectar_local()

    pipelines = {
        "P1 - Por entidad (2024)": p1_por_entidad(col),
        "P2 - Evolución temporal": p2_evolucion_temporal(col),
        "P3 - Por sexo": p3_por_sexo(col),
        "P4 - Tipo trabajador (2024)": p4_tipo_trabajador(col),
        "P5 - Por región (2024)": p5_por_region(col),
        "P6 - Top crecimiento": p6_top_crecimiento(col)
    }

    for nombre, datos in pipelines.items():

        print(f"\n{'='*60}")
        print(nombre)
        print(f"Resultados: {len(datos)}")
        print(f"{'='*60}")

        for fila in datos[:5]:
            print(fila)

    print("\nPipelines ejecutados correctamente.")