import os
import sys
import requests
import json
import time
from datetime import date, timedelta
import re
import unicodedata

from contador import cargar_contador, guardar_contador, registrar_solicitud
from filtros import coincide_rubro, coincidencias
from api import consultar_licitacion, consultar_licitaciones_por_fecha
from validacion import extraer_informacion, procesar_licitaciones














def filtrar_por_comuna(licitaciones, comuna):

    licitaciones_filtradas = []

    if not isinstance(comuna, str):
        return licitaciones_filtradas

    for licitacion in licitaciones:

        comuna_licitacion = licitacion.get("comuna")

        if not isinstance(comuna_licitacion, str):
            continue

        if comuna_licitacion.strip().lower() == comuna.strip().lower():

            licitaciones_filtradas.append(licitacion)

    return licitaciones_filtradas


def filtrar_licitaciones(licitaciones, comuna, monto_maximo):

    licitaciones_filtradas = []

    if not isinstance(comuna, str):
        return licitaciones_filtradas

    for licitacion in licitaciones:

        comuna_licitacion = licitacion.get("comuna")
        monto = licitacion.get("monto")
        moneda = licitacion.get("moneda")


        if moneda != "CLP":
            continue

        if not isinstance(comuna_licitacion, str):
            continue

        if not isinstance(monto, (int, float)) or isinstance(monto, bool):
            continue

        if (comuna_licitacion.strip().lower() == comuna.strip().lower()
                and monto <= monto_maximo):

            licitaciones_filtradas.append(licitacion)

    return licitaciones_filtradas





def obtener_detalles_por_fecha(fecha, maximo=20):

    ruta = os.path.join("data", f"detalles_{fecha}.json")

    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            cache = json.load(archivo)
    except (FileNotFoundError, json.JSONDecodeError):
        cache = {}

    if not isinstance(cache, dict):
        cache = {}

    licitaciones = consultar_licitaciones_por_fecha(fecha)

    if licitaciones is None:
        return None

    # Ordenadas por código, para revisar siempre las mismas primero
    publicadas = sorted(
        (
            l for l in licitaciones
            if isinstance(l, dict) and l.get("CodigoEstado") == 5
        ),
        key=lambda l: str(l.get("CodigoExterno") or "")
    )

    seleccion = publicadas[:maximo]
    guardadas = sum(1 for l in seleccion if l.get("CodigoExterno") in cache)

    print("Publicadas en la lista:", len(publicadas))
    print("A revisar:", len(seleccion), "| ya descargadas:", guardadas)

    detalles = []

    for numero, licitacion in enumerate(seleccion, start=1):

        codigo = licitacion.get("CodigoExterno")

        if not codigo:
            continue

        if codigo not in cache:
            print(f"Descargando {numero} de {len(seleccion)}: {codigo}")
            resultado = consultar_licitacion(codigo)
            time.sleep(3)

            if not resultado:
                print("No se pudieron obtener los detalles de:", codigo)
                continue

            cache[codigo] = resultado
            os.makedirs("data", exist_ok=True)

            # Se escribe aparte y luego se reemplaza: si cortas el
            # programa, el archivo anterior no queda dañado
            with open(ruta + ".tmp", "w", encoding="utf-8") as archivo:
                json.dump(cache, archivo, ensure_ascii=False)

            os.replace(ruta + ".tmp", ruta)

        detalles.extend(cache[codigo])

    return detalles




PERFIL = {
    "nombre": "Build.it",
    "palabras_clave": [
        "cocina",
        "mueble",
        "mobiliario",
        "terminacion",
        "mantencion de inmuebles",
    ],

        "palabras_duda": [
        "conservacion",
        "reparacion",
        "habilitacion",
        "remodelacion",
    ],

    "prefijos": [
        "561017",  # Muebles de oficina
        "561115",  # Estaciones de trabajo y muebles para oficina
        "561117",  # Muebles, escritorios y sistemas no modulares
        "561118",  # Muebles independientes
        "301619",  # Carpintería de terminaciones
        "721016",  # Revestimientos de techos, paredes o metalistería
        "721019",  # Acabados de interiores
    ],
}









if __name__ == "__main__":

    # Usa la fecha indicada (ddmmaaaa) o, si no hay, la de ayer
    if len(sys.argv) > 1:
        fecha = sys.argv[1]
    else:
        fecha = (date.today() - timedelta(days=1)).strftime("%d%m%Y")

    print("FECHA CONSULTADA:", fecha)

    maximo = int(sys.argv[2]) if len(sys.argv) > 2 else 50

    resultado = obtener_detalles_por_fecha(fecha, maximo=maximo)
    if resultado is not None:

        print("TOTAL DE LICITACIONES:", len(resultado))

        licitaciones_procesadas = procesar_licitaciones(resultado)

    else:

        print("No se pudieron obtener las licitaciones.")
        licitaciones_procesadas = []

    print("LICITACIONES COMPATIBLES CON EL PERFIL:")

    for licitacion in licitaciones_procesadas:

        claves = coincidencias(licitacion, PERFIL)
        dudas = coincidencias(licitacion, PERFIL, "palabras_duda")

        rubros = coincide_rubro(licitacion, PERFIL)

        if claves and rubros:
            etiqueta = "SIRVE"
        elif claves or rubros:
            etiqueta = "REVISAR"
        else:
            continue

        monto = licitacion["monto"]
        if monto is None:
            monto = "por verificar"

        print(f"\n[{etiqueta}]", licitacion["codigo"], licitacion["nombre"])
        print("  Palabras:", claves + dudas)
        print("  Rubros:", rubros)
        print("  Comuna compradora:", licitacion["comuna"])
        print("  Monto:", monto, licitacion["moneda"])

    contador = cargar_contador()

    print("RESUMEN DE SOLICITUDES:")
    print(contador)