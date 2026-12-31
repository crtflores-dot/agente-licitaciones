"""Administra el presupuesto diario de solicitudes a la API de Mercado Público."""

import json
import os
import tempfile
import uuid
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import time


LIMITE_ORDINARIAS = 8000
LIMITE_RESERVA = 1000
LIMITE_TOTAL = LIMITE_ORDINARIAS + LIMITE_RESERVA

TIPOS_CONSULTA = ("ordinaria", "prioritaria")
PRESUPUESTOS = ("ordinario", "reserva")
RESULTADOS_VALIDOS = ("exitosa", "fallida")

CLAVES_CONTADOR = {
    "fecha",
    "ordinarias",
    "reserva",
    "exitosas",
    "fallidas",
    "pendientes",
}
CLAVES_PENDIENTE = {"tipo", "presupuesto", "fecha_hora"}

RUTA_CONTADOR = Path(__file__).resolve().parent.parent / "data" / "contador_api.json"


class ErrorContador(RuntimeError):
    """Error de integridad, lectura, escritura o configuración del contador."""


class ErrorLimiteAlcanzado(ErrorContador):
    """Excepción usada por el puente temporal cuando no queda presupuesto."""


def _obtener_zona_chile():
    try:
        return ZoneInfo("America/Santiago")
    except ZoneInfoNotFoundError as error:
        raise ErrorContador(
            "No se encontró la zona horaria 'America/Santiago'. "
            "En Windows suele solucionarse ejecutando: pip install tzdata"
        ) from error


def _ahora_chile():
    return datetime.now(_obtener_zona_chile())


def _contador_vacio(fecha_str):
    return {
        "fecha": fecha_str,
        "ordinarias": 0,
        "reserva": 0,
        "exitosas": 0,
        "fallidas": 0,
        "pendientes": {},
    }


def validar_contador(contador):
    """Comprueba estructura, tipos, topes, reglas de reserva e invariante total."""
    if not isinstance(contador, dict):
        return False

    if set(contador.keys()) != CLAVES_CONTADOR:
        return False

    fecha = contador["fecha"]
    if type(fecha) is not str:
        return False

    try:
        if date.fromisoformat(fecha).isoformat() != fecha:
            return False
    except ValueError:
        return False

    ordinarias = contador["ordinarias"]
    reserva = contador["reserva"]
    exitosas = contador["exitosas"]
    fallidas = contador["fallidas"]
    pendientes = contador["pendientes"]

    if (
        type(ordinarias) is not int
        or type(reserva) is not int
        or type(exitosas) is not int
        or type(fallidas) is not int
    ):
        return False

    if (
        ordinarias < 0
        or ordinarias > LIMITE_ORDINARIAS
        or reserva < 0
        or reserva > LIMITE_RESERVA
        or ordinarias + reserva > LIMITE_TOTAL
        or exitosas < 0
        or fallidas < 0
    ):
        return False

    # La reserva solo puede usarse una vez agotado el presupuesto ordinario.
    if reserva > 0 and ordinarias != LIMITE_ORDINARIAS:
        return False

    if type(pendientes) is not dict:
        return False

    for id_intento, detalle in pendientes.items():
        if type(id_intento) is not str or not id_intento or id_intento != id_intento.strip():
            return False

        if not isinstance(detalle, dict) or set(detalle.keys()) != CLAVES_PENDIENTE:
            return False

        tipo = detalle["tipo"]
        presupuesto = detalle["presupuesto"]
        fecha_hora = detalle["fecha_hora"]

        if tipo not in TIPOS_CONSULTA or presupuesto not in PRESUPUESTOS:
            return False

        if tipo == "ordinaria" and presupuesto != "ordinario":
            return False

        if type(fecha_hora) is not str:
            return False

        try:
            dt = datetime.fromisoformat(fecha_hora)
            if dt.tzinfo is None:
                return False
        except ValueError:
            return False

    if ordinarias + reserva != exitosas + fallidas + len(pendientes):
        return False

    return True


def _cargar_estado(ruta=RUTA_CONTADOR, fecha_actual=None, permitir_cambio_dia=True):
    """Carga y valida el contador. Nunca reinicia ni modifica un archivo dañado."""
    if fecha_actual is None:
        fecha_actual = _ahora_chile().date().isoformat()

    ruta = Path(ruta)

    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            contador = json.load(archivo)
    except FileNotFoundError:
        return _contador_vacio(fecha_actual)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ErrorContador(
            f"El archivo del contador está dañado y no se modificó ({ruta.name}): {error}"
        ) from error
    except OSError as error:
        raise ErrorContador(
            f"No se pudo leer el archivo del contador ({ruta.name}): {error}"
        ) from error

    if not validar_contador(contador):
        raise ErrorContador(
            f"El archivo del contador tiene una estructura inválida o esquema antiguo "
            f"y no se modificó ({ruta.name})."
        )

    if contador["fecha"] > fecha_actual:
        raise ErrorContador(
            f"El contador tiene una fecha futura ({contador['fecha']} frente a "
            f"{fecha_actual}). Revisa la hora del sistema."
        )

    if permitir_cambio_dia and contador["fecha"] < fecha_actual:
        return _contador_vacio(fecha_actual)

    return contador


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


def _guardar_atomico(contador, ruta=RUTA_CONTADOR):
    """Guarda el contador mediante archivo temporal, fsync y reemplazo seguro."""
    if not validar_contador(contador):
        raise ErrorContador(
            "No se puede guardar el contador: los datos no cumplen la validación interna."
        )

    ruta = Path(ruta)
    ruta_temporal = None

    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=ruta.parent,
            prefix=".contador_",
            suffix=".tmp",
            delete=False,
        ) as archivo:
            ruta_temporal = Path(archivo.name)
            json.dump(contador, archivo, ensure_ascii=False, indent=4)
            archivo.flush()
            os.fsync(archivo.fileno())

        _reemplazar_atomico(ruta_temporal, ruta)
        ruta_temporal = None
    except OSError as error:
        raise ErrorContador(
            f"No se pudo guardar el archivo del contador ({ruta.name}): {error}"
        ) from error
    finally:
        if ruta_temporal is not None:
            try:
                ruta_temporal.unlink(missing_ok=True)
            except OSError:
                pass


def autorizar_y_registrar(tipo, ruta=RUTA_CONTADOR):
    """Comprueba presupuesto, registra consumo pendiente y autoriza el intento."""
    if tipo not in TIPOS_CONSULTA:
        raise ValueError(
            f"Tipo de consulta inválido: {tipo!r}. Use 'ordinaria' o 'prioritaria'."
        )

    ahora = _ahora_chile()
    fecha_actual = ahora.date().isoformat()
    fecha_hora = ahora.isoformat(timespec="seconds")

    contador = _cargar_estado(
        ruta=ruta,
        fecha_actual=fecha_actual,
        permitir_cambio_dia=True,
    )

    if contador["ordinarias"] < LIMITE_ORDINARIAS:
        presupuesto = "ordinario"
        contador["ordinarias"] += 1
    elif tipo == "prioritaria" and contador["reserva"] < LIMITE_RESERVA:
        presupuesto = "reserva"
        contador["reserva"] += 1
    else:
        motivo = (
            "limite_ordinario_alcanzado"
            if tipo == "ordinaria"
            else "limite_diario_alcanzado"
        )
        return {
            "autorizado": False,
            "id_intento": None,
            "tipo": tipo,
            "presupuesto": None,
            "fecha": contador["fecha"],
            "fecha_hora": fecha_hora,
            "motivo": motivo,
            "ordinarias_restantes": LIMITE_ORDINARIAS - contador["ordinarias"],
            "reserva_restantes": LIMITE_RESERVA - contador["reserva"],
        }

    id_intento = f"{ahora.strftime('%Y%m%dT%H%M%S')}-{uuid.uuid4().hex[:12]}"
    contador["pendientes"][id_intento] = {
        "tipo": tipo,
        "presupuesto": presupuesto,
        "fecha_hora": fecha_hora,
    }

    _guardar_atomico(contador, ruta=ruta)

    return {
        "autorizado": True,
        "id_intento": id_intento,
        "tipo": tipo,
        "presupuesto": presupuesto,
        "fecha": contador["fecha"],
        "fecha_hora": fecha_hora,
        "motivo": None,
        "ordinarias_restantes": LIMITE_ORDINARIAS - contador["ordinarias"],
        "reserva_restantes": LIMITE_RESERVA - contador["reserva"],
    }


def registrar_resultado(id_intento, resultado, ruta=RUTA_CONTADOR):
    """Cierra un intento previamente autorizado como 'exitosa' o 'fallida'."""
    if type(id_intento) is not str or not id_intento or id_intento != id_intento.strip():
        raise ValueError("id_intento debe ser un texto no vacío sin espacios extremos.")

    if resultado not in RESULTADOS_VALIDOS:
        raise ValueError(
            f"Resultado inválido: {resultado!r}. Use 'exitosa' o 'fallida'."
        )

    contador = _cargar_estado(
        ruta=ruta,
        fecha_actual=_ahora_chile().date().isoformat(),
        permitir_cambio_dia=False,
    )

    if id_intento not in contador["pendientes"]:
        raise ValueError(
            f"No existe un intento pendiente con id_intento={id_intento!r} "
            f"en el contador del {contador['fecha']}."
        )

    detalle = contador["pendientes"].pop(id_intento)

    if resultado == "exitosa":
        contador["exitosas"] += 1
    else:
        contador["fallidas"] += 1

    _guardar_atomico(contador, ruta=ruta)

    return {
        "id_intento": id_intento,
        "resultado": resultado,
        "tipo": detalle["tipo"],
        "presupuesto": detalle["presupuesto"],
        "fecha": contador["fecha"],
        "exitosas": contador["exitosas"],
        "fallidas": contador["fallidas"],
        "pendientes": len(contador["pendientes"]),
    }


# LECTURA DEL ESTADO (usada por api.py para el resumen diario)
# =============================================================================

def cargar_contador(ruta=RUTA_CONTADOR):
    """Devuelve el estado actual del contador en modo solo lectura."""
    return _cargar_estado(ruta=ruta, permitir_cambio_dia=True)
