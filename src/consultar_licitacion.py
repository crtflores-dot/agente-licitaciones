"""Coordina los comandos diario, detalle y reevaluar sobre los 6 módulos."""

import argparse
import copy
import re
import sys
from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import almacenamiento
import api
import filtros
import perfiles
import validacion


PERFIL_POR_DEFECTO = "Build.it"
CODIGO_ESTADO_PUBLICADA = 5

MAX_TIMEOUTS_CONSECUTIVOS = 3
MAX_ERRORES_SERVIDOR_CONSECUTIVOS = 5


def _zona_chile():
    try:
        return ZoneInfo("America/Santiago")
    except ZoneInfoNotFoundError as error:
        raise RuntimeError(
            "No se encontró la zona horaria 'America/Santiago'. "
            "En Windows suele solucionarse ejecutando: pip install tzdata"
        ) from error


def _ahora_chile(fecha_referencia=None):
    zona = _zona_chile()
    if fecha_referencia is None:
        return datetime.now(zona)
    if isinstance(fecha_referencia, datetime):
        return (
            fecha_referencia.replace(tzinfo=zona)
            if fecha_referencia.tzinfo is None
            else fecha_referencia.astimezone(zona)
        )
    if isinstance(fecha_referencia, date):
        return datetime(
            fecha_referencia.year,
            fecha_referencia.month,
            fecha_referencia.day,
            tzinfo=zona,
        )
    raise ValueError("fecha_referencia debe ser datetime, date o None.")


def _validar_fecha_cli(fecha_str):
    if type(fecha_str) is not str or not re.fullmatch(r"\d{8}", fecha_str.strip()):
        raise ValueError(
            f"Fecha inválida: {fecha_str!r}. Use el formato ddmmaaaa (por ejemplo '31122026')."
        )
    limpio = fecha_str.strip()
    dia = int(limpio[0:2])
    mes = int(limpio[2:4])
    anio = int(limpio[4:8])
    try:
        date(anio, mes, dia)
    except ValueError as error:
        raise ValueError(f"La fecha {limpio!r} no existe en el calendario.") from error
    return limpio


def _cargar_perfil_seguro(nombre_perfil, ruta_perfil=perfiles.RUTA_PERFILES, catalogo=None):
    try:
        return perfiles.cargar_perfil(nombre_perfil, ruta=ruta_perfil, catalogo=catalogo), None
    except (perfiles.ErrorPerfil, ValueError) as error:
        return None, f"Error de configuración del perfil '{nombre_perfil}': {error}"


def _calcular_estado_vigencia(datos_consolidados, ahora_dt):
    """Calcula la vigencia sin inventar etiquetas para códigos no confirmados."""
    zona = _zona_chile()
    codigo_estado = datos_consolidados.get("codigo_estado")
    fecha_cierre_str = datos_consolidados.get("fecha_cierre")

    cierre_pasado = None
    if type(fecha_cierre_str) is str and fecha_cierre_str.strip():
        limpio = fecha_cierre_str.strip()
        try:
            if "T" not in limpio and "t" not in limpio and " " not in limpio:
                cierre_pasado = date.fromisoformat(limpio) < ahora_dt.date()
            else:
                dt_cierre = datetime.fromisoformat(limpio)
                if dt_cierre.tzinfo is None:
                    dt_cierre = dt_cierre.replace(tzinfo=zona)
                else:
                    dt_cierre = dt_cierre.astimezone(zona)
                cierre_pasado = dt_cierre < ahora_dt
        except ValueError:
            cierre_pasado = None

    if cierre_pasado is True:
        return "cerrada"
    if codigo_estado == CODIGO_ESTADO_PUBLICADA:
        return "vigente"
    if codigo_estado is not None:
        return "no_vigente"
    return "sin_evaluar"


def _clasificar_prioridad_detalle(codigo, perfil, carpeta, ahora_dt):
    """Regla B: 'prioritaria' si ya existe guardada y requiere seguimiento."""
    registro = almacenamiento.obtener_licitacion(codigo, carpeta=carpeta)
    if registro is None:
        return "ordinaria"

    if registro.get("estado_vigencia") == "no_encontrada":
        return "ordinaria"

    eval_prev = registro.get("evaluacion")
    if not isinstance(eval_prev, dict):
        return "prioritaria"

    if eval_prev.get("estado_validacion") in ("incompleta", "apartada", None):
        return "prioritaria"

    if registro.get("campos_pendientes_actualizacion"):
        return "prioritaria"

    if registro.get("datos_consolidados"):
        res_local = filtros.evaluar_licitacion(registro, perfil, fecha_evaluacion=ahora_dt)
        if res_local["resultado"] in ("potencialmente_compatible", "por_revisar"):
            return "prioritaria"

    return "ordinaria"


def _registrar_resultado_en_resumen(resumen, item):
    resumen["detalle_resultados"].append(item)
    estado = item["estado"]

    if estado == "procesada":
        resumen["procesadas"] += 1
        eval_val = item["evaluacion"]
        if eval_val["estado_validacion"] == "incompleta":
            resumen["incompletas"] += 1
        elif eval_val["estado_validacion"] == "apartada":
            resumen["apartadas"] += 1
        if eval_val["estado_consistencia"] == "con_inconsistencia":
            resumen["con_inconsistencia"] += 1

        res_filtro = item["filtro"]
        if res_filtro is not None:
            if res_filtro["resultado"] == "potencialmente_compatible":
                prioridad = res_filtro["prioridad"] or "baja"
                resumen["compatibles"][prioridad].append(item)
            elif res_filtro["resultado"] == "por_revisar":
                resumen["por_revisar"].append(item)
            elif res_filtro["categoria_resultado"] == "descarte_ubicacion_estimada":
                resumen["descarte_ubicacion_estimada"].append(item)
            else:
                resumen["no_compatibles"].append(item)
    elif estado == "no_encontrada":
        resumen["no_encontradas"] += 1
    elif estado == "sin_datos_validos":
        resumen["sin_datos_validos"] += 1
    elif estado == "error_validacion":
        resumen["errores_validacion"] += 1
    elif estado == "error_almacenamiento":
        resumen["errores_almacenamiento"] += 1
    elif estado == "limite_ordinario":
        resumen["omitidas_limite"] += 1
    else:
        resumen["errores_api"] += 1


def _crear_resumen_base(comando, perfil_nombre, fecha=None):
    return {
        "comando": comando,
        "perfil": perfil_nombre,
        "fecha": fecha,
        "codigo_salida": 0,
        "detenido": False,
        "motivo_detencion": None,
        "error_fatal": None,
        "lista_total": 0,
        "omitidas_estado": 0,
        "cola_prioritaria": 0,
        "cola_ordinaria": 0,
        "procesadas": 0,
        "no_encontradas": 0,
        "sin_datos_validos": 0,
        "errores_api": 0,
        "errores_validacion": 0,
        "errores_almacenamiento": 0,
        "omitidas_limite": 0,
        "incompletas": 0,
        "apartadas": 0,
        "con_inconsistencia": 0,
        "compatibles": {"alta": [], "normal": [], "baja": []},
        "por_revisar": [],
        "descarte_ubicacion_estimada": [],
        "no_compatibles": [],
        "detalle_resultados": [],
        "resumen_contador": None,
        "error_contador": None,
    }


def _consultar_resumen_contador_seguro(resumen, ruta_contador=None):
    try:
        resumen["resumen_contador"] = api.obtener_resumen_contador(ruta_contador=ruta_contador)
    except api.ErrorContadorAPI as error:
        resumen["error_contador"] = str(error)


def _procesar_respuesta_detalle(
    codigo,
    tipo_consulta,
    perfil,
    ahora_dt,
    carpeta,
    ticket=None,
    ruta_contador=None,
    funcion_get=None,
    funcion_sleep=None,
    funcion_reloj=None,
):
    """Ejecuta el flujo completo para un código de licitación."""
    resp_api = api.consultar_detalle(
        codigo,
        tipo_consulta=tipo_consulta,
        ticket=ticket,
        ruta_contador=ruta_contador,
        funcion_get=funcion_get,
        funcion_sleep=funcion_sleep,
        funcion_reloj=funcion_reloj,
    )

    meta_api = {
        "tipo_consulta_contador": tipo_consulta,
        "codigo_http": resp_api["codigo_http"],
        "codigo_api": resp_api["codigo_api"],
        "mensaje_api": resp_api["mensaje_api"],
        "intentos": resp_api["intentos"],
        "tipo_error": resp_api["tipo_error"],
        "fecha_hora": resp_api["fecha_hora"],
    }

    if resp_api["resultado"] != "exito":
        tipo_err = resp_api["tipo_error"]

        if tipo_err == "limite_diario":
            try:
                existe = almacenamiento.obtener_licitacion(codigo, carpeta=carpeta) is not None
                if existe:
                    almacenamiento.registrar_error_o_pendiente(
                        codigo,
                        tipo_err,
                        detalle=resp_api["mensaje"],
                        estado_actualizacion="pendiente",
                        incrementar_dias_consecutivos=False,
                        metadatos=meta_api,
                        carpeta=carpeta,
                    )
            except almacenamiento.ErrorAlmacenamiento as error:
                return {
                    "codigo": codigo,
                    "estado": "error_almacenamiento",
                    "tipo_consulta": tipo_consulta,
                    "mensaje": str(error),
                    "api": resp_api,
                }

            return {
                "codigo": codigo,
                "estado": "limite_diario" if resp_api["detener"] else "limite_ordinario",
                "tipo_consulta": tipo_consulta,
                "mensaje": resp_api["mensaje"],
                "api": resp_api,
            }

        try:
            if resp_api["datos"] is not None:
                almacenamiento.guardar_respuesta(
                    codigo,
                    resp_api["datos"],
                    tipo_consulta="detalle",
                    metadatos=meta_api,
                    carpeta=carpeta,
                )

            almacenamiento.registrar_error_o_pendiente(
                codigo,
                tipo_err or "error_api",
                detalle=resp_api["mensaje"],
                estado_actualizacion="pendiente",
                incrementar_dias_consecutivos=True,
                metadatos=meta_api,
                carpeta=carpeta,
            )
        except almacenamiento.ErrorAlmacenamiento as error:
            return {
                "codigo": codigo,
                "estado": "error_almacenamiento",
                "tipo_consulta": tipo_consulta,
                "mensaje": str(error),
                "api": resp_api,
            }

        return {
            "codigo": codigo,
            "estado": "error_api",
            "tipo_consulta": tipo_consulta,
            "mensaje": resp_api["mensaje"],
            "api": resp_api,
        }

    # 1. Guardar respuesta original antes de validar
    try:
        guardada = almacenamiento.guardar_respuesta(
            codigo,
            resp_api["datos"],
            tipo_consulta="detalle",
            metadatos=meta_api,
            carpeta=carpeta,
        )
    except almacenamiento.ErrorAlmacenamiento as error:
        return {
            "codigo": codigo,
            "estado": "error_almacenamiento",
            "tipo_consulta": tipo_consulta,
            "mensaje": str(error),
            "api": resp_api,
        }

    # 2. Primera validación de detalle
    val1 = validacion.validar_respuesta_detalle(resp_api["datos"], codigo_solicitado=codigo)

    if not val1["respuesta_valida"]:
        motivo = val1["motivo_rechazo"] or "validacion_invalida"
        detalle_err = val1.get("mensaje_api") or f"Respuesta rechazada por validación: {motivo}"
        try:
            almacenamiento.registrar_error_o_pendiente(
                codigo,
                motivo,
                detalle=detalle_err,
                estado_actualizacion="pendiente",
                incrementar_dias_consecutivos=True,
                metadatos={"id_respuesta": guardada["id_respuesta"], "codigo_api": val1.get("codigo_api")},
                carpeta=carpeta,
            )
        except almacenamiento.ErrorAlmacenamiento as error:
            return {
                "codigo": codigo,
                "estado": "error_almacenamiento",
                "tipo_consulta": tipo_consulta,
                "mensaje": str(error),
                "api": resp_api,
            }
        return {
            "codigo": codigo,
            "estado": "error_validacion",
            "tipo_consulta": tipo_consulta,
            "mensaje": detalle_err,
            "api": resp_api,
        }

    if val1["no_encontrada"]:
        try:
            previo = almacenamiento.obtener_licitacion(codigo, carpeta=carpeta)
            if previo and isinstance(previo.get("evaluacion"), dict):
                eval_base = copy.deepcopy(previo["evaluacion"])
            else:
                eval_base = {
                    "estado_validacion": None,
                    "estado_consistencia": None,
                    "estados_campos": {},
                    "inconsistencias": [],
                    "motivo_apartada": None,
                }
            almacenamiento.guardar_evaluacion(
                codigo,
                eval_base,
                estado_vigencia="no_encontrada",
                carpeta=carpeta,
            )
        except almacenamiento.ErrorAlmacenamiento as error:
            return {
                "codigo": codigo,
                "estado": "error_almacenamiento",
                "tipo_consulta": tipo_consulta,
                "mensaje": str(error),
                "api": resp_api,
            }

        return {
            "codigo": codigo,
            "estado": "no_encontrada",
            "tipo_consulta": tipo_consulta,
            "estado_vigencia": "no_encontrada",
            "mensaje": "Licitación no encontrada (Listado vacío sin Mensaje de error).",
            "api": resp_api,
        }

    # 3. Consolidar datos validados en almacenamiento
    try:
        cons = almacenamiento.consolidar(
            codigo,
            val1["datos"],
            id_respuesta=guardada["id_respuesta"],
            campos_ausentes=val1["evaluacion"]["campos_ausentes"],
            campos_invalidos=val1["evaluacion"]["campos_invalidos"],
            carpeta=carpeta,
        )

        # 4. Segunda validación sobre el registro consolidado
        registro = almacenamiento.obtener_licitacion(codigo, carpeta=carpeta)
        val2 = validacion.validar_registro_consolidado(
            registro,
            inconsistencias=val1["evaluacion"]["inconsistencias"],
            campos_invalidos_recientes=val1["evaluacion"]["campos_invalidos"],
        )

        estado_vigencia = _calcular_estado_vigencia(registro["datos_consolidados"], ahora_dt)
        almacenamiento.guardar_evaluacion(
            codigo,
            val2,
            estado_vigencia=estado_vigencia,
            carpeta=carpeta,
        )

        # Si había un error pendiente previo, se marca como resuelto
        ep = registro["errores_pendientes"]
        if ep.get("estado_actualizacion") == "pendiente" or ep.get("dias_consecutivos_error", 0) > 0:
            almacenamiento.registrar_error_o_pendiente(
                codigo,
                "actualizacion_exitosa",
                detalle="Detalle actualizado correctamente.",
                estado_actualizacion="resuelto",
                resetear_dias_consecutivos=True,
                metadatos={"id_respuesta": guardada["id_respuesta"]},
                carpeta=carpeta,
            )

        registro_actual = almacenamiento.obtener_licitacion(codigo, carpeta=carpeta)
    except almacenamiento.ErrorAlmacenamiento as error:
        return {
            "codigo": codigo,
            "estado": "error_almacenamiento",
            "tipo_consulta": tipo_consulta,
            "mensaje": str(error),
            "api": resp_api,
        }

    # 5. Evaluar compatibilidad comercial (se excluyen las apartadas)
    if val2["estado_validacion"] == "apartada":
        res_filtro = None
    else:
        res_filtro = filtros.evaluar_licitacion(
            registro_actual,
            perfil,
            fecha_evaluacion=ahora_dt,
        )

    return {
        "codigo": codigo,
        "estado": "procesada",
        "tipo_consulta": tipo_consulta,
        "estado_vigencia": estado_vigencia,
        "cambios": len(cons["cambios"]),
        "datos_desaparecidos": len(cons["datos_desaparecidos"]),
        "evaluacion": val2,
        "filtro": res_filtro,
        "mensaje": None,
        "api": resp_api,
    }

def _tiene_antecedente_http_500(registro):
    """Indica si la licitación arrastra un HTTP 500 no resuelto en errores_pendientes."""
    if not isinstance(registro, dict):
        return False

    ep = registro.get("errores_pendientes")
    if not isinstance(ep, dict):
        return False

    if ep.get("estado_actualizacion") == "resuelto":
        return False

    def _es_http_500(evento):
        if not isinstance(evento, dict):
            return False
        meta = evento.get("metadatos")
        return isinstance(meta, dict) and meta.get("codigo_http") == 500

    if _es_http_500(ep.get("ultimo_error")):
        return True

    historial = ep.get("historial")
    if isinstance(historial, list):
        for evento in reversed(historial):
            if isinstance(evento, dict) and evento.get("estado_actualizacion") == "resuelto":
                break
            if _es_http_500(evento):
                return True

    return False


def _actualizar_umbrales(
    item,
    timeouts_consecutivos,
    errores_servidor_consecutivos,
    tiene_antecedente_500=False,
):
    """Evalúa umbrales entre licitaciones distintas y bandera detener de api.py."""
    resp_api = item.get("api")
    if resp_api is None:
        return timeouts_consecutivos, errores_servidor_consecutivos, None

    if resp_api["detener"]:
        motivo = resp_api["mensaje"] or f"Detención solicitada por api.py ({resp_api['tipo_error']})."
        return timeouts_consecutivos, errores_servidor_consecutivos, motivo

    if resp_api["resultado"] == "exito":
        return 0, 0, None

    tipo_err = resp_api["tipo_error"]
    if tipo_err == "timeout":
        timeouts_consecutivos += 1
        errores_servidor_consecutivos = 0
        if timeouts_consecutivos >= MAX_TIMEOUTS_CONSECUTIVOS:
            return (
                timeouts_consecutivos,
                errores_servidor_consecutivos,
                f"Se detuvo la ejecución tras {MAX_TIMEOUTS_CONSECUTIVOS} timeouts consecutivos entre licitaciones distintas.",
            )
    elif tipo_err == "servidor":
        codigo_http = resp_api.get("codigo_http")
        timeouts_consecutivos = 0
        if codigo_http == 500:
            excluir = tiene_antecedente_500 or api.es_error_500_no_reintentable(
                codigo_http,
                resp_api.get("codigo_api"),
                resp_api.get("mensaje_api"),
            )
            if not excluir:
                errores_servidor_consecutivos += 1
                if errores_servidor_consecutivos >= MAX_ERRORES_SERVIDOR_CONSECUTIVOS:
                    return (
                        timeouts_consecutivos,
                        errores_servidor_consecutivos,
                        f"Se detuvo la ejecución tras {MAX_ERRORES_SERVIDOR_CONSECUTIVOS} errores HTTP 500 consecutivos entre licitaciones distintas.",
                    )
    elif tipo_err != "limite_diario":
        timeouts_consecutivos = 0
        errores_servidor_consecutivos = 0

    return timeouts_consecutivos, errores_servidor_consecutivos, None


# =============================================================================
# COMANDOS PRINCIPALES
# =============================================================================

def ejecutar_diario(
    nombre_perfil=PERFIL_POR_DEFECTO,
    fecha=None,
    carpeta=almacenamiento.CARPETA,
    carpeta_listas=almacenamiento.CARPETA_LISTAS,
    ruta_perfil=perfiles.RUTA_PERFILES,
    catalogo=None,
    ticket=None,
    ruta_contador=None,
    funcion_get=None,
    funcion_sleep=None,
    funcion_reloj=None,
    fecha_referencia=None,
):
    """Ejecuta el flujo diario: lista -> detalles (Regla B) -> evaluación."""
    ahora_dt = _ahora_chile(fecha_referencia)

    try:
        fecha_api = _validar_fecha_cli(fecha) if fecha is not None else ahora_dt.strftime("%d%m%Y")
    except ValueError as error:
        resumen = _crear_resumen_base("diario", nombre_perfil, fecha=fecha)
        resumen["error_fatal"] = str(error)
        resumen["codigo_salida"] = 1
        return resumen

    resumen = _crear_resumen_base("diario", nombre_perfil, fecha=fecha_api)

    perfil, err_perfil = _cargar_perfil_seguro(
        nombre_perfil, ruta_perfil=ruta_perfil, catalogo=catalogo
    )
    if err_perfil:
        resumen["error_fatal"] = err_perfil
        resumen["codigo_salida"] = 1
        return resumen

    # 1. Consultar lista diaria como prioritaria
    try:
        resp_lista = api.consultar_lista_diaria(
            fecha_api,
            tipo_consulta="prioritaria",
            ticket=ticket,
            ruta_contador=ruta_contador,
            funcion_get=funcion_get,
            funcion_sleep=funcion_sleep,
            funcion_reloj=funcion_reloj,
        )
    except api.ErrorConfiguracionAPI as error:
        resumen["error_fatal"] = str(error)
        resumen["codigo_salida"] = 1
        _consultar_resumen_contador_seguro(resumen, ruta_contador=ruta_contador)
        return resumen

    # Guardar respuesta original de la lista antes de validar
    if resp_lista["datos"] is not None:
        try:
            almacenamiento.guardar_respuesta_lista(
                fecha_api,
                resp_lista["datos"],
                metadatos={
                    "codigo_http": resp_lista["codigo_http"],
                    "codigo_api": resp_lista["codigo_api"],
                    "mensaje_api": resp_lista["mensaje_api"],
                    "intentos": resp_lista["intentos"],
                    "tipo_error": resp_lista["tipo_error"],
                    "fecha_hora": resp_lista["fecha_hora"],
                },
                carpeta=carpeta_listas,
            )
        except almacenamiento.ErrorAlmacenamiento as error:
            resumen["error_fatal"] = f"No se pudo guardar la lista diaria: {error}"
            resumen["codigo_salida"] = 1
            _consultar_resumen_contador_seguro(resumen, ruta_contador=ruta_contador)
            return resumen

    if resp_lista["resultado"] != "exito":
        resumen["error_fatal"] = (
            f"Falló la consulta de la lista diaria ({resp_lista['tipo_error']}): "
            f"{resp_lista['mensaje']}"
        )
        resumen["detenido"] = bool(resp_lista["detener"])
        resumen["motivo_detencion"] = resumen["error_fatal"] if resp_lista["detener"] else None
        resumen["codigo_salida"] = 1
        _consultar_resumen_contador_seguro(resumen, ruta_contador=ruta_contador)
        return resumen

    val_lista = validacion.validar_respuesta_lista_diaria(resp_lista["datos"])
    if not val_lista["respuesta_valida"]:
        resumen["error_fatal"] = (
            f"Lista diaria rechazada por validación ({val_lista['motivo_rechazo']}): "
            f"{val_lista.get('detalle') or val_lista.get('mensaje_api') or 'estructura inválida'}"
        )
        resumen["codigo_salida"] = 1
        _consultar_resumen_contador_seguro(resumen, ruta_contador=ruta_contador)
        return resumen

    licitaciones_lista = val_lista["licitaciones"]
    resumen["lista_total"] = len(licitaciones_lista)

# 2. Filtrar publicadas (CodigoEstado == 5) y separar colas según Regla B
    #    (en cada grupo: primero sin antecedentes HTTP 500, al final con antecedentes)
    cola_prioritaria = []
    cola_prioritaria_500 = []
    cola_ordinaria = []
    cola_ordinaria_500 = []

    for entry in licitaciones_lista:
        if entry["codigo_estado"] != CODIGO_ESTADO_PUBLICADA:
            resumen["omitidas_estado"] += 1
            continue

        codigo = entry["codigo"]
        try:
            tipo = _clasificar_prioridad_detalle(codigo, perfil, carpeta, ahora_dt)
            # Reemplazar <FUNCION_CARGAR> por la función real de almacenamiento.py
            registro = almacenamiento.obtener_licitacion(codigo, carpeta=carpeta)
            tiene_500 = _tiene_antecedente_http_500(registro)   
        except almacenamiento.ErrorAlmacenamiento as error:
            _registrar_resultado_en_resumen(
                resumen,
                {
                    "codigo": codigo,
                    "estado": "error_almacenamiento",
                    "tipo_consulta": None,
                    "mensaje": str(error),
                    "api": None,
                },
            )
            continue

        if tipo == "prioritaria":
            (cola_prioritaria_500 if tiene_500 else cola_prioritaria).append(codigo)
        else:
            (cola_ordinaria_500 if tiene_500 else cola_ordinaria).append(codigo)

    resumen["cola_prioritaria"] = len(cola_prioritaria) + len(cola_prioritaria_500)
    resumen["cola_ordinaria"] = len(cola_ordinaria) + len(cola_ordinaria_500)

    # 3. Ejecutar primero prioritarias y después ordinarias
    #    (dejando las que tienen antecedentes HTTP 500 al final de cada grupo)
    timeouts_consecutivos = 0
    errores_servidor_consecutivos = 0
    ordinarias_agotadas = False

    cola_total = (
        [("prioritaria", c, False) for c in cola_prioritaria]
        + [("prioritaria", c, True) for c in cola_prioritaria_500]
        + [("ordinaria", c, False) for c in cola_ordinaria]
        + [("ordinaria", c, True) for c in cola_ordinaria_500]
    )

    for tipo_consulta, codigo, tiene_antecedente_500 in cola_total:
        if tipo_consulta == "ordinaria" and ordinarias_agotadas:
            resumen["omitidas_limite"] += 1
            continue

        try:
            item = _procesar_respuesta_detalle(
                codigo=codigo,
                tipo_consulta=tipo_consulta,
                perfil=perfil,
                ahora_dt=ahora_dt,
                carpeta=carpeta,
                ticket=ticket,
                ruta_contador=ruta_contador,
                funcion_get=funcion_get,
                funcion_sleep=funcion_sleep,
                funcion_reloj=funcion_reloj,
            )
        except api.ErrorConfiguracionAPI as error:
            resumen["detenido"] = True
            resumen["motivo_detencion"] = str(error)
            resumen["error_fatal"] = str(error)
            resumen["codigo_salida"] = 1
            break

        _registrar_resultado_en_resumen(resumen, item)

        if item["estado"] == "limite_ordinario":
            ordinarias_agotadas = True
            continue

        (
            timeouts_consecutivos,
            errores_servidor_consecutivos,
            motivo_stop,
        ) = _actualizar_umbrales(
            item,
            timeouts_consecutivos,
            errores_servidor_consecutivos,
            tiene_antecedente_500=tiene_antecedente_500,
        )

        if motivo_stop:
            resumen["detenido"] = True
            resumen["motivo_detencion"] = motivo_stop
            resumen["codigo_salida"] = 1
            break

    _consultar_resumen_contador_seguro(resumen, ruta_contador=ruta_contador)
    return resumen


def ejecutar_detalle(
    codigo,
    nombre_perfil=PERFIL_POR_DEFECTO,
    carpeta=almacenamiento.CARPETA,
    ruta_perfil=perfiles.RUTA_PERFILES,
    catalogo=None,
    ticket=None,
    ruta_contador=None,
    funcion_get=None,
    funcion_sleep=None,
    funcion_reloj=None,
    fecha_referencia=None,
):
    """Consulta y evalúa un código puntual como solicitud 'prioritaria'."""
    ahora_dt = _ahora_chile(fecha_referencia)
    codigo_limpio = codigo.strip() if type(codigo) is str else ""
    resumen = _crear_resumen_base("detalle", nombre_perfil)

    if not codigo_limpio:
        resumen["error_fatal"] = "Debe indicar un código de licitación no vacío."
        resumen["codigo_salida"] = 1
        return resumen

    perfil, err_perfil = _cargar_perfil_seguro(
        nombre_perfil, ruta_perfil=ruta_perfil, catalogo=catalogo
    )
    if err_perfil:
        resumen["error_fatal"] = err_perfil
        resumen["codigo_salida"] = 1
        return resumen

    try:
        item = _procesar_respuesta_detalle(
            codigo=codigo_limpio,
            tipo_consulta="prioritaria",
            perfil=perfil,
            ahora_dt=ahora_dt,
            carpeta=carpeta,
            ticket=ticket,
            ruta_contador=ruta_contador,
            funcion_get=funcion_get,
            funcion_sleep=funcion_sleep,
            funcion_reloj=funcion_reloj,
        )
    except api.ErrorConfiguracionAPI as error:
        resumen["detenido"] = True
        resumen["motivo_detencion"] = str(error)
        resumen["error_fatal"] = str(error)
        resumen["codigo_salida"] = 1
        _consultar_resumen_contador_seguro(resumen, ruta_contador=ruta_contador)
        return resumen

    _registrar_resultado_en_resumen(resumen, item)

    if item["estado"] in ("error_api", "error_validacion", "error_almacenamiento", "limite_diario", "limite_ordinario"):
        resumen["codigo_salida"] = 1
        if item.get("api") and item["api"]["detener"]:
            resumen["detenido"] = True
            resumen["motivo_detencion"] = item["mensaje"]

    _consultar_resumen_contador_seguro(resumen, ruta_contador=ruta_contador)
    return resumen


def ejecutar_reevaluar(
    nombre_perfil=PERFIL_POR_DEFECTO,
    carpeta=almacenamiento.CARPETA,
    ruta_perfil=perfiles.RUTA_PERFILES,
    catalogo=None,
    fecha_referencia=None,
):
    """Reevalúa registros locales sin llamar a la API ni tocar el contador."""
    ahora_dt = _ahora_chile(fecha_referencia)
    resumen = _crear_resumen_base("reevaluar", nombre_perfil)

    perfil, err_perfil = _cargar_perfil_seguro(
        nombre_perfil, ruta_perfil=ruta_perfil, catalogo=catalogo
    )
    if err_perfil:
        resumen["error_fatal"] = err_perfil
        resumen["codigo_salida"] = 1
        return resumen

    try:
        codigos = almacenamiento.listar_codigos_licitaciones(carpeta=carpeta)
    except almacenamiento.ErrorAlmacenamiento as error:
        resumen["error_fatal"] = f"Error al leer archivos locales: {error}"
        resumen["codigo_salida"] = 1
        return resumen

    resumen["lista_total"] = len(codigos)

    for codigo in codigos:
        try:
            registro = almacenamiento.obtener_licitacion(codigo, carpeta=carpeta)
            if registro is None:
                continue

            if registro.get("estado_vigencia") == "no_encontrada" and not registro.get("datos_consolidados"):
                _registrar_resultado_en_resumen(
                    resumen,
                    {
                        "codigo": codigo,
                        "estado": "no_encontrada",
                        "estado_vigencia": "no_encontrada",
                        "mensaje": "Registro marcado previamente como no encontrada.",
                        "api": None,
                    },
                )
                continue

            if not registro.get("datos_consolidados"):
                _registrar_resultado_en_resumen(
                    resumen,
                    {
                        "codigo": codigo,
                        "estado": "sin_datos_validos",
                        "mensaje": "Registro sin datos consolidados (solo errores o respuestas no válidas).",
                        "api": None,
                    },
                )
                continue

            val2 = validacion.validar_registro_consolidado(registro)
            if registro.get("estado_vigencia") == "no_encontrada":
                estado_vigencia = "no_encontrada"
            else:
                estado_vigencia = _calcular_estado_vigencia(registro["datos_consolidados"], ahora_dt)

            almacenamiento.guardar_evaluacion(
                codigo,
                val2,
                estado_vigencia=estado_vigencia,
                carpeta=carpeta,
            )

            registro_actual = almacenamiento.obtener_licitacion(codigo, carpeta=carpeta)
        except almacenamiento.ErrorAlmacenamiento as error:
            _registrar_resultado_en_resumen(
                resumen,
                {
                    "codigo": codigo,
                    "estado": "error_almacenamiento",
                    "mensaje": str(error),
                    "api": None,
                },
            )
            resumen["codigo_salida"] = 1
            continue

        if val2["estado_validacion"] == "apartada":
            res_filtro = None
        else:
            res_filtro = filtros.evaluar_licitacion(
                registro_actual,
                perfil,
                fecha_evaluacion=ahora_dt,
            )

        _registrar_resultado_en_resumen(
            resumen,
            {
                "codigo": codigo,
                "estado": "procesada",
                "estado_vigencia": estado_vigencia,
                "evaluacion": val2,
                "filtro": res_filtro,
                "mensaje": None,
                "api": None,
            },
        )

    return resumen


# =============================================================================
# PRESENTACIÓN Y CLI
# =============================================================================

def _imprimir_resumen_contador(resumen):
    rc = resumen.get("resumen_contador")
    if rc is not None:
        print(
            f"Contador del día ({rc['fecha']}): "
            f"ordinarias {rc['ordinarias']}/{rc['limite_ordinarias']} | "
            f"reserva {rc['reserva']}/{rc['limite_reserva']} | "
            f"exitosas {rc['exitosas']} | fallidas {rc['fallidas']} | "
            f"pendientes {rc['pendientes']}"
        )
    elif resumen.get("error_contador"):
        print(f"No se pudo obtener el resumen del contador: {resumen['error_contador']}")


def _imprimir_item_filtro(item):
    rf = item["filtro"]
    val = item["evaluacion"]
    etiquetas = []
    if val["estado_validacion"] == "incompleta":
        etiquetas.append("incompleta")
    if val["estado_consistencia"] == "con_inconsistencia":
        etiquetas.append("con_inconsistencia")
    sufijo = f" [{', '.join(etiquetas)}]" if etiquetas else ""
    print(f"  - {item['codigo']} ({item.get('estado_vigencia', 'sin_evaluar')}){sufijo}")
    if rf["rubros_coincidentes"]:
        prefijos = sorted({r["prefijo"] for r in rf["rubros_coincidentes"]})
        print(f"      Rubros: {', '.join(prefijos)}")
    if rf["palabras_coincidentes"]:
        palabras = list(dict.fromkeys(p["palabra"] for p in rf["palabras_coincidentes"]))
        print(f"      Palabras: {', '.join(palabras)}")
    if rf["motivos_descarte"]:
        print(f"      Motivos descarte: {'; '.join(rf['motivos_descarte'])}")
    if rf["observaciones_pendientes"]:
        print(f"      Observaciones: {'; '.join(rf['observaciones_pendientes'])}")


def imprimir_resumen(resumen):
    """Imprime un informe legible para cualquiera de los tres comandos."""
    encabezado = f"=== Comando: {resumen['comando']} | Perfil: {resumen['perfil']}"
    if resumen.get("fecha"):
        encabezado += f" | Fecha: {resumen['fecha']}"
    print(encabezado + " ===")

    if resumen.get("error_fatal"):
        print(f"ERROR: {resumen['error_fatal']}")
        _imprimir_resumen_contador(resumen)
        return

    if resumen["comando"] == "diario":
        print(
            f"Lista diaria: {resumen['lista_total']} registros | "
            f"omitidas por estado != 5: {resumen['omitidas_estado']} | "
            f"cola prioritaria: {resumen['cola_prioritaria']} | "
            f"cola ordinaria: {resumen['cola_ordinaria']}"
        )
    elif resumen["comando"] == "reevaluar":
        print(f"Registros locales encontrados: {resumen['lista_total']}")

    print(
        f"Procesadas: {resumen['procesadas']} | No encontradas: {resumen['no_encontradas']} | "
        f"Sin datos válidos: {resumen['sin_datos_validos']} | "
        f"Incompletas: {resumen['incompletas']} | Apartadas: {resumen['apartadas']} | "
        f"Con inconsistencia: {resumen['con_inconsistencia']}"
    )
    print(
        f"Errores API: {resumen['errores_api']} | Errores validación: {resumen['errores_validacion']} | "
        f"Errores almacenamiento: {resumen['errores_almacenamiento']} | "
        f"Omitidas por límite ordinario: {resumen['omitidas_limite']}"
    )

    if resumen.get("detenido"):
        print(f"EJECUCIÓN DETENIDA: {resumen['motivo_detencion']}")

    for prioridad in ("alta", "normal", "baja"):
        grupo = resumen["compatibles"][prioridad]
        if grupo:
            print(f"\nPotencialmente compatibles (prioridad {prioridad}): {len(grupo)}")
            for item in grupo:
                _imprimir_item_filtro(item)

    if resumen["por_revisar"]:
        print(f"\nPor revisar: {len(resumen['por_revisar'])}")
        for item in resumen["por_revisar"]:
            _imprimir_item_filtro(item)

    if resumen["descarte_ubicacion_estimada"]:
        print(f"\nDescarte por ubicación estimada: {len(resumen['descarte_ubicacion_estimada'])}")
        for item in resumen["descarte_ubicacion_estimada"]:
            _imprimir_item_filtro(item)

    if resumen["no_compatibles"]:
        print(f"\nNo compatibles: {len(resumen['no_compatibles'])}")

    errores_detalle = [
        item for item in resumen["detalle_resultados"]
        if item["estado"] in ("error_api", "error_validacion", "error_almacenamiento", "limite_diario")
    ]
    if errores_detalle:
        print(f"\nIncidencias ({len(errores_detalle)}):")
        for item in errores_detalle:
            print(f"  - {item['codigo']} [{item['estado']}]: {item['mensaje']}")

    print()
    _imprimir_resumen_contador(resumen)


def construir_parser():
    parser = argparse.ArgumentParser(
        description="Consulta, valida, almacena y evalúa licitaciones de Mercado Público."
    )
    subparsers = parser.add_subparsers(dest="comando", required=True)

    p_diario = subparsers.add_parser("diario", help="Consulta la lista diaria y sus detalles.")
    p_diario.add_argument(
        "--fecha",
        default=None,
        help="Fecha en formato ddmmaaaa (por defecto: hoy en America/Santiago).",
    )
    p_diario.add_argument(
        "--perfil",
        default=PERFIL_POR_DEFECTO,
        help=f"Nombre del perfil en data/perfiles.json (por defecto: {PERFIL_POR_DEFECTO}).",
    )

    p_detalle = subparsers.add_parser("detalle", help="Consulta un código puntual de licitación.")
    p_detalle.add_argument("codigo", help="Código externo de la licitación.")
    p_detalle.add_argument(
        "--perfil",
        default=PERFIL_POR_DEFECTO,
        help=f"Nombre del perfil en data/perfiles.json (por defecto: {PERFIL_POR_DEFECTO}).",
    )

    p_reeval = subparsers.add_parser(
        "reevaluar",
        help="Reevalúa las licitaciones guardadas localmente sin consultar la API.",
    )
    p_reeval.add_argument(
        "--perfil",
        default=PERFIL_POR_DEFECTO,
        help=f"Nombre del perfil en data/perfiles.json (por defecto: {PERFIL_POR_DEFECTO}).",
    )

    return parser


def main(argv=None):
    parser = construir_parser()
    args = parser.parse_args(argv)

    if args.comando == "diario":
        resumen = ejecutar_diario(nombre_perfil=args.perfil, fecha=args.fecha)
    elif args.comando == "detalle":
        resumen = ejecutar_detalle(codigo=args.codigo, nombre_perfil=args.perfil)
    else:
        resumen = ejecutar_reevaluar(nombre_perfil=args.perfil)

    imprimir_resumen(resumen)
    return resumen["codigo_salida"]


if __name__ == "__main__":
    sys.exit(main())