# ATLAS — ARCHITECTURE

## 1. Propósito

Atlas es la capa central de gobierno y control de los modelos,
agentes, herramientas y aplicaciones.

Su arquitectura debe permitir sustituir modelos y runtimes
sin perder el control de permisos, políticas y acciones.

## 2. Arquitectura de control

Flujo de referencia:

USER / APPLICATION
        |
        v
ATLAS CONTROL PLANE
        |
        v
MODEL ROUTER
        |
        v
AGENT HARNESS
        |
        v
AGENT RUNTIME
        |
        v
ACTION PROPOSAL
        |
        v
POLICYSTORE + GUARDRAILS
        |
        v
ACTION VALIDATOR
        |
        v
HUMAN-IN-THE-LOOP
(WHEN REQUIRED)
        |
        v
TOOL GATEWAY
        |
        v
AUTHORIZED TOOLS
        |
        v
VERIFICATION
        |
        v
AUDIT

El flujo es conceptual. Las comprobaciones de seguridad y
autorización deben aplicarse antes de ejecutar cualquier acción.

## 3. Componentes y responsabilidades

### Atlas Control Plane

Gobierna la infraestructura y establece las reglas comunes
de funcionamiento.

### Model Router

Selecciona proveedores y modelos autorizados, por ejemplo:

- Ollama
- DeepSeek
- OpenAI
- Otros proveedores aprobados

Un proveedor no obtiene permisos por disponer de capacidades
de tool calling.

### Agent Harness

Define el contrato de cada agente:

- identidad
- objetivo
- contexto
- memoria autorizada
- herramientas permitidas
- permisos
- límites
- aprobaciones
- verificación
- condiciones de parada
- auditoría

Cada agente dispone de su propio Harness.

### Agent Runtime

Ejecuta el ciclo de razonamiento y planificación del agente.

Puede generar propuestas de acciones, pero no puede saltarse
las comprobaciones de Atlas ni ejecutar herramientas fuera
del mecanismo autorizado.

### PolicyStore

Almacena las políticas de autorización y las reglas aplicables
a identidades, acciones, recursos y herramientas.

### Guardrails

Evalúa las acciones propuestas conforme a las políticas.

Principios:

- default-deny
- mínimo privilegio
- permisos explícitos
- límites de recursos
- aislamiento
- aprobaciones cuando correspondan

### ActionValidator

Comprueba la acción concreta antes de autorizar su ejecución:

- identidad del agente
- herramienta solicitada
- operación
- parámetros
- recursos afectados
- permisos y límites
- condiciones de seguridad

### Human-in-the-loop

Solicita aprobación humana para operaciones sensibles,
externas o irreversibles.

La ausencia de aprobación requerida implica detener la acción.

### Tool Gateway

Es la única puerta de acceso de los agentes a las herramientas
controladas por Atlas.

No concede permisos por sí mismo. Solo ejecuta acciones
previamente autorizadas y validadas.

### Verification

Comprueba que el resultado cumple el objetivo y las condiciones
de aceptación.

### Audit

Registra las propuestas, decisiones de autorización,
aprobaciones, ejecuciones y resultados.

## 4. Modelo de control de agentes

Atlas utilizará agentes especializados:

- Researcher
- Coder
- Analyst
- Fact Checker
- Security Reviewer
- Document Agent
- Content Agent

Cada agente tendrá:

- identidad propia
- Harness independiente
- permisos explícitos
- herramientas autorizadas
- límites de ejecución
- condiciones de parada
- mecanismos de verificación
- registros de auditoría

Las capacidades no se heredan automáticamente entre agentes.

## 5. Principio de mínimo privilegio

Cada agente recibe únicamente las capacidades necesarias
para cumplir su objetivo.

Por defecto no dispone de:

- shell
- sudo
- acceso a secretos
- filesystem irrestricto
- red irrestricta
- herramientas no declaradas

Toda capacidad debe ser explícita y verificable.

## 6. Tratamiento de propuestas y acciones

Las respuestas de modelos, documentos externos, resultados web
y entradas de usuarios se consideran datos no confiables.

Una propuesta de acción nunca constituye una autorización.

Toda ejecución debe pasar por:

1. Identificación del agente.
2. Consulta de políticas.
3. Evaluación de Guardrails.
4. Validación de ActionValidator.
5. Aprobación humana cuando sea necesaria.
6. Ejecución mediante Tool Gateway.
7. Verificación y auditoría.

Si una comprobación falla, la acción se deniega.

## 7. Ciclo de ejecución

OBJECTIVE
    |
    v
PLAN
    |
    v
ACTION PROPOSAL
    |
    v
POLICY CHECK
    |
    v
VALIDATION
    |
    +---- DENY ----> STOP / AUDIT
    |
    v
APPROVAL (WHEN REQUIRED)
    |
    v
TOOL EXECUTION
    |
    v
RESULT
    |
    v
VERIFICATION
    |
    +---- FAIL ----> REVIEW / CORRECT
    |
    v
AUDIT
    |
    v
NEXT STEP OR FINISH

## 8. Regla arquitectónica

Ningún modelo, agente o Agent Runtime podrá saltarse los
controles de Atlas.

- Atlas gobierna.
- Model Router selecciona modelos.
- Harness dirige.
- Runtime ejecuta el ciclo del agente.
- Guardrails autorizan o deniegan.
- ActionValidator valida acciones.
- Human-in-the-loop aprueba cuando corresponde.
- Tool Gateway controla la ejecución.
- Verification comprueba.
- Audit registra.

## 9. Estado

Este documento define la arquitectura objetivo de Atlas.

La presencia de un componente en esta arquitectura no significa
que su implementación esté terminada.

El estado real de cada componente debe verificarse en el
Roadmap y en las pruebas correspondientes.
