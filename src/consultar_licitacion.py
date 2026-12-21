
import os
import requests
from dotenv import load_dotenv

# Cargar las variables del archivo .env
load_dotenv()

# Obtener el ticket de acceso
ticket = os.getenv("MERCADOPUBLICO_TICKET")

if not ticket:
    raise ValueError("No se encontró el ticket de acceso en el archivo .env")


def consultar_licitacion(codigo):

    # Dirección de la API
    url = "https://api.mercadopublico.cl/servicios/v1/publico/licitaciones.json"

    # Parámetros de la consulta
    parametros = {
    "codigo": codigo,
    "ticket": ticket
    }

    try:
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

        if (licitacion["comuna"].lower() == comuna.lower()
                and licitacion["monto"] <= monto_maximo):

            licitaciones_filtradas.append(licitacion)

    return licitaciones_filtradas


def consultar_licitaciones_por_fecha(fecha):

    url = "https://api.mercadopublico.cl/servicios/v1/publico/licitaciones.json"

    parametros = {
        "fecha": fecha,
        "ticket": ticket
    }

    try:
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

    detalles = []

    for licitacion in licitaciones:

        codigo = licitacion["CodigoExterno"]

        resultado = consultar_licitacion(codigo)

        if resultado is None:
            print("No se pudieron obtener los detalles de:", codigo)
            continue

        resultado = consultar_licitacion(codigo)

        if resultado is None:
            print("No se pudieron obtener los detalles de:", codigo)
            continue

        detalles.extend(resultado)

    return detalles



resultado = obtener_detalles_por_fecha("20122026")

if resultado:

    print("TOTAL DE LICITACIONES:", len(resultado))

    for licitacion in resultado:

        informacion = extraer_informacion(licitacion)

        print(informacion)

else:
    print("No se encontraron licitaciones.")
