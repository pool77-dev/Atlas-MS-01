# ATLAS — ROADMAP

**Última revisión documental:** 5 de diciembre de 2026

Este roadmap registra la evolución de Atlas, sus componentes,
dependencias y estados de implementación.

La presencia de un componente en un documento o directorio
no significa que esté implementado ni validado.

---

## FASE A — Modelo local + interfaz

**Estado: CERRADA**

Componentes:

- Ollama.
- Modelos locales.
- Qwen.
- Open WebUI.
- Validación inicial.

Los servicios Ollama y Open WebUI se observaron saludables
en la auditoría Docker del 5 de diciembre de 2026.

---

## FASE B — Guardrails

**Estado: BASE IMPLEMENTADA / VALIDACIÓN PENDIENTE**

Componentes documentados e implementados en la base de Atlas:

- Policy Engine.
- Path Guard.
- Payload Validator.
- Rate Limiter.
- Tool Gateway.
- Audit Logger.
- Tests.
- Kill switch.
- Separación de secretos.

Pendiente de verificar:

- Políticas específicas por agente.
- Allowed Actions y Denied Actions.
- Configuración efectiva de rate limits.
- Activación y persistencia de auditoría.
- Pruebas del kill switch.
- Validación de autorizaciones.
- Denegación por defecto.
- Aprobaciones humanas en acciones sensibles.

La fase no se considera cerrada hasta comprobar estos elementos.

---

## FASE B.5 — Harness Foundation

**Estado: EN CONSTRUCCIÓN**

Objetivo:

Crear el contrato común que utilizarán los agentes Atlas.

Componentes:

- Agent Contract.
- Harness Template.
- Agent Policies.
- Schemas.
- Stop Conditions.
- Verification Rules.
- Approval Rules.
- Identidad y permisos.
- Límites de ejecución.
- Auditoría.

No se habilitarán agentes autónomos hasta completar
las dependencias de seguridad.

---

## FASE C — Context + Documents

**Estado: EN DESARROLLO / VALIDACIÓN PENDIENTE**

Objetivo:

Construir el sistema de gestión y procesamiento documental.

Pipeline previsto:

DOCUMENT
    |
    v
INGEST
    |
    v
TEXT EXTRACTION
    |
    v
NORMALIZATION
    |
    v
METADATA
    |
    v
POSTGRESQL

Evolución posterior:

EMBEDDINGS
    |
    v
PGVECTOR
    |
    v
RAG

Existe una estructura de Context Engine dentro de Atlas.

Se deben verificar individualmente los procesos de ingestión,
extracción, normalización, almacenamiento y recuperación
antes de declarar la fase terminada.

---

## FASE C.1 — Memory

**Estado: PENDIENTE**

Objetivo:

Implementar una memoria persistente y controlada.

Separación entre:

- Contexto temporal.
- Memoria persistente.
- Historial.
- Conocimiento documental.

La memoria deberá disponer de políticas de acceso,
retención, actualización y eliminación.

---

## FASE C.2 — Controlled Tools

**Estado: PENDIENTE**

Objetivo:

Implementar la ejecución real de herramientas detrás
del Tool Gateway.

Requisitos:

- Identidad del agente.
- Autorización previa.
- ActionValidator.
- Límites y timeouts.
- Registro de acciones.
- Aprobación humana cuando corresponda.
- Verificación de resultados.

---

## FASE C.5 — Agent Runtime

**Estado: PENDIENTE DE EVALUACIÓN**

Opciones que se estudiarán:

- Hermes.
- Otros runtimes compatibles.
- Runtime propio Atlas.

La selección de un runtime no implica autorización
para ejecutar herramientas.

Todo runtime deberá respetar:

HARNESS
    +
GUARDRAILS
    +
ACTION VALIDATOR
    +
TOOL GATEWAY

---

## FASE D — Professional Development Environment

**Estado: PARCIALMENTE PREPARADO**

Componentes:

| Herramienta | Estado observado |
|---|---|
| Git | Instalado |
| Python 3.12 | Instalado |
| Docker Engine | Instalado |
| Docker Compose | Instalado |
| SSH hacia MS-01 | Operativo |
| Node.js | Pendiente |
| npm | Pendiente |
| pip3 nativo | Pendiente |
| uv | Pendiente de auditoría |
| GitHub CLI | Pendiente de auditoría |
| ripgrep | Pendiente de auditoría |
| jq | Pendiente de auditoría |
| Codex CLI | Pendiente |
| Hermes Agent | Pendiente |
| Visual Studio Code | Disponible en FamiliaLS; integración remota pendiente |

El desarrollo se realizará principalmente en el MS-01.

FamiliaLS actuará como puesto de trabajo y acceso mediante
Visual Studio Code Remote SSH.

Las instalaciones se realizarán conforme a las necesidades
de cada fase.

---

## FASE E — Model Router / Coding

**Estado: DISEÑO / IMPLEMENTACIÓN PENDIENTE**

Objetivo:

Establecer el sistema de selección y utilización de modelos.

Proveedores contemplados:

- Ollama.
- DeepSeek.
- OpenAI.
- Otros proveedores expresamente autorizados.

Componentes previstos:

- Model Router.
- Selección de modelos por tarea.
- Gestión de proveedores.
- Control de costes y límites.
- Registro de solicitudes.
- Flujo de programación asistida.
- Integración de Codex.

No existe todavía un Model Router formal validado.

---

## FASE F — Production Agents

**Estado: PENDIENTE**

Agentes previstos:

- Researcher.
- Coder.
- Analyst.
- Fact Checker.
- Security Reviewer.
- Document Agent.
- Content Agent.

Cada agente dispondrá de un Harness independiente,
permisos específicos, herramientas autorizadas,
límites y mecanismos de verificación.

La ejecución autónoma requiere completar las fases
de seguridad y herramientas controladas.

---

## FASE G — Applications

**Estado: DESARROLLO PROGRESIVO**

Los productos se organizarán mediante repositorios Git
independientes y repositorios privados de GitHub.

Proyectos contemplados:

- Escudo Digital.
- Consumer Intelligence.
- Analytics.
- Top5CalidadPrecio.
- Congregacion Web.

### Próximo proyecto aprobado: Congregacion Web

**Estado: PREPARACIÓN PENDIENTE**

Arquitectura aprobada:

- Next.js.
- TypeScript.
- Tailwind CSS.
- shadcn/ui.
- Supabase.
- PostgreSQL.
- PWA.
- Hebcal.
- YouTube.

El proyecto tendrá documentación, repositorio, Skills,
pruebas y ciclo de desarrollo independientes.

Atlas será su entorno de construcción y pruebas.
El alojamiento de producción se decidirá posteriormente
con la congregación.

---

## REGLAS DE AVANCE DEL ROADMAP

1. No declarar una fase cerrada únicamente porque exista
   su documentación o estructura de carpetas.

2. Verificar los componentes y sus pruebas.

3. Mantener la seguridad como requisito transversal.

4. No habilitar agentes autónomos sin Harness,
   Guardrails y herramientas controladas.

5. No conceder permisos directamente a los modelos.

6. Registrar cambios importantes de infraestructura.

7. Mantener cada producto en un repositorio independiente.

8. Conservar documentación, pruebas y decisiones técnicas.

9. Exigir aprobación humana para acciones sensibles
   o irreversibles.

10. Mantener los cambios reversibles y auditables.

---

**Atlas — evolución progresiva, verificable y gobernada.**
