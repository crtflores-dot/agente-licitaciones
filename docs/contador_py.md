# Diseño del módulo `contador.py`

**Estado:** Diseño cerrado y aprobado  
**Etapa:** Modularización – Punto 5

## 1. Responsabilidad principal

El módulo `contador.py` se encarga de administrar el presupuesto diario de solicitudes a Mercado Público.

Su objetivo es controlar el consumo, autorizar cada intento HTTP y evitar que el programa supere el límite interno de solicitudes establecido.

El límite diario será de **9.000 solicitudes**, distribuido en dos presupuestos:

- 8.000 solicitudes ordinarias.
- 1.000 solicitudes de reserva para consultas prioritarias.

Este límite corresponde a una decisión interna del proyecto, no a una afirmación sobre la cuota oficial de Mercado Público.

## 2. Distribución del presupuesto

| Tipo de presupuesto | Capacidad | Uso |
|---|---:|---|
| Ordinario | 8.000 | Consultas ordinarias y prioritarias. |
| Reserva | 1.000 | Consultas prioritarias cuando se agota el presupuesto ordinario. |
| **Total** | **9.000** | Límite diario interno. |

### 2.1 Clasificación de las consultas

El coordinador (`consultar_licitacion.py`) determina la prioridad de cada consulta.

Los tipos permitidos serán:

- `ordinaria`
- `prioritaria`

`api.py` recibe esa clasificación y se la entrega a `contador.py`.

El contador no decide qué licitaciones son prioritarias.

### 2.2 Reglas de consumo

- Las consultas ordinarias solo utilizan el presupuesto ordinario.
- Las consultas prioritarias utilizan primero el presupuesto ordinario.
- Cuando se agotan las 8.000 solicitudes ordinarias, las prioritarias pueden utilizar la reserva.
- La consulta de la lista diaria se considera prioritaria.
- Las solicitudes prioritarias no pueden superar las 9.000 solicitudes totales.
- Las consultas ordinarias no pueden utilizar la reserva, aunque todavía quede presupuesto disponible en ella.

## 3. Registro de solicitudes

La autorización y el registro del consumo se realizarán en una sola operación.

Esto evita que una solicitud sea autorizada sin quedar registrada en el contador.

### 3.1 Secuencia de funcionamiento

1. `api.py` necesita enviar una solicitud HTTP.
2. Consulta a `contador.py` si puede realizar el intento, indicando su tipo: `ordinaria` o `prioritaria`.
3. `contador.py` comprueba el presupuesto disponible.
4. Si existe presupuesto, registra el consumo y devuelve la autorización.
5. `api.py` recibe la autorización y envía la solicitud HTTP.
6. Después informa a `contador.py` si el intento terminó exitosamente o falló.

Si no existe presupuesto disponible, el contador rechaza la solicitud y `api.py` no debe enviarla.

### 3.2 Registro antes del envío

El consumo se registra inmediatamente antes de enviar la solicitud HTTP.

Esto permite evitar que una interrupción inesperada del programa provoque que una solicitud enviada quede fuera del conteo.

Si el programa se interrumpe después de registrar el consumo, pero antes de enviar la solicitud, igualmente se contabiliza.

Se adopta este comportamiento conservador para evitar superar el límite diario.

### 3.3 Resultado de los intentos

Cada solicitud autorizada debe tener un resultado registrado:

- Exitosa.
- Fallida.
- Pendiente de resultado.

Por lo tanto, no se debe exigir que las solicitudes contabilizadas coincidan únicamente con la suma de las exitosas y fallidas.

La relación será:

`solicitudes = exitosas + fallidas + pendientes de resultado`

Los intentos pendientes deben mantenerse identificables para no perder trazabilidad ante interrupciones.

## 4. Persistencia del contador

El contador debe conservar su información entre ejecuciones del programa.

### 4.1 Archivo de almacenamiento

Se utilizará un archivo persistente para guardar el consumo diario y sus resultados.

El archivo debe permitir identificar:

- Fecha del registro.
- Solicitudes ordinarias consumidas.
- Solicitudes de reserva consumidas.
- Solicitudes exitosas.
- Solicitudes fallidas.
- Solicitudes pendientes de resultado.

### 4.2 Integridad del archivo

El archivo se actualizará mediante un procedimiento de reemplazo seguro para evitar que una interrupción durante la escritura deje el contador parcialmente guardado.

Se aplicarán las siguientes reglas:

- Si el archivo no existe durante el primer uso, el contador comienza en cero.
- Si cambia el día, comienza un nuevo conteo.
- Si el archivo está dañado o tiene una estructura inválida, el programa debe detenerse y avisar.
- Nunca se debe reiniciar silenciosamente un contador dañado.
- No se debe autorizar una solicitud cuando no sea posible comprobar de forma confiable el presupuesto disponible.

## 5. Fecha y hora

El período diario se determina utilizando la zona horaria de Chile:

`America/Santiago`

El cambio de día debe respetar esa zona horaria, incluyendo los cambios de horario de verano e invierno.

La fecha utilizada para el contador debe corresponder al día chileno y no a la fecha UTC del servidor o del equipo.

## 6. Operaciones del módulo

El módulo tendrá dos operaciones principales.

| Operación | Funcionamiento |
|---|---|
| Autorizar y registrar (`tipo`) | Comprueba el presupuesto, registra el consumo y devuelve la autorización o el rechazo. |
| Registrar resultado | Anota si el intento autorizado terminó exitosamente o falló. |

### 6.1 Autorizar y registrar

Recibe el tipo de consulta:

- `ordinaria`
- `prioritaria`

Si existe presupuesto disponible:

- Registra el consumo.
- Identifica si se descontó del presupuesto ordinario o de la reserva.
- Devuelve la autorización.

Si no existe presupuesto:

- Rechaza la solicitud.
- No registra un consumo adicional.
- Informa que se alcanzó el límite correspondiente.

### 6.2 Registrar resultado

Recibe el resultado de un intento previamente autorizado y actualiza su estado:

- Exitosa.
- Fallida.

Si el programa se interrumpe antes de registrar el resultado, el intento permanece pendiente.

## 7. Comunicación con otros módulos

### `consultar_licitacion.py`

- Determina la prioridad de las consultas.
- Indica si cada consulta es ordinaria o prioritaria.
- Controla los umbrales de errores consecutivos entre licitaciones distintas.

### `api.py`

- Consulta al contador antes de cada intento HTTP.
- Entrega el tipo de consulta.
- No envía solicitudes si el contador rechaza la autorización.
- Informa el resultado de cada intento autorizado.
- Vuelve a solicitar autorización antes de cada reintento.

### `contador.py`

Administra el presupuesto, autoriza solicitudes y conserva el registro de consumo y resultados.

El contador no necesita conocer los códigos de las licitaciones ni el ticket de Mercado Público.

## 8. Límites del módulo

`contador.py` no debe:

- Decidir qué licitaciones son prioritarias.
- Realizar solicitudes HTTP.
- Conocer ni utilizar el ticket de Mercado Público.
- Gestionar reintentos.
- Aplicar pausas entre solicitudes.
- Validar información de licitaciones.
- Determinar compatibilidad comercial.
- Decidir cuándo detener toda la ejecución por errores de API.

## 9. Principios de diseño

1. Ninguna solicitud se envía sin autorización previa.
2. Cada intento HTTP autorizado consume presupuesto, incluidos los reintentos.
3. La autorización y el registro del consumo son una sola operación.
4. Ante una interrupción, el consumo registrado nunca se elimina automáticamente.
5. Un contador dañado no se reinicia silenciosamente.
6. Las consultas prioritarias tienen acceso a la reserva, pero las ordinarias no.
7. El día se determina según la hora de Chile.
8. El presupuesto nunca puede superar las 9.000 solicitudes diarias.

---

**Estado del módulo:** Diseño terminado y aprobado.  
**Implementación:** Pendiente de la etapa de desarrollo.