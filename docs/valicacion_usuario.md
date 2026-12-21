# Validación de usuarios – Agente de Licitaciones

## 1. Antecedentes

Como parte del desarrollo del proyecto Agente de Licitaciones, se realizó una primera validación con una persona que participa en procesos de licitación mediante su emprendimiento Build.it, dedicado al rubro del mobiliario.

El objetivo de esta conversación fue identificar problemas reales durante la búsqueda y evaluación de licitaciones, conocer las necesidades de una empresa proveedora y evaluar el interés en una posible solución.

## 2. Problemas identificados

A partir de las respuestas del entrevistado, se identificaron los siguientes problemas:

- **Filtrado de oportunidades:** existe una gran cantidad de licitaciones que no corresponden al rubro de la empresa.
- **Revisión documental:** es necesario abrir y revisar documentos extensos para determinar si una oportunidad es relevante.
- **Información distribuida:** los requisitos importantes pueden encontrarse repartidos entre bases administrativas, técnicas y anexos.
- **Detección tardía de requisitos excluyentes:** algunas condiciones que impiden participar se descubren después de haber invertido tiempo en revisar la licitación.
- **Limitación de recursos:** al tratarse de un equipo pequeño, el tiempo dedicado a revisar licitaciones se resta a otras actividades del negocio.

## 3. Necesidades identificadas

El entrevistado manifestó interés en contar con una herramienta que permita:

1. Filtrar licitaciones según el rubro y los servicios de la empresa.
2. Buscar oportunidades según comuna o región.
3. Analizar las bases administrativas, técnicas y sus anexos.
4. Identificar garantías, experiencia, certificaciones, plazos, montos y zonas de ejecución.
5. Detectar requisitos excluyentes antes de realizar una revisión completa.
6. Recibir alertas sobre oportunidades relevantes.
7. Obtener un informe breve, idealmente de una página, con los datos principales y una evaluación preliminar de compatibilidad.

## 4. Interés comercial

El entrevistado manifestó que consideraría pagar por un servicio de estas características, siempre que:

- Le permita ahorrar tiempo.
- Encuentre oportunidades relacionadas con su negocio.
- Pueda probar el servicio antes de contratarlo.

También mencionó dos posibles modalidades comerciales:

- Suscripción mensual accesible para pequeñas y medianas empresas.
- Pago individual por informe.

Estas alternativas quedan pendientes de validación. No se ha definido un modelo comercial.

## 5. Implicancias para el desarrollo

Esta primera validación permite orientar el proyecto hacia un asistente de evaluación de oportunidades, no solamente hacia un buscador de licitaciones.

Se identifican las siguientes funcionalidades como prioritarias para investigar y desarrollar:

- Configuración del perfil comercial de cada empresa.
- Filtrado de oportunidades por rubro y ubicación.
- Análisis conjunto de bases administrativas, técnicas y anexos.
- Identificación de requisitos obligatorios y criterios de evaluación.
- Comparación de requisitos con las capacidades de la empresa.
- Identificación de documentación necesaria para presentar una oferta.
- Generación de alertas e informes resumidos.

## 6. Primer caso de prueba potencial: Build.it

Build.it es un emprendimiento relacionado con el rubro del mobiliario.

En la conversación se mencionaron las siguientes áreas de interés:

- Cocinas.
- Muebles.
- Terminaciones.
- Mantención de inmuebles.

También se manifestó interés en filtrar oportunidades por comuna y región.

Se propone solicitar autorización para utilizar información comercial general de Build.it como perfil de prueba del sistema.

La información específica sobre experiencia, capacidad de producción, personal, certificaciones, garantías y cobertura geográfica queda pendiente de recopilar.

## 7. Decisiones y criterios de diseño

A partir de esta validación se establecen los siguientes criterios preliminares:

- El sistema debe priorizar la detección temprana de requisitos excluyentes.
- Los documentos de una licitación deben analizarse conjuntamente cuando sea necesario.
- El resultado de la evaluación debe estar relacionado con el perfil de cada empresa.
- El sistema debe distinguir entre requisitos obligatorios y criterios que solamente afectan el puntaje.
- La IA debe respaldar sus evaluaciones con información extraída de los documentos.
- Cuando falte información, debe indicar que el requisito está pendiente de verificación.
- La evaluación será preliminar y no garantizará la admisibilidad ni la adjudicación.

## 8. Pendientes de validación

- Obtener autorización para utilizar Build.it como caso de prueba.
- Recopilar información general del perfil comercial.
- Identificar otros posibles usuarios para validar el problema.
- Comprobar si el sistema logra encontrar oportunidades relevantes.
- Medir cuánto tiempo puede ahorrar el análisis automatizado.
- Evaluar si los informes generados son útiles para tomar decisiones.

## 9. Estado de la validación

Primera conversación realizada.

El entrevistado manifestó una necesidad concreta, interés en utilizar una solución y disposición inicial a pagar si demuestra utilidad.

Esta conversación constituye una primera evidencia de validación del problema, pero todavía no demuestra la viabilidad comercial del producto.