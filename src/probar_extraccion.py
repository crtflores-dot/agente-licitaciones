
import consultar_licitacion as modulo
import requests


# =====================================
# SIMULACIONES
# =====================================

class RespuestaPrueba:

    def __init__(self, datos):
        self.datos = datos

    def json(self):

        if isinstance(self.datos, Exception):
            raise self.datos

        return self.datos


respuesta_simulada = None


def simular_solicitud(url, parametros):
    return respuesta_simulada


def simular_fallo(url, parametros):
    return None


# =====================================
# PRUEBAS CONSULTAR POR CÓDIGO
# =====================================

modulo.realizar_solicitud = simular_solicitud

respuesta_simulada = RespuestaPrueba({
    "Listado": [{"CodigoExterno": "1111-1-LE26"}]
})
print("CASO 1:", modulo.consultar_licitacion("1111-1-LE26"))

respuesta_simulada = RespuestaPrueba({
    "Mensaje": "No se encontraron resultados"
})
print("CASO 2:", modulo.consultar_licitacion("1111-1-LE26"))

respuesta_simulada = RespuestaPrueba({
    "Listado": "No es una lista"
})
print("CASO 3:", modulo.consultar_licitacion("1111-1-LE26"))

respuesta_simulada = RespuestaPrueba([
    {"CodigoExterno": "1111-1-LE26"}
])
print("CASO 4:", modulo.consultar_licitacion("1111-1-LE26"))

respuesta_simulada = RespuestaPrueba(
    requests.exceptions.JSONDecodeError("JSON inválido", "respuesta", 0)
)
print("CASO 5:", modulo.consultar_licitacion("1111-1-LE26"))

modulo.realizar_solicitud = simular_fallo
print("CASO 6:", modulo.consultar_licitacion("1111-1-LE26"))


# =====================================
# PRUEBAS CONSULTAR POR FECHA
# =====================================

modulo.realizar_solicitud = simular_solicitud

respuesta_simulada = RespuestaPrueba({
    "Listado": [
        {"CodigoExterno": "1111-1-LE26"},
        {"CodigoExterno": "2222-2-LE26"}
    ]
})
print("FECHA CASO 1:", modulo.consultar_licitaciones_por_fecha("21122026"))

respuesta_simulada = RespuestaPrueba({
    "Mensaje": "No se encontraron resultados"
})
print("FECHA CASO 2:", modulo.consultar_licitaciones_por_fecha("21122026"))

respuesta_simulada = RespuestaPrueba({
    "Listado": "No es una lista"
})
print("FECHA CASO 3:", modulo.consultar_licitaciones_por_fecha("21122026"))

respuesta_simulada = RespuestaPrueba([
    {"CodigoExterno": "1111-1-LE26"}
])
print("FECHA CASO 4:", modulo.consultar_licitaciones_por_fecha("21122026"))

respuesta_simulada = RespuestaPrueba(
    requests.exceptions.JSONDecodeError("JSON inválido", "respuesta", 0)
)
print("FECHA CASO 5:", modulo.consultar_licitaciones_por_fecha("21122026"))

modulo.realizar_solicitud = simular_fallo
print("FECHA CASO 6:", modulo.consultar_licitaciones_por_fecha("21122026"))


# =====================================
# PRUEBAS OBTENER DETALLES POR FECHA
# =====================================

def simular_consulta_fecha(fecha):
    return licitaciones_simuladas


def simular_consulta_codigo(codigo):

    if codigo == "1111-1-LE26":
        return [{
            "CodigoExterno": codigo,
            "Nombre": "Compra de mobiliario"
        }]

    if codigo == "2222-2-LE26":
        return [{
            "CodigoExterno": codigo,
            "Nombre": "Compra de computadores"
        }]

    return None


modulo.consultar_licitaciones_por_fecha = simular_consulta_fecha
modulo.consultar_licitacion = simular_consulta_codigo


# CASO 1: Dos códigos válidos
licitaciones_simuladas = [
    {"CodigoExterno": "1111-1-LE26"},
    {"CodigoExterno": "2222-2-LE26"}
]
print("DETALLES CASO 1:", modulo.obtener_detalles_por_fecha("21122026"))


# CASO 2: Falta el código
licitaciones_simuladas = [
    {"Nombre": "Compra sin código"},
    {"CodigoExterno": "1111-1-LE26"}
]
print("DETALLES CASO 2:", modulo.obtener_detalles_por_fecha("21122026"))


# CASO 3: Código vacío
licitaciones_simuladas = [
    {"CodigoExterno": ""},
    {"CodigoExterno": "1111-1-LE26"}
]
print("DETALLES CASO 3:", modulo.obtener_detalles_por_fecha("21122026"))


# CASO 4: Código numérico
licitaciones_simuladas = [
    {"CodigoExterno": 12345},
    {"CodigoExterno": "1111-1-LE26"}
]
print("DETALLES CASO 4:", modulo.obtener_detalles_por_fecha("21122026"))


# CASO 5: Registro no es diccionario
licitaciones_simuladas = [
    "Registro incorrecto",
    {"CodigoExterno": "1111-1-LE26"}
]
print("DETALLES CASO 5:", modulo.obtener_detalles_por_fecha("21122026"))


# CASO 6: Consulta por fecha falla
def simular_consulta_fecha_fallida(fecha):
    return None


modulo.consultar_licitaciones_por_fecha = simular_consulta_fecha_fallida

print("DETALLES CASO 6:", modulo.obtener_detalles_por_fecha("21122026"))

# =====================================
# PRUEBAS PROCESAR LICITACIONES
# =====================================

licitaciones_simuladas = [

    {
        "CodigoExterno": "1111-1-LE26",
        "Nombre": "Compra de mobiliario",
        "MontoEstimado": 500000,
        "Moneda": "CLP"
    },

    {
        "CodigoExterno": "2222-2-LE26",
        "Nombre": "Compra de computadores",
        "MontoEstimado": None,
        "Moneda": "CLP"
    },

    {
        "CodigoExterno": "3333-3-LE26",
        "Nombre": "Compra de escritorios",
        "MontoEstimado": 1000000,
        "Moneda": "CLP"
    }

]

print("FUNCIÓN UTILIZADA:", modulo.procesar_licitaciones.__code__.co_filename)

resultado = modulo.procesar_licitaciones(licitaciones_simuladas)

print("RESULTADO PROCESAMIENTO:", resultado)

# =====================================
# PRUEBA AISLADA GUARDAR CONTADOR
# =====================================

import tempfile
import os
import json


# Creamos una carpeta temporal
with tempfile.TemporaryDirectory() as carpeta_temporal:

    # Guardamos la ubicación actual
    ruta_original = os.getcwd()

    # Cambiamos temporalmente a la carpeta de prueba
    os.chdir(carpeta_temporal)

    # Datos simulados del contador
    contador_prueba = {
        "fecha": "2026-12-21",
        "solicitudes": 3,
        "exitosas": 2,
        "fallidas": 1
    }

    # Ejecutamos la función real
    modulo.guardar_contador(contador_prueba)

    # Comprobamos que se creó la carpeta
    carpeta_creada = os.path.exists("data")

    # Comprobamos que se creó el archivo
    archivo_creado = os.path.exists("data/contador_api.json")

    print("CARPETA CREADA:", carpeta_creada)
    print("ARCHIVO CREADO:", archivo_creado)

    # Leemos el archivo generado
    with open("data/contador_api.json", "r", encoding="utf-8") as archivo:
        datos_guardados = json.load(archivo)

    print("DATOS GUARDADOS:", datos_guardados)

    # Restauramos la ubicación original
    os.chdir(ruta_original)
