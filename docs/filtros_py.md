# Diseño del módulo `filtros.py`

## 1. Objetivo

El módulo `filtros.py` será responsable de evaluar la compatibilidad comercial entre una licitación de Mercado Público y el perfil configurado por una empresa.

Su objetivo es identificar oportunidades que puedan ser relevantes para la empresa, considerando palabras clave, rubros, ubicación, monto y exclusiones.

La evaluación debe ser comprensible y explicar por qué una licitación fue considerada potencialmente compatible, no compatible o quedó pendiente de revisión.

## 2. Responsabilidades

El módulo tendrá las siguientes responsabilidades:

- Buscar palabras clave en la información de la licitación.
- Comparar los códigos de clasificación con los rubros seleccionados por la empresa.
- Evaluar la ubicación de la oportunidad.
- Comparar el monto cuando exista información suficiente.
- Aplicar las exclusiones configuradas en el perfil.
- Determinar el resultado de compatibilidad.
- Asignar una prioridad a las oportunidades potencialmente compatibles.
- Registrar los motivos que justifican cada resultado.

## 3. Separación de responsabilidades

| Módulo | Responsabilidad |
|---|---|
| `api.py` | Consultar Mercado Público. |
| `contador.py` | Controlar el presupuesto de solicitudes. |
| `almacenamiento.py` | Guardar y consolidar información. |
| `validacion.py` | Extraer, normalizar y validar los datos. |
| `filtros.py` | Evaluar compatibilidad comercial. |
| `consultar_licitacion.py` | Coordinar el procesamiento. |

`filtros.py` no debe consultar la API, descargar documentos, modificar los datos originales, enviar correos ni administrar el seguimiento.

La información recibida debe provenir de una licitación validada y consolidada.

## 4. Criterio general de compatibilidad

Se utilizará un sistema de coincidencias independientes.

Las palabras clave y los rubros pueden generar compatibilidad por separado.

No será obligatorio que ambos criterios coincidan.

Las restricciones se evaluarán después de identificar las coincidencias.

Esto permite detectar oportunidades relevantes aunque Mercado Público haya clasificado una licitación en un rubro diferente al esperado.

### 4.1. Resultados posibles

| Resultado | Significado |
|---|---|
| `potencialmente_compatible` | Existe una coincidencia por palabra clave o rubro y no se ha confirmado una restricción que la descarte. |
| `no_compatible` | Hay información suficiente para determinar que no cumple los criterios comerciales o una restricción confirmada falla. |
| `por_revisar` | No existe información suficiente o la coincidencia requiere revisión. |

### 4.2. Reglas de clasificación

| Situación | Resultado |
|---|---|
| Coincide una palabra o un rubro y no falla ninguna restricción | Potencialmente compatible |
| Coinciden palabras y rubros | Potencialmente compatible |
| Coincide, pero no hay comuna ni región disponible | Por revisar |
| Solo coincide una palabra marcada como dudosa | Por revisar |
| No hay texto ni códigos suficientes para evaluar | Por revisar |
| Coincide, pero una restricción falla con un dato confirmado | No compatible |
| No coincide y había texto y códigos suficientes para evaluar | No compatible |

La falta de información no debe interpretarse automáticamente como incompatibilidad.

## 5. Evaluación por palabras clave

### 5.1. Fuentes de búsqueda

La búsqueda debe considerar los siguientes campos:

- Nombre de la licitación.
- Descripción general.
- Nombre de cada producto o servicio.
- Descripción individual de cada producto o servicio.
- Categoría de cada producto o servicio.

Se deben utilizar todos los textos disponibles.

La descripción individual de cada producto es especialmente importante porque puede contener información que no aparece en el nombre general de la licitación.

### 5.2. Normalización

Antes de comparar los textos se debe:

- Ignorar diferencias entre mayúsculas y minúsculas.
- Normalizar tildes.
- Eliminar espacios sobrantes.
- Considerar correctamente los espacios y separadores.
- Evitar coincidencias parciales incorrectas.

La búsqueda debe identificar palabras o expresiones completas cuando corresponda, evitando que una palabra coincida accidentalmente con otra que solo contiene sus mismas letras.

### 5.3. Palabras dudosas

Las palabras configuradas como dudosas no deben generar automáticamente una clasificación potencialmente compatible.

Si la única coincidencia corresponde a una palabra dudosa, el resultado será `por_revisar`.

Si existen otras coincidencias válidas por palabras o rubros, estas se evaluarán normalmente.

### 5.4. Registro de coincidencias

Se debe registrar:

- Palabra encontrada.
- Campo donde apareció.
- Texto de origen.
- Si corresponde a una palabra normal o dudosa.

Esto permitirá explicar al cliente por qué recibió una oportunidad.

## 6. Evaluación por rubros

Se utilizará `rubros.json` como catálogo principal.

`BuscarRubros.json` se conservará como respaldo.

### 6.1. Selección de rubros

Una empresa podrá seleccionar múltiples rubros y subrubros en su perfil.

La comparación se realizará mediante códigos de clasificación.

### 6.2. Regla de comparación inicial

Para la primera versión se utilizarán prefijos de seis dígitos.

La comparación debe considerar los códigos disponibles en los productos o servicios de la licitación y los códigos seleccionados por la empresa.

No se utilizarán los nombres de los rubros como criterio principal de coincidencia.

### 6.3. Registro de coincidencias

Se debe conservar:

- Código encontrado en la licitación.
- Código seleccionado por la empresa.
- Prefijo que produjo la coincidencia.
- Producto o servicio asociado.

La coincidencia por rubro puede generar compatibilidad aunque ninguna palabra clave coincida.

## 7. Prioridad de las oportunidades

Las licitaciones potencialmente compatibles recibirán una prioridad explicable.

| Prioridad | Condición |
|---|---|
| Alta | Coinciden palabras clave y rubros. |
| Normal | Coincide un rubro o una palabra clave en el nombre de la licitación. |
| Baja | La palabra clave aparece solamente en descripciones u otros textos secundarios. |

La prioridad no reemplaza el resultado de compatibilidad.

Una oportunidad con prioridad baja puede seguir siendo potencialmente compatible.

Los resultados `por_revisar` y `no_compatible` no deben recibir una prioridad de oportunidad como si fueran compatibles.

Se debe conservar el detalle de las coincidencias que justifican la prioridad.

## 8. Evaluación de ubicación

### 8.1. Datos disponibles

Se utilizarán:

- Región.
- Comuna.
- Dirección de entrega, cuando esté disponible.
- Otros datos de ubicación que se incorporen posteriormente.

La ubicación del organismo comprador no debe confundirse con la ubicación confirmada de ejecución del trabajo.

### 8.2. Ubicación confirmada y estimada

Se distinguirán dos situaciones:

**Ubicación confirmada:**

Existe información que permite identificar directamente dónde se ejecutaría el trabajo.

**Ubicación estimada:**

No existe una ubicación de ejecución confirmada y se utiliza la región del organismo comprador como referencia aproximada.

Cuando se utilice la región del comprador, se debe indicar expresamente que es una estimación.

No se debe presentar como ubicación confirmada del proyecto.

### 8.3. Información incompleta

Se contemplan estos casos:

- Región y comuna disponibles.
- Región disponible y comuna ausente.
- Comuna disponible y región ausente.
- Ambas ausentes.

Si no existe región ni comuna utilizable, la evaluación geográfica queda pendiente.

Cuando existe una región estimada, se conserva esa información y se indica su origen.

### 8.4. Regiones y comunas del perfil

La empresa podrá seleccionar las regiones y comunas donde trabaja.

La evaluación debe comparar la ubicación disponible con las zonas seleccionadas.

Una oportunidad que se descarte por una ubicación estimada debe permanecer visible en una categoría separada, identificada como descarte basado en ubicación estimada.

No se debe eliminar ni perder esa oportunidad.

## 9. Evaluación del monto

El perfil de la empresa podrá definir un monto mínimo y máximo.

La comparación se realizará únicamente cuando exista un monto utilizable y una moneda compatible.

### 9.1. Monto desconocido

Si el monto no está publicado, no es estimable o no existe información suficiente:

- No se interpretará como cero.
- No se considerará automáticamente una incompatibilidad.
- No reducirá la clasificación de compatibilidad.
- Se mostrará el motivo `monto_por_verificar`.

Esto es importante porque una proporción considerable de las licitaciones puede llegar sin monto publicado.

### 9.2. Monedas

No se compararán directamente montos expresados en monedas diferentes.

La primera versión utilizará CLP como moneda de referencia del perfil.

Si una licitación está expresada en otra moneda:

- Se conservará su monto y moneda original.
- No se realizará una conversión automática.
- Se indicará `moneda_por_verificar`.
- No se descartará solamente por no poder comparar el monto.

### 9.3. Monto fuera del rango

Cuando exista un monto confirmado en CLP y esté fuera del rango configurado por la empresa, se aplicará la restricción correspondiente.

El motivo debe indicar si el monto está por debajo del mínimo o por encima del máximo.

## 10. Exclusiones

En la primera versión, las exclusiones se limitarán a información disponible en el JSON de Mercado Público.

Se consideran tres tipos:

### 10.1. Palabras excluidas

La empresa podrá configurar palabras o expresiones que permitan identificar oportunidades que no desea recibir.

Se buscarán en los textos disponibles de la licitación.

Una coincidencia debe registrar la palabra y el campo donde apareció.

### 10.2. Fecha de cierre

Se debe identificar si la fecha de cierre ya pasó.

Una licitación cuya fecha de cierre esté confirmada como vencida se considerará no compatible para nuevas postulaciones.

### 10.3. Días mínimos para postular

La empresa podrá configurar un mínimo de días disponibles antes del cierre.

Se comparará la fecha de cierre con la fecha de evaluación.

Si el tiempo disponible es inferior al mínimo configurado, se aplicará la exclusión.

El valor será configurable por empresa y no estará fijado directamente en el código.

### 10.4. Condiciones comerciales fuera de alcance

Las condiciones que requieren revisar las bases de licitación quedan fuera de esta primera versión.

Por ejemplo:

- Experiencia exigida.
- Garantías.
- Certificaciones.
- Condiciones técnicas.
- Requisitos específicos de contratación.
- Capacidad operativa.
- Condiciones de ejecución.

Estas condiciones se analizarán posteriormente mediante el módulo de lectura y análisis documental.

No se deben simular como si pudieran determinarse solamente desde el JSON.

## 11. Orden de evaluación

El proceso seguirá este orden:

1. Recibir licitación validada y consolidada.
2. Evaluar palabras clave.
3. Evaluar rubros.
4. Determinar si existe alguna coincidencia válida.
5. Evaluar ubicación.
6. Evaluar monto, cuando exista información suficiente.
7. Aplicar exclusiones.
8. Determinar el resultado de compatibilidad.
9. Asignar prioridad cuando corresponda.
10. Generar los motivos y observaciones.

Una restricción confirmada que falla puede descartar una oportunidad aunque existan coincidencias por palabras o rubros.

La falta de información no debe tratarse como una restricción fallida.

## 12. Resultado de la evaluación

El resultado debe contener, como mínimo:

- Código de licitación.
- Resultado de compatibilidad.
- Prioridad, cuando corresponda.
- Palabras coincidentes.
- Campos donde aparecieron las palabras.
- Rubros coincidentes.
- Ubicación utilizada.
- Origen de la ubicación: confirmada o estimada.
- Resultado de la evaluación geográfica.
- Monto y moneda disponibles.
- Estado de evaluación del monto.
- Exclusiones aplicadas.
- Motivos de descarte.
- Observaciones pendientes de revisión.

Los motivos deben ser claros y comprensibles para el cliente.

## 13. Límites del módulo

`filtros.py` no debe:

- Consultar Mercado Público.
- Conocer el ticket de la API.
- Modificar los datos originales.
- Consolidar información.
- Validar la estructura del JSON.
- Leer documentos PDF o anexos.
- Evaluar requisitos que solamente aparecen en las bases.
- Enviar correos.
- Aceptar o rechazar postulaciones.
- Administrar el seguimiento de oportunidades.

## 14. Pruebas

Se deben considerar pruebas para:

- Coincidencia solamente por palabra clave.
- Coincidencia solamente por rubro.
- Coincidencia por ambos criterios.
- Coincidencias en descripciones individuales.
- Coincidencias en el nombre de la licitación.
- Palabras dudosas.
- Palabras excluidas.
- Códigos coincidentes por prefijo de seis dígitos.
- Región confirmada.
- Región estimada desde el comprador.
- Comuna ausente.
- Región y comuna ausentes.
- Monto publicado dentro y fuera del rango.
- Monto no publicado.
- Moneda distinta de CLP.
- Fecha de cierre vencida.
- Días disponibles inferiores al mínimo.
- Falta de información para evaluar.

Las pruebas deben ejecutarse de forma aislada en directorios temporales cuando requieran datos persistentes.

## 15. Estado del diseño

**Diseño aprobado conceptualmente.**

La primera versión utilizará coincidencias independientes por palabras clave y rubros, restricciones posteriores y resultados explicables.

La prioridad se determinará según las coincidencias encontradas.

La ubicación obtenida desde el comprador se tratará como estimación y los descartes basados en ella permanecerán visibles por separado.

Las condiciones comerciales que requieren leer las bases quedan reservadas para una etapa posterior.