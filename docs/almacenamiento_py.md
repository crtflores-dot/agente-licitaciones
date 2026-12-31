# Diseño del módulo `almacenamiento.py`

**Estado:** Diseño cerrado y aprobado  
**Etapa:** Modularización – Punto 5

## 1. Responsabilidad principal

El módulo `almacenamiento.py` se encarga de administrar la información persistente de las licitaciones.

Es el único módulo responsable de consolidar información nueva con información previamente almacenada.

Su objetivo es conservar los datos válidos, evitar pérdidas de información, mantener la trazabilidad de los cambios y permitir recuperar la información ante errores o interrupciones.

Administrará:

- Caché de licitaciones.
- Datos vigentes y consolidados.
- Respuestas originales de la API.
- Historial de cambios.
- Registros de errores y pendientes.
- Estados de seguimiento y versiones.

## 2. Separación de responsabilidades

| Módulo | Responsabilidad |
|---|---|
| `api.py` | Obtener respuestas de Mercado Público. |
| `validacion.py` | Comprobar estructura, validar campos, normalizar datos y detectar duplicados dentro de una respuesta. |
| `almacenamiento.py` | Guardar respuestas originales, consolidar información, comparar con datos existentes y conservar el historial. |
| `filtros.py` | Evaluar compatibilidad comercial. |
| `consultar_licitacion.py` | Coordinar el orden de las operaciones. |

### 2.1 Validación en dos momentos

La validación ocurre en dos etapas:

**Primera validación: respuesta nueva**

1. `api.py` entrega la respuesta.
2. `almacenamiento.py` guarda el contenido original mediante una operación independiente.
3. `validacion.py` revisa la estructura y los datos recibidos.
4. Se identifican datos válidos, ausentes, inválidos y posibles duplicados dentro de la respuesta.

**Segunda validación: registro consolidado**

1. `almacenamiento.py` incorpora los datos validados a la información existente.
2. Devuelve los cambios producidos.
3. `validacion.py` evalúa nuevamente el registro resultante.
4. Se determina su estado de validación considerando también la información que ya estaba almacenada.

El coordinador organiza estos pasos.

Esto es especialmente importante porque los siete campos importantes se cuentan después de combinar la información nueva con la caché.

### 2.2 Responsabilidad exclusiva de consolidación

`almacenamiento.py` será el único módulo autorizado para modificar la información consolidada.

`validacion.py` entrega los resultados de sus comprobaciones, pero no modifica directamente los registros guardados.

## 3. Operaciones del módulo

El módulo tendrá cinco operaciones principales.

| Operación | Qué hace |
|---|---|
| Guardar respuesta | Guarda el original, sin ticket, y entrega su identificador. |
| Leer licitación | Entrega la información vigente. |
| Consolidar | Combina los datos validados y devuelve los cambios. |
| Guardar evaluación de datos | Registra estado de validación e inconsistencias. |
| Registrar error o pendiente | Guarda el historial correspondiente al punto 4. |

### 3.1 Guardar respuesta

Guarda la respuesta original recibida de Mercado Público antes de realizar la validación.

Reglas:

- No debe guardar el ticket ni credenciales.
- Debe conservar el contenido original recibido.
- Debe generar un identificador para cada respuesta almacenada.
- Las respuestas idénticas según su contenido normalizado no necesitan generar copias redundantes; se registra su recepción.
- Las respuestas diferentes deben conservarse para mantener la trazabilidad.
- La operación es independiente de la validación: incluso una respuesta que posteriormente sea rechazada debe quedar registrada.

### 3.2 Leer licitación

Permite recuperar la información vigente de una licitación utilizando su código de Mercado Público.

Debe entregar los datos consolidados y sus estados de vigencia.

No debe modificar la información durante la lectura.

### 3.3 Consolidar

Combina la información nueva validada con la información existente.

Debe respetar las reglas del punto 2:

- Información idéntica: no crear versiones redundantes.
- Información complementaria: incorporar los datos sin contradicción.
- Información contradictoria: conservar los valores y registrar la inconsistencia.
- Información ausente o inválida: no reemplazar automáticamente un dato válido anterior.
- Datos desaparecidos: no eliminarlos automáticamente.

La consolidación debe conservar la procedencia de los datos.

#### 3.3.1 Devolución de cambios

Después de consolidar, debe informar los cambios detectados mediante:

- Campo modificado.
- Valor anterior.
- Valor nuevo.

El módulo informa los cambios, pero no decide qué acciones deben ejecutarse.

El coordinador determina si corresponde reevaluar la compatibilidad, actualizar el seguimiento o enviar notificaciones.

### 3.4 Guardar evaluación de datos

Permite registrar los resultados entregados por `validacion.py`.

Debe conservar:

- Estado de validación.
- Estado de consistencia.
- Estados de los campos.
- Inconsistencias detectadas.
- Fecha de evaluación.

Los estados de validación, consistencia y vigencia se mantienen separados según las reglas del punto 3.

### 3.5 Registrar error o pendiente

Permite guardar información relacionada con errores y actualizaciones pendientes.

Debe conservar los antecedentes necesarios para cumplir las reglas del punto 4:

- Tipo de error.
- Fecha y hora.
- Código de la licitación.
- Estado de actualización.
- Cantidad de días consecutivos con errores individuales, cuando corresponda.
- Antecedentes necesarios para recuperar o reintentar el procesamiento.

Los errores no deben provocar la eliminación de información válida anterior.

## 4. Detección de duplicados y comparación

La detección de duplicados dentro de una respuesta corresponde a `validacion.py`.

La comparación con información previamente almacenada y la consolidación corresponden a `almacenamiento.py`.

Se utilizará el código de Mercado Público como identificador único de la licitación.

Se mantendrán las reglas de normalización del punto 2:

- Espacios.
- Mayúsculas y minúsculas.
- Tildes.
- Valores repetidos.
- Listas y elementos duplicados.

La normalización sirve para comparar, pero no reemplaza los valores originales almacenados.

Los datos contradictorios deben conservarse y quedar identificados como inconsistentes.

## 5. Formato de almacenamiento

La primera implementación utilizará **un archivo JSON por licitación**, identificado por su código de Mercado Público.

Por ejemplo:

`data/licitaciones/2080-413-LP26.json`

Esta estructura permitirá:

- Recuperar una licitación sin consultar nuevamente su historial completo desde la API.
- Evitar almacenar múltiples archivos de detalle para una misma licitación por cada fecha de consulta.
- Mantener los registros separados.
- Facilitar las pruebas y la inspección de datos.

### 5.1 Evolución futura

Cuando el sistema incorpore seguimiento más avanzado y múltiples empresas, se evaluará migrar a SQLite.

SQLite viene incluido en Python y permitirá administrar relaciones, historial y consultas de manera más eficiente.

La migración debe mantener las responsabilidades y operaciones definidas en este diseño.

El cambio de almacenamiento no debería obligar a modificar los demás módulos, siempre que estos interactúen exclusivamente mediante las operaciones de `almacenamiento.py`.

## 6. Seguimiento y versiones

El diseño contempla el historial de versiones y la información necesaria para gestionar el seguimiento de las licitaciones.

Sin embargo, estas funcionalidades más avanzadas no se implementarán en la primera entrega del módulo.

La primera implementación debe priorizar:

1. Guardar respuestas originales.
2. Leer información vigente.
3. Consolidar datos sin perder información válida.
4. Registrar evaluaciones.
5. Registrar errores y pendientes.

La evolución posterior incorporará el seguimiento completo y la gestión avanzada de versiones.

## 7. Integridad y seguridad

- Las respuestas originales deben conservarse sin credenciales.
- La información vigente no debe sobrescribirse con datos inválidos.
- Los cambios deben mantener su trazabilidad.
- Los archivos deben actualizarse mediante reemplazo seguro.
- Un archivo dañado no debe tratarse como si fuera un registro vacío.
- Los errores de almacenamiento deben informarse al coordinador.
- Las operaciones deben evitar que una interrupción deje información parcialmente escrita.

## 8. Límites del módulo

`almacenamiento.py` no debe:

- Realizar solicitudes HTTP.
- Conocer ni utilizar el ticket de Mercado Público.
- Validar directamente los siete campos importantes.
- Determinar compatibilidad comercial.
- Filtrar palabras clave o rubros.
- Decidir si una licitación debe notificarse.
- Decidir cuándo reevaluar perfiles empresariales.
- Controlar los reintentos de la API.
- Determinar cuándo detener toda la ejecución por errores de comunicación.

## 9. Principios de diseño

1. `almacenamiento.py` es el único responsable de consolidar información.
2. Las respuestas originales se guardan antes de validarlas.
3. La validación ocurre antes y después de la consolidación.
4. La información válida anterior nunca se pierde por recibir datos incompletos o inválidos.
5. Los cambios se informan al coordinador, que decide las acciones posteriores.
6. Los datos contradictorios se conservan y se identifican.
7. El código de Mercado Público identifica de manera única cada licitación.
8. La primera implementación utiliza un archivo JSON por licitación.
9. El diseño permite una futura migración a SQLite sin modificar las responsabilidades de los demás módulos.

---

**Estado del módulo:** Diseño terminado y aprobado.  
**Implementación:** Pendiente de la etapa de desarrollo.