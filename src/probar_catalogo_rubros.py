from src.catalogo_rubros import (
    cargar_catalogo,
    buscar_por_codigo,
    buscar_por_prefijo,
    buscar_por_nombre
)


print("\n--- PRUEBA DE CARGA ---")

catalogo = cargar_catalogo()

print("Total de rubros:", len(catalogo))


print("\n--- PRUEBA DE BÚSQUEDA POR CÓDIGO ---")

print("Código existente:", buscar_por_codigo("25101500"))
print("Código inexistente:", buscar_por_codigo("00000000"))


print("\n--- PRUEBA DE BÚSQUEDA POR PREFIJO ---")

print("Prefijo existente:", buscar_por_prefijo("251015"))
print("Prefijo inexistente:", buscar_por_prefijo("999999"))


print("\n--- PRUEBA DE BÚSQUEDA POR NOMBRE ---")

print("Con tilde:", len(buscar_por_nombre("vehículos")))
print("Sin tilde:", len(buscar_por_nombre("vehiculos")))
print("Sin coincidencias:", buscar_por_nombre("xyz123"))