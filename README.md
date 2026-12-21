# Agente de Licitaciones

## Descripción

Agente de Licitaciones es un proyecto desarrollado en Python que busca facilitar a las empresas la identificación y evaluación de oportunidades de negocio publicadas en Mercado Público.

El sistema busca utilizar inteligencia artificial para analizar las bases administrativas, técnicas y anexos de cada licitación, identificar sus requisitos y compararlos con el perfil de cada empresa.

Su propósito es ayudar a los proveedores a determinar si una oportunidad es de su interés, qué condiciones deben cumplir y qué documentación necesitan preparar para participar.

## Problema que busca resolver

La revisión de licitaciones puede requerir bastante tiempo debido a la extensión de sus documentos, la cantidad de requisitos y la necesidad de verificar si una empresa cuenta con las condiciones necesarias para participar.

El proyecto busca reducir ese esfuerzo mediante la extracción, organización y evaluación de información relevante.

## Objetivo general

Desarrollar un sistema que permita identificar oportunidades de licitación, analizar sus documentos y evaluar preliminarmente su compatibilidad con el perfil comercial y las capacidades de una empresa.

## Funcionalidades proyectadas

- Consulta de licitaciones publicadas en Mercado Público.
- Aplicación de filtros según las características de cada empresa.
- Análisis de bases administrativas, técnicas y anexos.
- Identificación de requisitos obligatorios y criterios de evaluación.
- Comparación de requisitos con el perfil de la empresa.
- Identificación de documentación necesaria para participar.
- Generación de informes con los resultados del análisis.
- Envío de alertas sobre posibles oportunidades.

## Tecnologías

- Python.
- API de Mercado Público.
- Inteligencia artificial.
- Git y GitHub.

## Estructura del proyecto

```text
agente-licitaciones/
├── docs/
├── src/
├── tests/
├── .venv/
├── .gitignore
├── .env
├── requirements.txt
└── README.md
```

## Configuración del entorno

### 1. Clonar el repositorio

```bash
git clone URL_DEL_REPOSITORIO
cd agente-licitaciones
```

### 2. Crear un entorno virtual

```bash
py -m venv .venv
```

### 3. Activar el entorno virtual

En Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

### 5. Configurar las credenciales

Crear un archivo `.env` en la raíz del proyecto con la siguiente variable:

```env
MERCADOPUBLICO_TICKET=TU_TICKET_DE_ACCESO
```

No compartir ni subir este archivo al repositorio.

## Estado del proyecto

Proyecto en etapa inicial de desarrollo.

Actualmente se está preparando el entorno de trabajo y la integración con la API de Mercado Público. Las funcionalidades de análisis documental, evaluación de requisitos y generación de informes se encuentran en etapa de diseño.
