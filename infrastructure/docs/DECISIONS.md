es/# Atlas Technical Decisions

Este documento registra decisiones técnicas importantes de Atlas,
incluyendo el motivo, alternativas consideradas y consecuencias.

---

## DEC-001 — Atlas como infraestructura independiente del runtime de IA

**Fecha:** 2026-09-09
**Estado:** Aprobada

### Decisión

Atlas no dependerá estructuralmente de un proveedor, modelo,
runtime de IA, GPU o herramienta concreta.

### Motivo

Queremos que la infraestructura pueda evolucionar y migrarse
sin reconstruir los proyectos.

### Consecuencia

Ollama, modelos concretos, GPU y otros runtimes serán componentes
reemplazables.

---

## DEC-002 — Docker Desktop + WSL2 como plataforma inicial

**Fecha:** 2026-09-09
**Estado:** Aprobada

### Decisión

Atlas utilizará inicialmente Windows 11 + WSL2 + Ubuntu 24.04
+ Docker Desktop.

### Motivo

Permite desarrollar y administrar Atlas sin abandonar el entorno
Windows existente y mantiene una ruta razonable hacia una futura
migración.

### Consecuencia

Los servicios de Atlas se ejecutarán principalmente como
contenedores Docker.

---

## DEC-003 — Red interna Docker para servicios Atlas

**Fecha:** 2026-09-09
**Estado:** Aprobada

### Decisión

Los servicios internos utilizarán la red Docker:

`atlas-internal`

### Motivo

Permitir comunicación entre contenedores sin exponer
innecesariamente los servicios a la LAN.

### Consecuencia

Los servicios internos podrán comunicarse mediante la red Docker,
mientras que los puertos publicados hacia el host deberán
justificarse individualmente.

---

## DEC-004 — PostgreSQL como base de datos relacional inicial

**Fecha:** 2026-09-09
**Estado:** Aprobada

### Decisión

PostgreSQL 16 será la base de datos relacional inicial de Atlas.

### Motivo

Necesitamos una base sólida, madura y portable para almacenar
estado estructurado y metadatos de los proyectos.

### Consecuencia

PostgreSQL se ejecutará mediante Docker y sus datos persistirán
fuera del contenedor.

---

## DEC-005 — PostgreSQL no se expondrá directamente a la LAN

**Fecha:** 2026-09-09
**Estado:** Aprobada

### Decisión

PostgreSQL se publica únicamente en:

`127.0.0.1:5432`

### Motivo

No existe actualmente una necesidad de permitir conexiones
directas desde otros equipos de la red.

### Consecuencia

Se reduce la superficie de ataque. Los servicios Atlas que
necesiten PostgreSQL deberán utilizar la red interna Docker.

---

## DEC-006 — Backups separados del código

**Fecha:** 2026-09-09
**Estado:** Aprobada

### Decisión

Los backups se almacenarán bajo:

`~/atlas/backups/`

con separación entre backups diarios, semanales y configuraciones.

### Motivo

Los datos y backups no deben formar parte del repositorio de código.

### Consecuencia

Git ignorará los backups y estos tendrán permisos de filesystem
restrictivos.

---

## DEC-007 — Backups protegidos mediante permisos del filesystem

**Fecha:** 2026-09-09
**Estado:** Aprobada

### Decisión

Los directorios de backups utilizarán permisos `700` y los archivos
de backup permisos `600`.

### Motivo

Los dumps de bases de datos pueden contener información sensible.

### Consecuencia

El acceso queda limitado al usuario propietario del sistema.

---

## DEC-008 — Backup PostgreSQL validado mediante restauración real

**Fecha:** 2026-09-10
**Estado:** Validada

### Decisión

Los backups de PostgreSQL no se considerarán confiables únicamente
porque `pg_dump` termine correctamente.

Cada backup importante debe poder restaurarse en una base de datos
temporal y verificarse antes de considerarlo válido.

### Validación realizada

1. Se creó la base de datos temporal `atlas_restore_test`.
2. Se restauró el backup mediante `psql`.
3. PostgreSQL creó correctamente las tablas y secuencias.
4. Se verificó la existencia de los datos restaurados.
5. Se comprobó el registro:

`1 | Atlas persistence test`

6. La base de datos temporal fue eliminada correctamente.

### Resultado

El backup:

`backups/postgres/atlas_20260909_221318.sql`

fue restaurado y verificado correctamente.

### Consecuencia

Atlas adopta como principio que un backup no se considera
completamente validado hasta que una restauración haya sido
probada correctamente.
---

## DEC-009 — Redis compartido con prioridad inicial para n8n Queue

### Decisión

Redis 7 será utilizado inicialmente como infraestructura compartida para la cola de n8n y otros usos internos controlados.

Se mantendrá la configuración actual:

- Límite de memoria: 512 MB.
- Política de memoria: `allkeys-lru`.
- Persistencia AOF activada.
- Sin puertos publicados directamente al host.
- Acceso mediante la red privada `atlas-internal`.

### Motivo

En la fase inicial, n8n utilizará Redis principalmente para trabajos temporales de cola.

El consumo actual de memoria es muy bajo respecto al límite configurado. Mantener `allkeys-lru` permite que Redis continúe operativo si en el futuro alcanza el límite de memoria, eliminando claves antiguas según su política LRU.

### Riesgos controlados

`allkeys-lru` no debe considerarse una garantía de almacenamiento duradero de trabajos. Por ello:

- Se monitorizará el uso de memoria.
- Se observarán errores de Redis y de n8n.
- No se utilizará Redis como almacenamiento definitivo de datos de negocio.
- PostgreSQL seguirá siendo el sistema de persistencia principal.
- Si la carga de n8n crece, se reevaluará separar Redis Queue y Redis Cache.

### Alcance

Esta decisión es válida para la fase inicial de Atlas. Podrá revisarse cuando aumente el número de workflows, workers o proyectos.

---

## DEC-010 — Redis como capa de caché interna

**Fecha:** 2026-09-11
**Estado:** Aprobada

### Decisión

Redis 7 corriendo en atlas-internal, sin exponer puertos al exterior.
Límite 512 MB, política allkeys-lru, persistencia AOF activada.

### Motivo

Reducir carga sobre PostgreSQL y acelerar respuestas de agentes y servicios.

### Consecuencia

Los servicios internos acceden a Redis por la red atlas-internal únicamente.


---

## DEC-011 — n8n como motor de automatización

**Fecha:** 2026-09-13
**Estado:** Aprobada

### Decisión

n8n community edition corriendo en atlas-n8n, puerto 127.0.0.1:5678.
Conectado a PostgreSQL (DB n8n, usuario n8n) y Redis (queue mode).
Acceso externo únicamente via túnel SSH local.

### Consecuencia

Todos los flujos de automatización y agentes se gestionan desde n8n.
Sin exposición directa a internet hasta Fase 7.

---

## DEC-012 — Fase 5 validada: n8n + PostgreSQL + Redis

**Fecha:** 2026-09-14
**Estado:** Validada

### Prueba ejecutada

Flujo n8n: Webhook → PostgreSQL (INSERT) → Redis (SET) → Respond.

### Resultado

- PostgreSQL: registro insertado correctamente en test_eventos
- Redis: clave atlas:ultimo-evento cacheada correctamente
- Los tres servicios se comunican via red atlas-internal
- n8n orquesta el flujo sin errores

### Consecuencia

El stack Atlas está listo para recibir flujos de automatización reales.

---

## DEC-013 — PostgreSQL + pgvector como capa vectorial inicial

**Fecha:** 2026-09-15
**Estado:** Aprobada

### Decisión

Atlas utilizará PostgreSQL como sistema principal de almacenamiento estructurado y,
inicialmente, como capa de almacenamiento y búsqueda vectorial mediante la extensión
`pgvector`.

No se instalará por ahora un Vector DB independiente como Qdrant, Milvus o Chroma.

### Distribución prevista

PostgreSQL gestionará:

- Datos estructurados.
- Documentos y metadatos.
- Información de proyectos.
- Embeddings.
- Búsqueda por similitud vectorial mediante `pgvector`.

La capa vectorial deberá mantenerse separada lógicamente mediante una base de datos,
esquema o conjunto de tablas claramente identificado.

### Justificación

- Menor complejidad operativa.
- Menor consumo de recursos.
- Persistencia y copias de seguridad centralizadas.
- Integración con consultas SQL y filtros por metadatos.
- Arquitectura sencilla y reversible.
- Adecuación para la fase inicial de Atlas y Escudo Digital.
- Posibilidad futura de migrar a un Vector DB independiente si las métricas lo justifican.

### Condiciones

Antes de utilizar `pgvector` en producción se deberán validar:

1. Compatibilidad con la versión actual de PostgreSQL.
2. Instalación reproducible de la extensión.
3. Creación y uso de una tabla vectorial de prueba.
4. Inserción y consulta de embeddings.
5. Consumo de memoria y rendimiento.
6. Estrategia de copias de seguridad y restauración.
7. Separación lógica entre datos de Atlas, n8n y proyectos.

### Criterio de revisión

Se reconsiderará un Vector DB independiente únicamente cuando existan necesidades
medibles de escala, latencia, volumen, concurrencia o funcionalidades que PostgreSQL
con `pgvector` no cubra adecuadamente.

### Consecuencia

La primera implementación vectorial de Atlas será:

PostgreSQL + pgvector + modelo de embeddings separado.
