
import consultar_licitacion as modulo


codigos = [
    "1976-10-LE26",
    "529318-2-LE266",
    "5418-10-LP26",
    "1426102-3-LE26"
]


for codigo in codigos:

    print("\n" + "=" * 50)
    print("CONSULTANDO:", codigo)

    resultado = modulo.consultar_licitacion(codigo)

    if not resultado:
        print("No se obtuvo información.")
        continue

    for licitacion in resultado:

        print("LICITACIÓN:", licitacion.get("Nombre"))

        items = licitacion.get("Items")

        if not isinstance(items, dict):
            print("No se encontraron productos.")
            continue

        listado = items.get("Listado")

        if not isinstance(listado, list):
            print("Listado de productos inválido.")
            continue

        for item in listado:

            if not isinstance(item, dict):
                continue

            print("\nPRODUCTO:", item.get("NombreProducto"))
            print("CATEGORÍA:", item.get("Categoria"))
            print("CÓDIGO PRODUCTO:", item.get("CodigoProducto"))
            print("CÓDIGO CATEGORÍA:", item.get("CodigoCategoria"))
