"""Evalúa la compatibilidad comercial entre una licitación consolidada y un perfil."""

import copy
import math
import re
import unicodedata
from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


CONECTORES_ES = {
    "de", "del", "la", "el", "los", "las", "y", "e", "o", "u",
    "en", "para", "por", "con", "sin", "a", "al",
}

ESTADOS_MONTO_DESCARTE = ("bajo_minimo", "sobre_maximo")


class ErrorFiltros(RuntimeError):
    """Error de entorno o configuración en el módulo de filtros."""


def _zona_chile():
    try:
        return ZoneInfo("America/Santiago")
    except ZoneInfoNotFoundError as error:
        raise ErrorFiltros(
            "No se encontró la zona horaria 'America/Santiago'. "
            "En Windows suele solucionarse ejecutando: pip install tzdata"
        ) from error


def _ahora_chile():
    return datetime.now(_zona_chile())


def normalizar(texto):
    """Convierte a minúsculas, quita tildes y colapsa espacios/saltos/tabs."""
    if texto is None or type(texto) is not str:
        return ""
    descompuesto = unicodedata.normalize("NFD", texto.lower())
    sin_tildes = "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")
    return " ".join(sin_tildes.split())


def _normalizar_region(texto):
    norm = normalizar(texto)
    if not norm:
        return ""
    return re.sub(r"^region\s+(?:del?\s+)?", "", norm)


def _patron_token(token):
    if not token.isalpha() or token in CONECTORES_ES or len(token) <= 3:
        return re.escape(token)

    if token.endswith(("ciones", "siones")) and len(token) > 6:
        return re.escape(token[:-2]) + r"(?:es)?"

    if token.endswith(("cion", "sion")) and len(token) > 4:
        return re.escape(token) + r"(?:es)?"

    if token.endswith("s") and len(token) >= 5:
        if token.endswith(("as", "os", "es")):
            return re.escape(token[:-1]) + r"s?"
        return re.escape(token)

    if token.endswith("z"):
        return re.escape(token[:-1]) + r"(?:z|ces)"

    if token[-1] in "aeiou":
        return re.escape(token) + r"s?"

    if token[-1] in "lndr":
        return re.escape(token) + r"(?:es)?"

    return re.escape(token)


def _compilar_patron_expresion(expresion):
    norm = normalizar(expresion)
    if not norm:
        return None
    tokens = norm.split(" ")
    cuerpo = r"\s+".join(_patron_token(tok) for tok in tokens)
    return re.compile(rf"(?<![a-z0-9]){cuerpo}(?![a-z0-9])")


def _extraer_datos_licitacion(licitacion):
    if not isinstance(licitacion, dict):
        raise ValueError("La licitación debe ser un diccionario.")
    if "datos_consolidados" in licitacion and isinstance(licitacion["datos_consolidados"], dict):
        return licitacion["datos_consolidados"]
    return licitacion


def _extraer_fuentes_texto(datos):
    """Retorna lista de tuplas (campo, texto_original) conservando cada fuente."""
    fuentes = []

    nombre = datos.get("nombre")
    if type(nombre) is str and nombre.strip():
        fuentes.append(("nombre", nombre))

    descripcion = datos.get("descripcion")
    if type(descripcion) is str and descripcion.strip():
        fuentes.append(("descripcion", descripcion))

    productos = datos.get("productos")
    if isinstance(productos, list):
        for idx, item in enumerate(productos):
            if type(item) is str and item.strip():
                fuentes.append((f"productos[{idx}]", item))
            elif isinstance(item, dict):
                for clave_prod in ("nombre_producto", "descripcion", "categoria"):
                    valor = item.get(clave_prod)
                    if type(valor) is str and valor.strip():
                        fuentes.append((f"productos[{idx}].{clave_prod}", valor))

    return fuentes


def _buscar_expresiones(fuentes_norm, lista_expresiones, es_dudosa=False):
    hallazgos = []
    vistas = set()

    if not isinstance(lista_expresiones, list):
        return hallazgos

    for expresion in lista_expresiones:
        if type(expresion) is not str or not expresion.strip():
            continue
        patron = _compilar_patron_expresion(expresion)
        if patron is None:
            continue

        for campo, texto_original, texto_norm in fuentes_norm:
            if patron.search(texto_norm):
                clave_unica = (normalizar(expresion), campo)
                if clave_unica in vistas:
                    continue
                vistas.add(clave_unica)
                hallazgos.append({
                    "palabra": expresion,
                    "campo": campo,
                    "texto_origen": texto_original,
                    "es_dudosa": es_dudosa,
                })

    return hallazgos


def _normalizar_codigo_6(valor):
    """Extrae código limpio y prefijo de 6 dígitos, o None si no es válido."""
    if valor is None or type(valor) is bool:
        return None, None
    if type(valor) is int:
        if valor <= 0:
            return None, None
        texto = str(valor)
    elif type(valor) is str:
        texto = "".join(valor.split())
    else:
        return None, None

    if len(texto) < 6 or not texto.isdigit():
        return None, None

    return texto, texto[:6]


def _extraer_codigos_licitacion(datos):
    """Obtiene códigos conservando vínculo con producto y evitando duplicados exactos."""
    extraidos = []
    vistos = set()

    productos = datos.get("productos")
    mapa_productos = {}
    if isinstance(productos, list):
        for idx, prod in enumerate(productos):
            if isinstance(prod, dict):
                mapa_productos[idx] = prod.get("nombre_producto")

    def _agregar(valor, tipo_codigo, indice_producto=None, nombre_producto=None):
        limpio, prefijo = _normalizar_codigo_6(valor)
        if limpio is None:
            return
        clave = (indice_producto, tipo_codigo, limpio)
        if clave in vistos:
            return
        vistos.add(clave)
        extraidos.append({
            "codigo_licitacion": limpio,
            "tipo_codigo": tipo_codigo,
            "prefijo": prefijo,
            "indice_producto": indice_producto,
            "producto": nombre_producto,
        })

    codigos_clasif = datos.get("codigos_clasificacion")
    if isinstance(codigos_clasif, list):
        for entry in codigos_clasif:
            if isinstance(entry, dict):
                idx = entry.get("indice_producto")
                nom = entry.get("nombre_producto") or mapa_productos.get(idx)
                _agregar(entry.get("codigo_producto"), "codigo_producto", idx, nom)
                _agregar(entry.get("codigo_categoria"), "codigo_categoria", idx, nom)

    if isinstance(productos, list):
        for idx, prod in enumerate(productos):
            if isinstance(prod, dict):
                nom = prod.get("nombre_producto")
                _agregar(prod.get("codigo_producto"), "codigo_producto", idx, nom)
                _agregar(prod.get("codigo_categoria"), "codigo_categoria", idx, nom)

    # Compatibilidad si llega un diccionario antiguo con clave "codigos"
    codigos_legacy = datos.get("codigos")
    if isinstance(codigos_legacy, list):
        for valor in codigos_legacy:
            _agregar(valor, "legacy", None, None)

    return extraidos


def _evaluar_rubros(codigos_licitacion, perfil):
    seleccionados = perfil.get("prefijos")
    if not isinstance(seleccionados, list) or not seleccionados:
        return []

    mapa_prefijos = {}
    for cod_perfil in seleccionados:
        limpio, prefijo = _normalizar_codigo_6(cod_perfil)
        if prefijo is None:
            continue
        mapa_prefijos.setdefault(prefijo, []).append(limpio)

    coincidencias_rubro = []
    vistas = set()

    for item in codigos_licitacion:
        prefijo = item["prefijo"]
        if prefijo not in mapa_prefijos:
            continue
        for cod_perfil in mapa_prefijos[prefijo]:
            clave = (item["indice_producto"], item["codigo_licitacion"], cod_perfil)
            if clave in vistas:
                continue
            vistas.add(clave)
            coincidencias_rubro.append({
                "codigo_licitacion": item["codigo_licitacion"],
                "tipo_codigo": item["tipo_codigo"],
                "codigo_perfil": cod_perfil,
                "prefijo": prefijo,
                "indice_producto": item["indice_producto"],
                "producto": item["producto"],
            })

    return coincidencias_rubro


def _texto_limpio_o_none(valor):
    if type(valor) is not str:
        return None
    limpio = " ".join(valor.split())
    return limpio or None


def _extraer_ubicacion(datos):
    """Distingue ubicación de ejecución confirmada vs. comprador (estimada)."""
    ub_ejec = datos.get("ubicacion_ejecucion")
    if isinstance(ub_ejec, dict):
        reg = _texto_limpio_o_none(ub_ejec.get("region"))
        com = _texto_limpio_o_none(ub_ejec.get("comuna"))
        dir_ent = _texto_limpio_o_none(ub_ejec.get("direccion_entrega"))
        if reg or com:
            return {
                "region": reg,
                "comuna": com,
                "nombre_unidad": None,
                "direccion_entrega": dir_ent,
            }, "confirmada"

    ub = datos.get("ubicacion")
    if isinstance(ub, dict):
        reg_ejec = _texto_limpio_o_none(ub.get("region_ejecucion"))
        com_ejec = _texto_limpio_o_none(ub.get("comuna_ejecucion"))
        dir_ent = _texto_limpio_o_none(ub.get("direccion_entrega"))
        if reg_ejec or com_ejec:
            return {
                "region": reg_ejec,
                "comuna": com_ejec,
                "nombre_unidad": _texto_limpio_o_none(ub.get("nombre_unidad")),
                "direccion_entrega": dir_ent,
            }, "confirmada"

        reg = _texto_limpio_o_none(ub.get("region"))
        com = _texto_limpio_o_none(ub.get("comuna"))
        nom_u = _texto_limpio_o_none(ub.get("nombre_unidad"))
        if reg or com:
            origen = "confirmada" if ub.get("origen") == "confirmada" else "estimada"
            return {
                "region": reg,
                "comuna": com,
                "nombre_unidad": nom_u,
                "direccion_entrega": dir_ent,
            }, origen

    # Compatibilidad con diccionario plano antiguo (solo "comuna" / "region")
    reg_plana = _texto_limpio_o_none(datos.get("region"))
    com_plana = _texto_limpio_o_none(datos.get("comuna"))
    dir_plana = _texto_limpio_o_none(datos.get("direccion_entrega"))
    if reg_plana or com_plana:
        return {
            "region": reg_plana,
            "comuna": com_plana,
            "nombre_unidad": None,
            "direccion_entrega": dir_plana,
        }, "estimada"

    return {
        "region": None,
        "comuna": None,
        "nombre_unidad": _texto_limpio_o_none(ub.get("nombre_unidad")) if isinstance(ub, dict) else None,
        "direccion_entrega": dir_plana,
    }, "no_disponible"


def _evaluar_ubicacion(datos, perfil, observaciones, motivos_descarte):
    ubicacion, origen = _extraer_ubicacion(datos)

    regiones_cfg = perfil.get("regiones")
    comunas_cfg = perfil.get("comunas")
    hay_filtro_reg = isinstance(regiones_cfg, list) and len(regiones_cfg) > 0
    hay_filtro_com = isinstance(comunas_cfg, list) and len(comunas_cfg) > 0

    if origen == "estimada":
        observaciones.append(
            "Ubicación estimada a partir del organismo comprador; confirmar lugar de ejecución."
        )

    if origen == "no_disponible":
        observaciones.append("Ubicación por verificar: no hay región ni comuna disponible.")
        return ubicacion, origen, "pendiente"

    if not hay_filtro_reg and not hay_filtro_com:
        return ubicacion, origen, "sin_restriccion"

    estados_dim = []

    if hay_filtro_reg:
        reg_permitidas = {_normalizar_region(r) for r in regiones_cfg if type(r) is str and r.strip()}
        if ubicacion["region"] is None:
            estados_dim.append("pendiente")
            observaciones.append(
                "Región ausente: no se pudo confirmar si coincide con las regiones del perfil."
            )
        elif _normalizar_region(ubicacion["region"]) in reg_permitidas:
            estados_dim.append("compatible")
        else:
            estados_dim.append("no_compatible")
            etiqueta = "estimada" if origen == "estimada" else "confirmada"
            motivos_descarte.append(
                f"La región {etiqueta} ({ubicacion['region']}) está fuera de las regiones del perfil."
            )

    if hay_filtro_com:
        com_permitidas = {normalizar(c) for c in comunas_cfg if type(c) is str and c.strip()}
        if ubicacion["comuna"] is None:
            estados_dim.append("pendiente")
            observaciones.append(
                "Comuna ausente: no se pudo confirmar si coincide con las comunas del perfil."
            )
        elif normalizar(ubicacion["comuna"]) in com_permitidas:
            estados_dim.append("compatible")
        else:
            estados_dim.append("no_compatible")
            etiqueta = "estimada" if origen == "estimada" else "confirmada"
            motivos_descarte.append(
                f"La comuna {etiqueta} ({ubicacion['comuna']}) está fuera de las comunas del perfil."
            )

    if "no_compatible" in estados_dim:
        return ubicacion, origen, "no_compatible"
    if "pendiente" in estados_dim:
        return ubicacion, origen, "pendiente"
    return ubicacion, origen, "compatible"


def _evaluar_monto(datos, perfil, observaciones, motivos_descarte):
    monto = datos.get("monto")
    moneda = _texto_limpio_o_none(datos.get("moneda"))
    monto_no_publicado = datos.get("monto_no_publicado") is True or datos.get("visibilidad_monto") == 0

    moneda_perfil = _texto_limpio_o_none(perfil.get("moneda")) or "CLP"
    moneda_perfil = moneda_perfil.upper()

    monto_usable = (
        type(monto) in (int, float)
        and math.isfinite(monto)
        and monto >= 0
        and not (monto_no_publicado and monto == 0)
    )

    if not monto_usable or (monto_no_publicado and monto is None):
        observaciones.append(
            "monto_por_verificar: el monto no está publicado o no es utilizable para comparar."
        )
        return monto, moneda, "monto_por_verificar"

    if moneda is None:
        observaciones.append(
            "moneda_por_verificar: la licitación no informa moneda para comparar el monto."
        )
        return monto, moneda, "moneda_por_verificar"

    if moneda.upper() != moneda_perfil:
        observaciones.append(
            f"moneda_por_verificar: moneda original '{moneda}' distinta de '{moneda_perfil}' (sin conversión automática)."
        )
        return monto, moneda, "moneda_por_verificar"

    monto_min = perfil.get("monto_minimo")
    monto_max = perfil.get("monto_maximo")

    if monto_min is None and monto_max is None:
        return monto, moneda, "sin_restriccion"

    if monto_min is not None and monto < monto_min:
        motivos_descarte.append(
            f"Monto ({monto} {moneda}) por debajo del mínimo configurado ({monto_min} {moneda_perfil})."
        )
        return monto, moneda, "bajo_minimo"

    if monto_max is not None and monto > monto_max:
        motivos_descarte.append(
            f"Monto ({monto} {moneda}) por encima del máximo configurado ({monto_max} {moneda_perfil})."
        )
        return monto, moneda, "sobre_maximo"

    return monto, moneda, "dentro_rango"


def _normalizar_fecha_evaluacion(fecha_evaluacion):
    zona = _zona_chile()
    if fecha_evaluacion is None:
        return _ahora_chile()
    if isinstance(fecha_evaluacion, datetime):
        return fecha_evaluacion.replace(tzinfo=zona) if fecha_evaluacion.tzinfo is None else fecha_evaluacion.astimezone(zona)
    if isinstance(fecha_evaluacion, date):
        return datetime(fecha_evaluacion.year, fecha_evaluacion.month, fecha_evaluacion.day, tzinfo=zona)
    if type(fecha_evaluacion) is str and fecha_evaluacion.strip():
        limpio = fecha_evaluacion.strip()
        if "T" not in limpio and "t" not in limpio and " " not in limpio:
            d = date.fromisoformat(limpio)
            return datetime(d.year, d.month, d.day, tzinfo=zona)
        dt = datetime.fromisoformat(limpio)
        return dt.replace(tzinfo=zona) if dt.tzinfo is None else dt.astimezone(zona)
    raise ValueError("fecha_evaluacion debe ser datetime, date, texto ISO o None.")


def _parsear_fecha_cierre(valor):
    """Retorna ('datetime'|'date', objeto) o (None, None) si ausente o inválida."""
    if type(valor) is not str or not valor.strip():
        return None, None
    limpio = valor.strip()
    zona = _zona_chile()
    try:
        if "T" not in limpio and "t" not in limpio and " " not in limpio:
            return "date", date.fromisoformat(limpio)
        dt = datetime.fromisoformat(limpio)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=zona)
        else:
            dt = dt.astimezone(zona)
        return "datetime", dt
    except ValueError:
        return None, None


def _evaluar_exclusiones(fuentes_norm, datos, perfil, eval_dt, observaciones, motivos_descarte):
    exclusiones = []

    # 10.1 Palabras excluidas
    hallazgos_excl = _buscar_expresiones(
        fuentes_norm, perfil.get("palabras_excluidas", []), es_dudosa=False
    )
    for item in hallazgos_excl:
        motivo = f"Palabra excluida '{item['palabra']}' encontrada en '{item['campo']}'."
        exclusiones.append({
            "tipo": "palabra_excluida",
            "palabra": item["palabra"],
            "campo": item["campo"],
            "texto_origen": item["texto_origen"],
            "motivo": motivo,
        })
        motivos_descarte.append(motivo)

    # 10.2 Fecha de cierre vencida y 10.3 Días mínimos para postular
    tipo_cierre, cierre_obj = _parsear_fecha_cierre(datos.get("fecha_cierre"))
    dias_minimos = perfil.get("dias_minimos")

    if tipo_cierre is None:
        observaciones.append("Fecha de cierre por verificar: no está disponible o no es válida.")
        return exclusiones

    vencida = False
    if tipo_cierre == "date":
        dias_disponibles = (cierre_obj - eval_dt.date()).days
        if dias_disponibles < 0:
            vencida = True
    else:
        dias_disponibles = (cierre_obj - eval_dt).total_seconds() / 86400
        if cierre_obj < eval_dt:
            vencida = True

    if vencida:
        motivo = f"Fecha de cierre vencida ({datos.get('fecha_cierre')})."
        exclusiones.append({
            "tipo": "fecha_cierre_vencida",
            "fecha_cierre": datos.get("fecha_cierre"),
            "motivo": motivo,
        })
        motivos_descarte.append(motivo)
    elif dias_minimos is not None and dias_disponibles < dias_minimos:
        dias_texto = f"{dias_disponibles:.1f}" if tipo_cierre == "datetime" else str(dias_disponibles)
        motivo = (
            f"Días disponibles ({dias_texto}) inferiores al mínimo configurado ({dias_minimos})."
        )
        exclusiones.append({
            "tipo": "dias_minimos_insuficientes",
            "fecha_cierre": datos.get("fecha_cierre"),
            "dias_disponibles": round(dias_disponibles, 2) if tipo_cierre == "datetime" else dias_disponibles,
            "dias_minimos": dias_minimos,
            "motivo": motivo,
        })
        motivos_descarte.append(motivo)

    return exclusiones


def _calcular_prioridad(palabras_normales, rubros_coincidentes):
    if palabras_normales and rubros_coincidentes:
        return "alta", "Coinciden palabras clave y rubros."

    if rubros_coincidentes:
        return "normal", "Coincide al menos un rubro seleccionado."

    en_nombre = any(item["campo"] == "nombre" for item in palabras_normales)
    if en_nombre:
        return "normal", "Coincide al menos una palabra clave en el nombre de la licitación."

    return "baja", "La palabra clave aparece únicamente en descripciones u otros textos secundarios."


# =============================================================================
# OPERACIÓN PRINCIPAL DEL DISEÑO CERRADO
# =============================================================================

def evaluar_licitacion(licitacion, perfil, fecha_evaluacion=None):
    """Ejecuta los 10 pasos del diseño y devuelve la evaluación explicable."""
    # 1. Recibir licitación validada y consolidada
    datos = _extraer_datos_licitacion(licitacion)
    if not isinstance(perfil, dict):
        raise ValueError("El perfil debe ser un diccionario válido.")

    eval_dt = _normalizar_fecha_evaluacion(fecha_evaluacion)

    fuentes_raw = _extraer_fuentes_texto(datos)
    fuentes_norm = [(campo, texto, normalizar(texto)) for campo, texto in fuentes_raw]
    codigos_lic = _extraer_codigos_licitacion(datos)

    hay_texto = len(fuentes_norm) > 0
    hay_codigos = len(codigos_lic) > 0

    observaciones = []
    motivos_descarte = []

    # 2. Evaluar palabras clave y palabras dudosas
    palabras_normales = _buscar_expresiones(
        fuentes_norm, perfil.get("palabras_clave", []), es_dudosa=False
    )
    palabras_dudosas = _buscar_expresiones(
        fuentes_norm, perfil.get("palabras_duda", []), es_dudosa=True
    )
    palabras_coincidentes = palabras_normales + palabras_dudosas
    campos_palabras = sorted({item["campo"] for item in palabras_coincidentes})

    # 3. Evaluar rubros
    rubros_coincidentes = _evaluar_rubros(codigos_lic, perfil)

    # 4. Determinar coincidencias válidas vs solo dudosas
    tiene_coincidencia_valida = bool(palabras_normales or rubros_coincidentes)
    solo_dudosas = (not tiene_coincidencia_valida) and bool(palabras_dudosas)

    # 5. Evaluar ubicación
    ubicacion_utilizada, origen_ubicacion, resultado_ubicacion = _evaluar_ubicacion(
        datos, perfil, observaciones, motivos_descarte
    )

    # 6. Evaluar monto
    monto, moneda, estado_monto = _evaluar_monto(
        datos, perfil, observaciones, motivos_descarte
    )

    # 7. Aplicar exclusiones
    exclusiones_aplicadas = _evaluar_exclusiones(
        fuentes_norm, datos, perfil, eval_dt, observaciones, motivos_descarte
    )

    # 8. Determinar resultado de compatibilidad
    fallo_monto = estado_monto in ESTADOS_MONTO_DESCARTE
    fallo_exclusion = bool(exclusiones_aplicadas)
    fallo_ubicacion = resultado_ubicacion == "no_compatible"
    otras_restricciones_fallidas = fallo_monto or fallo_exclusion

    descarte_ubicacion_estimada = (
        fallo_ubicacion
        and origen_ubicacion == "estimada"
        and not otras_restricciones_fallidas
    )

    if fallo_monto or fallo_exclusion or fallo_ubicacion:
        resultado = "no_compatible"
        categoria_resultado = (
            "descarte_ubicacion_estimada"
            if descarte_ubicacion_estimada
            else "no_compatible"
        )
    elif tiene_coincidencia_valida:
        if resultado_ubicacion == "pendiente":
            resultado = "por_revisar"
            categoria_resultado = "por_revisar"
        else:
            resultado = "potencialmente_compatible"
            categoria_resultado = "compatible"
    elif solo_dudosas:
        resultado = "por_revisar"
        categoria_resultado = "por_revisar"
        observaciones.append(
            "Solo se encontraron coincidencias con palabras dudosas; requiere revisión manual."
        )
    elif hay_texto and hay_codigos:
        resultado = "no_compatible"
        categoria_resultado = "no_compatible"
        motivos_descarte.append(
            "No se encontraron coincidencias con palabras clave ni rubros del perfil."
        )
    else:
        resultado = "por_revisar"
        categoria_resultado = "por_revisar"
        faltantes = []
        if not hay_texto:
            faltantes.append("texto")
        if not hay_codigos:
            faltantes.append("códigos de clasificación")
        observaciones.append(
            f"Información insuficiente para evaluar compatibilidad (sin {', '.join(faltantes)})."
        )

    # 9. Asignar prioridad solo a oportunidades potencialmente compatibles
    if resultado == "potencialmente_compatible":
        prioridad, detalle_prioridad = _calcular_prioridad(
            palabras_normales, rubros_coincidentes
        )
    else:
        prioridad = None
        detalle_prioridad = None

    # 10. Generar resultado explicable
    return {
        "codigo": datos.get("codigo"),
        "resultado": resultado,
        "categoria_resultado": categoria_resultado,
        "prioridad": prioridad,
        "detalle_prioridad": detalle_prioridad,
        "palabras_coincidentes": palabras_coincidentes,
        "campos_palabras": campos_palabras,
        "rubros_coincidentes": rubros_coincidentes,
        "ubicacion_utilizada": copy.deepcopy(ubicacion_utilizada),
        "origen_ubicacion": origen_ubicacion,
        "resultado_ubicacion": resultado_ubicacion,
        "descarte_ubicacion_estimada": descarte_ubicacion_estimada,
        "monto": monto,
        "moneda": moneda,
        "estado_monto": estado_monto,
        "exclusiones_aplicadas": exclusiones_aplicadas,
        "motivos_descarte": motivos_descarte,
        "observaciones_pendientes": observaciones,
        "fecha_evaluacion": eval_dt.isoformat(timespec="seconds"),
    }
