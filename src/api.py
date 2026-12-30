import os
import time

import requests
from dotenv import load_dotenv

from contador import registrar_solicitud


load_dotenv()

ticket = os.getenv("MERCADOPUBLICO_TICKET")

if not ticket:
    raise ValueError("No se encontró el ticket de acceso en el archivo .env")

def realizar_solicitud(url, parametros):

    intentos = 0

    while intentos < 3:

        intentos += 1

        try:


            respuesta = requests.get(
                url,
                params=parametros,
                timeout=30
            )

            respuesta.raise_for_status()

            registrar_solicitud("exitosa")


            return respuesta

        except requests.exceptions.HTTPError:

            registrar_solicitud("fallida")


            estado = respuesta.status_code

            # 429: límite de solicitudes. 500 a 504: falla del servidor.
            if estado in (429, 500, 502, 503, 504):
                print(f"Error HTTP {estado} (intento {intentos} de 3)")

                if intentos < 3:
                    espera = intentos * 3
                    print(f"Reintentando en {espera} segundos...")
                    time.sleep(espera)

            else:
                print("Error HTTP:", estado)
                return None

        except requests.exceptions.Timeout:

            registrar_solicitud("fallida")

            print("La API tardó demasiado en responder.")
            return None

        except requests.exceptions.ConnectionError:
            registrar_solicitud("fallida")

            print("No fue posible conectar con Mercado Público.")
            return None

        except requests.exceptions.RequestException as error:

            registrar_solicitud("fallida")

            print("Error en la solicitud a Mercado Público:",type(error).__name__)
            return None

    return None

def consultar_licitacion(codigo):

    url = "https://api.mercadopublico.cl/servicios/v1/publico/licitaciones.json"

    parametros = {
        "codigo": codigo,
        "ticket": ticket
    }

    respuesta = realizar_solicitud(url, parametros)

    if respuesta is None:
        return None

    try:

        datos = respuesta.json()

        if not isinstance(datos, dict):
            print("La respuesta de la API no tiene una estructura válida.")
            return None

        licitaciones = datos.get("Listado")

        if not isinstance(licitaciones, list):
            print("Respuesta inesperada:", datos.get("Mensaje"))
            return None

        return licitaciones

    except requests.exceptions.JSONDecodeError:
        print("La respuesta recibida no tiene un formato JSON válido.")
        return None


def consultar_licitaciones_por_fecha(fecha):

    url = "https://api.mercadopublico.cl/servicios/v1/publico/licitaciones.json"

    parametros = {
        "fecha": fecha,
        "ticket": ticket
    }

    respuesta = realizar_solicitud(url, parametros)

    if respuesta is None:
        return None

    try:

        datos = respuesta.json()

        if not isinstance(datos, dict):
            print("La respuesta de la API no tiene una estructura válida.")
            return None

        licitaciones = datos.get("Listado")

        if not isinstance(licitaciones, list):
            print("Respuesta inesperada:", datos.get("Mensaje"))
            return None

        return licitaciones

    except requests.exceptions.JSONDecodeError:
        print("La respuesta recibida no tiene un formato JSON válido.")
        return None
