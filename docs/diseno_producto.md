# Diseño del producto – Agente de Licitaciones

## 1. Objetivo general del producto

El Agente de Licitaciones busca ayudar a pequeñas y medianas empresas (PYMES) a identificar oportunidades de negocio en Mercado Público que sean compatibles con sus actividades, capacidades, experiencia y condiciones comerciales.

El objetivo principal es reducir el tiempo que las empresas dedican a buscar licitaciones, revisar oportunidades irrelevantes y leer documentos extensos para determinar si pueden participar.

El sistema debe realizar una evaluación previa y entregar oportunidades que tengan sentido para cada empresa, indicando tanto las coincidencias como los requisitos que todavía necesitan verificarse.

El producto no busca reemplazar Mercado Público ni realizar automáticamente las postulaciones.

---

## 2. Perfil empresarial configurable

### Decisión 2.1: El perfil debe ser reutilizable para distintas empresas

La estructura del perfil debe servir para empresas de rubros completamente diferentes.

Por ejemplo:
- Una empresa dedicada a la fabricación de muebles.
- Una empresa dedicada a servicios informáticos.
- Una empresa dedicada a mantención de instalaciones.

No se debe construir la estructura del perfil pensando exclusivamente en una empresa particular.

Se debe diferenciar entre:
- **Estructura común:** campos y categorías que cualquier empresa puede completar.
- **Información específica:** valores que cada empresa registra según sus actividades y características.

### Decisión 2.2: Rubros y subrubros

Una empresa puede desarrollar varios rubros y subrubros.

Se utilizarán inicialmente los rubros que ofrece Mercado Público como referencia para construir el catálogo de selección.

La empresa podrá seleccionar aquellos que representen sus actividades.

La selección definitiva del catálogo y su correspondencia con la información de las licitaciones todavía debe estudiarse.

### Decisión 2.3: Capacidades y experiencia deben estar separadas

El perfil debe diferenciar dos conceptos:

**Capacidades:**
- Trabajos que la empresa puede realizar.
- Servicios que puede ofrecer.
- Productos que puede fabricar o suministrar.
- Instalaciones, mantenciones u otras actividades que puede ejecutar.

**Experiencia:**
- Trabajos que la empresa ha realizado anteriormente.
- Proyectos que puede acreditar.
- Experiencia demostrable mediante contratos, certificados u otros antecedentes.

Una empresa puede tener la capacidad de realizar un trabajo sin contar necesariamente con experiencia acreditable en ese tipo de actividad.

El sistema no debe considerar ambos conceptos como equivalentes.

### Decisión 2.4: Ubicación geográfica

La empresa podrá seleccionar regiones y comunas específicas donde está dispuesta o tiene capacidad para ejecutar trabajos.

La comparación geográfica debe considerar el lugar donde se realizará el trabajo o se entregarán los productos.

No se debe utilizar automáticamente la ubicación física del organismo comprador como si fuera el lugar de ejecución de la licitación.

Si el lugar de ejecución no se puede identificar con la información disponible, deberá quedar pendiente de revisión.

### Decisión 2.5: Monto mínimo y máximo

Cada empresa podrá establecer un monto mínimo y un monto máximo general para las licitaciones que está dispuesta a abordar.

Estos valores representan el monto de la licitación, no los costos internos de ejecución de la empresa.

El sistema utilizará este rango como filtro inicial.

### Decisión 2.6: Exclusiones empresariales

El perfil tendrá una lista única de exclusiones.

La empresa podrá establecer condiciones que no desea aceptar en una licitación.

Ejemplos:
- No participar en determinadas regiones.
- Evitar licitaciones con poco tiempo para preparar una oferta.
- No participar en obras civiles.
- Evitar visitas obligatorias a terreno.
- No aceptar determinados plazos de ejecución.
- No participar cuando se exige una garantía de seriedad.

Las exclusiones se configurarán mediante controles y valores predefinidos, evitando depender de texto libre.

Cada condición deberá utilizar el tipo de dato que corresponda:
- Valores numéricos.
- Selecciones de catálogos.
- Opciones sí/no.

No todas las exclusiones pueden tratarse como un mismo tipo de dato.

También se debe distinguir entre:
- Tiempo disponible para preparar la oferta antes del cierre.
- Plazo de ejecución del trabajo una vez adjudicada la licitación.

### Decisión 2.7: Tratamiento de exclusiones

En la primera etapa, si una licitación incumple una condición que la empresa configuró como excluyente, el sistema deberá descartarla automáticamente.

Ejemplo:

Si una empresa establece que necesita al menos 10 días para preparar una oferta y una licitación tiene solamente 7 días disponibles, esta oportunidad se descarta.

A futuro se podría incorporar mayor flexibilidad para que algunas condiciones puedan tratarse como advertencias en lugar de exclusiones absolutas.

### Decisión 2.8: Selección de rubros y subrubros

Se utilizará el clasificador de Mercado Público como referencia para construir el catálogo de actividades empresariales.

El clasificador presenta las categorías de manera jerárquica y permite navegar por sus distintos niveles. La selección dentro del clasificador se realiza de una opción a la vez.

Sin embargo, la página de selección de rubros permite incorporar varios rubros a una misma empresa.

Por lo tanto, el Agente de Licitaciones deberá permitir que cada empresa seleccione múltiples rubros y subrubros dentro de su perfil.

La navegación del catálogo y la selección final de actividades serán conceptos distintos:
- **Navegación:** explorar las categorías y sus niveles.
- **Selección:** agregar varias actividades al perfil empresarial.

La estructura definitiva del catálogo y los niveles que se utilizarán todavía deben contrastarse con los datos de la API de Mercado Público.

---

## 3. Filtros iniciales de licitaciones

El sistema realizará una primera evaluación utilizando la información disponible en Mercado Público.

Entre los criterios iniciales estarán:

- Rubros y actividades relacionadas con la empresa.
- Monto mínimo y máximo.
- Ubicación geográfica de ejecución o entrega.
- Tiempo disponible para preparar la oferta.
- Estado de la licitación.
- Fechas relevantes.

El propósito es reducir la cantidad de oportunidades que necesitan un análisis documental más profundo.

Las condiciones excluyentes configuradas por la empresa deben aplicarse en esta etapa cuando sea posible comprobarlas con información confiable.

No se debe descartar una licitación por un dato que simplemente no está disponible.

---

## 4. Análisis de bases y anexos mediante IA

Las licitaciones que superen el filtro inicial pasarán a una segunda etapa de análisis documental.

El sistema deberá revisar las bases de licitación y sus anexos para identificar información que no necesariamente aparece en los datos generales de Mercado Público.

Entre los aspectos que deberá analizar se encuentran:

- Requisitos técnicos.
- Requisitos administrativos.
- Experiencia exigida.
- Certificaciones.
- Garantías.
- Documentos que debe presentar la empresa.
- Plazos.
- Lugar de ejecución.
- Presupuesto y condiciones económicas.
- Visitas obligatorias.
- Criterios de evaluación.
- Condiciones que podrían impedir la participación.

También deberá distinguir entre:

- Requisitos obligatorios.
- Criterios que entregan puntaje.
- Documentos requeridos al momento de presentar la oferta.
- Documentos o condiciones exigidos antes de iniciar los trabajos.

No se debe tratar un criterio puntuable como si fuera necesariamente un requisito excluyente.

---

## 5. Evaluación de compatibilidad

### Decisión 5.1: No descartar automáticamente información desconocida

Si una licitación coincide con el perfil de la empresa, pero existe un requisito importante que no se puede confirmar, podrá continuar hacia la etapa de notificación.

Ejemplo:

Una licitación exige experiencia acreditable en fabricación de mobiliario. El perfil de la empresa no contiene suficiente información para confirmar si cumple.

El sistema no debe asumir que cumple ni concluir automáticamente que no cumple.

Debe identificar el requisito como pendiente de verificación.

### Decisión 5.2: Diferenciar cumplimiento e información pendiente

El análisis deberá distinguir claramente:

- **Cumple:** existe evidencia suficiente para confirmar que la empresa satisface el requisito.
- **No cumple:** existe evidencia de que la empresa no satisface el requisito.
- **Pendiente de verificación:** no existe información suficiente para determinar si cumple.

La ausencia de evidencia de cumplimiento no significa necesariamente incumplimiento.

### Decisión 5.3: Evidencia documental

Las conclusiones del análisis deberán estar respaldadas por información de las bases o anexos cuando corresponda.

El sistema deberá indicar de dónde obtuvo la información, por ejemplo, mediante referencias a páginas o fragmentos del documento.

Cuando no exista evidencia suficiente, deberá indicarlo expresamente.

El informe será una evaluación preliminar y no garantizará la admisibilidad ni la adjudicación de la licitación.

---

## 6. Tratamiento de ubicación desconocida

### Decisión 6.1: No descartar automáticamente

Si una licitación cumple con los demás criterios, pero no es posible identificar el lugar de ejecución o entrega, podrá enviarse a la empresa.

El sistema deberá incorporar una advertencia visible:

**"Revisar ubicación".**

La finalidad es no perder oportunidades potencialmente válidas por falta de información geográfica.

La ubicación deberá quedar identificada como pendiente de revisión, sin asumir que coincide con las comunas seleccionadas por la empresa.

---

## 7. Flujo de funcionamiento del producto

El flujo general acordado es el siguiente:

### Etapa 1: Registro del perfil empresarial

La empresa registra sus rubros, capacidades, experiencia, ubicación, montos y exclusiones.

### Etapa 2: Consulta de Mercado Público

El sistema consulta las licitaciones disponibles y obtiene la información general.

### Etapa 3: Filtro inicial

Se descartan las oportunidades que incumplen condiciones excluyentes comprobables y se seleccionan aquellas que tienen relación con el perfil empresarial.

### Etapa 4: Análisis documental

La IA revisa las bases y anexos de las licitaciones que superaron el filtro inicial.

### Etapa 5: Evaluación de compatibilidad

El sistema compara los requisitos de cada licitación con la información del perfil empresarial.

Identifica:
- Requisitos que cumple.
- Requisitos que no cumple.
- Requisitos pendientes de verificación.
- Advertencias y riesgos.

### Etapa 6: Notificación por correo

La empresa recibe un correo cuando se identifica una oportunidad que merece su atención.

El correo debe presentar información breve y útil para decidir si desea recibir el análisis completo.

### Etapa 7: Aceptación del informe

Desde el correo, la empresa podrá seleccionar una opción para recibir el informe completo.

Esta acción significa aceptar recibir el análisis detallado, no aceptar la licitación ni comprometerse a postular.

### Etapa 8: Entrega del informe PDF

El sistema entrega un documento con el análisis completo de la oportunidad.

---

## 8. Sistema de notificaciones por correo

### Decisión 8.1: El correo será el principal medio de comunicación inicial

La empresa no debería tener que ingresar constantemente a una plataforma para buscar oportunidades.

El sistema debe detectar oportunidades y notificar a la empresa por correo electrónico.

### Decisión 8.2: El correo debe ser breve

La notificación inicial no debe contener todo el análisis documental.

Debe presentar información suficiente para reconocer la oportunidad.

Por ejemplo:
- Nombre de la licitación.
- Código de Mercado Público.
- Organismo comprador.
- Monto estimado, cuando esté disponible.
- Fecha de cierre.
- Coincidencias principales.
- Advertencias relevantes.
- Opción para recibir el informe completo.

### Decisión 8.3: La empresa decide si recibe el informe completo

La notificación debe incluir una opción similar a:

**"Recibir informe completo".**

Al seleccionar esta opción, la empresa solicita la entrega del PDF con el análisis detallado.

El sistema debe evitar confundir esta acción con una postulación o aceptación comercial de la licitación.

---

## 9. Informe completo en PDF

El informe PDF será uno de los principales productos entregados por el sistema.

Su objetivo es que la empresa pueda comprender rápidamente:

- De qué trata la licitación.
- Por qué fue seleccionada.
- En qué requisitos coincide con su perfil.
- Qué requisitos no cumple.
- Qué requisitos debe verificar.
- Qué documentos necesita preparar.
- Qué acciones debe realizar para postular.
- Qué riesgos o condiciones importantes debe considerar.

El informe debe ser claro, ordenado y práctico.

No debe limitarse a resumir las bases: debe transformar la información documental en una evaluación útil para tomar decisiones.

La estructura definitiva del PDF todavía está pendiente de diseño.

---

## 10. Principios generales del producto

El desarrollo deberá respetar los siguientes principios:

1. No inventar información que no esté disponible en Mercado Público o en los documentos.
2. No asumir que una empresa cumple un requisito sin evidencia.
3. No confundir información desconocida con incumplimiento.
4. No descartar oportunidades solamente porque un dato importante no está disponible.
5. Diferenciar requisitos obligatorios de criterios puntuables.
6. Considerar el lugar real de ejecución o entrega, no solamente la ubicación del organismo comprador.
7. Evitar enviar oportunidades que incumplen condiciones que la empresa configuró como excluyentes.
8. Priorizar la utilidad y pertinencia de las oportunidades por sobre la cantidad de notificaciones.
9. Entregar información que permita a la empresa tomar una decisión, sin prometer admisibilidad ni adjudicación.
10. Reducir el trabajo de investigación que actualmente debe realizar la empresa.

---

## 11. Decisiones pendientes

Los siguientes aspectos todavía deben definirse:

- Catálogo definitivo de rubros y subrubros de Mercado Público.
- Campos exactos del perfil empresarial.
- Forma de registrar y acreditar experiencia.
- Estructura definitiva de las exclusiones y sus valores.
- Reglas de compatibilidad y clasificación de oportunidades.
- Estructura y contenido del correo de notificación.
- Diseño y secciones del informe PDF.
- Funcionamiento técnico de la aceptación y entrega del PDF.
- Almacenamiento definitivo de perfiles empresariales.
- Validación con empresas reales y evaluación de disposición de pago.

---

## 12. Estado actual del diseño

Se encuentra definida la orientación general del producto, la estructura conceptual del perfil empresarial, los filtros iniciales, el tratamiento de información desconocida y el flujo de notificación por correo.

Todavía no se ha cerrado el diseño detallado del informe PDF ni todas las reglas de evaluación.

**Próximo paso acordado:** diseñar el contenido y la estructura del informe PDF completo, considerando como referencia los informes de análisis que se han trabajado para Build.it.

Las decisiones de este documento deben considerarse la base actual del diseño del Agente de Licitaciones. Si se modifica alguna de ellas, se debe actualizar este registro para mantener una única referencia del funcionamiento esperado del producto.


### Observación sobre el clasificador de Mercado Público

Durante la exploración de la página de selección de rubros se identificó que:

- El primer selector presenta categorías generales.
- El segundo selector presenta actividades más específicas.
- Al seleccionar una actividad, pueden aparecer una o varias rutas de clasificación en la parte inferior.

Ejemplo comprobado:

**Selección:**
- Categoría general: Tecnología, información y comunicaciones (TIC).
- Actividad: Servicio de diseño y desarrollo de software.

**Rutas mostradas:**
1. Servicios profesionales, administrativos y consultorías de gestión empresarial → Servicios de recursos humanos → Contratación de personal.
2. Servicios basados en ingeniería, ciencias sociales y tecnología de la información → Servicios informáticos → Ingeniería en computación e informática.

Esta observación debe investigarse antes de utilizar las rutas inferiores como equivalencias directas de las actividades empresariales.

No se debe asumir que existe una relación única entre cada actividad seleccionable y una clasificación inferior.

### Observación adicional: múltiples rutas de clasificación

Al continuar explorando las actividades de Mercado Público, se encontraron nuevas rutas asociadas a una selección de servicios TIC.

Entre las rutas observadas aparecen:

- Servicios de construcción y mantenimiento → Servicios de atención, mantenimiento y reparaciones de edificios → Servicios eléctricos.
- Servicios basados en ingeniería, ciencias sociales y tecnología de la información → Servicios informáticos → Administración de sistemas.
- Servicios basados en ingeniería, ciencias sociales y tecnología de la información → Servicios informáticos → Mantenimiento y soporte de software.
- Servicios básicos y de información pública → Telecomunicaciones → Telefonía local y de larga distancia.

Esto refuerza la necesidad de investigar cómo Mercado Público relaciona las actividades seleccionables con las clasificaciones inferiores.

No se deben considerar todas las rutas devueltas como actividades equivalentes ni incorporarlas automáticamente al perfil empresarial.

Al seleccionar «Servicio de soporte y mantención» dentro de TIC, Mercado Público muestra cuatro rutas de clasificación. Algunas parecen relacionadas con soporte informático, mientras que otras corresponden a servicios eléctricos y telefonía. Se debe investigar qué relación existe entre la actividad seleccionada y las rutas devueltas antes de utilizarlas como criterio de filtrado.

### Observación: relación entre actividades empresariales y categorías de licitación

Se realizó una prueba seleccionando la actividad «Servicio de soporte y mantención» en Mercado Público.

La plataforma mostró cuatro rutas de clasificación:

| Categoría | Código |
|---|---:|
| Administración de sistemas | 81111800 |
| Mantenimiento y soporte de software | 81112200 |
| Servicios eléctricos | 72102200 |
| Telefonía local y de larga distancia | 83111500 |

Se consultaron licitaciones reales mediante la API de Mercado Público para comprobar sus categorías y códigos de producto.

**Resultados preliminares:**

- Administración de sistemas y mantenimiento y soporte de software presentan relación con servicios informáticos.
- Servicios eléctricos y telefonía corresponden a actividades aparentemente distintas del soporte informático.
- Una categoría puede contener diferentes códigos de producto.
- Una licitación puede incluir productos pertenecientes a distintas categorías.

**Decisión de diseño pendiente de validación:**

No se utilizarán automáticamente todas las rutas devueltas por Mercado Público como equivalencias de una actividad empresarial.

Se deberá construir y validar una relación entre las actividades que selecciona la empresa y las categorías utilizadas en las licitaciones.

El análisis de clasificación deberá considerar los productos individuales de cada licitación, sin asumir que todos pertenecen a una misma categoría.

**Limitación:** las pruebas realizadas permiten comprobar las categorías de las licitaciones consultadas, pero todavía no explican por qué Mercado Público asocia las cuatro rutas a la actividad seleccionada.


## Estado actualizado del desarrollo

Al 29 de diciembre de 2026, el proyecto cuenta con una base técnica funcional para consultar licitaciones de Mercado Público, recuperar sus detalles, procesar información y realizar una primera clasificación mediante palabras clave y códigos de productos.

### Componentes implementados

- Conexión con la API de Mercado Público mediante ticket de acceso.
- Consulta de licitaciones por fecha y código.
- Registro diario de solicitudes exitosas y fallidas.
- Reintentos ante determinados errores HTTP.
- Extracción de información general de las licitaciones.
- Obtención y almacenamiento de detalles en archivos JSON.
- Implementación inicial de caché para evitar descargas repetidas.
- Filtrado experimental mediante palabras clave y prefijos de códigos de productos.
- Creación de un catálogo local de rubros con 1.795 códigos únicos.
- Implementación de funciones para buscar rubros por código, prefijo y nombre.
- Validación estructural y pruebas del módulo de catálogo.

### Problemas y aspectos pendientes identificados

- Definir una estrategia de actualización de los registros almacenados en caché.
- Validar completamente los datos recuperados desde archivos JSON.
- Incorporar deduplicación explícita de licitaciones.
- Revisar la gestión de registros que no pudieron descargarse.
- Separar la ubicación del organismo comprador del lugar de ejecución.
- Ampliar los filtros de monto para contemplar rangos y datos desconocidos.
- Integrar el catálogo de rubros con el sistema de clasificación.
- Mejorar las reglas de clasificación para evitar depender exclusivamente de coincidencias de palabras.
- Incorporar el tratamiento de palabras de revisión en la clasificación.

### Etapa actual

El proyecto se encuentra en la **Etapa 1: Consolidación de la base actual**.

La etapa 2 tiene un primer componente preparatorio implementado: el catálogo local de rubros. Sin embargo, todavía no se ha desarrollado el perfil empresarial configurable.

Las etapas de análisis documental, evaluación de requisitos, generación de informes y notificaciones todavía no se han implementado.

### Próximo objetivo

Completar la consolidación de la obtención, almacenamiento y procesamiento de licitaciones antes de integrar el catálogo de rubros con las reglas de clasificación y comenzar el diseño técnico del perfil empresarial.


### Actualización y reevaluación de licitaciones