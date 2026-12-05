# ATLAS

## 1. Propósito

Atlas es una infraestructura local de inteligencia artificial
orientada a construir sistemas seguros, escalables, verificables
y especializados.

Su objetivo no es simplemente ejecutar modelos.

Atlas proporciona una arquitectura controlada en la que modelos,
agentes, herramientas, memoria y aplicaciones pueden operar bajo
políticas explícitas.

Atlas actúa como capa de gobierno y control de los proyectos que
utilizan sus capacidades.

## 2. Principio fundamental

Atlas debe construir:

> Agentes dirigidos, limitados, verificables, auditables
> y especializados.

La capacidad de un modelo para generar llamadas a herramientas
no constituye autorización para ejecutarlas.

## 3. Principios de funcionamiento

1. Mínimo privilegio.
2. Denegación por defecto.
3. Separación de responsabilidades.
4. Modelos y proveedores sustituibles.
5. Validación de acciones antes de ejecutarlas.
6. Aprobación humana cuando corresponda.
7. Verificación y auditoría.
8. Secretos protegidos y separados del código.
9. Proyectos independientes y aislados.
10. Cambios controlados y reversibles.

## 4. Arquitectura de control

La arquitectura de referencia de Atlas comprende:

- Atlas Control Plane.
- Model Router.
- Agent Harness.
- Agent Runtime.
- PolicyStore.
- Guardrails.
- ActionValidator.
- Human-in-the-loop.
- Tool Gateway.
- Verification.
- Audit.

Flujo conceptual:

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
HUMAN APPROVAL (WHEN REQUIRED)
        |
        v
TOOL GATEWAY
        |
        v
AUTHORIZED TOOLS
        |
        v
VERIFICATION + AUDIT

Este flujo representa la arquitectura objetivo.
La existencia de un componente en el diseño no significa
que su implementación esté terminada.

## 5. Separación de responsabilidades

### Model Router

Selecciona modelos y proveedores autorizados.

### Harness

Dirige al agente y define:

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

### Agent Runtime

Ejecuta el ciclo de razonamiento y planificación.
No puede saltarse las políticas ni ejecutar herramientas
fuera de los mecanismos autorizados.

### Guardrails

Evalúa si una acción está permitida.

### PolicyStore

Mantiene las políticas de autorización.

### ActionValidator

Valida la identidad, herramienta, operación, parámetros,
recursos afectados y límites de cada acción.

### Tool Gateway

Controla el acceso y la ejecución de herramientas autorizadas.

### Verification

Comprueba que los resultados cumplen el objetivo.

### Audit

Registra propuestas, autorizaciones, aprobaciones,
ejecuciones y resultados.

## 6. Agentes especializados

Atlas utilizará agentes especializados en lugar de conceder
capacidades universales a un único agente.

Agentes previstos:

- Researcher
- Coder
- Analyst
- Fact Checker
- Security Reviewer
- Document Agent
- Content Agent

Cada agente tendrá su propio Harness y sus propios permisos.

Las capacidades no se heredan automáticamente entre agentes.

## 7. Seguridad

Los agentes no deben obtener automáticamente:

- shell
- sudo
- acceso a secretos
- acceso irrestricto a red
- acceso irrestricto al sistema de archivos
- herramientas no declaradas

Toda capacidad debe ser explícita y verificable.

Las entradas procedentes de modelos, usuarios, documentos
y servicios externos se consideran datos no confiables.

Las acciones sensibles o irreversibles requieren aprobación
humana cuando así lo establezcan las políticas.

## 8. Infraestructura y servicios

Atlas utiliza actualmente un entorno Ubuntu 24.04.4 LTS
sobre WSL2 en el MS-01.

La infraestructura de contenedores incluye:

- Docker Engine
- Docker Compose
- Open WebUI
- Ollama
- PostgreSQL
- Redis
- n8n

Los estados y versiones observados se mantienen en:

`infrastructure/docs/INFRASTRUCTURE-REGISTRY.md`

Los estados deben volver a comprobarse antes de realizar
modificaciones o despliegues.

La aceleración GPU no se considera validada hasta superar
una prueba funcional específica.

## 9. Estado de desarrollo

### Infraestructura e interfaz

Base operativa. Ollama y Open WebUI están disponibles
mediante Docker.

### Guardrails

Existe una base implementada y documentada.

Quedan verificaciones pendientes sobre políticas individuales,
rate limits, auditoría y kill switch.

No se considera cerrada la validación completa.

### Harness Foundation

En construcción.

### Context / Documents

En desarrollo dentro de la infraestructura de contexto.

### Memory

Pendiente de implementación y validación.

### Controlled Tools

Pendiente de completar la ejecución controlada mediante
Tool Gateway.

### Agent Runtime

Pendiente de evaluación e integración subordinada
a Harness y Guardrails.

### Model Router

Arquitectura prevista. La selección y el enrutamiento
formal de modelos deben implementarse y probarse.

### Aplicaciones

Existen diferentes líneas de proyecto independientes,
gestionadas desde el directorio projects.

## 10. Organización de proyectos

Cada producto tendrá:

- repositorio Git independiente
- repositorio propio en GitHub
- documentación específica
- instrucciones y Skills propias
- dependencias independientes
- pruebas y despliegue propios

Atlas proporciona la infraestructura y los controles comunes,
sin mezclar el código de los productos con su repositorio central.

## 11. Documentación principal

- Arquitectura: `docs/ARCHITECTURE.md`
- Roadmap: `docs/ROADMAP.md`
- Agentes: `docs/AGENTS.md`
- Infraestructura: `infrastructure/docs/INFRASTRUCTURE-REGISTRY.md`
- Seguridad: `security/docs/GUARDRAILS.md`
- Harness: `harness/README.md`
- Context Engine: `context/README.md`
- Infraestructura Docker: `infrastructure/README.md`

## 12. Regla de evolución

Atlas evolucionará progresivamente.

Ningún componente se considerará terminado por estar
documentado o diseñado.

Cada implementación deberá disponer de comprobaciones,
pruebas y evidencias suficientes antes de cambiar su estado.

---

**Atlas — agentes dirigidos, limitados, verificables,
auditables y especializados.**
