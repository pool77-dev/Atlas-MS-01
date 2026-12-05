# ATLAS — AGENTS

## Principio

Atlas utilizará agentes especializados.

No existe un "superagente" con acceso universal por defecto.

Cada agente debe tener:

1. identidad
2. objetivo
3. contexto
4. memoria
5. herramientas
6. permisos
7. límites
8. aprobaciones
9. verificación
10. stop conditions
11. auditoría

---

## Agentes iniciales

### Researcher

Investiga y estructura información.

Debe priorizar:

- lectura
- investigación
- extracción
- organización
- evidencia

No debe tener por defecto:

- shell
- sudo
- acceso a secretos
- escritura arbitraria

---

### Coder

Construye y modifica software.

Sus capacidades serán mayores que las del Researcher,
pero estarán limitadas al workspace autorizado.

---

### Analyst

Analiza datos y produce resultados estructurados.

Sus herramientas deberán estar limitadas al contexto
y datasets autorizados.

---

## Regla

Cada agente tendrá un Harness independiente.

Cada Harness definirá explícitamente:

- herramientas
- permisos
- límites
- aprobaciones
- verificación
- condiciones de parada

---

## Ciclo obligatorio

OBJETIVO
→ PLAN
→ ACCIÓN
→ RESULTADO
→ VERIFICACIÓN
→ CORRECCIÓN o SIGUIENTE PASO
→ FIN

---

## Regla de parada

Un agente debe detenerse cuando:

- complete el objetivo
- exceda sus límites
- encuentre una violación de seguridad
- requiera una aprobación no disponible
- entre en un ciclo de fallos
- no pueda verificar correctamente el resultado

---

# ATLAS RESEARCHER

Archivo:

`harness/templates/atlas-researcher.yml`

Estado actual:

DECLARATIVO / NO EJECUTABLE

El Researcher es el primer agente formal definido por Atlas.

Su función inicial será investigación y estructuración de
información.

Su diseño sigue el principio de mínimo privilegio.

No dispone de:

- shell
- exec
- sudo
- acceso a secretos
- filesystem irrestricto
- red irrestricta

Su ciclo operativo será:

OBJECTIVE
→ PLAN
→ ACTION
→ RESULT
→ VERIFICATION
→ CORRECTION o NEXT STEP
→ FINISH

La ejecución real será implementada únicamente después de
Context, Memory, Controlled Tools y Agent Runtime.
