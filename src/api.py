"""Gestiona la comunicación HTTP con la API de Mercado Público."""

import math
import os
import re
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import requests
from dotenv import load_dotenv

import contador


URL_BASE = "https://api.mercadopublico.cl/servicios/v1/publico/licitaciones.json"

TIMEOUT_SEGUNDOS = 30
PAUSA_ENTRE_SOLICITUDES = 4.0
ESPERA_MINIMA_429 = 60.0

MAX_INTENTOS_TIMEOUT = 2
MAX_INTENTOS_CONEXION = 2
MAX_INTENTOS_429 = 2
MAX_INTENTOS_SERVIDOR = 3
MAX_INTENTOS_GLOBAL = 3

CODIGOS_SERVIDOR_REINTENTABLES = (500, 502, 503, 504)
TIPOS_CONSULTA = ("ordinaria", "prioritaria")
TIPOS_ERROR_PERMITIDOS = (
    "timeout",
    "conexion",
    "autenticacion",
    "solicitud",
    "limite_429",
    "limite_diario",
    "servidor",
    "json_invalido",
    "error_api",
)

PATRON_CREDENCIAL_URL = re.compile(
    r"(?i)(ticket|api_key|apikey|token)=([^&\s\"']+)"
)

_ultima_solicitud_ts = None

load_dotenv()


class ErrorConfiguracionAPI(RuntimeError):
    """Error de configuración o entorno en el módulo api.py."""


def reiniciar_control_pausa():
    """Reinicia la marca temporal entre solicitudes (útil en pruebas aisladas)."""
    global _ultima_solicitud_ts
    _ultima_solicitud_ts = None


def _ahora_chile_iso():
    try:
        zona = ZoneInfo("America/Santiago")
    except ZoneInfoNotFoundError as error:
        raise ErrorConfiguracionAPI(
            "No se encontró la zona horaria 'America/Santiago'. "
            "En Windows suele solucionarse ejecutando: pip install tzdata"
        ) from error
    return datetime.now(zona).isoformat(timespec="seconds")


def _obtener_ticket(ticket_explicito=None):
    if ticket_explicito is not None:
        if type(ticket_explicito) is not str or not ticket_explicito.strip():
            raise ErrorConfiguracionAPI("El ticket entregado a api.py no es válido.")
        return ticket_explicito.strip()

    valor = os.getenv("MERCADOPUBLICO_TICKET")
    if not valor or not valor.strip():
        raise ErrorConfiguracionAPI(
            "No se encontró el ticket de acceso (MERCADOPUBLICO_TICKET) en el entorno o archivo .env."
        )
    return valor.strip()


def _redactar_texto(valor, ticket):
    if type(valor) is not str:
        return valor
    limpio = valor
    if ticket:
        limpio = limpio.replace(ticket, "[REDACTADO]")
    return PATRON_CREDENCIAL_URL.sub(r"\1=[REDACTADO]", limpio)


def _redactar_valor(valor, ticket):
    if type(valor) is str:
        return _redactar_texto(valor, ticket)
    if isinstance(valor, dict):
        return {
            _redactar_texto(k, ticket) if type(k) is str else k: _redactar_valor(v, ticket)
            for k, v in valor.items()
        }
    if isinstance(valor, list):
        return [_redactar_valor(item, ticket) for item in valor]
    return valor


def _respuesta_uniforme(
    resultado,
    consulta,
    intentos,
    ticket,
    tipo_error=None,
    codigo_http=None,
    codigo_api=None,
    mensaje_api=None,
    datos=None,
    detener=False,
    mensaje=None,
):
    if tipo_error is not None and tipo_error not in TIPOS_ERROR_PERMITIDOS:
        raise ValueError(f"tipo_error fuera de contrato: {tipo_error!r}")

    return {
        "resultado": resultado,
        "tipo_error": tipo_error,
        "codigo_http": codigo_http,
        "codigo_api": _redactar_texto(codigo_api, ticket),
        "mensaje_api": _redactar_texto(mensaje_api, ticket),
        "datos": _redactar_valor(datos, ticket) if datos is not None else None,
        "intentos": intentos,
        "detener": bool(detener),
        "consulta": dict(consulta),
        "fecha_hora": _ahora_chile_iso(),
        "mensaje": _redactar_texto(mensaje, ticket),
    }


def _extraer_info_api(respuesta, ticket):
    """Intenta recuperar Codigo y Mensaje de una respuesta HTTP de error."""
    try:
        cuerpo = respuesta.json()
    except (ValueError, TypeError):
        return None, None

    if not isinstance(cuerpo, dict):
        return None, None

    codigo_api = cuerpo.get("Codigo")
    mensaje_raw = cuerpo.get("Mensaje")
    mensaje_api = None
    if type(mensaje_raw) is str:
        limpio = " ".join(mensaje_raw.split())
        mensaje_api = _redactar_texto(limpio, ticket) if limpio else None
    elif mensaje_raw is not None:
        mensaje_api = _redactar_texto(str(mensaje_raw), ticket)

    return _redactar_texto(codigo_api, ticket), mensaje_api

def es_error_500_no_reintentable(codigo_http, codigo_api, mensaje_api):
    """Detecta HTTP 500 SQL no transitorio (codigo_api 10000 por truncamiento)."""
    if codigo_http != 500:
        return False
    if str(codigo_api if codigo_api is not None else "").strip() != "10000":
        return False
    texto = str(mensaje_api if mensaje_api is not None else "").lower()
    return "string or binary data would be truncated" in texto


def _calcular_espera_429(headers):
    if not headers:
        return ESPERA_MINIMA_429

    retry_after = headers.get("Retry-After")
    if retry_after is None:
        return ESPERA_MINIMA_429

    valor = str(retry_after).strip()
    if not valor:
        return ESPERA_MINIMA_429

    try:
        segundos = float(valor)
        if math.isfinite(segundos) and segundos >= 0:
            return max(ESPERA_MINIMA_429, segundos)
    except ValueError:
        pass

    try:
        fecha_retry = parsedate_to_datetime(valor)
        if fecha_retry.tzinfo is None:
            fecha_retry = fecha_retry.replace(tzinfo=timezone.utc)
        segundos = (fecha_retry - datetime.now(timezone.utc)).total_seconds()
        if math.isfinite(segundos):
            return max(ESPERA_MINIMA_429, segundos)
    except (TypeError, ValueError):
        pass

    return ESPERA_MINIMA_429


def _esperar_antes_de_enviar(espera_minima, funcion_sleep, funcion_reloj):
    faltante_pausa = 0.0
    if _ultima_solicitud_ts is not None:
        transcurrido = funcion_reloj() - _ultima_solicitud_ts
        if transcurrido < PAUSA_ENTRE_SOLICITUDES:
            faltante_pausa = PAUSA_ENTRE_SOLICITUDES - transcurrido

    espera_total = max(faltante_pausa, espera_minima)
    if espera_total > 0:
        funcion_sleep(espera_total)


def _ejecutar_consulta(
    consulta,
    tipo_consulta,
    ticket=None,
    ruta_contador=None,
    funcion_get=None,
    funcion_sleep=None,
    funcion_reloj=None,
):
    global _ultima_solicitud_ts

    if tipo_consulta not in TIPOS_CONSULTA:
        raise ValueError(
            f"tipo_consulta inválido: {tipo_consulta!r}. Use 'ordinaria' o 'prioritaria'."
        )

    ticket_activo = _obtener_ticket(ticket)
    ruta = contador.RUTA_CONTADOR if ruta_contador is None else ruta_contador
    getter = requests.get if funcion_get is None else funcion_get
    sleeper = time.sleep if funcion_sleep is None else funcion_sleep
    reloj = time.monotonic if funcion_reloj is None else funcion_reloj

    parametros = dict(consulta)
    parametros["ticket"] = ticket_activo

    intentos = 0
    fallos_timeout = 0
    fallos_conexion = 0
    fallos_429 = 0
    fallos_servidor = 0
    espera_siguiente = 0.0

    while True:
        _esperar_antes_de_enviar(espera_siguiente, sleeper, reloj)
        espera_siguiente = 0.0

        # Se autoriza y descuenta antes de enviar cada intento (incluidos reintentos)
        autorizacion = contador.autorizar_y_registrar(tipo=tipo_consulta, ruta=ruta)
        if not autorizacion["autorizado"]:
            motivo = autorizacion["motivo"]
            detener_por_limite = motivo == "limite_diario_alcanzado"
            mensaje = (
                "Se alcanzó el límite diario total de solicitudes (9.000)."
                if detener_por_limite
                else "Se alcanzó el límite diario de solicitudes ordinarias (8.000)."
            )
            return _respuesta_uniforme(
                resultado="error",
                consulta=consulta,
                intentos=intentos,
                ticket=ticket_activo,
                tipo_error="limite_diario",
                detener=detener_por_limite,
                mensaje=mensaje,
            )

        id_intento = autorizacion["id_intento"]
        intentos += 1

        try:
            respuesta = getter(
                URL_BASE,
                params=parametros,
                timeout=TIMEOUT_SEGUNDOS,
            )
        except requests.exceptions.Timeout:
            _ultima_solicitud_ts = reloj()
            contador.registrar_resultado(id_intento, "fallida", ruta=ruta)
            fallos_timeout += 1
            if fallos_timeout < MAX_INTENTOS_TIMEOUT and intentos < MAX_INTENTOS_GLOBAL:
                espera_siguiente = PAUSA_ENTRE_SOLICITUDES
                continue
            return _respuesta_uniforme(
                resultado="error",
                consulta=consulta,
                intentos=intentos,
                ticket=ticket_activo,
                tipo_error="timeout",
                detener=False,
                mensaje=f"Tiempo de espera agotado después de {intentos} intento(s).",
            )
        except requests.exceptions.ConnectionError:
            _ultima_solicitud_ts = reloj()
            contador.registrar_resultado(id_intento, "fallida", ruta=ruta)
            fallos_conexion += 1
            if fallos_conexion < MAX_INTENTOS_CONEXION and intentos < MAX_INTENTOS_GLOBAL:
                espera_siguiente = PAUSA_ENTRE_SOLICITUDES
                continue
            perdida_confirmada = fallos_conexion >= MAX_INTENTOS_CONEXION
            return _respuesta_uniforme(
                resultado="error",
                consulta=consulta,
                intentos=intentos,
                ticket=ticket_activo,
                tipo_error="conexion",
                detener=perdida_confirmada,
                mensaje=(
                    f"No fue posible conectar con Mercado Público después de {intentos} intento(s)."
                ),
            )
        except requests.exceptions.RequestException as error:
            _ultima_solicitud_ts = reloj()
            contador.registrar_resultado(id_intento, "fallida", ruta=ruta)
            return _respuesta_uniforme(
                resultado="error",
                consulta=consulta,
                intentos=intentos,
                ticket=ticket_activo,
                tipo_error="conexion",
                detener=False,
                mensaje=f"Error en la solicitud HTTP ({type(error).__name__}).",
            )

        _ultima_solicitud_ts = reloj()
        estado = respuesta.status_code

        if estado != 200:
            contador.registrar_resultado(id_intento, "fallida", ruta=ruta)
            codigo_api, mensaje_api = _extraer_info_api(respuesta, ticket_activo)

            if estado in (401, 403):
                return _respuesta_uniforme(
                    resultado="error",
                    consulta=consulta,
                    intentos=intentos,
                    ticket=ticket_activo,
                    tipo_error="autenticacion",
                    codigo_http=estado,
                    codigo_api=codigo_api,
                    mensaje_api=mensaje_api,
                    detener=True,
                    mensaje=f"Error de autenticación HTTP {estado}.",
                )

            if estado == 400:
                return _respuesta_uniforme(
                    resultado="error",
                    consulta=consulta,
                    intentos=intentos,
                    ticket=ticket_activo,
                    tipo_error="solicitud",
                    codigo_http=estado,
                    codigo_api=codigo_api,
                    mensaje_api=mensaje_api,
                    detener=True,
                    mensaje="Error HTTP 400: revisar parámetros de la consulta.",
                )

            if estado == 404:
                return _respuesta_uniforme(
                    resultado="error",
                    consulta=consulta,
                    intentos=intentos,
                    ticket=ticket_activo,
                    tipo_error="solicitud",
                    codigo_http=estado,
                    codigo_api=codigo_api,
                    mensaje_api=mensaje_api,
                    detener=False,
                    mensaje="Error HTTP 404: recurso no disponible (no equivale a licitación inexistente).",
                )

            if estado == 429:
                fallos_429 += 1
                if fallos_429 < MAX_INTENTOS_429 and intentos < MAX_INTENTOS_GLOBAL:
                    espera_siguiente = _calcular_espera_429(getattr(respuesta, "headers", None))
                    continue
                return _respuesta_uniforme(
                    resultado="error",
                    consulta=consulta,
                    intentos=intentos,
                    ticket=ticket_activo,
                    tipo_error="limite_429",
                    codigo_http=estado,
                    codigo_api=codigo_api,
                    mensaje_api=mensaje_api,
                    detener=False,
                    mensaje=f"Límite HTTP 429 persistente después de {intentos} intento(s).",
                )

            if es_error_500_no_reintentable(estado, codigo_api, mensaje_api):
                return _respuesta_uniforme(
                    resultado="error",
                    consulta=consulta,
                    intentos=intentos,
                    ticket=ticket_activo,
                    tipo_error="servidor",
                    codigo_http=estado,
                    codigo_api=codigo_api,
                    mensaje_api=mensaje_api,
                    detener=False,
                    mensaje=(
                        f"Error no transitorio HTTP {estado} (código API {codigo_api}): "
                        f"no se reintenta en esta ejecución."
                    ),
                )

            if estado in CODIGOS_SERVIDOR_REINTENTABLES:
                fallos_servidor += 1
                if fallos_servidor < MAX_INTENTOS_SERVIDOR and intentos < MAX_INTENTOS_GLOBAL:
                    espera_siguiente = max(PAUSA_ENTRE_SOLICITUDES, fallos_servidor * 3.0)
                    continue
                return _respuesta_uniforme(
                    resultado="error",
                    consulta=consulta,
                    intentos=intentos,
                    ticket=ticket_activo,
                    tipo_error="servidor",
                    codigo_http=estado,
                    codigo_api=codigo_api,
                    mensaje_api=mensaje_api,
                    detener=False,
                    mensaje=f"Falló con error de servidor HTTP {estado} después de {intentos} intento(s).",
                )

            if 500 <= estado < 600:
                return _respuesta_uniforme(
                    resultado="error",
                    consulta=consulta,
                    intentos=intentos,
                    ticket=ticket_activo,
                    tipo_error="servidor",
                    codigo_http=estado,
                    codigo_api=codigo_api,
                    mensaje_api=mensaje_api,
                    detener=False,
                    mensaje=f"Error de servidor HTTP {estado}.",
                )

            return _respuesta_uniforme(
                resultado="error",
                consulta=consulta,
                intentos=intentos,
                ticket=ticket_activo,
                tipo_error="solicitud",
                codigo_http=estado,
                codigo_api=codigo_api,
                mensaje_api=mensaje_api,
                detener=False,
                mensaje=f"Error HTTP {estado}.",
            )

        # HTTP 200: interpretar JSON sin validar los 7 campos ni compatibilidad
        try:
            datos = respuesta.json()
        except (ValueError, TypeError):
            contador.registrar_resultado(id_intento, "fallida", ruta=ruta)
            return _respuesta_uniforme(
                resultado="error",
                consulta=consulta,
                intentos=intentos,
                ticket=ticket_activo,
                tipo_error="json_invalido",
                codigo_http=200,
                detener=False,
                mensaje="La respuesta HTTP 200 no contiene un JSON válido.",
            )

        if not isinstance(datos, dict):
            contador.registrar_resultado(id_intento, "fallida", ruta=ruta)
            return _respuesta_uniforme(
                resultado="error",
                consulta=consulta,
                intentos=intentos,
                ticket=ticket_activo,
                tipo_error="json_invalido",
                codigo_http=200,
                detener=False,
                mensaje="La respuesta JSON de la API no es un objeto válido.",
            )

        codigo_api = datos.get("Codigo")
        mensaje_raw = datos.get("Mensaje")
        mensaje_api = None
        if type(mensaje_raw) is str:
            limpio = " ".join(mensaje_raw.split())
            mensaje_api = limpio or None
        elif mensaje_raw is not None:
            mensaje_api = str(mensaje_raw)

        listado = datos.get("Listado")
        sin_listado_utilizable = (not isinstance(listado, list)) or len(listado) == 0

        if mensaje_api is not None and sin_listado_utilizable:
            contador.registrar_resultado(id_intento, "fallida", ruta=ruta)
            return _respuesta_uniforme(
                resultado="error",
                consulta=consulta,
                intentos=intentos,
                ticket=ticket_activo,
                tipo_error="error_api",
                codigo_http=200,
                codigo_api=codigo_api,
                mensaje_api=mensaje_api,
                datos=datos,
                detener=False,
                mensaje=mensaje_api,
            )

        contador.registrar_resultado(id_intento, "exitosa", ruta=ruta)
        return _respuesta_uniforme(
            resultado="exito",
            consulta=consulta,
            intentos=intentos,
            ticket=ticket_activo,
            codigo_http=200,
            codigo_api=codigo_api,
            mensaje_api=mensaje_api,
            datos=datos,
            detener=False,
            mensaje=None,
        )


# =============================================================================
# OPERACIONES DEL DISEÑO CERRADO
# =============================================================================

def consultar_lista_diaria(
    fecha,
    tipo_consulta="prioritaria",
    ticket=None,
    ruta_contador=None,
    funcion_get=None,
    funcion_sleep=None,
    funcion_reloj=None,
):
    """Consulta la lista diaria de Mercado Público y devuelve estructura uniforme."""
    if type(fecha) is not str or not fecha.strip():
        raise ValueError("La fecha debe ser un texto no vacío (por ejemplo '31122026').")

    return _ejecutar_consulta(
        consulta={"fecha": fecha.strip()},
        tipo_consulta=tipo_consulta,
        ticket=ticket,
        ruta_contador=ruta_contador,
        funcion_get=funcion_get,
        funcion_sleep=funcion_sleep,
        funcion_reloj=funcion_reloj,
    )


def consultar_detalle(
    codigo,
    tipo_consulta="ordinaria",
    ticket=None,
    ruta_contador=None,
    funcion_get=None,
    funcion_sleep=None,
    funcion_reloj=None,
):
    """Consulta el detalle individual de una licitación y devuelve estructura uniforme."""
    if type(codigo) is not str or not codigo.strip():
        raise ValueError("El código de licitación debe ser un texto no vacío.")

    return _ejecutar_consulta(
        consulta={"codigo": codigo.strip()},
        tipo_consulta=tipo_consulta,
        ticket=ticket,
        ruta_contador=ruta_contador,
        funcion_get=funcion_get,
        funcion_sleep=funcion_sleep,
        funcion_reloj=funcion_reloj,
    )


# =============================================================================
# RESUMEN DEL CONTADOR (solo lectura)
# =============================================================================

class ErrorContadorAPI(RuntimeError):
    """Error al leer el resumen del contador a través de api.py."""


def obtener_resumen_contador(ruta_contador=None):
    """Devuelve un resumen de solo lectura del contador sin exponer contador.py."""
    ruta = contador.RUTA_CONTADOR if ruta_contador is None else ruta_contador
    try:
        estado = contador.cargar_contador(ruta=ruta)
    except (RuntimeError, ValueError, OSError) as error:
        raise ErrorContadorAPI(str(error)) from error
    return {
        "fecha": estado["fecha"],
        "ordinarias": estado["ordinarias"],
        "limite_ordinarias": contador.LIMITE_ORDINARIAS,
        "ordinarias_restantes": contador.LIMITE_ORDINARIAS - estado["ordinarias"],
        "reserva": estado["reserva"],
        "limite_reserva": contador.LIMITE_RESERVA,
        "reserva_restantes": contador.LIMITE_RESERVA - estado["reserva"],
        "exitosas": estado["exitosas"],
        "fallidas": estado["fallidas"],
        "pendientes": len(estado["pendientes"]),
    }