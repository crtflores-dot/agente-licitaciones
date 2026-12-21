# Diagnóstico y hoja de ruta – Agente de Licitaciones

## 1. Estado general del proyecto

El proyecto cuenta con una primera base técnica que permite conectarse a Mercado Público, recuperar información de licitaciones, procesarla y realizar comparaciones iniciales con un perfil empresarial.

Sin embargo, todavía no se encuentra en condiciones de considerarse un MVP, porque falta implementar el flujo principal que entrega valor a una empresa: identificar oportunidades relevantes, analizar sus documentos y presentar información útil para decidir si conviene participar.

El objetivo de la siguiente etapa será transformar la base técnica existente en una solución funcional que pueda probarse con una empresa real.

## 2. Funcionalidades pendientes

### 2.1. Mejorar la obtención y almacenamiento de datos

- Revisar el funcionamiento de la caché de licitaciones.
- Definir cuándo se deben actualizar los registros almacenados.
- Evitar consultas innecesarias a la API.
- Validar la estructura de los datos recuperados desde archivos JSON.
- Evitar que registros duplicados ingresen al procesamiento.
- Revisar la gestión de errores y solicitudes fallidas.
- Definir qué ocurre cuando una licitación cambia de estado o modifica sus fechas.

### 2.2. Completar el sistema de filtrado

Actualmente se realiza una comparación mediante palabras clave, pero es necesario ampliar los criterios.

Se propone incorporar:

- Rubro de la empresa.
- Productos y servicios ofrecidos.
- Palabras clave y sinónimos.
- Categorías de productos y servicios.
- Región y comuna de ejecución.
- Presupuesto mínimo y máximo.
- Estado de la licitación.
- Fecha de cierre y tiempo disponible para preparar una oferta.

También se debe mejorar la clasificación de resultados.

Se proponen tres categorías iniciales:

- **Compatible:** existen coincidencias claras con las actividades de la empresa.
- **Revisar:** podría ser relevante, pero necesita un análisis adicional.
- **No compatible:** no presenta relación suficiente con el perfil empresarial.

Es importante evitar que una coincidencia de palabras sea interpretada automáticamente como una oportunidad válida.

### 2.3. Crear perfiles empresariales configurables

El perfil no debe depender de una variable escrita directamente en el código.

Se necesita definir una estructura que permita registrar información de cada empresa:

- Nombre de la empresa.
- Rubros y actividades.
- Productos y servicios.
- Palabras clave y sinónimos.
- Regiones y comunas de interés.
- Presupuesto mínimo y máximo.
- Experiencia acreditable.
- Certificaciones disponibles.
- Capacidad de producción o prestación de servicios.
- Personal, equipos y otros recursos relevantes.

La información debe almacenarse de manera que pueda recuperarse y modificarse sin alterar el código del programa.

Para el primer MVP se puede trabajar con una sola empresa piloto, pero la estructura debería permitir incorporar otras posteriormente.

### 2.4. Incorporar la descarga y el análisis de documentos

Esta es una de las funcionalidades centrales que todavía falta desarrollar.

El agente debe poder acceder a los documentos asociados a una licitación, descargar los archivos disponibles y extraer su contenido.

Se deberá evaluar el tratamiento de:

- PDF con texto seleccionable.
- PDF escaneados que requieren OCR.
- Documentos extensos.
- Anexos administrativos.
- Bases técnicas.
- Formularios y declaraciones juradas.

Una vez extraído el contenido, se deberá identificar:

- Requisitos obligatorios.
- Documentos exigidos para ofertar.
- Requisitos técnicos.
- Experiencia requerida.
- Certificaciones.
- Garantías.
- Plazos de ejecución.
- Lugar de ejecución.
- Presupuesto disponible.
- Causales de inadmisibilidad.
- Criterios de evaluación y sus ponderaciones.

No se debe confundir un requisito obligatorio con un criterio que solamente entrega puntaje.

### 2.5. Comparar los requisitos con el perfil empresarial

Una vez identificados los requisitos de la licitación, el agente debe compararlos con la información de la empresa.

Se propone utilizar tres estados:

- **Cumple:** existe información suficiente para respaldar que la empresa satisface el requisito.
- **No cumple:** existe información suficiente para identificar una incompatibilidad.
- **Por verificar:** no hay antecedentes suficientes para determinar si cumple.

Cada evaluación debe estar respaldada por evidencia del documento de origen, indicando el archivo, página o fragmento correspondiente cuando sea posible.

El agente no debe garantizar que una oferta será admisible ni que será adjudicada.

### 2.6. Generar informes de oportunidades

El resultado del análisis debe poder entregarse de forma clara y útil.

Se propone generar un informe PDF breve que contenga:

1. Identificación de la licitación.
2. Organismo comprador.
3. Descripción del servicio o producto.
4. Ubicación de ejecución.
5. Presupuesto estimado.
6. Fecha y hora de cierre.
7. Requisitos obligatorios.
8. Documentos que se deben presentar.
9. Comparación con el perfil empresarial.
10. Requisitos que no cumple o que debe verificar.
11. Criterios de evaluación relevantes.
12. Referencias a los documentos y páginas revisadas.

El informe debe distinguir claramente entre información confirmada, información pendiente y posibles incompatibilidades.

### 2.7. Incorporar un sistema de alertas

Una vez que el filtrado y el análisis estén funcionando, se deberá implementar un mecanismo de notificación.

La primera versión podría utilizar correo electrónico.

El flujo propuesto es:

- El sistema identifica una licitación potencialmente compatible.
- Genera una alerta breve.
- La empresa puede revisar la oportunidad.
- Si desea conocer más, solicita el informe detallado.

También será necesario evitar el envío repetido de alertas para una misma licitación.

## 3. Aspectos que no debemos pasar por alto

### Calidad de la información

La información entregada por la API puede estar incompleta, cambiar o no contener todos los antecedentes necesarios para evaluar una licitación.

Se debe conservar la procedencia de los datos y evitar completar información mediante suposiciones.

### Actualización de licitaciones

Una oportunidad puede cambiar sus fechas, estado, documentos o condiciones.

El sistema debe contemplar la actualización de los datos y la detección de cambios relevantes.

### Documentos difíciles de procesar

No todos los documentos tendrán texto seleccionable. Algunos pueden ser escaneados, contener tablas o presentar información distribuida en varios anexos.

Se debe contemplar el tratamiento de estos casos y permitir identificar cuando un documento no pudo analizarse correctamente.

### Costos de inteligencia artificial

Analizar todas las licitaciones y todos sus documentos mediante IA podría generar costos innecesarios.

Se recomienda utilizar un proceso por etapas:

1. Filtrado inicial mediante reglas tradicionales.
2. Selección de oportunidades potencialmente relevantes.
3. Descarga y extracción de documentos.
4. Análisis mediante IA solamente cuando corresponda.
5. Almacenamiento de resultados para evitar análisis repetidos.

### Seguridad y privacidad

Se deberán proteger las credenciales de acceso, los datos de las empresas y los documentos que se almacenen.

También se debe evitar registrar información sensible en archivos de depuración o mensajes de error.

### Trazabilidad

El sistema debe permitir entender por qué una licitación fue clasificada como compatible o descartada.

Las decisiones importantes deben poder relacionarse con los datos y documentos que las respaldan.

## 4. Propuesta de alcance del MVP

El primer MVP no necesita resolver todos los problemas ni incorporar una plataforma compleja.

Se propone limitarlo a:

- Una empresa piloto.
- Mercado Público como fuente inicial.
- Un perfil empresarial configurable.
- Consulta y almacenamiento de licitaciones.
- Filtrado inicial por rubro, productos, ubicación y presupuesto.
- Identificación de oportunidades que requieren revisión.
- Descarga y extracción de documentos de las oportunidades seleccionadas.
- Identificación de requisitos relevantes.
- Comparación de requisitos con el perfil de la empresa.
- Generación de un informe PDF.
- Envío de alertas por correo electrónico.

La primera prueba debe realizarse con una empresa real y oportunidades que puedan revisarse manualmente para comparar los resultados del agente.

## 5. Etapas propuestas de desarrollo

### Etapa 1: Consolidación de la base actual

- Revisar las funciones existentes.
- Corregir inconsistencias.
- Mejorar la caché.
- Definir la estructura de los datos.
- Separar consulta, procesamiento y filtrado.

### Etapa 2: Perfiles empresariales

- Definir la estructura del perfil.
- Permitir almacenar y recuperar perfiles.
- Incorporar criterios de filtrado configurables.
- Probar el filtrado con oportunidades reales.

### Etapa 3: Análisis documental

- Obtener los enlaces de documentos.
- Descargar archivos.
- Extraer texto.
- Identificar requisitos y fechas.
- Incorporar referencias a la evidencia.

### Etapa 4: Evaluación de compatibilidad

- Comparar los requisitos con el perfil.
- Clasificar cada requisito.
- Detectar incompatibilidades.
- Identificar información pendiente.
- Generar un resultado general de la oportunidad.

### Etapa 5: Entrega de resultados

- Diseñar el formato del informe.
- Generar PDF.
- Incorporar envío de alertas.
- Evitar notificaciones duplicadas.

### Etapa 6: Validación del MVP

- Probar con una empresa piloto.
- Comparar los resultados con una revisión humana.
- Registrar oportunidades relevantes detectadas y oportunidades omitidas.
- Medir el tiempo ahorrado.
- Identificar errores y falsos positivos.
- Recoger opiniones del usuario.
- Ajustar el sistema antes de incorporar más empresas.

## 6. Criterios para considerar el MVP funcional

El MVP debería cumplir, como mínimo, con estas condiciones:

- Permitir configurar el perfil de una empresa sin modificar el código.
- Recuperar licitaciones desde Mercado Público.
- Identificar oportunidades potencialmente relevantes.
- No descartar automáticamente oportunidades con información incompleta.
- Analizar los documentos de las oportunidades seleccionadas.
- Identificar requisitos obligatorios y criterios puntuables por separado.
- Comparar los requisitos con la información de la empresa.
- Respaldar las conclusiones con evidencia.
- Generar un informe comprensible.
- Evitar alertas duplicadas.
- Poder demostrar su utilidad mediante una prueba con una empresa real.

También se deberán definir métricas de validación, como la proporción de oportunidades relevantes detectadas, la cantidad de oportunidades irrelevantes enviadas y el tiempo que la empresa ahorra en su revisión.

## 7. Funcionalidades que pueden quedar fuera de la primera versión

Para evitar ampliar demasiado el proyecto, se propone dejar para etapas posteriores:

- Integración con otros portales de licitaciones.
- Aplicación web completa.
- Panel de administración multiempresa.
- Integración con WhatsApp.
- Chat conversacional para consultar licitaciones.
- Postulación automática.
- Automatización de la preparación de ofertas.
- Análisis avanzado de competencia y probabilidades de adjudicación.
- Suscripciones y cobros automáticos.

## 8. Objetivo final de la siguiente etapa

Transformar la base técnica actual en un prototipo capaz de acompañar a una empresa desde la identificación de una oportunidad hasta la comprensión de sus requisitos principales.

El objetivo no es reemplazar la revisión profesional de una licitación, sino reducir el tiempo dedicado a buscar oportunidades, descartar aquellas que no corresponden al negocio e identificar tempranamente requisitos que podrían impedir la participación.