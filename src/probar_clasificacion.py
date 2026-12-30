import sys
import time

import consultar_licitacion as modulo
from catalogo_rubros import cargar_catalogo


CODIGOS_PRUEBA = [
    "1976-10-LE26",
    "529318-2-LE26",
    "5418-10-LP26",
    "1426102-3-LE26",
    "2332-167-L126",   # CESFAM Padre Hurtado
]

# Rubros propuestos para Build.it (todavía por validar)
PREFIJOS_BUILDIT = {"561017", "561115", "561117", "561118", "301619", "721019"}


def revisar(codigos):

    catalogo = {rubro["codigo"]: rubro for rubro in cargar_catalogo()}
    total = 0
    encontrados = 0
    sin_respuesta = []

    for numero, codigo in enumerate(codigos):

        if numero:
            time.sleep(3)  # evita el error 429

        print("\n" + "=" * 60)
        print("CONSULTANDO:", codigo)

        resultado = modulo.consultar_licitacion(codigo)

        if not resultado:
            print("No se obtuvo información.")
            sin_respuesta.append(codigo)
            continue

        for licitacion in resultado:

            print("LICITACIÓN:", licitacion.get("Nombre"))

            items = licitacion.get("Items")
            listado = items.get("Listado") if isinstance(items, dict) else None

            if not isinstance(listado, list):
                print("No se encontraron productos.")
                continue

            for item in listado:

                if not isinstance(item, dict):
                    continue

                producto = str(item.get("CodigoProducto") or "")
                rubro = None

                if len(producto) == 8:
                    rubro = catalogo.get(producto[:6] + "00")

                total += 1

                print("\n  Producto :", item.get("NombreProducto"))
                print("  API dice :", item.get("Categoria"))
                print("  Código   :", producto or "(vacío)")

                if rubro is None:
                    print("  Catálogo : NO ENCONTRADO")
                    continue

                encontrados += 1
                print("  Catálogo :", " / ".join(rubro["nombres"]))

                if producto[:6] in PREFIJOS_BUILDIT:
                    print("  >>> Es un rubro de Build.it")

    print("\n" + "=" * 60)
    print(f"Productos encontrados en el catálogo: {encontrados} de {total}")

    if sin_respuesta:
        print("Licitaciones sin respuesta:", ", ".join(sin_respuesta))


if __name__ == "__main__":

    revisar(sys.argv[1:] or CODIGOS_PRUEBA)