"""Carga, valida y consulta el catálogo local de rubros (data/rubros.json)."""

import copy
import json
import re
import unicodedata
from pathlib import Path


RUTA_CATALOGO = Path(__file__).resolve().parent.parent / "data" / "rubros.json"
CLAVES_REQUERIDAS = ("codigo", "prefijo", "nombres")
PATRON_CODIGO = re.compile(r"[0-9]{8}")
PATRON_PREFIJO = re.compile(r"[0-9]{6}")


class ErrorCatalogoRubros(ValueError):
    """Error al leer o validar el catálogo de rubros."""


def normalizar_texto(texto):
    """Convierte texto a minúsculas, sin tildes y con espacios colapsados."""
    if type(texto) is not str:
        raise ErrorCatalogoRubros("El texto a normalizar debe ser una cadena.")
    limpio = " ".join(texto.split()).lower()
    descompuesto = unicodedata.normalize("NFD", limpio)
    return "".join(
        caracter for caracter in descompuesto
        if unicodedata.category(caracter) != "Mn"
    )


def _validar_catalogo(catalogo):
    if not isinstance(catalogo, list):
        raise ErrorCatalogoRubros("El catálogo debe ser una lista.")
    if not catalogo:
        raise ErrorCatalogoRubros("El catálogo de rubros no puede estar vacío.")

    codigos = set()

    for indice, rubro in enumerate(catalogo):
        if not isinstance(rubro, dict):
            raise ErrorCatalogoRubros(
                f"Cada rubro debe ser un diccionario (posición {indice})."
            )

        if not all(clave in rubro for clave in CLAVES_REQUERIDAS):
            raise ErrorCatalogoRubros(
                f"El rubro en posición {indice} no contiene todos los campos requeridos "
                f"({', '.join(CLAVES_REQUERIDAS)})."
            )

        codigo = rubro["codigo"]
        prefijo = rubro["prefijo"]
        nombres = rubro["nombres"]

        if type(codigo) is not str or not PATRON_CODIGO.fullmatch(codigo):
            raise ErrorCatalogoRubros(
                f"Código inválido: {codigo!r}. Debe ser texto de 8 dígitos ASCII (0-9)."
            )

        if type(prefijo) is not str or not PATRON_PREFIJO.fullmatch(prefijo):
            raise ErrorCatalogoRubros(
                f"Prefijo inválido: {prefijo!r}. Debe ser texto de 6 dígitos ASCII (0-9)."
            )

        if codigo[:6] != prefijo:
            raise ErrorCatalogoRubros(
                f"El prefijo {prefijo!r} no coincide con el código {codigo!r}."
            )

        if codigo in codigos:
            raise ErrorCatalogoRubros(f"Código duplicado: {codigo!r}.")

        if not isinstance(nombres, list) or not nombres:
            raise ErrorCatalogoRubros(
                f"Nombres inválidos para el código {codigo!r}: debe ser una lista no vacía."
            )

        for nombre in nombres:
            if type(nombre) is not str or not nombre.strip():
                raise ErrorCatalogoRubros(
                    f"Nombre inválido en el código {codigo!r}: {nombre!r}. "
                    "Cada elemento debe ser texto no vacío."
                )

        codigos.add(codigo)

    return catalogo


def cargar_catalogo(ruta=RUTA_CATALOGO):
    """Carga y valida el catálogo de rubros desde un archivo JSON."""
    ruta_archivo = Path(ruta)
    try:
        with open(ruta_archivo, "r", encoding="utf-8") as archivo:
            catalogo = json.load(archivo)
    except FileNotFoundError as error:
        raise ErrorCatalogoRubros(
            f"No se encontró el catálogo de rubros en: {ruta_archivo}"
        ) from error
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ErrorCatalogoRubros(
            f"El archivo del catálogo no contiene un JSON UTF-8 válido ({ruta_archivo}): {error}"
        ) from error
    except OSError as error:
        raise ErrorCatalogoRubros(
            f"No se pudo leer el catálogo de rubros ({ruta_archivo}): {error}"
        ) from error

    return _validar_catalogo(catalogo)


def _obtener_catalogo(catalogo=None, ruta=RUTA_CATALOGO):
    if catalogo is None:
        return cargar_catalogo(ruta=ruta)
    return _validar_catalogo(catalogo)


def buscar_por_codigo(codigo, catalogo=None, ruta=RUTA_CATALOGO):
    """Busca un rubro por código exacto de 8 dígitos."""
    if type(codigo) is not str:
        raise ErrorCatalogoRubros("El código debe ser texto.")
    codigo_limpio = codigo.strip()
    if not codigo_limpio:
        return None

    datos = _obtener_catalogo(catalogo=catalogo, ruta=ruta)
    for rubro in datos:
        if rubro["codigo"] == codigo_limpio:
            return copy.deepcopy(rubro)
    return None


def buscar_por_prefijo(prefijo, catalogo=None, ruta=RUTA_CATALOGO):
    """Devuelve todos los rubros que comparten un prefijo de 6 dígitos."""
    if type(prefijo) is not str:
        raise ErrorCatalogoRubros("El prefijo debe ser texto.")
    prefijo_limpio = prefijo.strip()
    if not prefijo_limpio:
        return []

    datos = _obtener_catalogo(catalogo=catalogo, ruta=ruta)
    return [copy.deepcopy(rubro) for rubro in datos if rubro["prefijo"] == prefijo_limpio]


def buscar_por_nombre(nombre, catalogo=None, ruta=RUTA_CATALOGO):
    """Busca rubros cuyo nombre contenga el texto indicado (sin tildes ni mayúsculas)."""
    if type(nombre) is not str:
        raise ErrorCatalogoRubros("El nombre de búsqueda debe ser texto.")
    nombre_norm = normalizar_texto(nombre)
    if not nombre_norm:
        return []

    datos = _obtener_catalogo(catalogo=catalogo, ruta=ruta)
    resultados = []

    for rubro in datos:
        for nombre_rubro in rubro["nombres"]:
            if nombre_norm in normalizar_texto(nombre_rubro):
                resultados.append(copy.deepcopy(rubro))
                break

    return resultados