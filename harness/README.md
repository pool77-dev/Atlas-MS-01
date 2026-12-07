# ATLAS — HARNESS FOUNDATION

El Harness dirige la ejecución de un agente, pero no sustituye a Guardrails.
El runtime ejecutable está en `harness/runtime.py`.

## Orden obligatorio

1. El agente presenta un paso y su payload.
2. Harness comprueba contrato, herramientas declaradas y límites.
3. ToolGateway valida payload, acción, rutas, permisos y rate limit.
4. Si se requiere aprobación, se crea una solicitud humana pendiente.
5. Solo después de consumir una aprobación exacta y de un solo uso, o de recibir autorización normal, se invoca el handler registrado.
6. Se registra el resultado y se aplica la verificación configurada.

## Límites máximos no ampliables por el agente

- 20 pasos
- 30 llamadas a herramientas
- 300 segundos

Los límites definidos en un contrato pueden ser más estrictos, nunca más amplios.

## Aprobaciones humanas

Las solicitudes se guardan en SQLite local, con permisos restrictivos. La aprobación queda ligada a:
- acción y herramienta exactas;
- principal/agente;
- hash SHA-256 del payload completo;
- caducidad;
- consumo único.

Un campo `approved: true` enviado por el agente no concede autorización.
La aprobación requiere una decisión explícita desde la consola humana.

Consola (desde la raíz del proyecto, dentro del servicio Docker):
- `pending`
- `show <request_id>`
- `approve <request_id>`
- `reject <request_id>`

La aprobación exige escribir una confirmación interactiva.

## Redis compartido

El runtime utiliza una instancia Redis dedicada (`atlas-redis-guardrails`) con política `noeviction` y una operación Lua atómica para el límite de ventana deslizante. Se separa del Redis de n8n, que usa `allkeys-lru`: así, la presión de memoria de n8n no puede expulsar las claves de seguridad. Si el Redis dedicado no está disponible o no puede escribir, la acción limitada se deniega; no existe fallback local.

## Integración de herramientas

`HarnessRuntime` recibe un registro de handlers confiables (`tool_handlers`). El agente no puede registrar handlers ni ejecutar código arbitrario. Cada handler debe ser implementado y revisado por Atlas.

Esta entrega proporciona el runtime y el contrato de autorización, no conecta todavía un proveedor de modelos ni crea handlers para herramientas que no estén implementadas. No se debe declarar un agente operativo hasta registrar y probar sus handlers.

## Ejecución segura

El servicio `harness-runtime` está bajo el perfil Docker `runtime`, no se inicia automáticamente. No publica puertos. Comparte únicamente la red interna de Atlas y utiliza el Redis existente.

Para más detalles, revisar `harness/runtime.py`, `security/guardrails/approval_store.py` y `security/guardrails/redis_rate_limiter.py`.


## Construcción y consola de aprobaciones

Desde la raíz `~/atlas`:

```bash
docker compose --profile runtime -f infrastructure/docker/compose.yml build harness-runtime
docker compose --profile runtime -f infrastructure/docker/compose.yml run --rm harness-runtime pending
docker compose --profile runtime -f infrastructure/docker/compose.yml run --rm harness-runtime show ID_DE_SOLICITUD
docker compose --profile runtime -f infrastructure/docker/compose.yml run --rm harness-runtime approve ID_DE_SOLICITUD
```

La construcción no arranca ni reinicia los servicios existentes. `run` ejecuta una tarea puntual en la red interna. El usuario humano debe revisar `show` antes de aprobar.

Para probar Redis compartido entre instancias, ejecutar:

```bash
docker compose --profile runtime -f infrastructure/docker/compose.yml run --rm --entrypoint python harness-runtime /home/atlas/atlas/harness/redis_smoke_test.py
```
