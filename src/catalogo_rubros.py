import json
from pathlib import Path
import unicodedata


RUTA_CATALOGO = Path(__file__).resolve().parent.parent / "data" / "rubros.json"


def cargar_catalogo():

    with open(RUTA_CATALOGO, "r", encoding="utf-8") as archivo:
        catalogo = json.load(archivo)

    if not isinstance(catalogo, list):
        raise ValueError("El catálogo debe ser una lista.")

    codigos = set()

    for rubro in catalogo:

        if not isinstance(rubro, dict):
            raise ValueError("Cada rubro debe ser un diccionario.")

        if not all(clave in rubro for clave in ["codigo", "prefijo", "nombres"]):
            raise ValueError("Un rubro no contiene todos los campos requeridos.")

        codigo = rubro["codigo"]
        prefijo = rubro["prefijo"]
        nombres = rubro["nombres"]

        if not isinstance(codigo, str) or not codigo.isdigit() or len(codigo) != 8:
            raise ValueError(f"Código inválido: {codigo}")

        if not isinstance(prefijo, str) or not prefijo.isdigit() or len(prefijo) != 6:
            raise ValueError(f"Prefijo inválido: {prefijo}")

        if codigo[:6] != prefijo:
            raise ValueError(f"El prefijo no coincide con el código: {codigo}")

        if codigo in codigos:
            raise ValueError(f"Código duplicado: {codigo}")

        if not isinstance(nombres, list) or not nombres:
            raise ValueError(f"Nombres inválidos para el código: {codigo}")

        codigos.add(codigo)

    return catalogo


def buscar_por_codigo(codigo):

    catalogo = cargar_catalogo()

    for rubro in catalogo:

        if rubro["codigo"] == codigo:
            return rubro

    return None


def buscar_por_prefijo(prefijo):

    catalogo = cargar_catalogo()

    resultados = []

    for rubro in catalogo:

        if rubro["prefijo"] == prefijo:
            resultados.append(rubro)

    return resultados  

def normalizar_texto(texto):

    texto = unicodedata.normalize("NFD", texto.lower())

    return "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )  


def buscar_por_nombre(nombre):

    catalogo = cargar_catalogo()

    nombre = normalizar_texto(nombre)

    resultados = []

    for rubro in catalogo:

        for nombre_rubro in rubro["nombres"]:

            nombre_rubro = normalizar_texto(nombre_rubro)

            if nombre in nombre_rubro:
                resultados.append(rubro)
                break

    return resultados