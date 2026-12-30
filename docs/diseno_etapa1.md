## 1. Caché y actualización de información

### 1.1. Niveles de información

El sistema distinguirá tres niveles operativos para determinar la frecuencia de actualización de cada licitación:

- **Encontradas:** licitaciones recuperadas desde Mercado Público.
- **Potencialmente compatibles:** licitaciones que cumplen criterios de compatibilidad de al menos una empresa.
- **En seguimiento:** licitaciones que una o más empresas han decidido seguir explícitamente.

Estos niveles no se almacenarán como una única clasificación definitiva. Se calcularán a partir de los hechos registrados para cada empresa.

### 1.2. Compatibilidad y seguimiento por empresa

Cada empresa tendrá su propia relación con una licitación.

Se registrará por separado:

- Si la licitación es compatible con la empresa.
- Si la empresa mantiene activa o cerrada su solicitud de seguimiento.
- La información y el historial de seguimiento correspondiente.

El nivel operativo global se calculará considerando todas las empresas:

| Condición | Nivel resultante |
|---|---|
| Al menos una empresa mantiene seguimiento activo | En seguimiento |
| Ninguna empresa la sigue, pero al menos una la considera compatible | Potencialmente compatible |
| Ninguna empresa la sigue ni la considera compatible | Encontrada |

Si una empresa retira el seguimiento, el nivel se recalcula automáticamente. Por ejemplo, si otra empresa todavía considera compatible la licitación, esta vuelve al nivel de potencialmente compatible.

### 1.3. Frecuencia de actualización

Cada licitación tendrá una sola frecuencia de actualización, determinada por el nivel más prioritario entre todas las empresas.

| Nivel operativo | Frecuencia |
|---|---|
| Encontrada | Lista general una vez al día. |
| Potencialmente compatible | Detalle individual una vez al día. |
| En seguimiento | Detalle individual entre dos y tres veces al día. |

La información obtenida mediante una consulta se comparte entre las empresas correspondientes, pero la compatibilidad y el seguimiento se conservan individualmente.

La frecuencia se recalculará cuando cambie la compatibilidad o el seguimiento de cualquier empresa.

### 1.4. Actualización según el estado de la licitación

El estado de la licitación puede modificar la frecuencia de actualización, independientemente de su nivel operativo.

| Estado | Frecuencia de actualización |
|---|---|
| Publicada | Según su nivel operativo. |
| Suspendida | Una vez al día si alguna empresa la considera compatible o la mantiene en seguimiento. |
| Cerrada | Una vez al día si al menos una empresa la mantiene en seguimiento. |
| Adjudicada, desierta o revocada | Una última actualización y luego se detienen las consultas periódicas. |

Las licitaciones suspendidas que no sean compatibles ni estén en seguimiento podrán mantenerse en la revisión general de encontradas.

Las licitaciones cerradas sin seguimiento no requieren consultas individuales diarias.

### 1.5. Licitaciones cerradas sin resultado

Una licitación puede permanecer cerrada durante un período prolongado sin que Mercado Público publique su resultado.

Para evitar consultas innecesarias, se establecen las siguientes reglas:

| Situación | Frecuencia |
|---|---|
| Cerrada y seguida, antes de la fecha estimada de adjudicación | Una vez al día. |
| Cerrada y seguida, hasta 30 días después de la fecha estimada, sin resultado | Una vez al día. |
| Más de 30 días después de la fecha estimada, sin resultado | Una vez por semana. |
| Resultado conocido | Avisar al cliente, cerrar el seguimiento y detener las consultas periódicas. |

Reglas complementarias:

- Si cambia la fecha estimada de adjudicación, se utilizará la nueva fecha para calcular los 30 días.
- Si no existe fecha estimada de adjudicación, se mantendrá la consulta diaria mientras el seguimiento esté activo y no exista resultado.
- La revisión semanal continuará mientras el seguimiento permanezca activo y no exista resultado definitivo.
- El cliente podrá retirar el seguimiento en cualquier momento.

### 1.6. Cierre y reapertura del seguimiento

Cuando una licitación llegue a un estado terminal conocido, el seguimiento se cerrará automáticamente, pero no se eliminará.

El seguimiento tendrá dos estados:

- Activo.
- Cerrado.

Se conservarán los siguientes antecedentes:

- Motivo del cierre.
- Fecha del cierre.
- Estado de la licitación que produjo el cierre.
- Historial de cambios y actualizaciones.

Los motivos de cierre serán:

- Adjudicada.
- Desierta.
- Revocada.
- Retirada por el cliente.

El resultado de la licitación se almacenará por separado del estado del seguimiento.

El cliente deberá recibir un aviso con el resultado antes de que la licitación pase a su historial.

**Excepción: readjudicación**

Una adjudicación no necesariamente representa un resultado definitivo. Puede producirse una readjudicación, por ejemplo, si el adjudicatario desiste.

Por este motivo:

- El sistema debe detectar cambios posteriores en el estado de la licitación.
- El seguimiento cerrado debe poder reabrirse si se detecta un cambio que justifique una nueva revisión.
- El cliente también podrá solicitar expresamente la reapertura o actualización.
- La reapertura debe conservar el historial del cierre anterior.

### 1.7. Resultado de participación de la empresa

En una etapa posterior se podrá registrar el resultado de participación de cada empresa:

- Ganó.
- No ganó.
- No postuló.

Este dato será independiente del estado de la licitación y del seguimiento.

Permitirá medir la utilidad del sistema, conocer cuántas oportunidades terminaron en postulaciones y evaluar los resultados obtenidos por las empresas.

### 1.8. Detección de cambios

El sistema comparará la información nueva con la última versión válida almacenada.

Se considerarán cambios relevantes:

- Estado de la licitación.
- Monto o presupuesto.
- Fecha de cierre.
- Productos o servicios.
- Códigos de clasificación.
- Lugar de ejecución o entrega.

Se mantendrá un historial de cambios con:

- Campo modificado.
- Valor anterior.
- Valor nuevo.
- Fecha y hora de detección.

La API actual no entrega necesariamente las bases, anexos ni documentos completos. La detección de cambios en esos documentos queda fuera del alcance actual.

### 1.9. Reevaluación por cambios en la licitación o en el perfil

La compatibilidad debe reevaluarse cuando:

- Cambie información relevante de la licitación.
- Una empresa modifique su perfil, incluyendo palabras clave, rubros, montos, ubicaciones u otros criterios.

Cuando cambie un perfil, se reevaluarán las licitaciones almacenadas que puedan verse afectadas, utilizando la información válida de la caché siempre que sea suficiente.

No será necesario consultar nuevamente la API si los datos almacenados permiten realizar la reevaluación.

### 1.10. Separación de procesos

El sistema mantendrá separados tres procesos:

1. Actualizar la información de la licitación.
2. Reevaluar su compatibilidad para cada empresa.
3. Determinar si corresponde enviar una notificación.

Esto permitirá actualizar información sin generar necesariamente una nueva alerta.

### 1.11. Errores de actualización

Si una consulta falla, el sistema conservará la última información válida.

Los datos anteriores podrán marcarse como pendientes de actualización, pero no deberán presentarse como verificados actualmente.

Una empresa no perderá automáticamente el seguimiento por un error temporal de la API.

### 1.12. Principios generales

- Una licitación debe consultarse una sola vez, aunque esté relacionada con varias empresas.
- La frecuencia global se determina por el nivel más prioritario.
- La compatibilidad y el seguimiento se almacenan individualmente por empresa.
- Los niveles operativos se calculan a partir de esos datos.
- El estado de la licitación puede modificar la frecuencia.
- El cierre del seguimiento no elimina sus antecedentes.
- El resultado de la licitación es independiente del resultado de participación de cada empresa.
- Los cambios posteriores pueden justificar una reapertura.
- No se debe perder información válida por errores temporales.



# 2. Control de duplicados, versiones e inconsistencias

## 2.1. Identificación única de licitaciones

Cada licitación tendrá como identificador único su código de Mercado Público.

El sistema utilizará este código para:

- Evitar procesar una misma licitación varias veces.
- Relacionar las respuestas recibidas de la API.
- Mantener una única información operativa por licitación.
- Asociar el historial de versiones y validaciones.
- Relacionar la licitación con diferentes empresas.

Una licitación podrá estar asociada a múltiples empresas, pero su información general se almacenará una sola vez.

La compatibilidad y el seguimiento se administrarán individualmente para cada empresa.

## 2.2. Detección de duplicados

El sistema deberá detectar registros repetidos tanto al recibir respuestas de la API como durante su procesamiento.

Se utilizará el código de licitación como identificador principal.

Cuando se reciban varios registros con el mismo código, se comparará su información para determinar si son:

- Idénticos.
- Complementarios.
- Contradictorios.

La comparación deberá considerar los campos disponibles y su validez, no solamente la cantidad de campos recibidos.

## 2.3. Normalización de datos

Antes de comparar registros, el sistema normalizará los datos para evitar diferencias irrelevantes.

Se aplicarán las siguientes reglas:

- Eliminar espacios adicionales al inicio y al final.
- Normalizar espacios repetidos.
- Comparar textos sin distinguir mayúsculas y minúsculas.
- Normalizar tildes para la comparación.
- Comparar listas sin depender del orden de sus elementos.
- Evitar elementos duplicados idénticos en las listas.
- Diferenciar campos ausentes, vacíos, inválidos y con información.

Ejemplos:

| Valor A | Valor B | Resultado |
|---|---|---|
| MANTENCIÓN | mantención | Iguales |
| mantención | mantencion | Iguales |
| Mesa, Silla | Silla, Mesa | Iguales |
| Muebles | Mobiliario | Diferentes |
| Campo ausente | Campo vacío | No necesariamente iguales |

La normalización se utilizará exclusivamente para comparar. Los registros originales conservarán los valores recibidos desde la API.

## 2.4. Registros idénticos

Cuando dos registros tengan la misma información válida después de normalizar:

- Se conservará una sola versión como información operativa.
- No se generará una nueva versión de datos.
- Se registrará la recepción del duplicado.
- No se repetirá el procesamiento de la misma información.
- No se generarán notificaciones por cambios inexistentes.

Cada recepción podrá quedar registrada con su fecha y hora, pero no se almacenarán copias innecesarias del mismo contenido.

## 2.5. Registros complementarios

Cuando dos registros de una misma licitación contengan información diferente que no se contradice, se combinarán los datos.

Ejemplo:

| Campo | Registro A | Registro B |
|---|---|---|
| Nombre | Mantención de mobiliario | Mantención de mobiliario |
| Estado | Publicada | Publicada |
| Monto | $5.000.000 | No informado |
| Productos | Mesas | Sillas |

Resultado consolidado:

- Nombre: Mantención de mobiliario.
- Estado: Publicada.
- Monto: $5.000.000.
- Productos: Mesas y sillas.

Reglas:

- Combinar información complementaria.
- Conservar los registros originales.
- Evitar duplicados idénticos en listas.
- No reemplazar información válida por campos vacíos.
- Mantener la procedencia de cada dato.
- Gestionar individualmente los campos que presenten contradicciones.

## 2.6. Registros contradictorios

Cuando dos registros de una misma licitación presenten valores diferentes para un mismo campo y no sea posible determinar cuál es correcto:

- Se conservarán ambas versiones originales.
- Se identificará el campo contradictorio.
- El campo se marcará como "Con inconsistencia de datos".
- No se utilizará en evaluaciones que dependan de él hasta resolver la contradicción.
- Los demás campos confiables seguirán disponibles.
- Se conservará la trazabilidad de los valores y sus respuestas de origen.

Ejemplo:

| Campo | Registro A | Registro B |
|---|---|---|
| Nombre | Mantención de mobiliario | Mantención de mobiliario |
| Estado | Publicada | Publicada |
| Monto | $5.000.000 | $7.000.000 |
| Productos | Mesas | Mesas |

El monto no podrá utilizarse para evaluar límites presupuestarios mientras exista la contradicción. Sin embargo, los productos y otros campos confiables podrán seguir utilizándose.

La inconsistencia se gestionará por campo y no invalidará automáticamente toda la licitación.

## 2.7. Resolución de contradicciones

Una contradicción podrá resolverse cuando llegue una respuesta posterior que cumpla las condiciones correspondientes.

La respuesta deberá:

- Ser posterior a las respuestas que originaron la contradicción.
- Corresponder al detalle de la misma licitación, salvo los campos que efectivamente entrega la lista diaria.
- Contener un único valor para el campo.
- Superar las validaciones correspondientes.

La lista diaria solamente podrá resolver contradicciones en los campos que realmente incluya, como el estado o la fecha de cierre.

Comportamiento:

| Respuesta nueva | Acción |
|---|---|
| Coincide con uno de los valores anteriores | Resolver con ese valor. |
| Presenta un tercer valor válido | Adoptarlo como vigente y registrar el cambio. |
| Está vacía o es inválida | Mantener la contradicción. |
| Vuelve a presentar valores contradictorios | Mantener la contradicción. |

Todos los valores anteriores deberán conservarse.

Al resolver una contradicción se registrará:

- Valores anteriores.
- Respuestas originales que originaron el conflicto.
- Valor finalmente adoptado.
- Identificador de la respuesta que resolvió la contradicción.
- Fecha y hora de resolución.
- Motivo de la resolución.

Si el cambio afecta información relevante, se deberá reevaluar la licitación para las empresas correspondientes y aplicar las reglas de notificación.

## 2.8. Información que desaparece

Cuando un dato presente en una versión anterior deje de aparecer en una respuesta nueva, no se eliminará automáticamente.

El sistema deberá:

- Conservar la información anterior.
- Registrar qué dato dejó de aparecer.
- Verificar si la nueva respuesta representa una actualización completa.
- Retirar el dato anterior solamente cuando exista evidencia suficiente de que fue eliminado o reemplazado.

Una respuesta parcial no deberá provocar pérdida de información válida.

## 2.9. Integridad de las respuestas

Cada respuesta recibida deberá clasificarse en uno de estos tres estados:

### Completa

La respuesta contiene la información esperada y permite comparar y actualizar los datos correspondientes.

### Parcial

La respuesta contiene información válida, pero no todos los campos esperados.

En este caso:

- Se actualizarán únicamente los campos válidos recibidos.
- Se conservará la información anterior que no venga incluida.
- No se interpretará la ausencia de un campo como eliminación.

### Indeterminada

No es posible determinar si la respuesta representa una actualización completa o parcial.

En este caso:

- No se reemplazará la información anterior.
- Se conservará la respuesta recibida.
- Se registrará la incertidumbre.
- Se dejará disponible para revisión.

Una respuesta indeterminada no deberá resolver contradicciones.

## 2.10. Almacenamiento de respuestas originales

Se utilizarán dos registros separados.

### A. Registro de respuestas

Cada respuesta nueva se almacenará una sola vez cuando su contenido represente información diferente de las respuestas anteriores comparables.

Campos:

| Campo | Descripción |
|---|---|
| Identificador | Identificador único de la respuesta. |
| Fecha y hora | Momento de recepción. |
| Endpoint | Dirección consultada, sin incluir el ticket. |
| Contenido original | Respuesta íntegra recibida desde la API. |

Reglas:

- No guardar el ticket de acceso en el endpoint.
- No almacenar copias de respuestas idénticas.
- Si llega una respuesta idéntica, actualizar la fecha de última verificación.
- Conservar el contenido original sin alteraciones.

### B. Registro de campos vigentes

Cada campo de la información operativa tendrá únicamente tres datos de procedencia y vigencia:

| Campo | Valor vigente | Respuesta | Vigencia |
|---|---|---|---|
| Nombre | Mantención de mobiliario | A | Verificado |
| Monto | $5.000.000 | B | Verificado |
| Estado | Publicada | A | Pendiente de actualización |

Los estados de vigencia serán:

- Verificado actualmente.
- Pendiente de actualización.
- Sin información disponible.

El identificador de respuesta permitirá recuperar la fecha, el endpoint y el contenido original.

Cuando un valor sea conservado desde una respuesta anterior, su vigencia deberá reflejar que está pendiente de actualización.

## 2.11. Tratamiento de datos inválidos

Los valores inválidos no reemplazarán la información vigente.

Reglas:

- El valor inválido permanecerá en la respuesta original.
- Se registrará el problema en el registro de validación.
- No reemplazará el valor vigente.
- Si existe un valor válido anterior, se conservará.
- Si no existe un valor válido anterior, el campo quedará sin información disponible.
- La información inválida no podrá utilizarse en evaluaciones dependientes.

## 2.12. Hash para detección de cambios

Se utilizará SHA-256 para generar una huella digital del contenido normalizado de cada respuesta.

El objetivo es detectar si la información recibida es idéntica a una versión anterior o si presenta modificaciones.

Reglas:

- Normalizar los datos antes de calcular el hash.
- Utilizar SHA-256.
- Comparar el hash nuevo con los anteriores.
- Si coincide, registrar la recepción y actualizar la fecha de última verificación, sin crear una nueva versión.
- Si cambia, comparar los campos individualmente para identificar las modificaciones.
- Conservar siempre las respuestas originales.

El hash será una herramienta de detección y no reemplazará la validación ni la comparación individual de campos.

### Alcance del hash

Se incluirán los campos propios de la licitación:

- Código.
- Nombre.
- Estado.
- Organismo.
- Monto y moneda.
- Fechas.
- Descripción.
- Productos y servicios.
- Códigos de clasificación.
- Otros datos propios de la licitación que se incorporen posteriormente.

Se excluirán:

- Fecha y hora de recepción.
- Contadores internos.
- Datos técnicos de las consultas.
- Seguimiento de las empresas.
- Compatibilidad de cada empresa.

La huella digital representará el contenido de la licitación, no los datos administrativos del sistema.

## 2.13. Información operativa e historial

Cada licitación tendrá dos niveles de información:

### Información operativa

Contendrá la información consolidada y confiable que utilizará el sistema para:

- Aplicar filtros.
- Evaluar compatibilidad.
- Administrar seguimiento.
- Generar informes.
- Enviar notificaciones.

No incorporará automáticamente datos inválidos o contradictorios.

### Historial de versiones y respuestas

Conservará:

- Respuestas originales diferentes.
- Fecha y hora de recepción.
- Endpoint de origen.
- Cambios detectados.
- Registros complementarios.
- Contradicciones.
- Resoluciones.
- Información de validación.

La información operativa podrá actualizarse sin modificar ni eliminar los registros originales.

## 2.14. Reevaluación de compatibilidad

Cuando cambie información relevante de una licitación, se deberá reevaluar su compatibilidad para todas las empresas registradas.

Esto incluye también a las empresas que anteriormente no consideraban compatible la oportunidad.

Un cambio de monto, ubicación, productos, servicios o clasificación puede convertir una oportunidad anteriormente descartada en una oportunidad compatible.

La reevaluación dependerá del cambio detectado y no exclusivamente del nivel de relación que la empresa tenga con la licitación.

## 2.15. Notificaciones según la relación de cada empresa

La notificación dependerá de la relación individual de cada empresa con la licitación.

| Relación de la empresa | Comportamiento |
|---|---|
| La sigue | Recibe aviso siempre que exista un cambio relevante. |
| Era compatible y sigue igual | Se actualiza internamente, sin alerta inmediata. |
| Era compatible y deja de serlo | Sin alerta inmediata; si ya recibió aviso de la oportunidad, se incluye en el resumen. |
| No era compatible y ahora sí | Recibe una alerta de nueva oportunidad. |
| No era compatible y continúa igual | Se actualiza internamente, sin alerta. |

Para evitar notificaciones repetidas, el sistema registrará qué cambios fueron notificados a cada empresa.

La reevaluación será global, pero las notificaciones serán individuales.

## 2.16. Principios generales

- El código de licitación será el identificador único.
- Una licitación tendrá una sola información operativa compartida.
- La relación de cada empresa con la licitación será independiente.
- No se perderán registros originales.
- Los datos complementarios podrán combinarse.
- Las contradicciones se gestionarán individualmente por campo.
- Los datos inválidos no reemplazarán valores válidos.
- Una respuesta parcial no eliminará información anterior.
- Una respuesta indeterminada no actualizará información operativa.
- Los duplicados idénticos no generarán versiones innecesarias.
- SHA-256 permitirá detectar cambios, pero no reemplazará la comparación de campos.
- Toda actualización deberá mantener trazabilidad.
- Los cambios relevantes obligarán a reevaluar todas las empresas.
- Las notificaciones dependerán de la relación de cada empresa con la licitación.
- No se asumirá que una información desconocida es incorrecta.
- No se asumirá que una respuesta más reciente es automáticamente válida.

# 3. Validación de datos y JSON

**Estado: Diseño acordado. Implementación y pruebas pendientes.**

## 3.1. Objetivo

Asegurar que la información obtenida desde Mercado Público y almacenada localmente tenga una estructura y calidad suficientes para ser utilizada por el sistema.

La validación debe evitar que datos incorrectos, incompletos o dañados provoquen errores durante el procesamiento o reemplacen información válida.

Se distinguen dos niveles de información:

- Lista diaria resumida.
- Detalle individual de cada licitación.

Las reglas de validación deberán adaptarse a la información que entrega cada uno.

Además, se deben mantener separadas tres dimensiones:

1. **Estado de validación:** determina si la información de la licitación es válida, incompleta o apartada.
2. **Estado de consistencia:** determina si existen contradicciones entre distintas respuestas.
3. **Estado de compatibilidad:** determina si la oportunidad coincide con los criterios de una empresa.

Una licitación puede estar incompleta y tener inconsistencias al mismo tiempo, sin que eso determine automáticamente su compatibilidad comercial.

## 3.2. Validación de respuestas de la API

Se establecen dos niveles de validación.

### A. Respuesta general

La respuesta debe contener la estructura esperada para el tipo de consulta.

- Si la estructura general es incorrecta, se detiene el procesamiento de esa respuesta.
- Se registra el error detectado.
- No se procesan registros de una respuesta cuya estructura general no sea confiable.
- Una respuesta que contenga un mensaje de error en lugar de la estructura esperada no se interpreta como una consulta sin resultados.
- La ausencia de `Listado` no significa que no existan licitaciones.

Una consulta exitosa sin resultados debe distinguirse de una respuesta inválida. Solo se considera sin resultados cuando la respuesta tiene una estructura correcta y contiene una lista vacía válida.

### B. Registros individuales

- Si una licitación individual contiene datos inválidos, se debe apartar o marcar según las reglas establecidas.
- El error de un registro no debe detener el procesamiento de las demás licitaciones.
- Si faltan datos importantes, se conserva la licitación cuando cumple los criterios de continuidad.
- Nunca se utiliza información inválida en evaluaciones que dependan de ella.

Una respuesta puede ser estructuralmente correcta y contener registros incompletos. Esto no obliga a rechazar todos los registros.

## 3.3. Validación de la lista diaria

La lista diaria de licitaciones contiene información resumida y no necesariamente incluye todos los datos disponibles en el detalle individual.

Por lo tanto:

- No se le aplica el límite de siete datos importantes definido para los detalles.
- Se valida que la respuesta general tenga una estructura correcta.
- Se comprueba que cada registro tenga un código de licitación válido.
- Se comprueban los campos disponibles que sean necesarios para detectar cambios básicos.
- La ausencia de campos que solo se entregan en el detalle no es motivo para apartar una licitación.
- Si un dato de la lista diaria es inválido, no se utiliza para actualizar o reemplazar información válida de la caché.
- La lista diaria se utiliza principalmente para identificar oportunidades y detectar cuándo corresponde consultar nuevamente sus detalles.

La información resumida no reemplaza automáticamente los datos más completos obtenidos mediante una consulta individual.

## 3.4. Identificación de licitaciones y correspondencia de códigos

El código de licitación es obligatorio porque permite identificar de manera única cada oportunidad.

- Si falta el código, está vacío o tiene un tipo inválido, el registro se aparta inmediatamente.
- El nombre de la licitación no es obligatorio.
- Si falta el nombre o está vacío, se conserva la licitación y se marca como incompleta cuando corresponda.
- La ausencia del nombre no se contabiliza dentro del límite de datos importantes faltantes.

Cuando se consulta una licitación por código:

- El código recibido debe coincidir con el código solicitado.
- La comparación se realiza después de eliminar espacios externos y normalizar el formato para comparar.
- No se deben modificar los códigos originales almacenados.
- Si el código recibido no coincide con el solicitado, se rechaza la respuesta para esa consulta.
- No se deben incorporar datos de una licitación distinta a la caché de la licitación consultada.
- El error debe quedar registrado para permitir una revisión posterior.

La coincidencia del código es obligatoria incluso si el resto de los datos recibidos parece válido.

## 3.5. Datos importantes y límite de información faltante

Los siguientes siete campos se consideran importantes para determinar si un detalle individual tiene información suficiente:

1. Estado de la licitación.
2. Organismo comprador.
3. Monto.
4. Moneda.
5. Fecha de cierre.
6. Productos o servicios asociados.
7. Códigos de clasificación.

Estas reglas se aplican exclusivamente al detalle individual de la licitación, no a la lista diaria resumida.

### Reglas del límite

- Entre 1 y 3 campos importantes sin información utilizable: conservar la licitación y marcarla como incompleta.
- Más de 3 campos importantes sin información utilizable: apartar la licitación del procesamiento normal.
- Si falta el código de licitación o es inválido, se aparta inmediatamente, independientemente de la cantidad de campos faltantes.
- El nombre ausente no cuenta para el límite.
- Los datos complementarios ausentes no afectan el límite.

### Momento en que se contabilizan los campos

Los siete campos se contabilizan sobre el **registro resultante después de combinar la información nueva con la información anterior válida de la caché**.

Por lo tanto:

- Si la respuesta nueva omite un campo, pero existe un valor anterior válido, se conserva ese valor.
- El campo conservado no se considera sin información disponible.
- Su vigencia pasa a ser Pendiente de actualización si la nueva consulta no permitió confirmarlo.
- Si no existe un valor anterior válido ni uno nuevo utilizable, el campo se considera sin información disponible.
- Un campo con una contradicción no resuelta se considera no utilizable para evaluaciones que dependan de él y cuenta como información importante no disponible cuando corresponda.

Cada campo importante se contabiliza una sola vez, aunque tenga más de un problema.

### Diferencia entre estados de un campo

Antes de contabilizar un campo, se debe distinguir entre:

- **Válido:** contiene información utilizable.
- **Ausente:** el dato debería estar disponible, pero no fue recibido o no existe un valor utilizable.
- **Inválido:** se recibió información que no supera las validaciones.
- **No aplicable:** el campo no corresponde a la licitación según evidencia explícita de la fuente o una regla de negocio comprobada.

Los campos no aplicables no se contabilizan como faltantes ni inválidos.

No se debe considerar un campo no aplicable solo porque llegó vacío.

## 3.6. Tratamiento especial del monto

La ausencia del monto no siempre significa que la información esté incompleta.

La API contempla indicadores que permiten distinguir situaciones relacionadas con la estimación y publicación del monto.

Se deben considerar, cuando estén disponibles:

- `VisibilidadMonto`: indica si el monto estimado se hace público.
- `Estimacion`: identifica el tipo de estimación.
- `MontoEstimado`: contiene el monto estimado.

Para interpretar `Estimacion` se consideran los códigos documentados:

- `1`: Presupuesto disponible.
- `2`: Precio referencial.
- `3`: Monto no es posible de estimar.

### Reglas de tratamiento

| Situación | Tratamiento |
|---|---|
| Existe monto numérico válido | Se utiliza el monto y se valida su moneda. |
| `VisibilidadMonto` indica que no se publica el monto | Se marca como no publicado. No cuenta como dato faltante. |
| `Estimacion` indica que no es posible estimar el monto | Se marca como no estimable. No cuenta como dato faltante. |
| El monto está vacío y no existen indicadores suficientes | Se considera ausente o pendiente de aclaración. |
| El monto llega con un tipo incorrecto o un valor no válido | Se marca como inválido. |
| Los indicadores se contradicen entre sí | Se registra una inconsistencia y no se utiliza el monto hasta resolverla. |

La ausencia de `MontoEstimado` por sí sola no permite afirmar que el monto no está publicado o que no es posible estimarlo.

Si existe un valor anterior válido y la nueva respuesta no permite confirmar el monto, se conserva el valor anterior con vigencia Pendiente de actualización.

El sistema debe mantener separadas estas situaciones:

- Monto conocido y utilizable.
- Monto no publicado.
- Monto no estimable.
- Monto ausente o desconocido.
- Monto inválido o contradictorio.

Los montos no publicados o no estimables no deben convertirse en cero ni utilizarse como si fueran presupuestos conocidos.

## 3.7. Protección de la caché y actualización por campo

La caché debe proteger la última información válida de cada licitación.

La actualización se realiza en dos niveles.

### A. Rechazo de la respuesta completa

Se rechaza la respuesta completa cuando:

- Su estructura general es incorrecta.
- Falta el código obligatorio.
- El código recibido no coincide con el código consultado.
- No es posible identificar de forma confiable la licitación a la que pertenecen los datos.

En estos casos no se actualiza la información operativa con esa respuesta.

Se conserva el contenido original recibido cuando sea posible y se registra el error.

### B. Actualización individual de campos

En los demás casos, se valida cada campo de manera independiente.

- Los campos nuevos válidos pueden actualizarse.
- Los campos ausentes conservan el último valor válido.
- Los campos inválidos conservan el último valor válido.
- Los campos contradictorios no reemplazan automáticamente un valor vigente.
- Los campos nuevos válidos pueden actualizarse aunque otros campos de la misma respuesta presenten problemas.

Una respuesta incompleta no se rechaza automáticamente si contiene información que puede aprovecharse de manera segura.

El límite de tres campos se evalúa después de esta combinación, no antes.

## 3.8. Actualización parcial y vigencia de los datos

Cuando una respuesta permita actualizar solo algunos campos:

- Los campos nuevos válidos se actualizan.
- Los campos vacíos conservan su último valor válido.
- Los campos inválidos conservan su último valor válido.
- Los campos contradictorios mantienen su estado de inconsistencia hasta que se resuelvan.
- Se registra qué campos fueron actualizados y cuáles no pudieron actualizarse.
- Los valores anteriores conservados no se presentan como información recién verificada.

La actualización de un campo no implica que todos los demás hayan sido verificados nuevamente.

La vigencia se controla individualmente para cada campo.

## 3.9. Relación con las inconsistencias del punto 2

El estado de consistencia se mantiene separado del estado de validación.

Se establecen dos estados:

- Sin inconsistencias.
- Con inconsistencia de datos.

Una licitación puede estar:

- Válida y sin inconsistencias.
- Incompleta y sin inconsistencias.
- Válida y con inconsistencias.
- Incompleta y con inconsistencias.
- Apartada y con o sin inconsistencias.

Cuando exista una contradicción entre respuestas:

- Se conserva el historial de valores originales.
- Se marca el campo afectado como Con inconsistencia de datos.
- El campo contradictorio no se utiliza en evaluaciones que dependan de él.
- Los demás campos confiables pueden seguir utilizándose.
- La licitación no se invalida completamente por una contradicción aislada.
- La resolución se realiza conforme a las reglas definidas en el punto 2.

Una contradicción no se resuelve automáticamente eligiendo el valor más reciente.

Cuando una contradicción se resuelva, se actualiza el campo vigente y se registra la resolución en el historial.

## 3.10. Registro de validación por licitación

Cada licitación debe contar con un registro de validación que permita conocer su estado y los problemas detectados.

Este registro debe incluir:

- Código de licitación.
- Estado general: válida, incompleta o apartada.
- Estado de consistencia: sin inconsistencias o con inconsistencia de datos.
- Campos faltantes.
- Campos inválidos.
- Campos no aplicables cuando corresponda.
- Errores detectados.
- Fecha y hora de última validación.
- Indicación de si se utilizó información anterior de la caché.
- Campos actualizados.
- Campos que conservaron valores anteriores.
- Cantidad de campos importantes sin información utilizable después de combinar.

El registro debe permitir identificar por qué una licitación continúa, queda incompleta o es apartada.

La información de validación debe conservar trazabilidad y no reemplazar el historial de respuestas originales definido en el punto 2.

## 3.11. Estado de vigencia de los datos

Cada campo debe distinguir entre tres estados de vigencia:

| Estado | Significado |
|---|---|
| Verificado actualmente | El dato fue recibido y validado correctamente en la consulta actual. |
| Pendiente de actualización | Se conserva un valor anterior válido, pero la nueva consulta no permitió confirmarlo. |
| Sin información disponible | No existe un valor válido anterior ni uno nuevo que pueda utilizarse. |

Estos estados permiten diferenciar información actual, información anterior conservada y ausencia de información.

Un campo con inconsistencia no debe presentarse como verificado actualmente hasta que la contradicción se resuelva.

El estado de vigencia no sustituye el estado de consistencia ni la clasificación de validez del campo.

## 3.12. Tratamiento de licitaciones apartadas y recuperación

Una licitación apartada no se elimina de la base de información.

Si una empresa mantiene seguimiento activo sobre ella:

- Sigue visible para esa empresa.
- Se muestra una advertencia indicando que su información está incompleta o presenta problemas de validación.
- No se utilizan datos inválidos o contradictorios en evaluaciones que dependan de ellos.
- Se conserva el historial y el seguimiento.

Cuando se recibe una nueva respuesta:

1. Se valida la estructura general y la correspondencia del código.
2. Se actualizan individualmente los campos que superen las validaciones.
3. Se combinan con los valores anteriores válidos.
4. Se vuelve a calcular la cantidad de campos importantes sin información utilizable.
5. Se determina nuevamente el estado de validación.

Si el registro resultante cumple los criterios de continuidad, deja de estar apartado y vuelve al procesamiento normal.

Si todavía no cumple los criterios, permanece apartado y conserva su advertencia.

La recuperación de la validación no resuelve automáticamente las contradicciones ni modifica el seguimiento de la empresa.

## 3.13. Clasificación cuando falta información para evaluar compatibilidad

La validación de datos no debe confundirse con la evaluación comercial.

La clasificación debe utilizar la información disponible en:

- Nombre de la licitación.
- Descripción.
- Productos o servicios asociados.
- Códigos de clasificación.

El sistema debe poder evaluar cada fuente de manera independiente, sin exigir que exista siempre un nombre.

Se establecen los siguientes criterios:

- Si existe una coincidencia positiva en palabras clave o rubros, la licitación puede clasificarse como potencialmente compatible, según las reglas de evaluación del producto.
- Si no existe texto evaluable ni códigos de clasificación utilizables, se clasifica como Por revisar.
- Si existe texto evaluable, pero no hay códigos utilizables, una ausencia de coincidencias en palabras clave no basta por sí sola para descartarla.
- Si existen códigos utilizables, pero no hay texto evaluable, una ausencia de coincidencias en rubros tampoco basta por sí sola para descartarla.
- Solo se clasifica como No compatible cuando existen fuentes suficientes para evaluar ambos criterios y no se encuentran coincidencias.
- La ausencia de información nunca debe interpretarse automáticamente como incompatibilidad.

La clasificación Por revisar permite mantener oportunidades que todavía no pueden evaluarse con suficiente información.

Una licitación apartada por validación también puede tener seguimiento activo. En ese caso se mantiene visible con su advertencia y no se confunde con una licitación No compatible.

## 3.14. Validaciones técnicas complementarias

La implementación debe contemplar:

- Validación de estructuras internas de los registros y sus elementos anidados.
- Validación de tipos de datos.
- Validación de valores numéricos, rechazando valores no válidos como `NaN` o infinito.
- Validación de fechas y formatos.
- Validación de códigos de licitación.
- Validación de campos y listas de productos o servicios.
- Validación de códigos de clasificación.
- Validación de estructuras de las respuestas generales.
- Validación de la estructura de los archivos JSON locales.
- Validación de los registros almacenados en caché antes de reutilizarlos.

Los valores numéricos deben cumplir el tipo y las restricciones definidos para cada campo. No se deben convertir automáticamente valores inválidos en cero.

Las fechas deben validarse considerando el formato recibido y su significado. Una fecha vacía, inválida o imposible no debe utilizarse en evaluaciones.

Si la caché contiene JSON inválido o una estructura inesperada:

- Se detecta el problema.
- No se utiliza la información dañada como si fuera válida.
- Se registra el error.
- Se intenta recuperar la información desde las respuestas originales del historial cuando exista una copia confiable.
- Si no existe una copia recuperable, se mantiene la licitación sin información operativa utilizable hasta obtener una respuesta válida.

La recuperación desde el historial debe respetar las validaciones, las versiones y las contradicciones definidas en el punto 2.

## 3.15. Pruebas

Las pruebas deben comprobar, al menos:

### Respuestas de la API

- Respuestas generales válidas e inválidas.
- Respuestas sin `Listado`.
- Respuestas que contienen mensajes de error.
- Listas vacías válidas.
- Respuestas de lista diaria con información resumida.
- Coincidencia y discrepancia entre el código consultado y el recibido.

### Registros individuales

- Registros con datos correctos.
- Registros con datos faltantes.
- Registros con datos inválidos.
- Ausencia de código.
- Ausencia de nombre.
- Estructuras internas inválidas.
- Validación de montos, fechas y tipos de datos.
- Listas de productos o servicios vacías, incompletas o inválidas.
- Códigos de clasificación faltantes o inválidos.

### Límite de información faltante

- Aplicación del límite de tres campos exclusivamente al detalle individual.
- Contabilización después de combinar la respuesta nueva con la caché.
- Conservación de licitaciones con hasta tres campos importantes sin información utilizable.
- Apartado cuando existan más de tres campos importantes sin información utilizable.
- Exclusión del nombre del límite.
- Exclusión de campos complementarios del límite.
- Tratamiento de campos no aplicables.
- Tratamiento de montos no publicados o no estimables.
- Tratamiento de montos ausentes sin indicadores suficientes.

### Protección y actualización de caché

- Protección ante respuestas inválidas.
- Actualización parcial de campos.
- Conservación de valores anteriores.
- Actualización de vigencia por campo.
- Registro de campos actualizados y no actualizados.
- Conservación de respuestas originales.
- Recuperación de registros apartados.
- Recuperación ante archivos JSON dañados.
- Recuperación desde el historial cuando exista información original confiable.

### Consistencia y compatibilidad

- Detección de contradicciones.
- Conservación de contradicciones sin resolver.
- Resolución conforme a las reglas del punto 2.
- Separación entre estado de validación y consistencia.
- Clasificación Por revisar cuando no existan fuentes suficientes para evaluar.
- Clasificación No compatible solo cuando exista información suficiente.
- Procesamiento de licitaciones sin nombre.
- Evaluación independiente de nombre, descripción y productos o servicios.
- Conservación de licitaciones apartadas que tengan seguimiento activo.

Las pruebas de caché deben realizarse en directorios temporales y aislados, evitando modificar los archivos reales de datos del proyecto.

Las pruebas deben utilizar respuestas simuladas y no depender de consultas reales a la API, salvo cuando se realicen pruebas de integración expresamente planificadas.

## 3.16. Principios generales

- No descartar una licitación por un error aislado si el resto de su información es aprovechable.
- No confundir información desconocida con información inválida.
- No confundir datos anteriores con datos verificados actualmente.
- No sobrescribir información válida con información incorrecta.
- No rechazar una respuesta completa por campos individuales incompletos.
- Rechazar respuestas cuya estructura o identificación no sea confiable.
- Combinar la información antes de aplicar el límite de campos importantes.
- No considerar automáticamente un monto ausente como un monto no publicado.
- No utilizar campos contradictorios hasta resolver su inconsistencia.
- Mantener separados los estados de validación, consistencia y compatibilidad.
- Conservar los registros apartados para una posible revisión.
- Mantener visibles las licitaciones apartadas que tengan seguimiento activo.
- Permitir la recuperación automática cuando llegue información válida suficiente.
- Registrar los errores y mantener trazabilidad de los cambios.
- Continuar procesando las licitaciones independientes cuando una de ellas presente problemas.
- No aplicar a la lista diaria las exigencias de información propias del detalle individual.
- No interpretar la ausencia de información como incompatibilidad comercial.
- No presentar información anterior conservada como si hubiera sido verificada nuevamente.

**Estado del punto 3:** Diseño acordado. Pendiente implementar las validaciones, actualizar el procesamiento de licitaciones sin nombre, integrar las reglas de actualización por campo y desarrollar las pruebas aisladas correspondientes.

# 4. Gestión y clasificación de errores

**Estado: Diseño acordado. Implementación y pruebas pendientes.**

## 4.1. Objetivo

Distinguir los diferentes tipos de errores que pueden ocurrir al consultar Mercado Público, evitando confundir una licitación inexistente con un problema temporal de conexión, servidor o configuración.

El sistema debe controlar los reintentos, evitar solicitudes innecesarias, respetar los límites de uso de la API, conservar la información válida y permitir recuperar las consultas que hayan fallado anteriormente.

Se deben diferenciar:

- Errores de comunicación con la API.
- Errores HTTP.
- Errores de autenticación o configuración.
- Respuestas con estructura inválida.
- Errores de validación de los datos recibidos.
- Problemas generales del servicio.

Estos problemas tienen tratamientos distintos y no deben compartir automáticamente el mismo estado.

## 4.2. Clasificación de resultados

El sistema debe distinguir los siguientes resultados:

| Resultado | Significado |
|---|---|
| Encontrada | La consulta se completó correctamente, la respuesta tiene una estructura válida y devolvió información para el código solicitado. |
| No encontrada | La consulta se completó correctamente, la respuesta tiene una estructura válida y confirmó que no existen resultados para el código solicitado. |
| Error temporal | No se pudo completar la consulta por un problema que permite intentar nuevamente. |
| Fallo persistente | Se agotaron los intentos establecidos sin obtener una consulta satisfactoria. |
| Error de solicitud o configuración | Existe un problema en los parámetros, permisos, autenticación, endpoint o configuración que requiere revisión. |

Una consulta fallida nunca debe interpretarse automáticamente como una licitación inexistente.

La clasificación del resultado de la consulta se mantiene separada del estado de validación de la información definido en el punto 3.

Una consulta puede ser técnicamente satisfactoria y devolver una licitación incompleta. En ese caso, el error de comunicación se considera recuperado, pero la licitación mantiene el estado de validación que corresponda.

## 4.3. Licitaciones inexistentes

Una licitación se considerará no encontrada solamente cuando Mercado Público responda correctamente y confirme que no existen resultados para el código consultado.

Se deben cumplir las siguientes condiciones:

- La respuesta debe tener una estructura general válida.
- Debe contener la estructura esperada para una consulta individual.
- La ausencia de resultados debe estar expresamente representada por una lista vacía válida.
- La respuesta debe corresponder al código consultado.

No se considera una licitación inexistente cuando:

- Se produce un error HTTP.
- Existe un problema de conexión.
- La autenticación falla.
- La respuesta contiene un mensaje de error en lugar de la estructura esperada.
- La respuesta no contiene `Listado`.
- La estructura recibida no permite confirmar la ausencia de resultados.

Cuando la ausencia esté confirmada:

- No se realizan reintentos innecesarios.
- Se registra el resultado de la consulta.
- Se conserva el registro histórico de la licitación si existía previamente.
- No se elimina automáticamente su información histórica ni su relación con las empresas.

## 4.4. Errores de conexión y tiempo de espera

Se distinguen los errores que afectan una consulta individual de aquellos que indican una posible pérdida general de conexión.

### A. Tiempo de espera agotado (Timeout)

Un timeout puede ocurrir porque una consulta individual tarda demasiado. Por sí solo no demuestra que se haya perdido la conexión general.

Comportamiento:

- Se considera inicialmente un error individual.
- Se permite un intento inicial y un único reintento.
- Si ambos intentos fallan por timeout, la licitación queda pendiente.
- Se conserva la información válida de la caché.
- Se registra el error y los intentos realizados.
- No se detiene inmediatamente todo el proceso por un único timeout.

**Detección de una posible falla general por timeout:**

Si se producen tres consultas consecutivas a licitaciones diferentes que agotan sus dos intentos por timeout, se detiene la ejecución para revisar una posible falla general.

- Los dos intentos de una misma licitación cuentan como un solo fallo para esta regla.
- Una consulta satisfactoria interrumpe la secuencia.
- Si se confirma una falla general, los errores pertenecientes a esa misma secuencia no incrementan los días consecutivos de error individual.
- Las licitaciones que no alcanzaron a consultarse quedan pendientes.

### B. Pérdida general de conexión

Ejemplos:

- Conexión rechazada de forma persistente.
- Servidor inaccesible.
- Error de resolución del servidor.
- Conexión interrumpida de forma general.

Comportamiento:

- Se permite un reintento para confirmar el problema.
- Si el segundo intento confirma que no existe conexión, se detiene la ejecución.
- No se siguen realizando consultas mientras exista el problema.
- Se conserva la información válida de la caché.
- Se registra el problema en el historial general de la API.
- Las licitaciones restantes quedan pendientes.

Los errores de conexión general no deben contabilizarse como tres días consecutivos de error individual para las licitaciones que no pudieron consultarse.

## 4.5. Errores de autenticación y configuración

### A. Errores de autenticación

Ejemplos:

- Ticket incorrecto.
- Ticket vencido o inválido.
- Falta de autorización.

Comportamiento:

- Ante HTTP 401 se detienen inmediatamente las consultas.
- Ante HTTP 403 se detiene el proceso y se revisan los permisos o la configuración.
- No se repiten solicitudes con las mismas credenciales o permisos que ya fueron rechazados.
- Se registra el código HTTP y el mensaje de la API, cuando estén disponibles.
- Se conserva la información válida de la caché.

No se debe asumir que todos los problemas relacionados con un ticket necesariamente llegarán como HTTP 401 o 403. Se debe registrar el código y mensaje realmente entregados por la API.

No se deben marcar todas las licitaciones pendientes como fallidas individualmente por un problema general de autenticación.

### B. Errores de solicitud o configuración

Cuando la solicitud contiene parámetros incorrectos o apunta a un recurso equivocado:

- Se registra el problema.
- No se repite automáticamente la misma solicitud.
- Se detiene la ejecución cuando el error puede afectar a las consultas siguientes.
- Se solicita revisión de los parámetros, endpoint o configuración.
- Se conserva la información válida existente.

## 4.6. Errores temporales del servidor

Para errores HTTP 500, 502, 503 y 504 se mantienen hasta tres intentos por consulta individual.

Se considera un máximo de tres intentos en total, incluyendo el intento inicial.

Comportamiento:

- Si la consulta tiene éxito, se continúa con el procesamiento.
- Si los tres intentos fallan, la licitación queda pendiente.
- Se registra el error y la cantidad de intentos realizados.
- Se continúa con la siguiente licitación, siempre que no exista un problema general que obligue a detener el proceso.

Los intentos deben respetar el intervalo mínimo entre solicitudes.

### Detección de un posible problema general HTTP 500

Se mantiene la regla de cinco licitaciones diferentes consecutivas con fallos HTTP 500, pero se ajusta el orden de procesamiento para evitar falsos positivos.

El objetivo es detectar una falla general del servidor y no detener el programa porque se estén repitiendo errores de licitaciones que ya habían presentado problemas.

Se establecen estas reglas:

1. Las licitaciones que ya tenían fallos HTTP 500 registrados en ejecuciones anteriores se consideran licitaciones con antecedentes de error.
2. Estas licitaciones no participan en el contador de cinco fallos generales.
3. Primero se procesan las licitaciones nuevas y aquellas que no tienen antecedentes de fallos HTTP 500.
4. Las licitaciones con antecedentes de fallos HTTP 500 se consultan al final de su grupo de prioridad, siempre que la ejecución no se haya detenido y exista presupuesto de solicitudes.
5. Una licitación solo cuenta como un fallo HTTP 500 después de agotar sus tres intentos.
6. Los tres intentos de una misma licitación cuentan como un solo fallo.
7. Una consulta satisfactoria interrumpe y restablece la secuencia.
8. Al alcanzar cinco licitaciones diferentes consecutivas con este resultado, se detiene la ejecución.

Los errores 502, 503 y 504 mantienen su tratamiento individual y no incrementan el contador específico de HTTP 500.

**Tratamiento de una caída general confirmada:**

Cuando se alcanza el límite de cinco licitaciones diferentes:

- Se registra una falla general del servidor.
- Los fallos que conformaron esa secuencia se identifican como parte del mismo incidente.
- No se contabilizan esos fallos como días consecutivos de error individual.
- Se conserva la información válida de las licitaciones.
- Las consultas restantes quedan pendientes.
- Las licitaciones con antecedentes de fallos que todavía no se consultaron permanecen pendientes, sin sumar un nuevo día de error.

Esto evita que un problema general de Mercado Público provoque que varias licitaciones pasen injustificadamente a revisión manual.

## 4.7. Intervalo entre consultas

Se establece una espera mínima de **4 segundos entre solicitudes individuales**.

Esta medida busca distribuir las solicitudes y reducir el riesgo de alcanzar los límites de uso de Mercado Público.

Reglas:

- Las consultas normales deben respetar los cuatro segundos.
- Los reintentos por errores temporales deben respetar el mismo intervalo mínimo.
- Las esperas especiales, como la correspondiente a HTTP 429, prevalecen sobre el intervalo normal.
- No se deben realizar solicitudes simultáneas que eviten el control del intervalo.
- El intervalo se aplica a las solicitudes efectivamente enviadas, incluyendo los reintentos.

La implementación debe sustituir la espera actual de tres segundos por el intervalo de cuatro segundos definido en este diseño.

## 4.8. Límite diario de solicitudes

Se establece un límite operativo interno para controlar el consumo de solicitudes a la API.

**Límite diario de diseño: 9.000 solicitudes.**

Este límite es una medida preventiva del sistema y debe poder configurarse si se confirma una cuota oficial diferente para el servicio.

### Distribución del presupuesto

| Uso | Límite |
|---|---:|
| Consultas ordinarias | 8.000 solicitudes |
| Reserva para seguimiento y cierres próximos | 1.000 solicitudes |
| Total máximo operativo | 9.000 solicitudes |

La reserva no se utiliza para procesamiento ordinario.

### Reglas de consumo

- Cada solicitud HTTP efectivamente enviada cuenta como una solicitud.
- Los reintentos también cuentan.
- Las consultas de lista diaria cuentan.
- Las consultas individuales cuentan.
- Las solicitudes fallidas también cuentan.
- Las solicitudes que no llegan a enviarse no se contabilizan.
- El contador debe mantenerse entre ejecuciones y no reiniciarse al cerrar el programa.
- El contador se reinicia según el día de operación definido para el sistema.

### Consultas ordinarias

Cuando se alcanzan las 8.000 solicitudes:

- Se detienen las consultas ordinarias.
- No se inicia una nueva búsqueda general de detalles.
- Se reserva el presupuesto restante para las licitaciones prioritarias.

### Consultas prioritarias

La reserva se utiliza exclusivamente para:

- Licitaciones con seguimiento activo.
- Licitaciones con fecha de cierre próxima.
- Licitaciones prioritarias que necesiten una actualización según las frecuencias definidas en el punto 1.

Cuando se alcanza el límite total de 9.000 solicitudes, se detienen todas las consultas, incluso las prioritarias.

Las consultas que no se alcanzaron a realizar quedan pendientes para la siguiente ejecución.

No se deben consumir solicitudes adicionales por encima del límite para completar una consulta o un ciclo de reintentos.

### Prioridad dentro del presupuesto

El orden general será:

1. Licitaciones en seguimiento activo.
2. Licitaciones con fecha de cierre dentro de las próximas 24 horas.
3. Otras licitaciones prioritarias cuya actualización corresponda según el punto 1.
4. Consultas ordinarias.

Dentro de cada grupo se deben considerar primero las licitaciones que no tengan antecedentes de fallos HTTP 500. Las que tengan esos antecedentes se consultan al final de su grupo.

Si una licitación cumple más de una condición de prioridad, se consulta una sola vez por ejecución.

## 4.9. Frecuencia de reintentos y relación con el punto 1

La regla de reintentar al día siguiente no debe aplicarse de forma general a todas las licitaciones.

Se mantiene la siguiente diferenciación:

### A. Licitaciones sin seguimiento activo

Cuando una consulta individual falla y agota sus intentos:

- Queda pendiente.
- No se vuelve a consultar durante la misma ejecución.
- Su próximo intento ordinario se programa para la siguiente ejecución diaria.
- Se conserva la información válida de la caché.

### B. Licitaciones en seguimiento activo

Las licitaciones en seguimiento deben respetar las frecuencias definidas en el punto 1.

- Si falla una consulta, queda pendiente.
- No se repite inmediatamente dentro de la misma ejecución.
- Puede reintentarse en la siguiente ejecución programada del mismo día.
- Se mantiene la frecuencia de dos o tres consultas diarias definida para su nivel de seguimiento.
- No se debe esperar obligatoriamente hasta el día siguiente si corresponde otra actualización durante la misma jornada.

### C. Licitaciones con cierre próximo

Las licitaciones cuyo cierre se encuentre dentro de las próximas 24 horas tienen prioridad de actualización.

- Si falla una consulta, puede reintentarse en la siguiente ejecución programada del mismo día.
- No se deben realizar ciclos ilimitados de reintentos.
- Se respetan los límites de intentos, el intervalo entre solicitudes y el presupuesto diario.
- Si no existe presupuesto disponible, la licitación permanece pendiente y se registra la situación.

### D. Una consulta por ejecución

Una misma licitación no debe iniciar más de un ciclo de consulta individual dentro de una ejecución.

Esto evita que los reintentos se conviertan en solicitudes repetidas sin control.

## 4.10. Tratamiento de errores HTTP específicos

| Código HTTP | Clasificación | Comportamiento |
|---|---|---|
| 400 | Error de solicitud o configuración | Registrar error. No reintentar automáticamente. Detener la ejecución para revisar los parámetros. |
| 401 | Error de autenticación | Detener inmediatamente las consultas y revisar la autenticación. |
| 403 | Error de autorización | Detener el proceso y revisar permisos o configuración. |
| 404 | Error de solicitud o recurso | Registrar como error de solicitud. No asumir que la licitación no existe. Revisar endpoint o recurso. |
| 429 | Error temporal por límite de solicitudes | Esperar 60 segundos y reintentar una vez. Si vuelve a ocurrir, detener el proceso. |
| 500 | Error temporal del servidor | Hasta tres intentos por consulta. Aplicar la detección de cinco licitaciones diferentes consecutivas. |
| 502 | Error temporal del servidor | Hasta tres intentos por consulta. Si falla, dejar pendiente. |
| 503 | Error temporal del servidor | Hasta tres intentos por consulta. Si falla, dejar pendiente. |
| 504 | Error temporal del servidor | Hasta tres intentos por consulta. Si falla, dejar pendiente. |

### Consideraciones adicionales

**HTTP 400**

No se debe repetir automáticamente una solicitud con parámetros que la API rechazó. Se debe revisar la construcción de la consulta antes de continuar con una nueva ejecución.

**HTTP 404**

Un HTTP 404 no confirma que una licitación no exista. Puede indicar que el endpoint, recurso o dirección consultada es incorrecto.

La condición No encontrada se determina exclusivamente mediante una respuesta satisfactoria y válida que confirme la ausencia de resultados.

**HTTP 429**

La espera de 60 segundos prevalece sobre el intervalo normal de cuatro segundos.

Solo se permite un reintento después de esa espera. Si vuelve a producirse HTTP 429, se detiene el proceso para evitar continuar superando los límites de solicitudes.

Si la respuesta proporciona un tiempo de espera explícito superior a 60 segundos, se debe respetar el tiempo indicado.

El intervalo de espera debe aplicarse sin perder el control del límite diario de solicitudes.

## 4.11. Fallo de la consulta de lista diaria

La consulta de lista diaria es necesaria para identificar las licitaciones que deben revisarse y detectar cambios que justifiquen nuevas consultas individuales.

Si la consulta de lista diaria falla:

- Se aplican los reintentos que correspondan según el tipo de error.
- Si se agotan los intentos o se produce un error que obliga a detener la ejecución, se termina el proceso.
- No se continúa con consultas individuales basadas en una lista que no pudo actualizarse correctamente.
- Se conserva la última lista y la información válida de la caché.
- No se interpretan los datos anteriores como una lista recién verificada.
- No se marcan licitaciones como inexistentes por no aparecer en una consulta fallida.
- Se registra el error en el historial general de la API.
- Se permite una nueva ejecución más tarde durante el mismo día, si corresponde.

La falla de la lista diaria no debe provocar que todas las licitaciones individuales acumulen un día de error.

La próxima ejecución debe volver a intentar obtener la lista diaria antes de continuar con el procesamiento normal.

## 4.12. Registro de errores y respuestas de la API

El sistema debe registrar la información necesaria para identificar y diagnosticar los errores, sin exponer credenciales.

Cuando la API entregue un cuerpo de respuesta con campos como `Codigo` y `Mensaje`, se deben registrar ambos valores.

### A. Información de cada error

Se debe conservar:

- Fecha y hora.
- Identificación de la ejecución.
- Código de licitación, cuando corresponda.
- Endpoint consultado, sin credenciales.
- Tipo de error.
- Código HTTP, cuando corresponda.
- `Codigo` entregado por la API, cuando esté disponible.
- `Mensaje` entregado por la API, cuando esté disponible.
- Cantidad de intentos realizados.
- Resultado final de la consulta.
- Motivo de detención, cuando corresponda.

### B. Historial por licitación

Debe incluir:

- Código de licitación.
- Fecha y hora del error.
- Identificación de la ejecución.
- Tipo de error.
- Código HTTP.
- `Codigo` y `Mensaje` de la API, cuando estén disponibles.
- Cantidad de intentos realizados.
- Estado actual.
- Fecha del próximo intento, cuando corresponda.
- Motivo de la recuperación, si se produjo.

### C. Historial general de la API

Debe incluir:

- Fecha y hora.
- Identificación de la ejecución.
- Tipo de error.
- Código HTTP.
- `Codigo` y `Mensaje` de la API, cuando estén disponibles.
- Cantidad de intentos.
- Motivo de detención del programa.
- Identificación de si se detectó una secuencia de errores generales del servidor.
- Cantidad de licitaciones pendientes al momento de la detención.

### D. Protección de credenciales

Nunca se deben almacenar:

- El ticket de Mercado Público.
- Parámetros de autenticación.
- URLs que contengan el ticket.
- Cabeceras con credenciales.
- Datos sensibles de configuración.

El endpoint registrado debe excluir el ticket y cualquier otro dato de autenticación.

El contenido de los mensajes debe revisarse antes de guardarse para evitar que incluya accidentalmente credenciales.

El registro de errores debe permitir diagnosticar el problema sin revelar información de acceso.

## 4.13. Límite de errores consecutivos por licitación

Se establece un máximo de tres días consecutivos con intentos fallidos para una misma licitación.

| Situación | Comportamiento |
|---|---|
| Primer día con error individual | Queda pendiente para el siguiente intento correspondiente. |
| Segundo día con error individual | Se mantiene pendiente. |
| Tercer día con error individual | Pasa a revisión manual. |

Consideraciones:

- Solo cuentan los días en que efectivamente se realiza una consulta individual y esta termina con un fallo atribuible a esa licitación.
- Los reintentos de una misma ejecución no cuentan como días diferentes.
- Si el programa no se ejecuta, ese día no cuenta.
- Si la consulta resulta satisfactoria, se restablece el contador de días consecutivos.
- Las licitaciones en revisión manual no se eliminan.
- Se conserva su información anterior y su historial de errores.
- No se realizan más reintentos automáticos mientras permanezcan en revisión manual.
- La revisión manual puede habilitarse nuevamente cuando se determine que corresponde consultar la licitación.

### Errores que no incrementan los días individuales

No deben incrementar el contador de tres días:

- Pérdida general de conexión.
- Caída general de la API.
- Secuencia de errores HTTP 500 identificada como problema general.
- Detención por HTTP 429.
- Error general de autenticación.
- Error general de configuración.
- Falla de la consulta de lista diaria.
- Detención por límite diario de solicitudes.
- Licitaciones que no alcanzaron a consultarse.

Cuando se identifica una caída general, los errores individuales que forman parte del mismo incidente deben marcarse como pertenecientes a ese incidente y excluirse del contador de días consecutivos.

Esto evita que un problema general de Mercado Público provoque que varias licitaciones pasen injustificadamente a revisión manual.

## 4.14. Recuperación de licitaciones

Cuando una licitación pendiente o en revisión manual vuelva a responder correctamente:

1. Se valida que la solicitud se haya completado satisfactoriamente.
2. Se comprueba que la respuesta tenga una estructura válida.
3. Se comprueba que el código recibido coincida con el código consultado.
4. Se valida la información según las reglas del punto 3.
5. Se actualiza la caché respetando las reglas de protección y actualización parcial.
6. Se registra que la consulta se recuperó.
7. Se restablece el contador de errores consecutivos de comunicación.
8. Se determina nuevamente el estado de validación de la licitación.

La recuperación de una consulta no significa necesariamente que todos los datos de la licitación sean válidos.

Por lo tanto:

- Si la respuesta es válida y contiene información suficiente, la licitación vuelve al procesamiento normal.
- Si la respuesta es válida, pero contiene información incompleta, se aplican los criterios del punto 3.
- Si la respuesta tiene contradicciones, estas se mantienen conforme a las reglas del punto 2.
- Si la respuesta no supera las validaciones generales, no se considera recuperada y se registra el problema correspondiente.

Una licitación no debe permanecer bloqueada por un problema de comunicación que ya fue solucionado.

La recuperación del error de consulta no elimina el historial anterior ni modifica automáticamente el seguimiento de las empresas.

## 4.15. Principios generales

- Una consulta fallida no significa que una licitación no exista.
- No realizar reintentos innecesarios ante errores que requieren corrección.
- Evitar acumular solicitudes cuando existe un problema general de conexión, autenticación o servidor.
- Priorizar la prevención de límites de solicitudes.
- Contabilizar cada solicitud HTTP efectivamente enviada, incluyendo reintentos.
- Reservar capacidad de consultas para licitaciones en seguimiento y con cierre próximo.
- Conservar la última información válida disponible.
- Mantener trazabilidad de los errores y recuperaciones.
- Diferenciar los errores individuales de los problemas generales de la API.
- No eliminar automáticamente licitaciones que hayan presentado errores.
- No confundir la detención general del proceso con un fallo individual de todas las licitaciones restantes.
- No confundir una consulta técnicamente satisfactoria con una validación completa de todos los datos.
- No interpretar HTTP 404 como confirmación de inexistencia.
- No contar reintentos de una misma licitación como fallos de licitaciones diferentes.
- No contabilizar varios intentos del mismo día como días consecutivos de error.
- No sumar fallos de una caída general al contador de tres días individuales.
- No volver a consultar una misma licitación varias veces dentro de una ejecución.
- Respetar las frecuencias de seguimiento definidas en el punto 1.
- Mantener separados el historial de errores, el historial de respuestas y la información operativa de las licitaciones.
- No almacenar tickets ni credenciales en registros de errores.

## 4.16. Pruebas

Las pruebas deben comprobar, al menos:

### Clasificación de resultados

- Consulta satisfactoria con resultados.
- Consulta satisfactoria sin resultados.
- Respuesta sin `Listado`.
- Respuesta con mensaje de error.
- Respuesta con estructura incorrecta.
- Código recibido distinto del consultado.

### Errores HTTP

- HTTP 400.
- HTTP 401.
- HTTP 403.
- HTTP 404.
- HTTP 429.
- HTTP 500.
- HTTP 502.
- HTTP 503.
- HTTP 504.

### Reintentos y conexión

- Timeout individual con un reintento.
- Tres licitaciones diferentes consecutivas con timeout y detención general.
- Conexión rechazada con un reintento y detención si persiste.
- Tres intentos totales para errores temporales del servidor.
- Espera de cuatro segundos entre solicitudes.
- Espera de 60 segundos ante HTTP 429.
- Respeto de un tiempo de espera superior indicado por la API.

### Detección de errores generales

- Cinco licitaciones diferentes nuevas con HTTP 500.
- Varias licitaciones con antecedentes de HTTP 500 que no incrementen el contador general.
- Consulta satisfactoria que restablezca la secuencia.
- Detención después de cinco fallos generales confirmados.
- Exclusión de los errores pertenecientes a una caída general del contador de tres días individuales.

### Frecuencia y prioridades

- Reintento de licitaciones ordinarias en la siguiente ejecución diaria.
- Reintento de licitaciones en seguimiento en la siguiente ejecución programada del mismo día.
- Prioridad para licitaciones con cierre dentro de las próximas 24 horas.
- Una sola ejecución de consulta individual por licitación en cada ciclo.
- Consultas prioritarias antes de las licitaciones con antecedentes de fallos HTTP 500.

### Límite diario

- Contabilización de todas las solicitudes HTTP enviadas.
- Inclusión de los reintentos en el contador.
- Detención de consultas ordinarias al llegar a 8.000 solicitudes.
- Uso exclusivo de la reserva para consultas prioritarias.
- Detención total al llegar a 9.000 solicitudes.
- Conservación del contador entre ejecuciones.
- Ausencia de incremento del contador cuando una solicitud no se envía.

### Lista diaria

- Consulta exitosa con lista válida.
- Lista vacía válida.
- Error temporal en la consulta.
- Agotamiento de intentos.
- Detención de la ejecución.
- Conservación de la caché anterior.
- Ausencia de falsos resultados de licitaciones inexistentes.
- Reintento en una ejecución posterior del mismo día.

### Historial y recuperación

- Registro de código y mensaje de la API.
- Exclusión del ticket y credenciales.
- Registro de errores individuales y generales.
- Recuperación de una licitación pendiente.
- Recuperación de una licitación en revisión manual.
- Restablecimiento de errores después de una consulta satisfactoria.
- Conservación de información anterior válida.
- Ausencia de incremento de días individuales ante una caída general.

Las pruebas deben utilizar respuestas simuladas y no depender de consultas reales a la API, salvo cuando se realicen pruebas de integración expresamente planificadas.

## 4.17. Consideraciones para la implementación

El código actual presenta diferencias respecto de este diseño que deberán corregirse:

- Actualmente utiliza una espera de tres segundos; debe cambiarse a cuatro.
- No implementa el reintento definido para errores de conexión.
- Ante HTTP 429 espera pocos segundos; debe aplicar 60 segundos y un único reintento.
- Debe incorporar el control del límite diario de solicitudes.
- Debe distinguir las licitaciones con antecedentes de fallos HTTP 500 de las nuevas.
- Debe implementar la prioridad de seguimiento y cierres próximos.
- Debe permitir reintentos en ejecuciones posteriores del mismo día para licitaciones prioritarias.
- Debe detener el procesamiento individual cuando falle la consulta de lista diaria.
- Debe registrar `Codigo` y `Mensaje` de las respuestas de error de la API.
- Debe excluir tickets y credenciales de los registros.
- Debe separar los errores individuales de los problemas generales del servicio.

La implementación debe mantener las funciones de consulta y reintento separadas de la gestión de caché, validación, contador e historial, respetando la organización modular definida para el proyecto.

**Estado del punto 4:** Diseño acordado. Pendiente implementar el control de reintentos, clasificación de errores, límite diario de solicitudes, prioridades, detención de procesos, registro histórico y recuperación de consultas.