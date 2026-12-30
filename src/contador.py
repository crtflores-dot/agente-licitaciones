import json
import os
from datetime import date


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
