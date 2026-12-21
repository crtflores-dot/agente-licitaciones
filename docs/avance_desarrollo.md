# Avance de desarrollo – Agente de Licitaciones

## 1. Conexión con Mercado Público

Se implementó la conexión con la API de Mercado Público utilizando Python y la biblioteca `requests`.

Las credenciales se obtienen desde un archivo `.env`, mediante `python-dotenv`, evitando incorporarlas directamente al código.

Actualmente se realizan consultas por código de licitación y por fecha de publicación.

## 2. Funcionalidades implementadas

Actualmente el proyecto cuenta con las siguientes funciones:

- `consultar_licitacion(codigo)`: consulta una licitación por su código.
- `consultar_licitaciones_por_fecha(fecha)`: obtiene licitaciones publicadas en una fecha determinada.
- `extraer_informacion(licitacion)`: selecciona los datos relevantes de una licitación.
- `procesar_licitaciones(licitaciones)`: procesa una lista de licitaciones.
- `filtrar_por_comuna(licitaciones, comuna)`: filtra por comuna.
- `filtrar_por_monto(licitaciones, monto_maximo)`: filtra por presupuesto máximo.
- `filtrar_licitaciones(licitaciones, comuna, monto_maximo)`: combina los filtros de comuna y monto.
- `obtener_detalles_por_fecha(fecha)`: conecta la consulta por fecha con las consultas individuales para recuperar información completa.

## 3. Contador de solicitudes a la API

Se implementó un contador para registrar las solicitudes realizadas a Mercado Público.

La información se almacena en el archivo `data/contador_api.json`, permitiendo conservar el registro entre ejecuciones del programa.

Se implementaron las siguientes funciones:

- `cargar_contador()`: obtiene los datos almacenados en el archivo JSON.
- `guardar_contador(contador)`: guarda los cambios del contador.
- `registrar_solicitud()`: incrementa el número de solicitudes realizadas.

El contador registra los intentos de consulta antes de realizar la petición HTTP, incluyendo aquellas que reciben errores.

## 4. Pruebas realizadas

Se comprobó que el sistema puede:

- Consultar licitaciones por fecha.
- Recuperar sus detalles mediante el código externo.
- Reunir los resultados en una lista.
- Extraer información relevante.
- Procesar los datos para obtener una estructura simplificada.
- Filtrar licitaciones por comuna.
- Filtrar licitaciones por monto máximo.
- Combinar ambos criterios en una sola función.
- Registrar y conservar el número de solicitudes entre ejecuciones.

Se realizó una prueba de integración con tres licitaciones:

- El filtro por monto identificó una licitación con un presupuesto de $12.000.000.
- El filtro por comuna identificó dos licitaciones de Punta Arenas.
- El filtro combinado no encontró resultados, ya que ninguna licitación cumplía simultáneamente ambos criterios.

Los resultados permitieron comprobar el funcionamiento esperado de los filtros.

## 5. Consideraciones detectadas

- La API puede responder con HTTP 429 cuando se supera su límite de solicitudes.
- Se incorporó una pausa de un segundo antes de realizar las solicitudes HTTP para controlar su frecuencia.
- Algunas licitaciones pueden devolver campos sin información, como `MontoEstimado = None`.
- Las consultas individuales generan solicitudes adicionales a la API.
- El filtro por monto omite las licitaciones cuyo monto no está informado.
- El filtro combinado utiliza el operador `and`, por lo que ambos criterios deben cumplirse simultáneamente.

## 6. Próximos pasos

1. Mejorar el manejo de errores HTTP 429 mediante mecanismos de reintento y espera.
2. Revisar el tratamiento de campos incompletos en los datos obtenidos.
3. Continuar incorporando criterios de filtrado utilizando la información disponible en la API.
4. Comenzar a definir la estructura de los perfiles de las empresas para utilizar sus preferencias en el filtrado.