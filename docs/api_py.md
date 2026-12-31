# Diseño del módulo `api.py`

**Estado:** Diseño cerrado  
**Etapa:** Modularización – Punto 5

## 1. Responsabilidad principal

El módulo `api.py` se encarga de comunicarse con la API de Mercado Público y gestionar las solicitudes HTTP, incluyendo autenticación, reintentos, pausas y errores de comunicación.

Tendrá dos tipos de consulta:

- **Consulta general:** obtiene la lista diaria de licitaciones.
- **Consulta individual:** obtiene el detalle de una licitación mediante su código.

Ambas utilizarán las mismas reglas de comunicación.

## 2. Responsabilidades

| Función | Responsabilidad |
|---|---|
| Consultar lista diaria | Solicitar licitaciones por fecha. |
| Consultar detalle | Solicitar una licitación por código. |
| Gestionar reintentos | Aplicar las reglas del punto 4. |
| Controlar solicitudes | Consultar `contador.py` antes de cada intento. |
| Aplicar pausas | Respetar los 4 segundos entre solicitudes. |
| Procesar respuesta HTTP | Obtener el contenido JSON sin validar comercialmente sus datos. |
| Informar errores | Devolver resultados estructurados. |
| Proteger credenciales | Utilizar el ticket sin exponerlo. |

## 3. Reglas de errores

Se mantienen las reglas aprobadas en el punto 4:

| Error | Comportamiento |
|---|---|
| Timeout | Intento inicial y un reintento. |
| Conexión | Intento inicial y un reintento; si se confirma una pérdida general, detener. |
| HTTP 401/403 | Detener inmediatamente. |
| HTTP 400 | No reintentar; detener para revisar parámetros. |
| HTTP 404 | Informar error de recurso, nunca como licitación no encontrada. |
| HTTP 429 | Esperar 60 segundos o el `Retry-After` mayor y reintentar una vez. |
| HTTP 500/502/503/504 | Hasta 3 intentos totales. |
| JSON inválido | Informar `json_invalido`. |
| Error dentro de respuesta HTTP exitosa | Informar `error_api` cuando corresponda. |
| Límite diario alcanzado | No enviar la solicitud. |

Los umbrales de tres timeouts y cinco errores 500 consecutivos entre licitaciones distintas los controla el coordinador, no `api.py`.

### 3.1 Errores dentro de respuestas exitosas

Una respuesta HTTP 200 no garantiza que la consulta haya sido correcta.

Si la API entrega un `Mensaje` y no incluye el `Listado` esperado, `api.py` debe informar `error_api` cuando corresponda.

Debe conservar los campos `Codigo` y `Mensaje` de la API.

También intentará recuperar `Codigo` y `Mensaje` cuando el servidor responda con un error HTTP y entregue esos datos.

La interpretación de la estructura y el contenido de la respuesta corresponde a `validacion.py`.

## 4. Comunicación con otros módulos

### `consultar_licitacion.py`

Coordina las consultas y controla los fallos consecutivos entre licitaciones distintas.

### `api.py`

Ejecuta las solicitudes, aplica reintentos y devuelve resultados estructurados.

### `contador.py`

- Autoriza cada intento antes de enviarlo.
- Registra cada solicitud HTTP efectivamente enviada.
- Incluye los reintentos en el conteo.

### `validacion.py`

Recibe los datos JSON y determina si la respuesta tiene la estructura y el contenido esperados.

También determina si una licitación no fue encontrada. `api.py` nunca debe clasificarla directamente como no encontrada.

### `almacenamiento.py`

No recibe ni administra directamente las solicitudes HTTP. Su trabajo comienza con los datos que deben conservarse.

## 5. Estructura de respuesta

Todas las consultas devuelven una estructura uniforme.

Ejemplo de respuesta exitosa:

```python
{
    "resultado": "exito",
    "tipo_error": None,
    "codigo_http": 200,
    "codigo_api": None,
    "mensaje_api": None,
    "datos": {},
    "intentos": 1,
    "detener": False,
    "consulta": {"codigo": "2080-413-LP26"},
    "fecha_hora": "2026-12-30T00:25:00",
    "mensaje": None
}
```

Ejemplo de error:

```python
{
    "resultado": "error",
    "tipo_error": "servidor",
    "codigo_http": 500,
    "codigo_api": None,
    "mensaje_api": None,
    "datos": None,
    "intentos": 3,
    "detener": False,
    "consulta": {"codigo": "2080-413-LP26"},
    "fecha_hora": "2026-12-30T00:25:00",
    "mensaje": "Falló después de 3 intentos"
}
```

### 5.1 Tipos de error permitidos

Los valores de `tipo_error` serán fijos:

```python
[
    "timeout",
    "conexion",
    "autenticacion",
    "solicitud",
    "limite_429",
    "limite_diario",
    "servidor",
    "json_invalido",
    "error_api"
]
```

### 5.2 Campo `detener`

Indica si corresponde interrumpir toda la ejecución.

- `True`: cuando `api.py` identifica una condición que obliga a detener inmediatamente el proceso.
- `False`: cuando el error debe ser informado al coordinador para que evalúe si corresponde detenerse.

Por ejemplo, agotar los tres intentos de una consulta por error 500 no significa detener automáticamente toda la ejecución. El coordinador contabiliza los fallos entre licitaciones distintas y aplica el umbral establecido.

## 6. Seguridad y trazabilidad

- `api.py` es el único módulo que conoce y utiliza el ticket de Mercado Público.
- El ticket nunca debe aparecer en mensajes, registros o resultados.
- Ningún mensaje debe incluir la URL completa si contiene información sensible.
- Cada respuesta debe registrar la consulta realizada y su fecha y hora.
- Se deben conservar los códigos y mensajes de error entregados por la API cuando estén disponibles.

## 7. Límites del módulo

`api.py` no debe:

- Validar los siete campos importantes de una licitación.
- Determinar compatibilidad comercial.
- Filtrar palabras clave o rubros.
- Combinar información nueva con la caché.
- Guardar historial de licitaciones.
- Controlar los umbrales de errores entre distintas licitaciones.
- Exponer el ticket o URLs completas que puedan contenerlo.
- Determinar si una licitación no existe.

## 8. Principio de diseño

`api.py` debe concentrarse exclusivamente en la comunicación con Mercado Público.

Su función es realizar solicitudes de forma controlada, segura y trazable, gestionar los errores de comunicación y entregar respuestas estructuradas a los módulos responsables de las siguientes etapas.

La validación, almacenamiento, clasificación comercial y coordinación general permanecen separados para evitar responsabilidades duplicadas.

---

**Estado del módulo:** Diseño terminado y aprobado.  
**Implementación:** Pendiente de la etapa de desarrollo.