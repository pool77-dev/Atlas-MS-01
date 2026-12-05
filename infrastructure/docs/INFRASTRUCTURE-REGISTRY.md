# Atlas Infrastructure Registry

## Registry Purpose

This document is the authoritative inventory of the Atlas infrastructure.

It records the known state of MS-01, infrastructure components, capabilities, dependencies and important architectural decisions.

Important infrastructure changes must be reflected here.

---
# Baseline v0.1

**Date:** 2026-09-08

**Status:** Initial infrastructure baseline

## 1. Host
| Component | Current State |
|---|---|
| Host | DESKTOP-VQSQ3TA |
| Operating System | Ubuntu 24.04.4 LTS |
| Virtualization | WSL2 |
| Kernel | 6.18.33.2-microsoft-standard-WSL2 |
| Architecture | x86-64 |
| CPU | Intel Core i9-13900H |
| CPUs exposed to WSL | 20 |
| RAM | ~15 GiB |
| Swap | 4 GiB |
| Root filesystem | ~1007 GiB |
| Root filesystem available | ~954 GiB |


## 2. GPU

| Capability | State |
|---|---|
| `/dev/dxg` | Present |
| NVIDIA GPU confirmed | No |
| `nvidia-smi` | Not available |
| Docker NVIDIA runtime registered | Yes |
| Real GPU acceleration | Not verified |

Atlas must not assume GPU acceleration until a real workload successfully verifies it.

## 3. Container Platform

| Component | Version |
|---|---|
| Docker Engine | 29.6.2 |
| Docker Compose | 5.3.1 |

Registered runtimes:

- runc
- io.containerd.runc.v2
- nvidia-container-runtime

The presence of the NVIDIA runtime does not prove that a usable NVIDIA GPU is available.

## 4. Atlas Filesystem

```text
~/atlas/
├── backups/
├── config/
├── data/
├── infrastructure/
│   ├── config/
│   ├── docker/
│   ├── docs/
│   ├── interfaces/
│   ├── runtime/
│   ├── scripts/
│   └── security/
├── logs/
├── models/
├── projects/
│   ├── analytics/
│   └── escudo-digital/
├── security/
│   ├── docs/
│   ├── private/
│   ├── public/
│   └── secrets/
└── services/


---

# Auditoria actual - 2026-12-05

**Fecha:** 5 de diciembre de 2026
**Entorno:** MS-01 / Ubuntu 24.04.4 LTS / WSL2
**Fuente:** Auditoria de solo lectura ejecutada en Atlas.

Esta seccion registra el estado observado durante la auditoria.
Los valores corresponden al entorno Ubuntu/WSL2 y no deben
interpretarse automaticamente como recursos fisicos totales del host.

## 1. Sistema y recursos

| Componente | Estado observado |
|---|---|
| Hostname | DESKTOP-VQSQ3TA |
| Usuario de desarrollo | atlas |
| Sistema operativo | Ubuntu 24.04.4 LTS |
| Virtualizacion | WSL2 |
| Kernel | 6.18.33.2-microsoft-standard-WSL2 |
| Arquitectura | x86_64 |
| CPU identificada | Intel Core i9-13900H |
| Procesadores expuestos a WSL | 16 |
| Memoria total visible | 23 GiB |
| Memoria disponible durante auditoria | 18 GiB |
| Swap | 8 GiB |
| Sistema de archivos raiz | ext4 |
| Capacidad del sistema de archivos | 1007 GiB |
| Espacio usado | 15 GiB |
| Espacio disponible | 942 GiB |

## 2. Red

| Componente | Estado observado |
|---|---|
| IP LAN | 192.168.0.16 |
| Interfaz activa | eth1 |
| Direccion IPv4 | 192.168.0.16/24 |

La IP es una observacion de la auditoria y puede cambiar si
se modifica la configuracion de red.

## 3. Plataforma Docker

| Componente | Version |
|---|---|
| Docker Engine | 29.6.2 |
| Docker Compose | 5.3.1 |
| Directorio de datos Docker | /var/lib/docker |

## 4. Contenedores observados

| Contenedor | Imagen | Estado durante auditoria |
|---|---|---|
| atlas-open-webui | ghcr.io/open-webui/open-webui:v0.11.3 | Up / healthy |
| atlas-ollama | ollama/ollama:0.34.0 | Up / healthy |
| atlas-n8n | n8nio/n8n:latest | Up / healthy |
| atlas-redis | redis:7-alpine | Up / healthy |
| atlas-postgres | postgres:16 | Up / healthy |
| atlas-pgvector-test | pgvector/pgvector:0.8.6-pg16-bookworm | Exited (255) |
| welcome-to-docker | docker/welcome-to-docker:latest | Exited (255) |

Los estados reflejan el momento de la auditoria y deben volver
a comprobarse antes de intervenir en los servicios.

Ollama funciona dentro de Docker. El comando nativo `ollama`
no esta instalado directamente en Ubuntu.

## 5. Herramientas de desarrollo

| Herramienta | Estado observado |
|---|---|
| Git | 2.43.0 |
| Python | 3.12.3 |
| pip3 | No instalado |
| Node.js | No instalado |
| npm | No instalado |
| pnpm | No instalado |
| Yarn | No instalado |
| Visual Studio Code CLI | No instalado en Ubuntu |
| Codex CLI | No instalado |
| Hermes Agent | No instalado |
| Docker CLI | 29.6.2 |
| Docker Compose | 5.3.1 |
| curl | 8.5.0 |

Estas herramientas se instalaran cuando las fases de desarrollo
y las comprobaciones de compatibilidad lo requieran.

## 6. GPU y aceleracion

La aceleracion GPU no se considera validada por esta auditoria.

La presencia de componentes o runtimes de NVIDIA no constituye
prueba suficiente de aceleracion funcional.

Se requiere una prueba especifica antes de habilitar cargas
de IA que dependan de GPU.

## 7. Observaciones operativas

- Atlas mantiene servicios principales ejecutandose en Docker.
- Los datos de PostgreSQL y Redis tienen permisos restringidos.
- No se deben cambiar permisos de estos directorios sin una
  justificacion y revision especifica.
- El repositorio central Atlas no tenia commits registrados
  durante la auditoria.
- Los proyectos se gestionaran mediante repositorios Git
  independientes.

## 8. Proxima revision

Actualizar este registro cuando cambien recursos, versiones,
servicios, red, almacenamiento o herramientas de desarrollo.

La informacion historica de Baseline v0.1 se conserva como
referencia y no debe confundirse con esta auditoria.
