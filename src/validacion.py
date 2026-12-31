def extraer_informacion(licitacion):

    comprador = licitacion.get("Comprador")

    if isinstance(comprador, dict):
        organismo = comprador.get("NombreOrganismo")
        comuna = comprador.get("ComunaUnidad")
    else:
        organismo = None
        comuna = None

    fechas = licitacion.get("Fechas")

    if isinstance(fechas, dict):
        fecha_cierre = fechas.get("FechaCierre")
    else:
        fecha_cierre = None

    monto = licitacion.get("MontoEstimado")
    moneda = licitacion.get("Moneda")

    if type(monto) == bool:
        monto = None
    else:
        try:
            monto = float(monto)

            if monto < 0:
                monto = None

        except (ValueError, TypeError):
            monto = None

    items = licitacion.get("Items")
    listado = items.get("Listado") if isinstance(items, dict) else None

    informacion = {
        "codigo": licitacion.get("CodigoExterno"),
        "nombre": licitacion.get("Nombre"),
        "estado": licitacion.get("Estado"),
        "organismo": organismo,
        "comuna": comuna,
        "monto": monto,
        "moneda": moneda,
        "visibilidad_monto": licitacion.get("VisibilidadMonto"),
        "tipo_estimacion": licitacion.get("Estimacion"),
        "fecha_cierre": fecha_cierre
    }

    informacion["descripcion"] = licitacion.get("Descripcion") or ""

    informacion["productos"] = [
        f"{i.get('NombreProducto') or ''} {i.get('Categoria') or ''}"
        for i in (listado or []) if isinstance(i, dict)
    ]

    informacion["codigos"] = [
        str(i.get("CodigoProducto") or "")
        for i in (listado or []) if isinstance(i, dict)
    ]

    return informacion


def procesar_licitaciones(licitaciones):

    if not isinstance(licitaciones, list):
        return None

    licitaciones_procesadas = []
    contador_sin_monto = 0

    for licitacion in licitaciones:

        if not isinstance(licitacion, dict):
            continue

        codigo = licitacion.get("CodigoExterno")
        nombre = licitacion.get("Nombre")

        if (not isinstance(codigo, str) or not codigo.strip()
            or not isinstance(nombre, str) or not nombre.strip()):
            continue

        licitacion["CodigoExterno"] = codigo.strip()
        licitacion["Nombre"] = nombre.strip()

        informacion = extraer_informacion(licitacion)

        if informacion.get("monto") is None:
            contador_sin_monto += 1

        licitaciones_procesadas.append(informacion)

    print("Licitaciones sin monto:", contador_sin_monto)

    return licitaciones_procesadas