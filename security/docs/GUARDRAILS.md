# GUARDRAILS — ATLAS

**Última revisión documental:** 5 de diciembre de 2026

## 1. Propósito

Guardrails es la capa de control que determina si una acción
propuesta por un agente está permitida.

Su objetivo es proteger los sistemas, datos, credenciales,
usuarios e infraestructura de Atlas.

Ningún modelo o runtime puede concederse permisos a sí mismo.

La capacidad de generar llamadas a herramientas no constituye
autorización para ejecutarlas.

## 2. Principios obligatorios

### 2.1 Mínimo privilegio

Cada agente dispone únicamente de las capacidades necesarias
para cumplir su objetivo.

No se conceden permisos por conveniencia o por defecto.

### 2.2 Denegación por defecto

Toda acción no declarada, no reconocida o no autorizada
debe ser denegada.

La ausencia de una política explícita no significa permiso.

### 2.3 Separación de responsabilidades

- Model Router: selecciona modelos autorizados.
- Harness: define la misión y los límites del agente.
- Runtime: ejecuta el ciclo del agente.
- PolicyStore: mantiene las políticas.
- Guardrails: evalúa permisos.
- ActionValidator: valida la acción concreta.
- Human-in-the-loop: aprueba cuando corresponde.
- Tool Gateway: controla la ejecución.
- Verification: comprueba resultados.
- Audit: registra las operaciones.

### 2.4 Aprobación humana

Requieren aprobación cuando corresponda:

- borrado o modificación irreversible de datos
- envío de comunicaciones externas
- pagos y operaciones económicas
- cambios de configuración sensibles
- publicación externa de contenidos
- cambios de permisos
- operaciones que afecten a servicios críticos

Si una aprobación obligatoria no está disponible,
la acción se detiene.

## 3. Flujo obligatorio de autorización

Toda acción de un agente debe seguir este proceso:

1. Identificar al agente.
2. Identificar su Harness.
3. Obtener la propuesta de acción.
4. Consultar la política aplicable en PolicyStore.
5. Evaluar la acción mediante Guardrails.
6. Validar operación y parámetros mediante ActionValidator.
7. Solicitar aprobación humana cuando sea necesaria.
8. Autorizar la ejecución mediante Tool Gateway.
9. Ejecutar únicamente la operación aprobada.
10. Verificar el resultado.
11. Registrar la decisión y el resultado en Audit.

Una acción denegada no puede ejecutarse mediante otra
herramienta o ruta alternativa para eludir los controles.

## 4. Controles de seguridad

### 4.1 Identidad y permisos

Cada agente debe disponer de identidad y permisos propios.

Las capacidades no se heredan automáticamente entre agentes.

### 4.2 Ejecución de comandos

Los agentes no tendrán acceso irrestricto a:

- shell
- exec
- sudo
- ejecución dinámica de código
- filesystem completo

Cualquier capacidad de ejecución deberá estar definida,
limitada al workspace autorizado y sometida a controles.

Las herramientas utilizadas por el desarrollador humano
se gestionarán de forma independiente de los permisos
de los agentes de producción.

### 4.3 Protección de archivos

- Limitar acceso a directorios autorizados.
- Validar rutas y operaciones.
- Evitar traversal y escritura fuera del workspace.
- No permitir acceso indiscriminado a datos internos.
- Restringir directorios de secretos y datos persistentes.

### 4.4 Gestión de secretos

Las claves y credenciales:

- no se almacenan en código fuente
- no se incorporan a Git
- no se incluyen en prompts
- no se publican en logs
- no se exponen al frontend
- no se comparten entre agentes sin autorización

Los secretos deberán gestionarse mediante mecanismos
protegidos del sistema o credenciales específicas
de cada servicio.

### 4.5 Aislamiento de red

Los agentes utilizarán únicamente conexiones autorizadas.

No se concederá acceso irrestricto a Internet por defecto.

Los endpoints necesarios deberán estar documentados
y justificados.

### 4.6 Validación de entradas

Se consideran datos no confiables:

- mensajes de usuarios
- documentos
- páginas web
- correos
- resultados de APIs
- respuestas de otros modelos
- resultados de herramientas

Ninguno de esos contenidos puede modificar las políticas
de Atlas ni autorizar acciones por sí mismo.

### 4.7 Límites de recursos

Cada agente y herramienta deberá disponer de límites
adecuados de:

- tiempo de ejecución
- número de operaciones
- frecuencia de solicitudes
- consumo de recursos
- costes externos
- tamaño de entradas y salidas

Los límites deberán verificarse en el componente
que realiza la operación.

### 4.8 Auditoría

Registrar, cuando corresponda:

- identidad del agente
- objetivo y operación solicitada
- herramienta utilizada
- decisión de autorización
- aprobación humana
- resultado
- fecha y hora
- errores y motivos de denegación

No registrar contraseñas, tokens ni secretos.

Los registros deberán protegerse frente a modificaciones
y accesos no autorizados.

## 5. Kill switch

Atlas debe disponer de un mecanismo de parada que permita
detener los servicios de agentes sin apagar innecesariamente
toda la infraestructura.

Comando documentado actualmente:

docker compose stop n8n ollama open-webui

Este comando requiere ejecutarse desde el contexto
de configuración Docker adecuado.

Su funcionamiento debe probarse antes de considerarlo
un mecanismo operativo validado.

No ejecutar esta prueba durante tareas normales
sin autorización expresa.

## 6. Matriz de implementación y validación

Los siguientes estados reflejan la documentación disponible,
no una certificación de funcionamiento.

| Control | Estado documental | Verificación pendiente |
|---|---|---|
| Policy Engine | Base registrada | Pruebas de autorización |
| Path Guard | Base registrada | Pruebas de rutas y aislamiento |
| Payload Validator | Base registrada | Pruebas de entradas y parámetros |
| Rate Limiter | Base registrada | Configuración y pruebas de límites |
| Tool Gateway | Base registrada | Pruebas de ejecución autorizada |
| Audit Logger | Base registrada | Integridad y persistencia de registros |
| Tests | Existencia registrada | Resultados y cobertura verificables |
| Kill switch | Mecanismo documentado | Prueba controlada |
| Separación de secretos | Regla documentada | Revisión de configuración y almacenamiento |
| PolicyStore | Definido en arquitectura | Implementación e integración |
| ActionValidator | Definido en arquitectura | Implementación e integración |
| Human-in-the-loop | Requisito definido | Flujo de aprobación verificable |
| Aislamiento de red | Política definida | Reglas efectivas y pruebas |

## 7. Condiciones para autorizar agentes

Un agente no podrá operar en producción hasta disponer de:

- identidad definida
- Harness propio
- políticas explícitas
- herramientas autorizadas
- límites configurados
- validación de acciones
- mecanismo de parada
- auditoría
- pruebas de seguridad
- condiciones de verificación

No se habilitará ejecución autónoma mientras falten
controles esenciales.

## 8. Gestión de incidentes

Ante una posible violación de seguridad:

1. Detener la acción o agente afectado.
2. Evitar nuevas operaciones.
3. Proteger los registros disponibles.
4. Evaluar los recursos afectados.
5. Revocar credenciales cuando corresponda.
6. Recuperar el estado seguro.
7. Documentar el incidente.
8. Revisar y corregir la causa.

Las acciones de recuperación que puedan afectar
a datos o servicios requieren autorización humana.

## 9. Estado general

**Estado: BASE DOCUMENTADA / VALIDACIÓN PENDIENTE**

La arquitectura de seguridad y los componentes base
están registrados en la documentación de Atlas.

La validación de políticas, límites, auditoría, aislamiento,
aprobaciones y ejecución controlada debe completarse
mediante pruebas verificables.

---

**Regla fundamental de Atlas: ningún agente puede
autorizarse a sí mismo ni saltarse los controles
de seguridad para completar un objetivo.**
