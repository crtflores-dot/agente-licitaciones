# Diseño del módulo `consultar_licitacion.py`

## 1. Objetivo

El módulo `consultar_licitacion.py` será el coordinador principal del programa.

Su responsabilidad es organizar la ejecución de los demás módulos, cargar el perfil empresarial, controlar el flujo de procesamiento y presentar los resultados.

No debe realizar directamente las tareas que corresponden a los módulos especializados.

## 2. Responsabilidades

- Interpretar el comando recibido al ejecutar el programa.
- Cargar el perfil empresarial correspondiente.
- Determinar qué consultas deben realizarse.
- Clasificar las consultas como ordinarias o prioritarias.
- Coordinar las solicitudes mediante `api.py`.
- Coordinar el guardado de respuestas originales.
- Solicitar la validación de los datos.
- Coordinar la consolidación de información.
- Solicitar la validación del registro consolidado.
- Ejecutar los filtros comerciales.
- Gestionar errores y condiciones de detención.
- Mostrar los resultados del procesamiento.

## 3. Separación de responsabilidades

| Módulo | Responsabilidad |
|---|---|
| `api.py` | Realizar solicitudes HTTP y solicitar autorización al contador antes de cada intento. |
| `contador.py` | Autorizar y registrar solicitudes. |
| `almacenamiento.py` | Guardar respuestas originales, recuperar información y consolidar datos. |
| `validacion.py` | Extraer, normalizar y validar información. |
| `filtros.py` | Evaluar compatibilidad comercial. |
| `consultar_licitacion.py` | Coordinar los módulos y controlar el flujo. |

El coordinador no debe consultar directamente a `contador.py`.

Debe indicar a `api.py` si cada consulta es ordinaria o prioritaria. `api.py` se encarga de solicitar autorización antes de cada intento HTTP, incluidos los reintentos.

## 4. Carga del perfil empresarial

Antes de procesar licitaciones, el coordinador debe cargar el perfil empresarial correspondiente.

El perfil contiene la configuración necesaria para evaluar las oportunidades:

- Palabras clave.
- Palabras dudosas.
- Palabras excluidas.
- Rubros y subrubros seleccionados.
- Regiones y comunas de trabajo.
- Monto mínimo y máximo.
- Días mínimos disponibles para postular.
- Otras restricciones configuradas para el MVP.

El perfil debe estar disponible para `filtros.py`.

Si no existe, está dañado o tiene una estructura inválida, el coordinador debe informar el problema y evitar realizar evaluaciones con información incorrecta.

## 5. Flujo general de procesamiento

El flujo normal será:

1. Cargar el perfil empresarial.
2. Solicitar información a `api.py`.
3. Guardar la respuesta original mediante `almacenamiento.py`.
4. Validar la respuesta mediante `validacion.py`.
5. Consolidar los datos mediante `almacenamiento.py`.
6. Validar nuevamente el registro consolidado.
7. Evaluar compatibilidad mediante `filtros.py`.
8. Mostrar los resultados.

### 5.1. Guardado previo a la validación

La respuesta original debe guardarse antes de realizar la validación.

Esto permite conservar la información recibida incluso cuando la respuesta sea rechazada o tenga campos inválidos.

El coordinador debe respetar este orden y no omitir el guardado por el hecho de que todavía no se haya validado la respuesta.

### 5.2. Consolidación

La consolidación se realiza después de la primera validación.

`almacenamiento.py` combina los datos nuevos con la información existente.

Después, `validacion.py` examina el registro consolidado para determinar si contiene información suficiente.

### 5.3. Evaluación comercial

Solo las licitaciones que puedan continuar según las reglas de validación pasan a la evaluación comercial.

El coordinador entrega a `filtros.py` el registro consolidado y el perfil empresarial cargado.

## 6. Comandos de ejecución

La primera versión implementará tres comandos.

### 6.1. `diario`

Comando:

`python src/consultar_licitacion.py diario`

Funcionamiento:

1. Cargar el perfil empresarial.
2. Consultar la lista diaria de Mercado Público.
3. Guardar la respuesta original.
4. Validar la lista.
5. Identificar las licitaciones que necesitan consulta de detalle.
6. Consultar los detalles necesarios.
7. Guardar cada respuesta original antes de validarla.
8. Validar y consolidar cada licitación.
9. Validar nuevamente los registros consolidados.
10. Evaluar compatibilidad comercial.
11. Mostrar resultados.

La consulta de lista diaria se clasificará como prioritaria.

Las consultas de detalle se clasificarán según las reglas de prioridad definidas por el proyecto.

El coordinador debe respetar los límites y las condiciones de detención establecidos por `api.py` y `contador.py`.

### 6.2. `detalle CODIGO`

Ejemplo:

`python src/consultar_licitacion.py detalle 2687-24-CO26`

Funcionamiento:

1. Cargar el perfil empresarial.
2. Consultar el detalle individual mediante `api.py`.
3. Guardar la respuesta original.
4. Validar la respuesta.
5. Consolidar con la información existente.
6. Validar el registro consolidado.
7. Evaluar compatibilidad comercial.
8. Mostrar el resultado.

La consulta será clasificada según las reglas de prioridad establecidas por el proyecto.

Una licitación inválida no debe detener el funcionamiento general del programa.

### 6.3. `reevaluar`

Comando:

`python src/consultar_licitacion.py reevaluar`

Funcionamiento:

1. Cargar el perfil empresarial actual.
2. Recuperar las licitaciones almacenadas.
3. Revisar los registros que puedan evaluarse.
4. Ejecutar nuevamente `filtros.py`.
5. Actualizar los resultados de compatibilidad.
6. Mostrar los resultados.

Este comando no debe realizar solicitudes HTTP ni consumir presupuesto de Mercado Público.

Su objetivo es permitir que los cambios en palabras clave, rubros, ubicación, montos o restricciones se apliquen rápidamente a la información ya almacenada.

La reevaluación no debe modificar los datos originales ni borrar el historial de información de las licitaciones.

## 7. Gestión de errores

El coordinador debe distinguir entre:

- Error de configuración del perfil.
- Error de comunicación con la API.
- Presupuesto de solicitudes agotado.
- Respuesta general inválida.
- Error de validación individual.
- Error de almacenamiento o consolidación.
- Error de evaluación comercial.

Debe continuar procesando otras licitaciones cuando el error sea individual y no exista una condición que obligue a detener la ejecución.

Debe detener el proceso cuando exista una condición crítica que impida continuar de manera segura.

Las decisiones de detención relacionadas con HTTP, autenticación y reintentos corresponden a `api.py`; el coordinador respeta la indicación recibida.

Un archivo de almacenamiento dañado o un perfil inválido no deben tratarse como información vacía.

## 8. Límites del módulo

`consultar_licitacion.py` no debe:

- Realizar solicitudes HTTP directamente.
- Conocer ni administrar el ticket de Mercado Público.
- Consultar directamente al contador.
- Guardar o consolidar JSON por su cuenta.
- Extraer o validar campos directamente.
- Comparar palabras clave o rubros directamente.
- Descargar documentos.
- Analizar bases o anexos.
- Generar PDF.
- Enviar correos.
- Administrar el seguimiento avanzado de oportunidades.

## 9. Pruebas

Se deben probar los tres comandos de forma independiente:

- Ejecución diaria completa.
- Consulta de detalle por código.
- Reevaluación sin solicitudes HTTP.

También se deben probar:

- Perfil inexistente o inválido.
- Lista diaria sin resultados.
- Respuesta general inválida.
- Error en una licitación individual.
- Presupuesto agotado.
- Error de almacenamiento.
- Detención por condición crítica.
- Cambio del perfil y reevaluación.
- Respuestas originales conservadas antes de validar.

Las primeras pruebas de integración deben realizarse con respuestas simuladas para evitar consumir solicitudes reales innecesariamente.

## 10. Estado del diseño

**Diseño cerrado.**

El coordinador implementará tres comandos: `diario`, `detalle CODIGO` y `reevaluar`.

La ejecución diaria será el flujo habitual, mientras que los otros dos comandos permitirán trabajar con licitaciones individuales y reevaluar información guardada sin consumir solicitudes de la API.