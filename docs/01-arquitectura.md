# 01 — Arquitectura General

## Visión general

**Impositor** es una aplicación standalone dedicada al cálculo de imposiciones óptimas para máquinas de impresión offset. Funciona de forma completamente autónoma, sin dependencia de la aplicación Imprenta ni de servicios externos.

## Stack Tecnológico

| Capa | Tecnología | Versión | Puerto |
|------|------------|---------|:------:|
| **Frontend** | React + Vite + MUI | React 19, Vite 8, MUI 6 | `4010` |
| **Backend** | FastAPI + Python | FastAPI 0.104, Python 3.11+ | `3010` |
| **Base de datos** | SQLite | Built-in | Archivo `.db` |
| **PDF Engine** | pikepdf + PyPDF2 | pikepdf 8.10, PyPDF2 3.0 | — |
| **Contenedores** | Docker + Docker Compose | — | — |

## Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                       CLIENTE                               │
│                                                             │
│  ┌─────────────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │  Calculadora     │  │  Catálogo     │  │  Imposición   │  │
│  │  Imposición      │  │  Esquemas     │  │  PDF          │  │
│  └────────┬─────────┘  └──────┬───────┘  └──────┬────────┘  │
│           │                   │                  │           │
│  ┌────────┴───────────────────┴──────────────────┴────────┐  │
│  │              Servicios API (fetch HTTP)                 │  │
│  │  api.js · schemeService · impositionService · pdfService│  │
│  └────────────────────────┬───────────────────────────────┘  │
│                           │ HTTP REST                        │
│  React + Vite + MUI       │ :4010                            │
└───────────────────────────┼──────────────────────────────────┘
                            │
                            ▼
┌───────────────────────────┼──────────────────────────────────┐
│                       SERVIDOR                               │
│                           │ :3010                            │
│  ┌────────────────────────┴───────────────────────────────┐  │
│  │                    FastAPI App                          │  │
│  │  main.py · CORS · Startup (init DB + seed CIP4)        │  │
│  └──────┬──────────┬──────────┬──────────┬────────────────┘  │
│         │          │          │          │                    │
│  ┌──────┴───┐ ┌────┴────┐ ┌──┴────┐ ┌───┴──────┐            │
│  │ /schemes │ │/imposit.│ │ /pdf  │ │/machines │            │
│  │  CRUD    │ │  Motor  │ │Engine │ │ /papers  │            │
│  └──────┬───┘ └────┬────┘ └──┬────┘ └───┬──────┘            │
│         │          │         │          │                    │
│  ┌──────┴──────────┴─────────┴──────────┴──────────────┐    │
│  │              Capa de Servicios                       │    │
│  │  scheme_service · imposition_engine · pdf_engine     │    │
│  └──────────────────────┬──────────────────────────────┘    │
│                         │                                    │
│  ┌──────────────────────┴──────────────────────────────┐    │
│  │              SQLite (impositor.db)                   │    │
│  │  schemes · machines · papers · imposition_jobs       │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
│  FastAPI + Python                                            │
└──────────────────────────────────────────────────────────────┘
```

## Principios de diseño

### 1. Autonomía total
La aplicación no depende de MongoDB, Redis, ni ningún servicio externo. SQLite se almacena como un único archivo `impositor.db` dentro de `backend/data/`.

### 2. API-first
Todos los cálculos se exponen como endpoints REST consumibles tanto por el frontend propio como por aplicaciones externas (ej: Imprenta en el futuro).

### 3. Sin autenticación (fase 1)
El acceso es libre. No hay login, tokens ni API keys. Esto simplifica la integración B2B.

### 4. Esquemas CIP4 como base
El estándar CIP4 define esquemas de plegado (F2-1, F4-1, F8-7, F16-7) que se usan como fundamento para las imposiciones. El catálogo es extensible con esquemas personalizados.

### 5. Optimización dual
El motor soporta selección **Greedy** (rápida, como Imprenta) y **Programación Dinámica** (óptima, minimiza desperdicio).

## Comunicación entre capas

| Origen → Destino | Protocolo | Formato | Autenticación |
|-------------------|-----------|---------|:-------------:|
| Frontend → Backend | HTTP REST | JSON | Ninguna |
| Backend → SQLite | SQL | Row/Dict | N/A |
| Backend → Filesystem | I/O | PDF binary | N/A |
| App externa → Backend | HTTP REST | JSON | Ninguna |

## Docker

El despliegue usa **2 containers** (vs 4 en Imprenta):

```yaml
services:
  backend:   # FastAPI + SQLite
    ports: ["3010:3010"]
  frontend:  # React + Vite (build estático)
    ports: ["4010:4010"]
```

No necesita container de base de datos porque SQLite es un archivo embebido.
