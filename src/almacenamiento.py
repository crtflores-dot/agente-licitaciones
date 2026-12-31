"""Administra el almacenamiento persistente, consolidación e historial de licitaciones."""

import copy
import hashlib
import json
import math
import os
import re
import tempfile
import unicodedata
import uuid
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import time


ESQUEMA_VERSION = 1

CARPETA_DATOS = Path(__file__).resolve().parent.parent / "data"
CARPETA = CARPETA_DATOS / "licitaciones"
CARPETA_LISTAS = CARPETA_DATOS / "listas_diarias"

CLAVES_SENSIBLES = {
    "ticket",
    "api_key",
    "apikey",
    "token",
    "authorization",
    "password",
    "secreto",
}

PATRON_CREDENCIAL_URL = re.compile(
    r"(?i)(ticket|api_key|apikey|token)=([^&\s\"']+)"
)

CLAVES_REGISTRO_V1 = {
    "esquema_version",
    "codigo",
    "datos_consolidados",
    "procedencia",
    "campos_pendientes_actualizacion",
    "estado_vigencia",
    "estado_consistencia",
    "inconsistencias",
    "evaluacion",
    "errores_pendientes",
    "respuestas",
    "historial_cambios",
}

ESTADOS_VALIDACION = ("valida", "incompleta", "apartada")
ESTADOS_CONSISTENCIA = ("sin_inconsistencias", "con_inconsistencia")


class ErrorAlmacenamiento(RuntimeError):
    """Error de lectura, escritura, integridad o esquema en almacenamiento."""


def _obtener_zona_chile():
    try:
        return ZoneInfo("America/Santiago")
    except ZoneInfoNotFoundError as error:
        raise ErrorAlmacenamiento(
            "No se encontró la zona horaria 'America/Santiago'. "
            "En Windows suele solucionarse ejecutando: pip install tzdata"
        ) from error


def _ahora_chile():
    return datetime.now(_obtener_zona_chile())


def _validar_codigo(codigo):
    if type(codigo) is not str or not codigo.strip():
        raise ValueError("El código de licitación debe ser un texto no vacío.")
    return codigo.strip()


def ruta_licitacion(codigo, carpeta=CARPETA):
    """Construye la ruta JSON única para un código evitando colisiones."""
    codigo_limpio = _validar_codigo(codigo)

    if re.fullmatch(r"[A-Za-z0-9-]+", codigo_limpio):
        nombre = codigo_limpio
    else:
        sanitizado = re.sub(r"[^A-Za-z0-9-]", "_", codigo_limpio)
        sufijo = hashlib.sha256(codigo_limpio.encode("utf-8")).hexdigest()[:8]
        nombre = f"{sanitizado}_{sufijo}"

    return Path(carpeta) / f"{nombre}.json"


def _ruta_lista_diaria(fecha, carpeta=CARPETA_LISTAS):
    if type(fecha) is not str or not fecha.strip():
        raise ValueError("La fecha de la lista diaria debe ser un texto no vacío.")
    fecha_limpia = fecha.strip()

    if re.fullmatch(r"[A-Za-z0-9-]+", fecha_limpia):
        nombre = fecha_limpia
    else:
        sanitizado = re.sub(r"[^A-Za-z0-9-]", "_", fecha_limpia)
        sufijo = hashlib.sha256(fecha_limpia.encode("utf-8")).hexdigest()[:8]
        nombre = f"{sanitizado}_{sufijo}"

    return Path(carpeta) / f"lista_{nombre}.json"


def _normalizar_texto(texto):
    texto_nfd = unicodedata.normalize("NFD", texto.lower())
    sin_tildes = "".join(c for c in texto_nfd if unicodedata.category(c) != "Mn")
    return " ".join(sin_tildes.split())


def _es_valor_ausente(valor):
    if valor is None:
        return True
    if type(valor) is str:
        return not valor.strip()
    if isinstance(valor, (list, dict)):
        return len(valor) == 0
    return False


def _limpiar_credenciales(valor):
    """Elimina claves sensibles y redacta credenciales en URLs sin mutar el original."""
    if isinstance(valor, dict):
        limpio = {}
        redactado = False
        for clave, subvalor in valor.items():
            if type(clave) is str and clave.strip().lower() in CLAVES_SENSIBLES:
                redactado = True
                continue
            sublimpio, subredactado = _limpiar_credenciales(subvalor)
            limpio[clave] = sublimpio
            redactado = redactado or subredactado
        return limpio, redactado

    if isinstance(valor, (list, tuple)):
        limpio = []
        redactado = False
        for item in valor:
            sublimpio, subredactado = _limpiar_credenciales(item)
            limpio.append(sublimpio)
            redactado = redactado or subredactado
        return limpio, redactado

    if type(valor) is str:
        nuevo = PATRON_CREDENCIAL_URL.sub(r"\1=[REDACTADO]", valor)
        return nuevo, (nuevo != valor)

    return valor, False


def _canonico_comparacion(valor):
    """Convierte un valor a forma canónica solo para comparar igualdad."""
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
        return {"t": "str", "v": _normalizar_texto(valor)}
    if isinstance(valor, list):
        elementos = [_canonico_comparacion(x) for x in valor]
        elementos_json = [
            json.dumps(e, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
            for e in elementos
        ]
        # Elimina duplicados y ordena para comparar listas como conjuntos normalizados
        return {"t": "list", "v": sorted(set(elementos_json))}
    if isinstance(valor, dict):
        pares = {}
        for k, v in valor.items():
            clave_norm = _normalizar_texto(str(k))
            pares[clave_norm] = _canonico_comparacion(v)
        return {"t": "dict", "v": pares}
    return {"t": "otro", "v": _normalizar_texto(str(valor))}


def _huella_normalizada(valor):
    canonico = _canonico_comparacion(valor)
    serializado = json.dumps(
        canonico,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    return hashlib.sha256(serializado.encode("utf-8")).hexdigest()


def _deduplicar_lista(lista):
    resultado = []
    huellas_vistas = set()
    for item in lista:
        huella = _huella_normalizada(item)
        if huella not in huellas_vistas:
            huellas_vistas.add(huella)
            resultado.append(copy.deepcopy(item))
    return resultado


def _registro_v1_vacio(codigo):
    return {
        "esquema_version": ESQUEMA_VERSION,
        "codigo": codigo,
        "datos_consolidados": {},
        "procedencia": {},
        "campos_pendientes_actualizacion": [],
        "estado_vigencia": "sin_evaluar",
        "estado_consistencia": "sin_inconsistencias",
        "inconsistencias": [],
        "evaluacion": None,
        "errores_pendientes": {
            "estado_actualizacion": "sin_pendientes",
            "dias_consecutivos_error": 0,
            "ultimo_dia_error": None,
            "ultimo_error": None,
            "historial": [],
        },
        "respuestas": [],
        "historial_cambios": [],
    }


def _validar_registro_v1(registro, codigo_esperado):
    if not isinstance(registro, dict):
        return False
    if set(registro.keys()) != CLAVES_REGISTRO_V1:
        return False
    if registro["esquema_version"] != ESQUEMA_VERSION:
        return False
    if registro["codigo"] != codigo_esperado:
        return False
    if not isinstance(registro["datos_consolidados"], dict):
        return False
    if not isinstance(registro["procedencia"], dict):
        return False
    if not isinstance(registro["campos_pendientes_actualizacion"], list):
        return False
    if type(registro["estado_vigencia"]) is not str:
        return False
    if registro["estado_consistencia"] not in ESTADOS_CONSISTENCIA:
        return False
    if not isinstance(registro["inconsistencias"], list):
        return False
    if registro["evaluacion"] is not None and not isinstance(registro["evaluacion"], dict):
        return False
    ep = registro["errores_pendientes"]
    if (
        not isinstance(ep, dict)
        or type(ep.get("dias_consecutivos_error")) is not int
        or ep.get("dias_consecutivos_error") < 0
        or not isinstance(ep.get("historial"), list)
    ):
        return False
    if not isinstance(registro["respuestas"], list):
        return False
    if not isinstance(registro["historial_cambios"], list):
        return False
    return True


_PAUSAS_REEMPLAZO = (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.3, 0.3)


def _reemplazar_atomico(ruta_temporal, ruta):
    """Reemplaza el archivo destino con reintentos breves ante bloqueos de Windows."""
    for indice in range(len(_PAUSAS_REEMPLAZO) + 1):
        try:
            os.replace(ruta_temporal, ruta)
            return
        except OSError as error:
            es_bloqueo_windows = (
                getattr(error, "winerror", None) in (5, 32)
                or (os.name == "nt" and isinstance(error, PermissionError))
            )
            if not es_bloqueo_windows or indice == len(_PAUSAS_REEMPLAZO):
                raise
            time.sleep(_PAUSAS_REEMPLAZO[indice])


def _guardar_json_atomico(ruta, datos):
    ruta = Path(ruta)
    ruta_temporal = None
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=ruta.parent,
            prefix=".almac_",
            suffix=".tmp",
            delete=False,
        ) as archivo:
            ruta_temporal = Path(archivo.name)
            json.dump(datos, archivo, ensure_ascii=False, indent=2)
            archivo.flush()
            os.fsync(archivo.fileno())
        _reemplazar_atomico(ruta_temporal, ruta)
        ruta_temporal = None
    except OSError as error:
        raise ErrorAlmacenamiento(
            f"No se pudo guardar el archivo ({ruta.name}): {error}"
        ) from error
    finally:
        if ruta_temporal is not None:
            try:
                ruta_temporal.unlink(missing_ok=True)
            except OSError:
                pass


def _cargar_json_estricto(ruta):
    """Lee JSON diferenciando ausencia (retorna None) de corrupción (lanza error)."""
    ruta = Path(ruta)
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except FileNotFoundError:
        return None
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ErrorAlmacenamiento(
            f"El archivo está dañado y no se modificó ({ruta.name}): {error}"
        ) from error
    except OSError as error:
        raise ErrorAlmacenamiento(
            f"No se pudo leer el archivo ({ruta.name}): {error}"
        ) from error


def _es_formato_antiguo(datos):
    return (
        isinstance(datos, list)
        and len(datos) > 0
        and all(isinstance(item, dict) for item in datos)
    )


def _cargar_registro_v1(codigo, carpeta=CARPETA):
    codigo_limpio = _validar_codigo(codigo)
    ruta = ruta_licitacion(codigo_limpio, carpeta=carpeta)
    datos = _cargar_json_estricto(ruta)

    if datos is None:
        return None, ruta

    if _es_formato_antiguo(datos):
        raise ErrorAlmacenamiento(
            f"El archivo de {codigo_limpio} está en formato antiguo (lista). "
            f"No se modificó automáticamente ({ruta.name})."
        )

    if not _validar_registro_v1(datos, codigo_limpio):
        raise ErrorAlmacenamiento(
            f"El archivo de {codigo_limpio} tiene una estructura inválida "
            f"y no se modificó ({ruta.name})."
        )

    return datos, ruta


def _registrar_en_lista_respuestas(respuestas, contenido_limpio, tipo_consulta, metadatos_limpios, redactado, ahora):
    fecha_hora = ahora.isoformat(timespec="seconds")
    huella = _huella_normalizada(contenido_limpio)

    for existente in respuestas:
        if existente.get("huella") == huella:
            existente["ultima_recepcion"] = fecha_hora
            existente["recepciones"] = existente.get("recepciones", 1) + 1
            fechas = existente.setdefault("fechas_recepcion", [])
            fechas.append(fecha_hora)
            return {
                "id_respuesta": existente["id_respuesta"],
                "duplicada": True,
                "huella": huella,
                "recepciones": existente["recepciones"],
                "fecha_hora": fecha_hora,
                "credenciales_omitidas": redactado,
            }

    id_respuesta = f"resp-{ahora.strftime('%Y%m%dT%H%M%S')}-{uuid.uuid4().hex[:8]}"
    entrada = {
        "id_respuesta": id_respuesta,
        "tipo_consulta": tipo_consulta,
        "huella": huella,
        "primera_recepcion": fecha_hora,
        "ultima_recepcion": fecha_hora,
        "recepciones": 1,
        "fechas_recepcion": [fecha_hora],
        "credenciales_omitidas": redactado,
        "metadatos": metadatos_limpios,
        "contenido": contenido_limpio,
    }
    respuestas.append(entrada)

    return {
        "id_respuesta": id_respuesta,
        "duplicada": False,
        "huella": huella,
        "recepciones": 1,
        "fecha_hora": fecha_hora,
        "credenciales_omitidas": redactado,
    }


def _registrar_inconsistencia(inconsistencias, campo, valor_existente, valor_nuevo, id_respuesta, fecha_hora, motivo):
    huella_existente = _huella_normalizada(valor_existente)
    huella_nuevo = _huella_normalizada(valor_nuevo)

    for inc in inconsistencias:
        if (
            inc.get("campo") == campo
            and inc.get("huella_existente") == huella_existente
            and inc.get("huella_nuevo") == huella_nuevo
        ):
            return False

    inconsistencias.append({
        "origen": "consolidacion",
        "campo": campo,
        "valor_existente": copy.deepcopy(valor_existente),
        "valor_nuevo": copy.deepcopy(valor_nuevo),
        "huella_existente": huella_existente,
        "huella_nuevo": huella_nuevo,
        "id_respuesta": id_respuesta,
        "fecha_hora": fecha_hora,
        "motivo": motivo,
    })
    return True


def _valor_existe_en_ruta(diccionario, ruta_campo):
    partes = ruta_campo.split(".")
    actual = diccionario
    for parte in partes:
        if not isinstance(actual, dict) or parte not in actual:
            return False
        actual = actual[parte]
    return not _es_valor_ausente(actual)


def _consolidar_dicts(
    destino,
    nuevo,
    procedencia,
    inconsistencias,
    pendientes_set,
    cambios,
    datos_desaparecidos,
    id_respuesta,
    fecha_hora,
    prefijo="",
):
    for clave, valor_nuevo in nuevo.items():
        ruta_campo = f"{prefijo}.{clave}" if prefijo else str(clave)
        tiene_clave = clave in destino
        valor_existente = destino.get(clave)

        # Información nueva ausente: nunca borra ni reemplaza un dato válido anterior
        if _es_valor_ausente(valor_nuevo):
            if tiene_clave and not _es_valor_ausente(valor_existente):
                pendientes_set.add(ruta_campo)
            continue

        # Si el campo nuevo es un diccionario, consolidar clave por clave
        if isinstance(valor_nuevo, dict):
            if not tiene_clave or _es_valor_ausente(valor_existente):
                destino[clave] = {}
                _consolidar_dicts(
                    destino[clave],
                    valor_nuevo,
                    procedencia,
                    inconsistencias,
                    pendientes_set,
                    cambios,
                    datos_desaparecidos,
                    id_respuesta,
                    fecha_hora,
                    prefijo=ruta_campo,
                )
            elif isinstance(valor_existente, dict):
                _consolidar_dicts(
                    valor_existente,
                    valor_nuevo,
                    procedencia,
                    inconsistencias,
                    pendientes_set,
                    cambios,
                    datos_desaparecidos,
                    id_respuesta,
                    fecha_hora,
                    prefijo=ruta_campo,
                )
            else:
                _registrar_inconsistencia(
                    inconsistencias,
                    ruta_campo,
                    valor_existente,
                    valor_nuevo,
                    id_respuesta,
                    fecha_hora,
                    "Tipo de dato contradictorio (objeto vs valor simple).",
                )
                cambios.append({
                    "campo": ruta_campo,
                    "valor_anterior": copy.deepcopy(valor_existente),
                    "valor_nuevo": copy.deepcopy(valor_nuevo),
                    "tipo": "contradiccion",
                })
            continue

        # Si el campo no existía o estaba ausente: incorporar dato complementario
        if not tiene_clave or _es_valor_ausente(valor_existente):
            valor_guardado = (
                _deduplicar_lista(valor_nuevo)
                if isinstance(valor_nuevo, list)
                else copy.deepcopy(valor_nuevo)
            )
            destino[clave] = valor_guardado
            procedencia[ruta_campo] = {
                "id_respuesta": id_respuesta,
                "fecha_hora": fecha_hora,
            }
            pendientes_set.discard(ruta_campo)
            cambios.append({
                "campo": ruta_campo,
                "valor_anterior": copy.deepcopy(valor_existente) if tiene_clave else None,
                "valor_nuevo": copy.deepcopy(valor_guardado),
                "tipo": "incorporado",
            })
            continue

        # Si ambos son listas: comparar conjuntos normalizados sin eliminar desaparecidos
        if isinstance(valor_existente, list) and isinstance(valor_nuevo, list):
            mapa_existente = {_huella_normalizada(x): x for x in valor_existente}
            mapa_nuevo = {_huella_normalizada(x): x for x in valor_nuevo}
            set_ext = set(mapa_existente.keys())
            set_nvo = set(mapa_nuevo.keys())

            if set_ext == set_nvo:
                pendientes_set.discard(ruta_campo)
                continue

            if set_ext.issubset(set_nvo):
                valor_anterior = copy.deepcopy(valor_existente)
                agregados = []
                for item in valor_nuevo:
                    huella = _huella_normalizada(item)
                    if huella not in mapa_existente:
                        mapa_existente[huella] = item
                        valor_existente.append(copy.deepcopy(item))
                        agregados.append(copy.deepcopy(item))
                procedencia[ruta_campo] = {
                    "id_respuesta": id_respuesta,
                    "fecha_hora": fecha_hora,
                }
                pendientes_set.discard(ruta_campo)
                cambios.append({
                    "campo": ruta_campo,
                    "valor_anterior": valor_anterior,
                    "valor_nuevo": copy.deepcopy(valor_existente),
                    "tipo": "incorporado",
                })
                continue

            if set_nvo.issubset(set_ext):
                faltantes = [
                    copy.deepcopy(mapa_existente[h]) for h in (set_ext - set_nvo)
                ]
                datos_desaparecidos.append({
                    "campo": ruta_campo,
                    "elementos": faltantes,
                })
                pendientes_set.add(ruta_campo)
                continue

            _registrar_inconsistencia(
                inconsistencias,
                ruta_campo,
                valor_existente,
                valor_nuevo,
                id_respuesta,
                fecha_hora,
                "Listas divergentes; se conservan los elementos existentes.",
            )
            cambios.append({
                "campo": ruta_campo,
                "valor_anterior": copy.deepcopy(valor_existente),
                "valor_nuevo": copy.deepcopy(valor_nuevo),
                "tipo": "contradiccion",
            })
            continue

        # Comparación de valores simples (normalizados solo para comparar)
        if _huella_normalizada(valor_existente) == _huella_normalizada(valor_nuevo):
            pendientes_set.discard(ruta_campo)
            continue

        # Valores contradictorios: conservar el valor válido existente y registrar inconsistencia
        _registrar_inconsistencia(
            inconsistencias,
            ruta_campo,
            valor_existente,
            valor_nuevo,
            id_respuesta,
            fecha_hora,
            "Valor nuevo contradice el dato válido existente.",
        )
        cambios.append({
            "campo": ruta_campo,
            "valor_anterior": copy.deepcopy(valor_existente),
            "valor_nuevo": copy.deepcopy(valor_nuevo),
            "tipo": "contradiccion",
        })


# =============================================================================
# OPERACIONES DEL DISEÑO CERRADO
# =============================================================================

def guardar_respuesta(
    codigo,
    contenido_respuesta,
    tipo_consulta="detalle",
    metadatos=None,
    carpeta=CARPETA,
):
    """Guarda la respuesta original sin credenciales antes de validarla."""
    codigo_limpio = _validar_codigo(codigo)
    registro, ruta = _cargar_registro_v1(codigo_limpio, carpeta=carpeta)
    if registro is None:
        registro = _registro_v1_vacio(codigo_limpio)

    contenido_limpio, red_contenido = _limpiar_credenciales(contenido_respuesta)
    metadatos_limpios, red_meta = _limpiar_credenciales(metadatos or {})
    redactado = red_contenido or red_meta

    resultado = _registrar_en_lista_respuestas(
        registro["respuestas"],
        contenido_limpio,
        tipo_consulta,
        metadatos_limpios,
        redactado,
        _ahora_chile(),
    )

    _guardar_json_atomico(ruta, registro)
    return {
        "codigo": codigo_limpio,
        **resultado,
    }


def guardar_respuesta_lista(
    fecha,
    contenido_respuesta,
    metadatos=None,
    carpeta=CARPETA_LISTAS,
):
    """Guarda la respuesta original de una lista diaria sin credenciales."""
    ruta = _ruta_lista_diaria(fecha, carpeta=carpeta)
    existente = _cargar_json_estricto(ruta)

    if existente is None:
        registro = {
            "esquema_version": ESQUEMA_VERSION,
            "fecha": fecha.strip(),
            "respuestas": [],
        }
    elif (
        isinstance(existente, dict)
        and existente.get("esquema_version") == ESQUEMA_VERSION
        and isinstance(existente.get("respuestas"), list)
    ):
        registro = existente
    else:
        raise ErrorAlmacenamiento(
            f"El archivo de lista diaria tiene una estructura inválida ({ruta.name})."
        )

    contenido_limpio, red_contenido = _limpiar_credenciales(contenido_respuesta)
    metadatos_limpios, red_meta = _limpiar_credenciales(metadatos or {})
    redactado = red_contenido or red_meta

    resultado = _registrar_en_lista_respuestas(
        registro["respuestas"],
        contenido_limpio,
        "lista_diaria",
        metadatos_limpios,
        redactado,
        _ahora_chile(),
    )

    _guardar_json_atomico(ruta, registro)
    return {
        "fecha": fecha.strip(),
        **resultado,
    }


def obtener_licitacion(codigo, carpeta=CARPETA):
    """Lee la información vigente y el estado completo sin modificar el archivo."""
    registro, _ = _cargar_registro_v1(codigo, carpeta=carpeta)
    if registro is None:
        return None
    return copy.deepcopy(registro)


def listar_codigos_licitaciones(carpeta=CARPETA):
    """Devuelve los códigos con archivo JSON en la carpeta (sin modificar nada)."""
    carpeta_path = Path(carpeta)
    if not carpeta_path.exists():
        return []
    codigos = []
    for ruta in sorted(carpeta_path.glob("*.json")):
        datos = _cargar_json_estricto(ruta)
        if isinstance(datos, dict) and datos.get("esquema_version") == ESQUEMA_VERSION:
            codigo = datos.get("codigo")
            if type(codigo) is str and codigo.strip():
                codigos.append(codigo)
    return codigos


def consolidar(
    codigo,
    datos_validados,
    id_respuesta=None,
    campos_ausentes=None,
    campos_invalidos=None,
    carpeta=CARPETA,
):
    """Combina datos validados con los existentes y devuelve los cambios detectados."""
    if not isinstance(datos_validados, dict):
        raise ValueError("datos_validados debe ser un diccionario.")

    codigo_limpio = _validar_codigo(codigo)
    registro, ruta = _cargar_registro_v1(codigo_limpio, carpeta=carpeta)
    if registro is None:
        registro = _registro_v1_vacio(codigo_limpio)

    datos_limpios, _ = _limpiar_credenciales(datos_validados)
    fecha_hora = _ahora_chile().isoformat(timespec="seconds")

    pendientes_set = set(registro["campos_pendientes_actualizacion"])
    cambios = []
    datos_desaparecidos = []

    _consolidar_dicts(
        registro["datos_consolidados"],
        datos_limpios,
        registro["procedencia"],
        registro["inconsistencias"],
        pendientes_set,
        cambios,
        datos_desaparecidos,
        id_respuesta,
        fecha_hora,
    )

    # Marcar como pendientes de actualización los campos válidos previos que llegaron ausentes/inválidos
    for lista_campos in (campos_ausentes or (), campos_invalidos or ()):
        for ruta_campo in lista_campos:
            if type(ruta_campo) is str and _valor_existe_en_ruta(
                registro["datos_consolidados"], ruta_campo
            ):
                pendientes_set.add(ruta_campo)

    registro["campos_pendientes_actualizacion"] = sorted(pendientes_set)

    if registro["inconsistencias"]:
        registro["estado_consistencia"] = "con_inconsistencia"

    if cambios:
        registro["historial_cambios"].append({
            "fecha_hora": fecha_hora,
            "id_respuesta": id_respuesta,
            "cambios": copy.deepcopy(cambios),
        })

    _guardar_json_atomico(ruta, registro)

    return {
        "codigo": codigo_limpio,
        "cambios": cambios,
        "datos_desaparecidos": datos_desaparecidos,
        "estado_consistencia": registro["estado_consistencia"],
        "campos_pendientes_actualizacion": list(registro["campos_pendientes_actualizacion"]),
        "datos_consolidados": copy.deepcopy(registro["datos_consolidados"]),
    }


def guardar_evaluacion(codigo, evaluacion, estado_vigencia=None, carpeta=CARPETA):
    """Registra la evaluación de validacion.py manteniendo separados los estados."""
    if not isinstance(evaluacion, dict):
        raise ValueError("evaluacion debe ser un diccionario.")

    codigo_limpio = _validar_codigo(codigo)
    registro, ruta = _cargar_registro_v1(codigo_limpio, carpeta=carpeta)
    if registro is None:
        registro = _registro_v1_vacio(codigo_limpio)

    estado_val = evaluacion.get("estado_validacion")
    if estado_val is not None and estado_val not in ESTADOS_VALIDACION:
        raise ValueError(
            f"estado_validacion inválido: {estado_val!r}. "
            f"Valores permitidos: {ESTADOS_VALIDACION}"
        )

    estado_cons = evaluacion.get("estado_consistencia")
    if estado_cons is not None and estado_cons not in ESTADOS_CONSISTENCIA:
        raise ValueError(
            f"estado_consistencia inválido: {estado_cons!r}. "
            f"Valores permitidos: {ESTADOS_CONSISTENCIA}"
        )

    fecha_eval = evaluacion.get("fecha_evaluacion") or _ahora_chile().isoformat(
        timespec="seconds"
    )

    registro["evaluacion"] = {
        "estado_validacion": estado_val,
        "estado_consistencia": estado_cons,
        "estados_campos": copy.deepcopy(evaluacion.get("estados_campos", {})),
        "inconsistencias": copy.deepcopy(evaluacion.get("inconsistencias", [])),
        "motivo_apartada": evaluacion.get("motivo_apartada"),
        "fecha_evaluacion": fecha_eval,
    }

    # No rebajar inconsistencias ya detectadas durante la consolidación
    if estado_cons == "con_inconsistencia" or registro["inconsistencias"]:
        registro["estado_consistencia"] = "con_inconsistencia"
    elif estado_cons == "sin_inconsistencias":
        registro["estado_consistencia"] = "sin_inconsistencias"

    # La vigencia se gestiona como un estado independiente
    if estado_vigencia is not None:
        if type(estado_vigencia) is not str or not estado_vigencia.strip():
            raise ValueError("estado_vigencia debe ser un texto no vacío.")
        registro["estado_vigencia"] = estado_vigencia.strip()

    _guardar_json_atomico(ruta, registro)
    return copy.deepcopy(registro["evaluacion"])


def registrar_error_o_pendiente(
    codigo,
    tipo_error,
    detalle=None,
    estado_actualizacion="pendiente",
    incrementar_dias_consecutivos=False,
    resetear_dias_consecutivos=False,
    metadatos=None,
    carpeta=CARPETA,
):
    """Registra errores o actualizaciones pendientes sin eliminar datos válidos."""
    codigo_limpio = _validar_codigo(codigo)

    if type(tipo_error) is not str or not tipo_error.strip():
        raise ValueError("tipo_error debe ser un texto no vacío.")
    if type(estado_actualizacion) is not str or not estado_actualizacion.strip():
        raise ValueError("estado_actualizacion debe ser un texto no vacío.")

    registro, ruta = _cargar_registro_v1(codigo_limpio, carpeta=carpeta)
    if registro is None:
        registro = _registro_v1_vacio(codigo_limpio)

    ahora = _ahora_chile()
    fecha_hora = ahora.isoformat(timespec="seconds")
    hoy = ahora.date()

    metadatos_limpios, _ = _limpiar_credenciales(metadatos or {})
    detalle_limpio, _ = _limpiar_credenciales(detalle)

    ep = registro["errores_pendientes"]
    ep["estado_actualizacion"] = estado_actualizacion.strip()

    if resetear_dias_consecutivos or estado_actualizacion.strip() == "resuelto":
        ep["dias_consecutivos_error"] = 0
        ep["ultimo_dia_error"] = None
    elif incrementar_dias_consecutivos:
        ultimo_str = ep["ultimo_dia_error"]
        if ultimo_str is None:
            ep["dias_consecutivos_error"] = 1
        else:
            diferencia = (hoy - date.fromisoformat(ultimo_str)).days
            if diferencia < 0:
                raise ErrorAlmacenamiento(
                    f"Fecha de error futura en {codigo_limpio}: {ultimo_str} vs {hoy.isoformat()}"
                )
            elif diferencia == 1:
                ep["dias_consecutivos_error"] += 1
            elif diferencia > 1:
                ep["dias_consecutivos_error"] = 1
        ep["ultimo_dia_error"] = hoy.isoformat()

    entrada = {
        "tipo_error": tipo_error.strip(),
        "fecha_hora": fecha_hora,
        "codigo": codigo_limpio,
        "estado_actualizacion": estado_actualizacion.strip(),
        "dias_consecutivos_error": ep["dias_consecutivos_error"],
        "detalle": detalle_limpio,
        "metadatos": metadatos_limpios,
    }
    ep["ultimo_error"] = copy.deepcopy(entrada)
    ep["historial"].append(entrada)

    _guardar_json_atomico(ruta, registro)
    return copy.deepcopy(entrada)


# UTILIDAD DE MIGRACIÓN DE CACHÉ ANTIGUA
# =============================================================================

def migrar_cache_antigua():
    """Copia detalles_*.json antiguos sin sobrescribir archivos existentes ni dañados."""
    copiadas = 0

    rutas = sorted(
        CARPETA_DATOS.glob("detalles_*.json"),
        key=lambda r: r.stat().st_mtime,
        reverse=True,
    )

    for ruta in rutas:
        with open(ruta, "r", encoding="utf-8") as archivo:
            cache = json.load(archivo)

        if not isinstance(cache, dict):
            print("Formato antiguo, se omite:", ruta.name)
            continue

        for codigo, datos in cache.items():
            destino = ruta_licitacion(codigo)
            if not destino.exists() and _es_formato_antiguo(datos):
                _guardar_json_atomico(destino, datos)
                copiadas += 1

    return copiadas


if __name__ == "__main__":
    print("Licitaciones copiadas:", migrar_cache_antigua())