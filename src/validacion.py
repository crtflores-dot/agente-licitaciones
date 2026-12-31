"""Extrae, normaliza y valida respuestas JSON de la API de Mercado Público."""

import copy
import hashlib
import json
import math
import unicodedata
from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


CAMPOS_IMPORTANTES = (
    "estado",
    "organismo",
    "monto",
    "moneda",
    "fecha_cierre",
    "productos",
    "codigos_clasificacion",
)

ESTADOS_CAMPO_PERMITIDOS = ("valido", "ausente", "invalido", "no_aplicable")


class ErrorValidacion(RuntimeError):
    """Error de configuración o entorno en el módulo de validación."""


def _ahora_chile_iso():
    try:
        zona = ZoneInfo("America/Santiago")
    except ZoneInfoNotFoundError as error:
        raise ErrorValidacion(
            "No se encontró la zona horaria 'America/Santiago'. "
            "En Windows suele solucionarse ejecutando: pip install tzdata"
        ) from error
    return datetime.now(zona).isoformat(timespec="seconds")


def _normalizar_texto(valor):
    """Limpia espacios, saltos y tabs. Retorna (valor_or_None, tipo_valido)."""
    if valor is None:
        return None, True
    if type(valor) is not str:
        return None, False
    limpio = " ".join(valor.split())
    if not limpio:
        return None, True
    return limpio, True


def _normalizar_comparacion(texto):
    texto_nfd = unicodedata.normalize("NFD", texto.lower())
    sin_tildes = "".join(c for c in texto_nfd if unicodedata.category(c) != "Mn")
    return " ".join(sin_tildes.split())


def _canonico(valor):
    if valor is None:
        return {"t": "none", "v": None}
    if type(valor) is bool:
        return {"t": "bool", "v": valor}
    if type(valor) is int:
        return {"t": "num", "v": float(valor)}
    if type(valor) is float:
        if not math.isfinite(valor):
            return {"t": "num_especial", "v": str(valor)}
        return {"t": "num", "v": valor}
    if type(valor) is str:
        return {"t": "str", "v": _normalizar_comparacion(valor)}
    if isinstance(valor, list):
        items = sorted(
            json.dumps(_canonico(x), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
            for x in valor
        )
        return {"t": "list", "v": items}
    if isinstance(valor, dict):
        return {
            "t": "dict",
            "v": {_normalizar_comparacion(str(k)): _canonico(v) for k, v in valor.items()},
        }
    return {"t": "otro", "v": _normalizar_comparacion(str(valor))}


def _huella(valor):
    serializado = json.dumps(
        _canonico(valor),
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    return hashlib.sha256(serializado.encode("utf-8")).hexdigest()


def _normalizar_fecha_iso(valor):
    """Parsea fechas ISO (incluyendo fracciones de segundo irregulares en Python 3.11+)."""
    if valor is None:
        return None, "ausente"
    if type(valor) is not str:
        return None, "invalido"

    limpio = valor.strip()
    if not limpio:
        return None, "ausente"

    try:
        if "T" not in limpio and "t" not in limpio and " " not in limpio:
            return date.fromisoformat(limpio).isoformat(), "valido"
        return datetime.fromisoformat(limpio).isoformat(), "valido"
    except ValueError:
        return None, "invalido"


def _normalizar_numero_no_negativo(valor):
    if valor is None:
        return None, "ausente"
    if type(valor) is bool:
        return None, "invalido"
    if type(valor) is int:
        if valor < 0:
            return None, "invalido"
        return valor, "valido"
    if type(valor) is float:
        if not math.isfinite(valor) or valor < 0:
            return None, "invalido"
        return valor, "valido"
    if type(valor) is str:
        limpio = valor.strip()
        if not limpio:
            return None, "ausente"
        try:
            numero = float(limpio)
        except ValueError:
            return None, "invalido"
        if not math.isfinite(numero) or numero < 0:
            return None, "invalido"
        return numero, "valido"
    return None, "invalido"


def _normalizar_entero(valor):
    if valor is None:
        return None, "ausente"
    if type(valor) is bool:
        return None, "invalido"
    if type(valor) is int:
        return valor, "valido"
    if type(valor) is str:
        limpio = valor.strip()
        if not limpio:
            return None, "ausente"
        try:
            return int(limpio), "valido"
        except ValueError:
            return None, "invalido"
    return None, "invalido"


def _normalizar_codigo_clasificacion(valor):
    """Normaliza CodigoProducto/CodigoCategoria sin inventar valores ni aceptar '0'."""
    if valor is None:
        return None, "ausente"
    if type(valor) is bool:
        return None, "invalido"
    if type(valor) is int:
        if valor < 0:
            return None, "invalido"
        if valor == 0:
            return None, "ausente"
        return str(valor), "valido"
    if type(valor) is str:
        limpio = " ".join(valor.split())
        if not limpio:
            return None, "ausente"
        if limpio.isdigit() and int(limpio) == 0:
            return None, "ausente"
        return limpio, "valido"
    return None, "invalido"


def _normalizar_estimacion(valor):
    """Conserva el indicador crudo de Estimacion sin inventar etiquetas no confirmadas."""
    if valor is None:
        return None, "ausente"
    if type(valor) is bool:
        return None, "invalido"
    if type(valor) is int:
        return valor, "valido"
    if type(valor) is float:
        if not math.isfinite(valor):
            return None, "invalido"
        return valor, "valido"
    if type(valor) is str:
        limpio, valido = _normalizar_texto(valor)
        if not valido:
            return None, "invalido"
        if limpio is None:
            return None, "ausente"
        return limpio, "valido"
    return None, "invalido"


def _evaluar_umbral_campos(estados_campos):
    campos_validos = []
    campos_ausentes = []
    campos_invalidos = []
    campos_no_aplicables = []

    for campo in CAMPOS_IMPORTANTES:
        estado = estados_campos.get(campo, "ausente")
        if estado == "valido":
            campos_validos.append(campo)
        elif estado == "no_aplicable":
            campos_no_aplicables.append(campo)
        elif estado == "invalido":
            campos_invalidos.append(campo)
        else:
            campos_ausentes.append(campo)

    sin_utilizable = campos_ausentes + campos_invalidos
    cantidad_faltante = len(sin_utilizable)

    if cantidad_faltante == 0:
        estado_validacion = "valida"
        motivo_apartada = None
    elif cantidad_faltante <= 3:
        estado_validacion = "incompleta"
        motivo_apartada = None
    else:
        estado_validacion = "apartada"
        motivo_apartada = (
            f"Más de 3 campos importantes sin información utilizable "
            f"({cantidad_faltante}/7): {', '.join(sin_utilizable)}"
        )

    return {
        "estado_validacion": estado_validacion,
        "campos_validos": campos_validos,
        "campos_ausentes": campos_ausentes,
        "campos_invalidos": campos_invalidos,
        "campos_no_aplicables": campos_no_aplicables,
        "motivo_apartada": motivo_apartada,
    }


def _construir_resultado_validacion(
    codigo,
    estados_campos,
    inconsistencias=None,
    campos_pendientes_actualizacion=None,
):
    umbral = _evaluar_umbral_campos(estados_campos)
    lista_inc = copy.deepcopy(list(inconsistencias or []))
    lista_pend = sorted(set(campos_pendientes_actualizacion or []))

    estado_consistencia = (
        "con_inconsistencia" if lista_inc else "sin_inconsistencias"
    )

    return {
        "codigo": codigo,
        "estado_validacion": umbral["estado_validacion"],
        "estado_consistencia": estado_consistencia,
        "estados_campos": {campo: estados_campos.get(campo, "ausente") for campo in CAMPOS_IMPORTANTES},
        "campos_validos": umbral["campos_validos"],
        "campos_ausentes": umbral["campos_ausentes"],
        "campos_invalidos": umbral["campos_invalidos"],
        "campos_no_aplicables": umbral["campos_no_aplicables"],
        "campos_pendientes_actualizacion": lista_pend,
        "inconsistencias": lista_inc,
        "motivo_apartada": umbral["motivo_apartada"],
        "fecha_evaluacion": _ahora_chile_iso(),
    }


def _validar_estructura_respuesta(respuesta_json):
    """Comprueba estructura general y evita confundir un Mensaje de error con lista vacía."""
    if not isinstance(respuesta_json, dict):
        return {
            "respuesta_valida": False,
            "motivo_rechazo": "estructura_invalida",
            "codigo_api": None,
            "mensaje_api": None,
            "listado": None,
        }

    codigo_api = respuesta_json.get("Codigo")
    mensaje_raw = respuesta_json.get("Mensaje")
    mensaje_api, _ = _normalizar_texto(mensaje_raw)
    if mensaje_api is None and mensaje_raw is not None:
        mensaje_api = str(mensaje_raw)

    listado = respuesta_json.get("Listado")

    if not isinstance(listado, list):
        motivo = "error_api" if mensaje_api else "estructura_invalida"
        return {
            "respuesta_valida": False,
            "motivo_rechazo": motivo,
            "codigo_api": codigo_api,
            "mensaje_api": mensaje_api,
            "listado": None,
        }

    if len(listado) == 0 and mensaje_api:
        return {
            "respuesta_valida": False,
            "motivo_rechazo": "error_api",
            "codigo_api": codigo_api,
            "mensaje_api": mensaje_api,
            "listado": None,
        }

    return {
        "respuesta_valida": True,
        "motivo_rechazo": None,
        "codigo_api": codigo_api,
        "mensaje_api": mensaje_api,
        "listado": listado,
    }


def _extraer_codigo_externo(item):
    if not isinstance(item, dict):
        return None
    codigo, valido = _normalizar_texto(item.get("CodigoExterno"))
    if not valido or codigo is None:
        return None
    return codigo


def _comparar_diccionarios_campos(base, alternativo, prefijo=""):
    """Encuentra campos con valores distintos para registrar contradicciones."""
    diferencias = []
    claves = sorted(set(base.keys()) | set(alternativo.keys()))
    for clave in claves:
        ruta = f"{prefijo}.{clave}" if prefijo else clave
        v1 = base.get(clave)
        v2 = alternativo.get(clave)
        if v1 is None and v2 is None:
            continue
        if isinstance(v1, dict) and isinstance(v2, dict):
            diferencias.extend(_comparar_diccionarios_campos(v1, v2, prefijo=ruta))
        elif _huella(v1) != _huella(v2):
            diferencias.append((ruta, v1, v2))
    return diferencias


def _extraer_productos_y_codigos(licitacion_raw, inconsistencias):
    """Extrae Items.Listado conservando la descripción individual y los códigos asociados."""
    items = licitacion_raw.get("Items")
    if items is None:
        return [], [], "ausente", "ausente", []

    if not isinstance(items, dict):
        inconsistencias.append({
            "origen": "validacion",
            "campo": "productos",
            "valor_existente": None,
            "valor_nuevo": type(items).__name__,
            "motivo": "El campo Items no es un objeto válido.",
        })
        return [], [], "invalido", "invalido", []

    listado = items.get("Listado")
    if listado is None:
        return [], [], "ausente", "ausente", []

    if not isinstance(listado, list):
        inconsistencias.append({
            "origen": "validacion",
            "campo": "productos",
            "valor_existente": None,
            "valor_nuevo": type(listado).__name__,
            "motivo": "El campo Items.Listado no es una lista válida.",
        })
        return [], [], "invalido", "invalido", []

    if len(listado) == 0:
        return [], [], "ausente", "ausente", []

    productos = []
    huellas_vistas = set()
    duplicados = []
    items_invalidos = 0
    codigos_invalidos = 0

    for pos, raw in enumerate(listado):
        if not isinstance(raw, dict):
            items_invalidos += 1
            inconsistencias.append({
                "origen": "validacion",
                "campo": f"productos[{pos}]",
                "valor_existente": None,
                "valor_nuevo": type(raw).__name__,
                "motivo": "Elemento de Items.Listado con tipo inválido; se omite solo ese ítem.",
            })
            continue

        cod_prod, est_cod_prod = _normalizar_codigo_clasificacion(raw.get("CodigoProducto"))
        cod_cat, est_cod_cat = _normalizar_codigo_clasificacion(raw.get("CodigoCategoria"))
        categoria, est_cat = _normalizar_texto(raw.get("Categoria"))
        nombre_prod, est_nom = _normalizar_texto(raw.get("NombreProducto"))
        descripcion, est_desc = _normalizar_texto(raw.get("Descripcion"))
        unidad, est_uni = _normalizar_texto(raw.get("UnidadMedida"))
        cantidad, est_cant = _normalizar_numero_no_negativo(raw.get("Cantidad"))

        if est_cod_prod == "invalido":
            codigos_invalidos += 1
            inconsistencias.append({
                "origen": "validacion",
                "campo": f"productos[{pos}].codigo_producto",
                "valor_existente": None,
                "valor_nuevo": raw.get("CodigoProducto"),
                "motivo": "CodigoProducto con tipo o valor inválido.",
            })
        if est_cod_cat == "invalido":
            codigos_invalidos += 1
            inconsistencias.append({
                "origen": "validacion",
                "campo": f"productos[{pos}].codigo_categoria",
                "valor_existente": None,
                "valor_nuevo": raw.get("CodigoCategoria"),
                "motivo": "CodigoCategoria con tipo o valor inválido.",
            })
        if not est_cat or not est_nom or not est_desc or not est_uni or est_cant == "invalido":
            inconsistencias.append({
                "origen": "validacion",
                "campo": f"productos[{pos}]",
                "valor_existente": None,
                "valor_nuevo": None,
                "motivo": "Uno o más campos opcionales del producto tienen formato inválido.",
            })

        producto = {
            "codigo_producto": cod_prod,
            "codigo_categoria": cod_cat,
            "categoria": categoria,
            "nombre_producto": nombre_prod,
            "descripcion": descripcion,
            "unidad_medida": unidad,
            "cantidad": cantidad,
        }

        if all(valor is None for valor in producto.values()):
            continue

        huella_prod = _huella(producto)
        if huella_prod in huellas_vistas:
            duplicados.append({
                "tipo": "producto_identico",
                "indice_origen": pos,
                "producto": copy.deepcopy(producto),
            })
            continue

        huellas_vistas.add(huella_prod)
        productos.append(producto)

    if productos:
        estado_productos = "valido"
    elif items_invalidos > 0:
        estado_productos = "invalido"
    else:
        estado_productos = "ausente"

    codigos_clasificacion = []
    for idx, prod in enumerate(productos):
        if prod["codigo_producto"] is not None or prod["codigo_categoria"] is not None:
            codigos_clasificacion.append({
                "indice_producto": idx,
                "codigo_producto": prod["codigo_producto"],
                "codigo_categoria": prod["codigo_categoria"],
                "nombre_producto": prod["nombre_producto"],
            })

    if codigos_clasificacion:
        estado_codigos = "valido"
    elif codigos_invalidos > 0:
        estado_codigos = "invalido"
    else:
        estado_codigos = "ausente"

    return productos, codigos_clasificacion, estado_productos, estado_codigos, duplicados


# =============================================================================
# OPERACIONES DEL DISEÑO CERRADO
# =============================================================================

def validar_respuesta_lista_diaria(respuesta_json):
    """Valida la lista diaria exigiendo solo CodigoExterno válido (Nombre es opcional)."""
    estructura = _validar_estructura_respuesta(respuesta_json)
    if not estructura["respuesta_valida"]:
        return {
            "respuesta_valida": False,
            "motivo_rechazo": estructura["motivo_rechazo"],
            "codigo_api": estructura["codigo_api"],
            "mensaje_api": estructura["mensaje_api"],
            "licitaciones": [],
            "duplicados": [],
            "inconsistencias": [],
            "estado_consistencia": "sin_inconsistencias",
            "fecha_evaluacion": _ahora_chile_iso(),
        }

    licitaciones = []
    por_codigo = {}
    duplicados = []
    inconsistencias = []

    for pos, raw in enumerate(estructura["listado"]):
        codigo = _extraer_codigo_externo(raw)
        if codigo is None:
            return {
                "respuesta_valida": False,
                "motivo_rechazo": "codigo_invalido",
                "codigo_api": estructura["codigo_api"],
                "mensaje_api": estructura["mensaje_api"],
                "detalle": f"Registro en posición {pos} sin CodigoExterno válido.",
                "licitaciones": [],
                "duplicados": [],
                "inconsistencias": [],
                "estado_consistencia": "sin_inconsistencias",
                "fecha_evaluacion": _ahora_chile_iso(),
            }

        nombre, est_nombre = _normalizar_texto(raw.get("Nombre"))
        codigo_estado, est_cod_estado = _normalizar_entero(raw.get("CodigoEstado"))
        fecha_cierre, est_fecha = _normalizar_fecha_iso(raw.get("FechaCierre"))

        if not est_nombre or est_cod_estado == "invalido" or est_fecha == "invalido":
            inconsistencias.append({
                "origen": "validacion",
                "campo": codigo,
                "valor_existente": None,
                "valor_nuevo": None,
                "motivo": "Uno o más campos opcionales de la lista diaria tienen formato inválido.",
            })

        registro = {
            "codigo": codigo,
            "nombre": nombre,
            "codigo_estado": codigo_estado,
            "fecha_cierre": fecha_cierre,
        }

        clave_codigo = codigo.upper()
        if clave_codigo in por_codigo:
            existente = por_codigo[clave_codigo]
            diferencias = _comparar_diccionarios_campos(existente, registro)
            if not diferencias:
                duplicados.append({
                    "tipo": "identico",
                    "codigo": codigo,
                    "indice_origen": pos,
                })
            else:
                duplicados.append({
                    "tipo": "contradictorio",
                    "codigo": codigo,
                    "indice_origen": pos,
                })
                for campo_diff, v_ant, v_nvo in diferencias:
                    inconsistencias.append({
                        "origen": "validacion",
                        "campo": f"{codigo}.{campo_diff}",
                        "valor_existente": v_ant,
                        "valor_nuevo": v_nvo,
                        "motivo": "Registro duplicado en la lista diaria con valores contradictorios.",
                    })
            continue

        por_codigo[clave_codigo] = registro
        licitaciones.append(registro)

    return {
        "respuesta_valida": True,
        "motivo_rechazo": None,
        "codigo_api": estructura["codigo_api"],
        "mensaje_api": estructura["mensaje_api"],
        "licitaciones": licitaciones,
        "duplicados": duplicados,
        "inconsistencias": inconsistencias,
        "estado_consistencia": "con_inconsistencia" if inconsistencias else "sin_inconsistencias",
        "fecha_evaluacion": _ahora_chile_iso(),
    }


def extraer_y_validar_detalle(licitacion_raw, codigo_solicitado=None):
    """Primera validación de un detalle individual sin mutar el diccionario original."""
    if not isinstance(licitacion_raw, dict):
        return {
            "valida_estructura": False,
            "motivo_rechazo": "estructura_invalida",
            "datos": None,
            "evaluacion": None,
            "duplicados": [],
        }

    codigo = _extraer_codigo_externo(licitacion_raw)
    if codigo is None:
        return {
            "valida_estructura": False,
            "motivo_rechazo": "codigo_invalido",
            "datos": None,
            "evaluacion": None,
            "duplicados": [],
        }

    if codigo_solicitado is not None:
        if type(codigo_solicitado) is not str or not codigo_solicitado.strip():
            raise ValueError("codigo_solicitado debe ser un texto no vacío.")
        if codigo.upper() != codigo_solicitado.strip().upper():
            return {
                "valida_estructura": False,
                "motivo_rechazo": "codigo_no_coincide",
                "codigo_encontrado": codigo,
                "datos": None,
                "evaluacion": None,
                "duplicados": [],
            }

    inconsistencias = []
    estados_campos = {}

    # Campos descriptivos opcionales (fuera de los 7 importantes)
    nombre, est_nombre = _normalizar_texto(licitacion_raw.get("Nombre"))
    if not est_nombre:
        inconsistencias.append({
            "origen": "validacion",
            "campo": "nombre",
            "valor_existente": None,
            "valor_nuevo": type(licitacion_raw.get("Nombre")).__name__,
            "motivo": "El campo Nombre tiene tipo inválido.",
        })

    descripcion, est_desc = _normalizar_texto(licitacion_raw.get("Descripcion"))
    if not est_desc:
        inconsistencias.append({
            "origen": "validacion",
            "campo": "descripcion",
            "valor_existente": None,
            "valor_nuevo": type(licitacion_raw.get("Descripcion")).__name__,
            "motivo": "El campo Descripcion tiene tipo inválido.",
        })

    codigo_estado, est_cod_estado = _normalizar_entero(licitacion_raw.get("CodigoEstado"))
    if est_cod_estado == "invalido":
        inconsistencias.append({
            "origen": "validacion",
            "campo": "codigo_estado",
            "valor_existente": None,
            "valor_nuevo": licitacion_raw.get("CodigoEstado"),
            "motivo": "CodigoEstado inválido.",
        })

    # 1. Estado
    estado, est_estado_ok = _normalizar_texto(licitacion_raw.get("Estado"))
    if not est_estado_ok:
        estados_campos["estado"] = "invalido"
        inconsistencias.append({
            "origen": "validacion",
            "campo": "estado",
            "valor_existente": None,
            "valor_nuevo": type(licitacion_raw.get("Estado")).__name__,
            "motivo": "El campo Estado tiene tipo inválido.",
        })
    elif estado is not None:
        estados_campos["estado"] = "valido"
    else:
        estados_campos["estado"] = "ausente"

    # 2. Organismo y ubicación independiente (Comprador)
    comprador = licitacion_raw.get("Comprador")
    nombre_unidad = None
    comuna = None
    region = None
    if comprador is None:
        organismo = None
        estados_campos["organismo"] = "ausente"
    elif not isinstance(comprador, dict):
        organismo = None
        estados_campos["organismo"] = "invalido"
        inconsistencias.append({
            "origen": "validacion",
            "campo": "organismo",
            "valor_existente": None,
            "valor_nuevo": type(comprador).__name__,
            "motivo": "El campo Comprador no es un objeto válido.",
        })
    else:
        organismo, est_org_ok = _normalizar_texto(comprador.get("NombreOrganismo"))
        if not est_org_ok:
            estados_campos["organismo"] = "invalido"
            inconsistencias.append({
                "origen": "validacion",
                "campo": "organismo",
                "valor_existente": None,
                "valor_nuevo": type(comprador.get("NombreOrganismo")).__name__,
                "motivo": "Comprador.NombreOrganismo tiene tipo inválido.",
            })
        elif organismo is not None:
            estados_campos["organismo"] = "valido"
        else:
            estados_campos["organismo"] = "ausente"

        nombre_unidad, est_nu = _normalizar_texto(comprador.get("NombreUnidad"))
        comuna, est_com = _normalizar_texto(comprador.get("ComunaUnidad"))
        region, est_reg = _normalizar_texto(comprador.get("RegionUnidad"))

        for campo_ub, ok_ub in (
            ("ubicacion.nombre_unidad", est_nu),
            ("ubicacion.comuna", est_com),
            ("ubicacion.region", est_reg),
        ):
            if not ok_ub:
                inconsistencias.append({
                    "origen": "validacion",
                    "campo": campo_ub,
                    "valor_existente": None,
                    "valor_nuevo": None,
                    "motivo": f"El campo {campo_ub} tiene tipo inválido.",
                })

    # 3. Monto (VisibilidadMonto + Estimacion + MontoEstimado)
    visibilidad_monto, est_vis = _normalizar_entero(licitacion_raw.get("VisibilidadMonto"))
    if est_vis == "invalido":
        inconsistencias.append({
            "origen": "validacion",
            "campo": "visibilidad_monto",
            "valor_existente": None,
            "valor_nuevo": licitacion_raw.get("VisibilidadMonto"),
            "motivo": "VisibilidadMonto inválido.",
        })

    tipo_estimacion, est_tipo_est = _normalizar_estimacion(licitacion_raw.get("Estimacion"))
    if est_tipo_est == "invalido":
        inconsistencias.append({
            "origen": "validacion",
            "campo": "tipo_estimacion",
            "valor_existente": None,
            "valor_nuevo": licitacion_raw.get("Estimacion"),
            "motivo": "Estimacion con formato inválido.",
        })

    monto, est_monto = _normalizar_numero_no_negativo(licitacion_raw.get("MontoEstimado"))
    monto_no_publicado = False

    if visibilidad_monto == 0:
        if est_monto == "ausente" or (est_monto == "valido" and monto == 0):
            estados_campos["monto"] = "no_aplicable"
            monto_no_publicado = True
            monto = None
        elif est_monto == "valido":
            estados_campos["monto"] = "valido"
            inconsistencias.append({
                "origen": "validacion",
                "campo": "monto",
                "valor_existente": visibilidad_monto,
                "valor_nuevo": monto,
                "motivo": "VisibilidadMonto indica no publicado (0), pero MontoEstimado tiene valor positivo.",
            })
        else:
            estados_campos["monto"] = "invalido"
            monto_no_publicado = True
            inconsistencias.append({
                "origen": "validacion",
                "campo": "monto",
                "valor_existente": None,
                "valor_nuevo": licitacion_raw.get("MontoEstimado"),
                "motivo": "MontoEstimado tiene formato inválido.",
            })
    else:
        estados_campos["monto"] = est_monto
        if est_monto == "invalido":
            inconsistencias.append({
                "origen": "validacion",
                "campo": "monto",
                "valor_existente": None,
                "valor_nuevo": licitacion_raw.get("MontoEstimado"),
                "motivo": "MontoEstimado tiene formato inválido.",
            })

    # 4. Moneda
    moneda, est_moneda_ok = _normalizar_texto(licitacion_raw.get("Moneda"))
    if not est_moneda_ok:
        estados_campos["moneda"] = "invalido"
        inconsistencias.append({
            "origen": "validacion",
            "campo": "moneda",
            "valor_existente": None,
            "valor_nuevo": type(licitacion_raw.get("Moneda")).__name__,
            "motivo": "El campo Moneda tiene tipo inválido.",
        })
    elif moneda is not None:
        estados_campos["moneda"] = "valido"
    else:
        estados_campos["moneda"] = "ausente"

    # 5. Fecha de cierre (Fechas.FechaCierre como fuente principal)
    fechas = licitacion_raw.get("Fechas")
    fecha_raiz, est_fecha_raiz = _normalizar_fecha_iso(licitacion_raw.get("FechaCierre"))

    if isinstance(fechas, dict):
        fecha_cierre, est_fecha = _normalizar_fecha_iso(fechas.get("FechaCierre"))
        if est_fecha == "invalido":
            inconsistencias.append({
                "origen": "validacion",
                "campo": "fecha_cierre",
                "valor_existente": None,
                "valor_nuevo": fechas.get("FechaCierre"),
                "motivo": "Fechas.FechaCierre no tiene un formato de fecha válido.",
            })
        elif est_fecha_raiz == "valido" and est_fecha == "valido" and fecha_raiz != fecha_cierre:
            inconsistencias.append({
                "origen": "validacion",
                "campo": "fecha_cierre",
                "valor_existente": fecha_cierre,
                "valor_nuevo": fecha_raiz,
                "motivo": "FechaCierre raíz difiere de Fechas.FechaCierre.",
            })
        elif est_fecha_raiz == "valido" and est_fecha == "ausente":
            inconsistencias.append({
                "origen": "validacion",
                "campo": "fecha_cierre",
                "valor_existente": None,
                "valor_nuevo": fecha_raiz,
                "motivo": "Fechas.FechaCierre está ausente aunque FechaCierre raíz trae valor.",
            })
    elif fechas is None:
        fecha_cierre, est_fecha = fecha_raiz, est_fecha_raiz
        if est_fecha == "invalido":
            inconsistencias.append({
                "origen": "validacion",
                "campo": "fecha_cierre",
                "valor_existente": None,
                "valor_nuevo": licitacion_raw.get("FechaCierre"),
                "motivo": "FechaCierre raíz no tiene un formato de fecha válido.",
            })
    else:
        fecha_cierre = None
        est_fecha = "invalido"
        inconsistencias.append({
            "origen": "validacion",
            "campo": "fecha_cierre",
            "valor_existente": None,
            "valor_nuevo": type(fechas).__name__,
            "motivo": "El campo Fechas no es un objeto válido.",
        })

    estados_campos["fecha_cierre"] = est_fecha

    # 6 y 7. Productos y códigos de clasificación
    (
        productos,
        codigos_clasificacion,
        est_productos,
        est_codigos,
        duplicados_prod,
    ) = _extraer_productos_y_codigos(licitacion_raw, inconsistencias)

    estados_campos["productos"] = est_productos
    estados_campos["codigos_clasificacion"] = est_codigos

    datos_extraidos = {
        "codigo": codigo,
        "nombre": nombre,
        "descripcion": descripcion,
        "estado": estado,
        "codigo_estado": codigo_estado,
        "organismo": organismo,
        "ubicacion": {
            "nombre_unidad": nombre_unidad,
            "comuna": comuna,
            "region": region,
        },
        "monto": monto,
        "moneda": moneda,
        "visibilidad_monto": visibilidad_monto,
        "tipo_estimacion": tipo_estimacion,
        "monto_no_publicado": monto_no_publicado,
        "fecha_cierre": fecha_cierre,
        "productos": productos,
        "codigos_clasificacion": codigos_clasificacion,
    }

    evaluacion = _construir_resultado_validacion(
        codigo=codigo,
        estados_campos=estados_campos,
        inconsistencias=inconsistencias,
    )

    return {
        "valida_estructura": True,
        "motivo_rechazo": None,
        "datos": datos_extraidos,
        "evaluacion": evaluacion,
        "duplicados": duplicados_prod,
    }


def validar_respuesta_detalle(respuesta_json, codigo_solicitado):
    """Primera validación de una respuesta de consulta individual de detalle."""
    if type(codigo_solicitado) is not str or not codigo_solicitado.strip():
        raise ValueError("codigo_solicitado debe ser un texto no vacío.")

    estructura = _validar_estructura_respuesta(respuesta_json)
    if not estructura["respuesta_valida"]:
        return {
            "respuesta_valida": False,
            "no_encontrada": False,
            "motivo_rechazo": estructura["motivo_rechazo"],
            "codigo_api": estructura["codigo_api"],
            "mensaje_api": estructura["mensaje_api"],
            "datos": None,
            "evaluacion": None,
            "duplicados": [],
            "fecha_evaluacion": _ahora_chile_iso(),
        }

    listado = estructura["listado"]
    if len(listado) == 0:
        return {
            "respuesta_valida": True,
            "no_encontrada": True,
            "motivo_rechazo": None,
            "codigo_api": estructura["codigo_api"],
            "mensaje_api": estructura["mensaje_api"],
            "datos": None,
            "evaluacion": None,
            "duplicados": [],
            "fecha_evaluacion": _ahora_chile_iso(),
        }

    resultados = []
    for raw in listado:
        res = extraer_y_validar_detalle(raw, codigo_solicitado=codigo_solicitado)
        if not res["valida_estructura"]:
            return {
                "respuesta_valida": False,
                "no_encontrada": False,
                "motivo_rechazo": res["motivo_rechazo"],
                "codigo_api": estructura["codigo_api"],
                "mensaje_api": estructura["mensaje_api"],
                "datos": None,
                "evaluacion": None,
                "duplicados": [],
                "fecha_evaluacion": _ahora_chile_iso(),
            }
        resultados.append(res)

    primero = resultados[0]
    datos_base = primero["datos"]
    inconsistencias = list(primero["evaluacion"]["inconsistencias"])
    duplicados = list(primero["duplicados"])

    for idx, extra in enumerate(resultados[1:], start=1):
        diferencias = _comparar_diccionarios_campos(datos_base, extra["datos"])
        if not diferencias:
            duplicados.append({
                "tipo": "licitacion_identica",
                "codigo": datos_base["codigo"],
                "indice_origen": idx,
            })
        else:
            duplicados.append({
                "tipo": "licitacion_contradictoria",
                "codigo": datos_base["codigo"],
                "indice_origen": idx,
            })
            for campo_diff, v_ant, v_nvo in diferencias:
                inconsistencias.append({
                    "origen": "validacion",
                    "campo": campo_diff,
                    "valor_existente": v_ant,
                    "valor_nuevo": v_nvo,
                    "motivo": "Registro duplicado en la misma respuesta con datos contradictorios.",
                })
        inconsistencias.extend(extra["evaluacion"]["inconsistencias"])
        duplicados.extend(extra["duplicados"])

    evaluacion = _construir_resultado_validacion(
        codigo=datos_base["codigo"],
        estados_campos=primero["evaluacion"]["estados_campos"],
        inconsistencias=inconsistencias,
    )

    return {
        "respuesta_valida": True,
        "no_encontrada": False,
        "motivo_rechazo": None,
        "codigo_api": estructura["codigo_api"],
        "mensaje_api": estructura["mensaje_api"],
        "datos": datos_base,
        "evaluacion": evaluacion,
        "duplicados": duplicados,
        "fecha_evaluacion": evaluacion["fecha_evaluacion"],
    }


def validar_registro_consolidado(
    registro_o_datos,
    inconsistencias=None,
    campos_pendientes_actualizacion=None,
    campos_invalidos_recientes=None,
):
    """Segunda validación sobre el registro consolidado por almacenamiento.py."""
    if not isinstance(registro_o_datos, dict):
        raise ValueError("registro_o_datos debe ser un diccionario.")

    # Acepta tanto el registro completo de almacenamiento.obtener_licitacion() como datos_consolidados
    if "datos_consolidados" in registro_o_datos and isinstance(registro_o_datos["datos_consolidados"], dict):
        datos = registro_o_datos["datos_consolidados"]
        codigo = registro_o_datos.get("codigo") or datos.get("codigo")
        inc_combinadas = list(registro_o_datos.get("inconsistencias") or [])
        pendientes = list(registro_o_datos.get("campos_pendientes_actualizacion") or [])
    else:
        datos = registro_o_datos
        codigo = datos.get("codigo")
        inc_combinadas = []
        pendientes = []

    if inconsistencias:
        inc_combinadas.extend(inconsistencias)
    if campos_pendientes_actualizacion:
        pendientes.extend(campos_pendientes_actualizacion)

    invalidos_recientes = set(campos_invalidos_recientes or ())
    estados_campos = {}

    # 1. Estado
    estado, est_ok = _normalizar_texto(datos.get("estado"))
    if not est_ok:
        estados_campos["estado"] = "invalido"
    elif estado is not None:
        estados_campos["estado"] = "valido"
    elif "estado" in invalidos_recientes:
        estados_campos["estado"] = "invalido"
    else:
        estados_campos["estado"] = "ausente"

    # 2. Organismo
    organismo, org_ok = _normalizar_texto(datos.get("organismo"))
    if not org_ok:
        estados_campos["organismo"] = "invalido"
    elif organismo is not None:
        estados_campos["organismo"] = "valido"
    elif "organismo" in invalidos_recientes:
        estados_campos["organismo"] = "invalido"
    else:
        estados_campos["organismo"] = "ausente"

    # 3. Monto
    monto, est_monto = _normalizar_numero_no_negativo(datos.get("monto"))
    monto_no_pub = datos.get("monto_no_publicado") is True or datos.get("visibilidad_monto") == 0
    if est_monto == "valido":
        if monto_no_pub and monto == 0:
            estados_campos["monto"] = "no_aplicable"
        else:
            estados_campos["monto"] = "valido"
    elif est_monto == "invalido":
        estados_campos["monto"] = "invalido"
    elif monto_no_pub:
        estados_campos["monto"] = "no_aplicable"
    elif "monto" in invalidos_recientes:
        estados_campos["monto"] = "invalido"
    else:
        estados_campos["monto"] = "ausente"

    # 4. Moneda
    moneda, mon_ok = _normalizar_texto(datos.get("moneda"))
    if not mon_ok:
        estados_campos["moneda"] = "invalido"
    elif moneda is not None:
        estados_campos["moneda"] = "valido"
    elif "moneda" in invalidos_recientes:
        estados_campos["moneda"] = "invalido"
    else:
        estados_campos["moneda"] = "ausente"

    # 5. Fecha de cierre
    _, est_fecha = _normalizar_fecha_iso(datos.get("fecha_cierre"))
    if est_fecha == "valido":
        estados_campos["fecha_cierre"] = "valido"
    elif est_fecha == "invalido" or "fecha_cierre" in invalidos_recientes:
        estados_campos["fecha_cierre"] = "invalido"
    else:
        estados_campos["fecha_cierre"] = "ausente"

    # 6. Productos
    productos = datos.get("productos")
    if productos is None:
        estados_campos["productos"] = (
            "invalido" if "productos" in invalidos_recientes else "ausente"
        )
    elif not isinstance(productos, list):
        estados_campos["productos"] = "invalido"
    elif len(productos) == 0:
        estados_campos["productos"] = (
            "invalido" if "productos" in invalidos_recientes else "ausente"
        )
    elif any(
        isinstance(p, dict) and any(v is not None for v in p.values())
        for p in productos
    ):
        estados_campos["productos"] = "valido"
    else:
        estados_campos["productos"] = "invalido"

    # 7. Códigos de clasificación
    codigos = datos.get("codigos_clasificacion")
    if codigos is None:
        estados_campos["codigos_clasificacion"] = (
            "invalido" if "codigos_clasificacion" in invalidos_recientes else "ausente"
        )
    elif not isinstance(codigos, list):
        estados_campos["codigos_clasificacion"] = "invalido"
    elif any(
        isinstance(c, dict) and (c.get("codigo_producto") or c.get("codigo_categoria"))
        for c in codigos
    ):
        estados_campos["codigos_clasificacion"] = "valido"
    elif "codigos_clasificacion" in invalidos_recientes:
        estados_campos["codigos_clasificacion"] = "invalido"
    else:
        estados_campos["codigos_clasificacion"] = "ausente"

    return _construir_resultado_validacion(
        codigo=codigo,
        estados_campos=estados_campos,
        inconsistencias=inc_combinadas,
        campos_pendientes_actualizacion=pendientes,
    )


