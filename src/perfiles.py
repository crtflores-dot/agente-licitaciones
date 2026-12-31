import json
from pathlib import Path

from catalogo_rubros import cargar_catalogo


RUTA_PERFILES = Path(__file__).resolve().parent.parent / "data" / "perfiles.json"


def cargar_perfil(nombre):

    with open(RUTA_PERFILES, "r", encoding="utf-8") as archivo:
        perfiles = json.load(archivo)

    for perfil in perfiles:

        if perfil["nombre"] == nombre:
            validar_rubros(perfil)
            return perfil

    raise ValueError(f"No existe el perfil: {nombre}")


def validar_rubros(perfil):

    validos = {rubro["prefijo"] for rubro in cargar_catalogo()}

    for prefijo in perfil.get("prefijos", []):

        if prefijo not in validos:
            raise ValueError(f"Rubro que no está en el catálogo: {prefijo}")