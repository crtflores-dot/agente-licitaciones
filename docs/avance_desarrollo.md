# Avance de desarrollo – Agente de Licitaciones

## 1. Conexión con Mercado Público

Se implementó la conexión con la API de Mercado Público utilizando Python y la biblioteca `requests`.

Las credenciales se obtienen desde un archivo `.env`, mediante `python-dotenv`, evitando incorporarlas directamente al código.

## 2. Funcionalidades implementadas

Actualmente el proyecto cuenta con las siguientes funciones:

- `consultar_licitacion(codigo)`: consulta una licitación por su código.
- `consultar_licitaciones_por_fecha(fecha)`: obtiene licitaciones publicadas en una fecha determinada.
- `extraer_informacion(licitacion)`: selecciona los datos relevantes de una licitación.
- `procesar_licitaciones(licitaciones)`: procesa una lista de licitaciones.
- `filtrar_por_comuna(licitaciones, comuna)`: filtra por comuna.
- `filtrar_por_monto(licitaciones, monto_maximo)`: filtra por presupuesto máximo.
- `filtrar_licitaciones(licitaciones, comuna, monto_maximo)`: combina ambos criterios.
- `obtener_detalles_por_fecha(fecha)`: conecta la consulta por fecha con las consultas individuales para recuperar información completa.

## 3. Pruebas realizadas

Se comprobó que el sistema puede:

- Consultar licitaciones por fecha.
- Recuperar sus detalles mediante el código externo.
- Reunir los resultados en una lista.
- Extraer información relevante.
- Aplicar filtros por comuna y monto.

Se realizó una prueba de integración que recuperó y procesó correctamente tres licitaciones.

## 4. Consideraciones detectadas

- La API puede responder con HTTP 429 cuando se supera su límite de solicitudes.
- Algunas licitaciones pueden devolver campos sin información, como `MontoEstimado = None`.
- Las consultas individuales generan solicitudes adicionales a la API.

## 5. Próximos pasos

1. Implementar un contador de solicitudes a la API.
2. Registrar el consumo para conservarlo entre ejecuciones.
3. Incorporar controles de frecuencia y manejo de errores HTTP 429.
4. Definir cómo procesar campos incompletos.
5. Continuar desarrollando los filtros de licitaciones.