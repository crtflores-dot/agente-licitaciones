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
from perfiles import cargar_perfil
from almacenamiento import guardar_licitacion, leer_licitacion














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
    guardadas = sum(
        1 for l in seleccion
        if leer_licitacion(l.get("CodigoExterno")) is not None
    )

    print("Publicadas en la lista:", len(publicadas))
    print("A revisar:", len(seleccion), "| ya descargadas:", guardadas)

    detalles = []

    for numero, licitacion in enumerate(seleccion, start=1):

        codigo = licitacion.get("CodigoExterno")

        if not codigo:
            continue

        datos = leer_licitacion(codigo)

        if datos is None:
            print(f"Descargando {numero} de {len(seleccion)}: {codigo}")
            datos = consultar_licitacion(codigo)
            time.sleep(3)

            if not datos:
                print("No se pudieron obtener los detalles de:", codigo)
                continue

            guardar_licitacion(codigo, datos)

        detalles.extend(datos)

    return detalles




PERFIL = cargar_perfil("Build.it")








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