
import os
import requests
from dotenv import load_dotenv
import json
import time

# Cargar las variables del archivo .env
load_dotenv()

# Obtener el ticket de acceso
ticket = os.getenv("MERCADOPUBLICO_TICKET")

if not ticket:
    raise ValueError("No se encontró el ticket de acceso en el archivo .env")


def cargar_contador():

    with open("data/contador_api.json", "r", encoding="utf-8") as archivo:

        contador = json.load(archivo)

    return contador

def guardar_contador(contador):

    with open("data/contador_api.json", "w", encoding="utf-8") as archivo:

        json.dump(contador, archivo, indent=4)


def registrar_solicitud():

    contador = cargar_contador()

    contador["solicitudes"] += 1

    guardar_contador(contador)


def consultar_licitacion(codigo):

    # Dirección de la API
    url = "https://api.mercadopublico.cl/servicios/v1/publico/licitaciones.json"

    # Parámetros de la consulta
    parametros = {
    "codigo": codigo,
    "ticket": ticket
    }

    try:

        time.sleep(2)


        registrar_solicitud()
        # Enviar solicitud a la API
        respuesta = requests.get(
            url,
            params=parametros,
            timeout=30
        )

        respuesta.raise_for_status()

        # Convertir respuesta JSON a datos de Python
        datos = respuesta.json()

        # Obtener la lista de licitaciones
        licitaciones = datos["Listado"]

        return licitaciones

    except requests.exceptions.Timeout:
        print("La API tardó demasiado en responder.")

    except requests.exceptions.ConnectionError:
        print("No fue posible conectar con Mercado Público.")

    except requests.exceptions.HTTPError:
        print("La API respondió con un error HTTP:", respuesta.status_code)

    except requests.exceptions.JSONDecodeError:
        print("La respuesta recibida no tiene un formato JSON válido.")

def extraer_informacion(licitacion):


    informacion = {
        "codigo": licitacion["CodigoExterno"],
        "nombre": licitacion["Nombre"],
        "estado": licitacion["Estado"],
        "organismo": licitacion["Comprador"]["NombreOrganismo"],
        "comuna": licitacion["Comprador"]["ComunaUnidad"],
        "monto": licitacion["MontoEstimado"],
        "visibilidad_monto": licitacion["VisibilidadMonto"],
        "tipo_estimacion": licitacion["Estimacion"],
        "fecha_cierre": licitacion["Fechas"]["FechaCierre"]
    }

    

    return informacion

def procesar_licitaciones(licitaciones):

    licitaciones_procesadas = []

    for licitacion in licitaciones:

        informacion = extraer_informacion(licitacion)

        licitaciones_procesadas.append(informacion)

    return licitaciones_procesadas

def filtrar_por_comuna(licitaciones, comuna):

    licitaciones_filtradas = []

    for licitacion in licitaciones:

        if licitacion["comuna"].lower() == comuna.lower():

            licitaciones_filtradas.append(licitacion)

    return licitaciones_filtradas

def filtrar_por_monto(licitaciones, monto_maximo):

    licitaciones_filtradas = []

    for licitacion in licitaciones:

        if licitacion["monto"] <= monto_maximo:

            licitaciones_filtradas.append(licitacion)

    return licitaciones_filtradas

def filtrar_licitaciones(licitaciones, comuna, monto_maximo):

    licitaciones_filtradas = []

    for licitacion in licitaciones:

        monto = licitacion["monto"]

        if monto is None:
            continue

        if (licitacion["comuna"].lower() == comuna.lower()
                and monto <= monto_maximo):

            licitaciones_filtradas.append(licitacion)

    return licitaciones_filtradas


def consultar_licitaciones_por_fecha(fecha):

    url = "https://api.mercadopublico.cl/servicios/v1/publico/licitaciones.json"

    parametros = {
        "fecha": fecha,
        "ticket": ticket
    }

    try:


        time.sleep(2)

        registrar_solicitud()
        respuesta = requests.get(
            url,
            params=parametros,
            timeout=30
        )

        respuesta.raise_for_status()

        datos = respuesta.json()

        licitaciones = datos["Listado"]

        return licitaciones

    except requests.exceptions.Timeout:
        print("La API tardó demasiado en responder.")

    except requests.exceptions.ConnectionError:
        print("No fue posible conectar con Mercado Público.")

    except requests.exceptions.HTTPError:
        print("La API respondió con un error HTTP:", respuesta.status_code)

    except requests.exceptions.JSONDecodeError:
        print("La respuesta recibida no tiene un formato JSON válido.")


def obtener_detalles_por_fecha(fecha):

    licitaciones = consultar_licitaciones_por_fecha(fecha)

    if licitaciones is None:
        return None 

    detalles = []

    for licitacion in licitaciones:

        codigo = licitacion["CodigoExterno"]

        resultado = consultar_licitacion(codigo)

        if resultado is None:
            print("No se pudieron obtener los detalles de:", codigo)
            continue
        detalles.extend(resultado)

    return detalles


def filtrar_por_monto(licitaciones, monto_maximo):

    filtradas = []

    for licitacion in licitaciones:

        monto = licitacion["monto"]

        if monto is None:
            continue

        if monto <= monto_maximo:
            filtradas.append(licitacion)

    return filtradas



resultado = obtener_detalles_por_fecha("20122026")

if resultado:

    print("TOTAL DE LICITACIONES:", len(resultado))

    for licitacion in resultado:

        informacion = extraer_informacion(licitacion)

        print(informacion)

else:
    print("No se encontraron licitaciones.")

contador = cargar_contador()

print(contador)
print("Solicitudes:", contador["solicitudes"])

licitaciones_procesadas = procesar_licitaciones(resultado)

resultado_monto = filtrar_por_monto(licitaciones_procesadas, 15000000)

print("LICITACIONES QUE CUMPLEN EL MONTO:")

for licitacion in resultado_monto:
    print(licitacion["codigo"], licitacion["monto"])

resultado_comuna = filtrar_por_comuna(
    licitaciones_procesadas,
    "Punta Arenas"
)

print("LICITACIONES DE PUNTA ARENAS:")

for licitacion in resultado_comuna:
    print(licitacion["codigo"], licitacion["comuna"])


resultado_combinado = filtrar_licitaciones(
    licitaciones_procesadas,
    "Punta Arenas",
    15000000
)

print("LICITACIONES QUE CUMPLEN AMBOS FILTROS:")

for licitacion in resultado_combinado:
    print(licitacion["codigo"], licitacion["comuna"], licitacion["monto"])

