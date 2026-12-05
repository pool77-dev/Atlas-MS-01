# ATLAS
## Infraestructura local de IA, agentes y aplicaciones

Atlas es una infraestructura local de inteligencia artificial orientada
a construir sistemas seguros, escalables, verificables y especializados.

Su objetivo no es simplemente ejecutar modelos, sino proporcionar un
entorno controlado en el que modelos, agentes, herramientas, memoria
y aplicaciones puedan operar bajo políticas explícitas.

---

## 1. Objetivos

- Construir sistemas de IA especializados.
- Mantener el control de herramientas y permisos.
- Separar modelos, agentes, infraestructura y aplicaciones.
- Proteger datos, credenciales y recursos.
- Permitir sustituir proveedores de modelos.
- Mantener trazabilidad, verificación y auditoría.
- Desarrollar proyectos independientes sobre una infraestructura común.

## 2. Principios de arquitectura

1. Mínimo privilegio.
2. Denegación por defecto.
3. Separación de responsabilidades.
4. Modelos y proveedores sustituibles.
5. Validación de acciones antes de ejecutarlas.
6. Aprobación humana para acciones sensibles.
7. Auditoría y verificación.
8. Secretos fuera del código y de los repositorios.
9. Proyectos independientes y aislados.
10. Cambios controlados y reversibles.

La capacidad de un modelo para generar llamadas a herramientas
no constituye autorización para ejecutarlas.

## 3. Arquitectura de control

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
GUARDRAILS
POLICYSTORE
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
        +------> VERIFICATION
        |
        +------> AUDIT

Responsabilidades:

- Atlas: gobierno y control general.
- Model Router: selección de modelos autorizados.
- Harness: identidad, objetivo, contexto, permisos y límites.
- Runtime: ejecución del ciclo del agente bajo controles.
- Guardrails: autorización y denegación.
- PolicyStore: políticas de seguridad.
- ActionValidator: validación de acciones.
- Tool Gateway: acceso controlado a herramientas.
- Verification: comprobación de resultados.
- Audit: registro de actividad.

Ningún runtime puede saltarse los controles de Atlas.

## 4. Infraestructura actual

Entorno de desarrollo:

| Componente | Estado observado |
|---|---|
| Ubuntu | 24.04.4 LTS |
| Virtualización | WSL2 |
| Kernel | 6.18.33.2-microsoft-standard-WSL2 |
| Arquitectura | x86-64 |
| CPU visible en WSL | 16 procesadores |
| RAM visible en WSL | 23 GiB |
| Swap | 8 GiB |
| Sistema de archivos raíz | Aproximadamente 1 TB |
| Espacio disponible | Aproximadamente 942 GiB |

Plataforma de contenedores:

| Componente | Versión observada |
|---|---|
| Docker Engine | 29.6.2 |
| Docker Compose | 5.3.1 |

## 5. Servicios Atlas

Contenedores observados como saludables en la auditoría del
5 de diciembre de 2026:

| Servicio | Imagen |
|---|---|
| Open WebUI | ghcr.io/open-webui/open-webui:v0.11.3 |
| Ollama | ollama/ollama:0.34.0 |
| PostgreSQL | postgres:16 |
| Redis | redis:7-alpine |
| n8n | n8nio/n8n:latest |

El estado de los servicios debe comprobarse nuevamente antes de
cualquier despliegue o modificación.

Ollama se ejecuta en Docker. Su CLI no está instalada directamente
en el entorno Ubuntu auditado.

La aceleración GPU no se considera validada hasta superar una
prueba funcional específica.

## 6. Herramientas de desarrollo

| Herramienta | Estado en la auditoría |
|---|---|
| Git | Instalado |
| Python | 3.12.3 |
| Node.js | Pendiente |
| npm | Pendiente |
| Codex CLI | Pendiente |
| Hermes Agent | Pendiente |

Las herramientas se incorporarán conforme a las necesidades de
las fases de desarrollo y bajo las políticas de Atlas.

## 7. Seguridad y Guardrails

Los controles de Atlas se fundamentan en:

- Mínimo privilegio.
- Denegación por defecto.
- Validación de entradas y acciones.
- Límites de recursos y tiempo.
- Aislamiento de red.
- Gestión protegida de secretos.
- Auditoría.
- Aprobación humana.
- Kill switch.

La implementación y validación de estos controles se mantiene
sujeta a las pruebas registradas en la documentación de seguridad.

No se considera habilitada la ejecución autónoma de agentes
hasta completar las fases correspondientes.

## 8. Organización del repositorio

```text
atlas/
├── backups/
├── config/
├── context/
├── docs/
├── harness/
├── infrastructure/
├── logs/
├── models/
├── projects/
├── security/
├── services/
└── tests/
```

Los proyectos de `projects/` tendrán repositorios Git independientes.
No forman parte del historial del repositorio central de Atlas.

## 9. Documentación principal

- [Descripción general](docs/ATLAS.md)
- [Arquitectura](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Agentes](docs/AGENTS.md)
- [Infraestructura](infrastructure/docs/INFRASTRUCTURE-REGISTRY.md)
- [Guardrails](security/docs/GUARDRAILS.md)
- [Harness](harness/README.md)
- [Context Engine](context/README.md)
- [Infraestructura Docker](infrastructure/README.md)

## 10. Roadmap

Las fases de Atlas se desarrollan progresivamente:

- Modelo local e interfaz.
- Guardrails y seguridad.
- Harness Foundation.
- Contexto y documentos.
- Memoria.
- Herramientas controladas.
- Evaluación de Agent Runtime.
- Model Router y entorno profesional de desarrollo.
- Agentes especializados.
- Aplicaciones independientes.

Consultar [docs/ROADMAP.md](docs/ROADMAP.md) para el detalle
y estado de cada fase.

## 11. Gestión de proyectos

Cada producto tendrá:

- Repositorio Git independiente.
- Repositorio privado de GitHub.
- Documentación propia.
- Instrucciones y Skills específicas.
- Dependencias y configuración independientes.
- Pruebas y ciclo de despliegue propio.

Atlas proporciona la infraestructura y los controles comunes,
sin mezclar el código de los productos con su repositorio central.

## 12. Estado del proyecto

Este README representa una fotografía de la infraestructura
observada el 5 de diciembre de 2026.

Los estados de implementación, seguridad y pruebas se actualizarán
a medida que se verifiquen técnicamente.

---

**Atlas — agentes dirigidos, limitados, verificables, auditables
y especializados.**
