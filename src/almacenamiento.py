"""Guarda y lee las licitaciones descargadas, un archivo por código."""

import json
import os
import re
from pathlib import Path


CARPETA_DATOS = Path(__file__).resolve().parent.parent / "data"
CARPETA = CARPETA_DATOS / "licitaciones"


def ruta_licitacion(codigo):

    nombre = re.sub(r"[^A-Za-z0-9-]", "_", str(codigo))

    return CARPETA / f"{nombre}.json"


def leer_licitacion(codigo):

    try:
        with open(ruta_licitacion(codigo), "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except (FileNotFoundError, json.JSONDecodeError):
        return None

    if not isinstance(datos, list) or not datos:
        return None

    return datos


def guardar_licitacion(codigo, datos):

    CARPETA.mkdir(parents=True, exist_ok=True)

    ruta = ruta_licitacion(codigo)
    temporal = ruta.with_suffix(".tmp")

    # Se escribe aparte y luego se reemplaza, para no dañar el archivo
    with open(temporal, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False)

    os.replace(temporal, ruta)


def migrar_cache_antigua():

    copiadas = 0

    # Del archivo más nuevo al más antiguo: gana la copia más reciente
    rutas = sorted(
        CARPETA_DATOS.glob("detalles_*.json"),
        key=lambda r: r.stat().st_mtime,
        reverse=True
    )

    for ruta in rutas:

        with open(ruta, "r", encoding="utf-8") as archivo:
            cache = json.load(archivo)

        if not isinstance(cache, dict):
            print("Formato antiguo, se omite:", ruta.name)
            continue

        for codigo, datos in cache.items():

            if leer_licitacion(codigo) is None:
                guardar_licitacion(codigo, datos)
                copiadas += 1

    return copiadas


if __name__ == "__main__":

    print("Licitaciones copiadas:", migrar_cache_antigua())