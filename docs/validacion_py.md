# Diseño del módulo `validacion.py`

## 1. Objetivo

El módulo `validacion.py` será responsable de extraer, normalizar y validar la información recibida desde la API de Mercado Público.

Su objetivo es determinar si los datos de una licitación tienen una estructura válida y si contienen información suficiente para continuar con el procesamiento.

Debe tolerar variaciones entre licitaciones, campos ausentes y diferencias de formato sin detener el procesamiento general.

La extracción se limita a las respuestas JSON de Mercado Público. La lectura de documentos PDF, bases de licitación y anexos queda fuera de este módulo y corresponde a una etapa posterior de análisis documental.

## 2. Responsabilidades

El módulo tendrá las siguientes responsabilidades:

- Validar la estructura general de las respuestas recibidas.
- Extraer los datos relevantes de cada licitación.
- Normalizar textos, fechas y valores.
- Validar tipos y formatos de los campos.
- Identificar información ausente o inválida.
- Detectar duplicados dentro de una misma respuesta.
- Identificar inconsistencias en los datos recibidos.
- Evaluar la información de una licitación después de combinarla con los datos almacenados.
- Determinar si una licitación queda válida, incompleta o apartada.

## 3. Separación de responsabilidades

| Módulo | Responsabilidad |
|---|---|
| `api.py` | Realizar consultas HTTP y devolver respuestas estructuradas. |
| `contador.py` | Controlar el presupuesto de solicitudes. |
| `almacenamiento.py` | Guardar respuestas, recuperar información y consolidar datos. |
| `validacion.py` | Extraer, normalizar y validar información. |
| `filtros.py` | Evaluar palabras clave, rubros y ubicación. |
| `consultar_licitacion.py` | Coordinar el procesamiento. |

`validacion.py` no decide si una licitación es comercialmente compatible. Tampoco decide si debe enviarse una notificación.

## 4. Flujo de validación

Se mantienen dos instancias de validación:

1. **Primera validación:** examina la respuesta nueva de Mercado Público.
2. **Consolidación:** `almacenamiento.py` combina los datos nuevos con la información existente.
3. **Segunda validación:** examina el registro consolidado para determinar si contiene información suficiente.

El orden será:

1. Recibir respuesta JSON desde `api.py`.
2. Guardar la respuesta original mediante `almacenamiento.py`.
3. Validar la estructura general.
4. Extraer y normalizar los campos disponibles.
5. Detectar duplicados e inconsistencias.
6. Consolidar con la información existente.
7. Validar nuevamente el registro consolidado.
8. Entregar el resultado al coordinador.

Guardar la respuesta original debe ocurrir antes de validarla, para conservar también las respuestas que posteriormente sean rechazadas.

## 5. Validación de la respuesta general

La respuesta general debe tener una estructura que permita identificar correctamente las licitaciones.

Se debe rechazar la respuesta completa cuando:

- La estructura general sea inválida.
- Falte el código de una licitación.
- El código esté vacío o tenga un tipo inválido.
- El código no coincida con el código solicitado, cuando corresponda a una consulta individual.

Una respuesta con un mensaje de error de la API y sin el listado esperado no debe interpretarse como una lista vacía.

Una respuesta individual inválida no debe detener el procesamiento de las demás licitaciones.

## 6. Validación de la lista diaria

La lista diaria tiene una validación mínima.

Se debe comprobar:

- Que cada registro tenga un `CodigoExterno` válido.
- Que el código pueda utilizarse para identificar la licitación.

No se aplica el límite de siete campos importantes a la lista diaria.

El nombre de la licitación es opcional y no debe ser requisito para conservar el registro.

## 7. Validación del detalle individual

Para el detalle se consideran siete campos importantes:

1. Estado.
2. Organismo.
3. Monto.
4. Moneda.
5. Fecha de cierre.
6. Productos o servicios.
7. Códigos de clasificación.

El nombre de la licitación es útil, pero no forma parte de los siete campos.

### 7.1. Estados de los campos

Cada campo podrá clasificarse como:

- `valido`: contiene información utilizable.
- `ausente`: no contiene información disponible.
- `invalido`: contiene información que no cumple las condiciones esperadas.
- `no_aplicable`: existe evidencia explícita de que el campo no corresponde o no está disponible para esa licitación.

Un campo `no_aplicable` no cuenta como faltante.

### 7.2. Umbral de información

El límite se aplica después de combinar los datos nuevos con los existentes.

- Entre 1 y 3 campos sin información utilizable: la licitación queda `incompleta`.
- Más de 3 campos sin información utilizable: queda `apartada`.

Los campos válidos conservados desde una consulta anterior siguen contando como información disponible.

Si un campo anterior no se pudo actualizar, debe quedar identificado como `Pendiente de actualización`, sin perder su valor válido.

Una licitación apartada no se elimina. Si tiene seguimiento activo, debe seguir siendo visible con una advertencia.

Puede volver al procesamiento normal cuando reciba información suficiente y válida.

## 8. Reglas específicas de extracción y normalización

### 8.1. Código de licitación

El código se obtiene desde `CodigoExterno`.

Es obligatorio, debe tener un valor utilizable y debe coincidir con el código solicitado en las consultas individuales.

### 8.2. Fecha de cierre

La fecha de cierre debe extraerse desde:

`Fechas.FechaCierre`

El campo raíz `FechaCierre` puede venir en `null`, por lo que no debe considerarse la fuente principal cuando existe el objeto `Fechas`.

Se debe validar el formato de la fecha y normalizarlo para su almacenamiento y uso posterior.

La ausencia de `Fechas.FechaCierre` debe tratarse como información ausente, salvo que exista evidencia explícita que permita clasificarla de otra manera.

### 8.3. Monto

Se deben revisar conjuntamente:

- `VisibilidadMonto`
- `Estimacion`
- `MontoEstimado`

Cuando `VisibilidadMonto` indica que el monto no está publicado, un `MontoEstimado` en `null` no debe contarse como faltante.

En los ejemplos revisados:

- `VisibilidadMonto: 0` y `MontoEstimado: null`: monto no publicado.
- `VisibilidadMonto: 1` y `MontoEstimado` con valor: monto disponible.

El monto no publicado no debe transformarse en cero.

También se deben conservar las distinciones entre presupuesto disponible, precio referencial y monto no estimable cuando los indicadores de la API permitan identificarlas.

No se debe inferir un monto a partir de otros campos.

### 8.4. Organismo y ubicación

El organismo se extrae desde el objeto `Comprador`.

Se deben recuperar, cuando estén disponibles:

- Nombre del organismo.
- Nombre de la unidad.
- Comuna.
- Región.

La comuna y la región deben tratarse como datos independientes.

La ausencia de comuna no invalida automáticamente la región disponible.

Por ejemplo, una licitación puede tener una región informada y una comuna vacía. En ese caso se conserva la región y se deja la comuna como ausente.

La evaluación comercial de la ubicación corresponde a `filtros.py`.

### 8.5. Productos y servicios

La información se extrae desde `Items.Listado`.

Se deben conservar, cuando estén disponibles:

- `CodigoProducto`
- `CodigoCategoria`
- `Categoria`
- `NombreProducto`
- `Descripcion`
- `UnidadMedida`
- `Cantidad`

Cada producto o servicio debe mantener su propia descripción.

La descripción individual del producto es especialmente importante porque puede contener información que no aparece en el nombre general de la licitación.

`validacion.py` debe extraerla y dejarla disponible para que `filtros.py` pueda utilizarla en la búsqueda de palabras clave.

La ausencia de un campo individual no debe provocar el rechazo automático de toda la licitación.

### 8.6. Códigos de clasificación

Se deben extraer los códigos de clasificación disponibles desde los productos o servicios.

Se deben conservar los códigos originales y sus relaciones con los productos correspondientes.

La ausencia de un código debe registrarse como información ausente, sin detener el procesamiento general.

### 8.7. Textos

Antes de validar o almacenar textos se deben normalizar los espacios.

Reglas:

- Eliminar espacios al principio y al final.
- Considerar un texto compuesto únicamente por espacios como vacío.
- Conservar el contenido significativo.
- No eliminar palabras ni modificar el significado del texto.
- Tolerar saltos de línea y tabulaciones.

Un texto `""` o compuesto solamente por espacios no debe considerarse información utilizable.

### 8.8. Fechas irregulares

Se deben tolerar fechas que incluyan fracciones de segundo con distinta cantidad de decimales.

Ejemplo:

`2026-12-28T11:36:40.86`

Antes de implementar la conversión se debe revisar la versión de Python utilizada mediante:

`python --version`

La estrategia de normalización debe ser compatible con la versión objetivo y no depender de que todas las fechas tengan exactamente el mismo formato.

Una fecha inválida debe marcarse como tal, sin provocar que se detenga el procesamiento de las demás licitaciones.

### 8.9. Campo `Obras`

No se utilizará el campo `Obras` como criterio único para determinar si una licitación corresponde a una obra.

Los ejemplos revisados muestran que puede venir con valor `"0"` incluso en licitaciones cuyo objeto parece corresponder a trabajos de construcción o mejoramiento.

La identificación comercial debe apoyarse en la información descriptiva y en los códigos de clasificación, tarea que corresponde a `filtros.py`.

## 9. Duplicados e inconsistencias

### 9.1. Duplicados

`validacion.py` debe identificar registros repetidos dentro de una misma respuesta.

La comparación con información que ya existe en almacenamiento corresponde a `almacenamiento.py`.

### 9.2. Inconsistencias

Una contradicción entre datos no se resuelve automáticamente utilizando el valor más reciente.

Se deben conservar los valores y registrar la inconsistencia para que pueda revisarse.

Un valor vacío, inválido o contradictorio no debe reemplazar automáticamente un valor válido anterior.

La decisión de consolidación corresponde a `almacenamiento.py`.

## 10. Resultado de la validación

El resultado debe permitir distinguir tres aspectos independientes:

**Estado de validación:**
- `valida`
- `incompleta`
- `apartada`

**Consistencia:**
- `sin_inconsistencias`
- `con_inconsistencia`

**Compatibilidad comercial:**
- No la determina este módulo.
- Se evalúa en `filtros.py`.

El resultado debe incluir, como mínimo:

- Código de licitación.
- Estado de validación.
- Estado de consistencia.
- Campos válidos.
- Campos ausentes.
- Campos inválidos.
- Campos no aplicables.
- Campos pendientes de actualización.
- Detalle de las inconsistencias detectadas.
- Motivo de una eventual clasificación como apartada.

## 11. Tolerancia a variaciones de la API

Los dos ejemplos revisados muestran diferencias en la información entregada por Mercado Público.

Por eso:

- No se debe exigir que todas las licitaciones tengan los mismos campos opcionales.
- No se debe asumir que todos los textos están correctamente normalizados.
- No se debe depender de un único campo cuando existe una fuente alternativa válida.
- No se deben detener las consultas por la ausencia de un dato individual.
- Se deben conservar los campos originales relevantes para facilitar futuras revisiones.

La validación debe distinguir entre una estructura general inválida y una licitación que simplemente contiene información incompleta.

## 12. Errores y límites del módulo

`validacion.py` no debe:

- Realizar solicitudes HTTP.
- Conocer ni utilizar el ticket de Mercado Público.
- Gestionar reintentos o pausas.
- Controlar el presupuesto diario.
- Guardar o consolidar directamente la información.
- Evaluar compatibilidad comercial.
- Decidir qué notificaciones enviar.
- Leer documentos PDF, bases o anexos.
- Detener toda la ejecución por un error individual.

Los errores deben entregarse al coordinador con información suficiente para decidir cómo continuar.

## 13. Pruebas

Las pruebas deben considerar:

- Respuestas generales válidas e inválidas.
- Licitaciones con campos opcionales ausentes.
- Código ausente, vacío o incorrecto.
- Fecha de cierre en `Fechas` y campo raíz en `null`.
- Montos publicados y no publicados.
- Textos vacíos y con espacios sobrantes.
- Fechas con fracciones de segundo.
- Productos con descripciones individuales.
- Regiones disponibles sin comuna.
- Duplicados dentro de una respuesta.
- Inconsistencias entre datos nuevos y anteriores.
- Registros incompletos que se completan después de consolidar.

Las pruebas deben ejecutarse de forma aislada en directorios temporales para no modificar la información real.

## 14. Estado del diseño

**Diseño cerrado.**

El módulo queda delimitado a la extracción, normalización y validación de respuestas JSON de Mercado Público.

La búsqueda de palabras clave en las descripciones de productos, la evaluación de rubros y el filtrado por región y comuna se implementarán en `filtros.py`, utilizando los datos extraídos por este módulo.

La lectura y análisis de documentos de licitación queda para una etapa posterior.