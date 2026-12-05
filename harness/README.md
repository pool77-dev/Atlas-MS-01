# ATLAS — HARNESS FOUNDATION

El Harness es la capa de dirección del agente.

Su función es definir:

> qué debe hacer el agente, con qué contexto,
> utilizando qué capacidades y bajo qué límites.

El Harness NO sustituye a los Guardrails.

## Separación

HARNESS
    ↓
Define la misión y las restricciones operativas.

GUARDRAILS
    ↓
Autoriza o deniega acciones.

RUNTIME
    ↓
Ejecuta el ciclo del agente.

MODEL
    ↓
Razona y genera.

TOOLS
    ↓
Realizan acciones.

VERIFICATION
    ↓
Comprueba resultados.

AUDIT
    ↓
Registra actividad.

---

## Contrato de agente

Todo agente Atlas deberá definir:

- IDENTITY
- OBJECTIVE
- CONTEXT
- MEMORY
- TOOLS
- PERMISSIONS
- LIMITS
- APPROVALS
- VERIFICATION
- STOP CONDITIONS
- AUDIT

---

## Ciclo

OBJECTIVE
    ↓
PLAN
    ↓
ACTION
    ↓
RESULT
    ↓
VERIFICATION

Si falla:

RESULT
    ↓
CORRECT
    ↓
VERIFICATION

Si funciona:

VERIFICATION
    ↓
OBJECTIVE COMPLETE?
    ├── NO → NEXT STEP
    └── YES → FINISH
