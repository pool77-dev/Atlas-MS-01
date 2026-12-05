# Atlas — Ingest

Este directorio contiene el punto de entrada de documentos para Atlas.

## Flujo

original/
    ↓
normalización
    ↓
storage/normalized/
    ↓
storage/metadata/

## Principios

- Los documentos originales no se modifican.
- Cada documento debe poder identificarse mediante checksum.
- La procedencia debe conservarse.
- La normalización se realiza dentro de Atlas.
- Los documentos externos no adquieren permisos de ejecución.
- La ingestión no implica autorización para agentes.
