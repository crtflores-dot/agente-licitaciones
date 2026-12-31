"""Carga y valida perfiles empresariales desde data/perfiles.json."""

import copy
import json
import math
import re
from pathlib import Path

from catalogo_rubros import cargar_catalogo


RUTA_PERFILES = Path(__file__).resolve().parent.parent / "data" / "perfiles.json"


class ErrorPerfil(RuntimeError):
    """Error de lectura, integridad, esquema o validación del perfil empresarial."""


def _es_numero_no_negativo(valor):
    return type(valor) in (int, float) and math.isfinite(valor) and valor >= 0


def _validar_lista_textos(perfil, clave, permitir_none=False):
    if clave not in perfil:
        return None if permitir_none else []

    valor = perfil[clave]
    if permitir_none and valor is None:
        return None

    if not isinstance(valor, list):
        detalle = "una lista de textos o null" if permitir_none else "una lista de textos"
        raise ErrorPerfil(f"El campo '{clave}' debe ser {detalle}.")

    resultado = []
    for item in valor:
        if type(item) is not str or not item.strip():
            raise ErrorPerfil(f"El campo '{clave}' solo puede contener textos no vacíos.")
        resultado.append(item.strip())

    return resultado


def validar_esquema_perfil(perfil):
    """Valida tipos, valores null y rangos del perfil y devuelve una copia limpia."""
    if not isinstance(perfil, dict):
        raise ErrorPerfil("Cada perfil debe ser un objeto JSON.")

    nombre = perfil.get("nombre")
    if type(nombre) is not str or not nombre.strip():
        raise ErrorPerfil("El perfil debe tener un campo 'nombre' de tipo texto no vacío.")

    normalizado = copy.deepcopy(perfil)
    normalizado["nombre"] = nombre.strip()

    for clave in ("palabras_clave", "palabras_duda", "palabras_excluidas"):
        normalizado[clave] = _validar_lista_textos(perfil, clave, permitir_none=False)

    for clave in ("regiones", "comunas"):
        normalizado[clave] = _validar_lista_textos(perfil, clave, permitir_none=True)

    if "prefijos" not in perfil:
        normalizado["prefijos"] = []
    else:
        prefijos = perfil["prefijos"]
        if not isinstance(prefijos, list):
            raise ErrorPerfil("El campo 'prefijos' debe ser una lista de códigos de 6 dígitos.")
        for prefijo in prefijos:
            if type(prefijo) is not str or not re.fullmatch(r"\d{6}", prefijo):
                raise ErrorPerfil(
                    f"Prefijo inválido en el perfil: {prefijo!r}. Debe tener exactamente 6 dígitos."
                )
        normalizado["prefijos"] = list(prefijos)

    monto_minimo = perfil.get("monto_minimo")
    if monto_minimo is not None and not _es_numero_no_negativo(monto_minimo):
        raise ErrorPerfil("El campo 'monto_minimo' debe ser un número no negativo o null.")
    normalizado["monto_minimo"] = monto_minimo

    monto_maximo = perfil.get("monto_maximo")
    if monto_maximo is not None and not _es_numero_no_negativo(monto_maximo):
        raise ErrorPerfil("El campo 'monto_maximo' debe ser un número no negativo o null.")
    normalizado["monto_maximo"] = monto_maximo

    if (
        monto_minimo is not None
        and monto_maximo is not None
        and monto_minimo > monto_maximo
    ):
        raise ErrorPerfil("El campo 'monto_minimo' no puede ser mayor que 'monto_maximo'.")

    if "moneda" not in perfil:
        normalizado["moneda"] = "CLP"
    else:
        moneda = perfil["moneda"]
        if type(moneda) is not str or not moneda.strip():
            raise ErrorPerfil("El campo 'moneda' debe ser un texto no vacío (por ejemplo 'CLP').")
        normalizado["moneda"] = moneda.strip().upper()

    dias_minimos = perfil.get("dias_minimos")
    if dias_minimos is not None and (type(dias_minimos) is not int or dias_minimos < 0):
        raise ErrorPerfil("El campo 'dias_minimos' debe ser un entero no negativo o null.")
    normalizado["dias_minimos"] = dias_minimos

    return normalizado


def validar_rubros(perfil, catalogo=None):
    """Comprueba que cada prefijo del perfil exista en el catálogo de rubros."""
    if not isinstance(perfil, dict):
        raise ErrorPerfil("El perfil debe ser un diccionario válido.")

    if "prefijos" not in perfil:
        prefijos = []
    else:
        prefijos = perfil["prefijos"]
        if not isinstance(prefijos, list):
            raise ErrorPerfil("El campo 'prefijos' debe ser una lista de códigos de 6 dígitos.")
        for prefijo in prefijos:
            if type(prefijo) is not str or not re.fullmatch(r"\d{6}", prefijo):
                raise ErrorPerfil(
                    f"Prefijo inválido en el perfil: {prefijo!r}. Debe tener exactamente 6 dígitos."
                )

    if not prefijos:
        return []

    if catalogo is None:
        try:
            catalogo = cargar_catalogo()
        except Exception as error:
            raise ErrorPerfil(f"No se pudo cargar el catálogo de rubros: {error}") from error

    if not isinstance(catalogo, list):
        raise ErrorPerfil("El catálogo de rubros no tiene una estructura válida.")

    validos = set()
    for rubro in catalogo:
        if not isinstance(rubro, dict) or type(rubro.get("prefijo")) is not str:
            raise ErrorPerfil("El catálogo de rubros contiene una entrada inválida.")
        validos.add(rubro["prefijo"])

    for prefijo in prefijos:
        if prefijo not in validos:
            raise ErrorPerfil(f"Rubro que no está en el catálogo: {prefijo}")

    return list(prefijos)


def cargar_perfil(nombre, ruta=RUTA_PERFILES, catalogo=None):
    """Carga, valida el esquema y comprueba los rubros del perfil solicitado."""
    if type(nombre) is not str or not nombre.strip():
        raise ValueError("El nombre del perfil debe ser un texto no vacío.")

    nombre_buscado = nombre.strip()
    ruta = Path(ruta)

    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            perfiles = json.load(archivo)
    except FileNotFoundError as error:
        raise ErrorPerfil(f"No se encontró el archivo de perfiles ({ruta.name}).") from error
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ErrorPerfil(f"El archivo de perfiles está dañado ({ruta.name}): {error}") from error
    except OSError as error:
        raise ErrorPerfil(f"No se pudo leer el archivo de perfiles ({ruta.name}): {error}") from error

    if not isinstance(perfiles, list):
        raise ErrorPerfil(f"El archivo de perfiles debe contener una lista ({ruta.name}).")

    nombres_vistos = set()
    encontrado = None

    for pos, entrada in enumerate(perfiles):
        if not isinstance(entrada, dict):
            raise ErrorPerfil(f"Entrada inválida en posición {pos} de {ruta.name}: debe ser un objeto.")

        nombre_entrada = entrada.get("nombre")
        if type(nombre_entrada) is not str or not nombre_entrada.strip():
            raise ErrorPerfil(f"Entrada en posición {pos} de {ruta.name} sin 'nombre' válido.")

        clave_nombre = " ".join(nombre_entrada.split()).casefold()
        if clave_nombre in nombres_vistos:
            raise ErrorPerfil(f"Perfil duplicado en {ruta.name}: {nombre_entrada!r}.")
        nombres_vistos.add(clave_nombre)

        if nombre_entrada.strip() == nombre_buscado:
            encontrado = entrada

    if encontrado is None:
        raise ErrorPerfil(f"No existe el perfil: {nombre_buscado}")

    perfil_validado = validar_esquema_perfil(encontrado)
    validar_rubros(perfil_validado, catalogo=catalogo)

    return perfil_validado