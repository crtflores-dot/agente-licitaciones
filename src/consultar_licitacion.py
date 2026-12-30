import os
import sys
import requests
from dotenv import load_dotenv
import json
import time
from datetime import date, timedelta
import re
import unicodedata

# Cargar las variables del archivo .env
load_dotenv()

# Obtener el ticket de acceso
ticket = os.getenv("MERCADOPUBLICO_TICKET")

if not ticket:
    raise ValueError("No se encontró el ticket de acceso en el archivo .env")


def validar_contador(contador):
    

    if not isinstance(contador, dict):
        return False

    lista_json = ["fecha", "solicitudes", "exitosas", "fallidas"]
    
    if not all(clave in contador for clave in lista_json):
        return False


    if type(contador["fecha"]) != str:
        return False

    try:
        date.fromisoformat(contador["fecha"])

    except ValueError:
        return False



    if (type(contador["solicitudes"]) != int
        or type(contador["exitosas"]) != int
        or type(contador["fallidas"]) != int):
        return False

    if (contador["solicitudes"] < 0
        or contador["exitosas"] < 0
        or contador["fallidas"] < 0):
        return False

    if contador["solicitudes"] != contador["exitosas"] + contador["fallidas"]:
        return False

    return True



def guardar_contador(contador):

    os.makedirs("data", exist_ok=True)

    with open("data/contador_api.json", "w", encoding="utf-8") as archivo:
        json.dump(contador, archivo, indent=4)


def cargar_contador():

    fecha_actual = str(date.today())

    contador_inicial = {
        "fecha": fecha_actual,
        "solicitudes": 0,
        "exitosas": 0,
        "fallidas": 0
    }

    try:

        if os.path.exists("data/contador_api.json"):

            with open("data/contador_api.json", "r", encoding="utf-8") as archivo:

                contador = json.load(archivo)


                if not validar_contador(contador):
                    contador = contador_inicial.copy()
                    guardar_contador(contador)

        else:

            contador = contador_inicial.copy()
            guardar_contador(contador)

    except (json.JSONDecodeError, FileNotFoundError):

        contador = contador_inicial.copy()
        guardar_contador(contador)

    if contador["fecha"] != fecha_actual:

        contador["fecha"] = fecha_actual
        contador["solicitudes"] = 0
        contador["exitosas"] = 0
        contador["fallidas"] = 0

        guardar_contador(contador)

    return contador


def registrar_solicitud(resultado):

    contador = cargar_contador()

    contador["solicitudes"] += 1

    if resultado == "exitosa":
        contador["exitosas"] += 1

    elif resultado == "fallida":
        contador["fallidas"] += 1

    guardar_contador(contador)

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


def extraer_informacion(licitacion):

    comprador = licitacion.get("Comprador")

    if isinstance(comprador, dict):
        organismo = comprador.get("NombreOrganismo")
        comuna = comprador.get("ComunaUnidad")
    else:
        organismo = None
        comuna = None

    fechas = licitacion.get("Fechas")

    if isinstance(fechas, dict):
        fecha_cierre = fechas.get("FechaCierre")
    else:
        fecha_cierre = None

    monto = licitacion.get("MontoEstimado")
    moneda = licitacion.get("Moneda")

    if type(monto) == bool:
        monto = None
    else:
        try:
            monto = float(monto)

            if monto < 0:
                monto = None

        except (ValueError, TypeError):
            monto = None

    items = licitacion.get("Items")
    listado = items.get("Listado") if isinstance(items, dict) else None

    informacion = {
        "codigo": licitacion.get("CodigoExterno"),
        "nombre": licitacion.get("Nombre"),
        "estado": licitacion.get("Estado"),
        "organismo": organismo,
        "comuna": comuna,
        "monto": monto,
        "moneda": moneda,
        "visibilidad_monto": licitacion.get("VisibilidadMonto"),
        "tipo_estimacion": licitacion.get("Estimacion"),
        "fecha_cierre": fecha_cierre
    }

    informacion["descripcion"] = licitacion.get("Descripcion") or ""

    informacion["productos"] = [
        f"{i.get('NombreProducto') or ''} {i.get('Categoria') or ''}"
        for i in (listado or []) if isinstance(i, dict)
    ]

    informacion["codigos"] = [
        str(i.get("CodigoProducto") or "")
        for i in (listado or []) if isinstance(i, dict)
    ]

    return informacion


def procesar_licitaciones(licitaciones):

    if not isinstance(licitaciones, list):
        return None

    licitaciones_procesadas = []
    contador_sin_monto = 0

    for licitacion in licitaciones:

        if not isinstance(licitacion, dict):
            continue

        codigo = licitacion.get("CodigoExterno")
        nombre = licitacion.get("Nombre")

        if (not isinstance(codigo, str) or not codigo.strip()
            or not isinstance(nombre, str) or not nombre.strip()):
            continue

        licitacion["CodigoExterno"] = codigo.strip()
        licitacion["Nombre"] = nombre.strip()

        informacion = extraer_informacion(licitacion)

        if informacion.get("monto") is None:
            contador_sin_monto += 1

        licitaciones_procesadas.append(informacion)

    print("Licitaciones sin monto:", contador_sin_monto)

    return licitaciones_procesadas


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


def normalizar(texto):

    texto = unicodedata.normalize("NFD", texto.lower())

    return "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )


def coincidencias(licitacion, perfil, lista="palabras_clave"):

    texto = normalizar(" ".join(
        [licitacion["nombre"], licitacion["descripcion"]]
        + licitacion["productos"]
    ))

    return [
        palabra for palabra in perfil[lista]
        if re.search(rf"\b{re.escape(palabra)}(s|es)?\b", texto)
    ]


def coincide_rubro(licitacion, perfil):

    prefijos = set(perfil.get("prefijos", []))

    return [
        codigo for codigo in licitacion["codigos"]
        if codigo[:6] in prefijos
    ]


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