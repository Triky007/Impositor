# Impositor — Aplicación Standalone de Imposición Offset

Aplicación independiente dedicada al cálculo de imposiciones óptimas para máquinas offset, con motor de optimización CIP4 y generación de pliegos PDF.

## Arquitectura

```
Frontend (React + Vite + MUI)  →  Backend (FastAPI + Python)  →  SQLite
     :4010                              :3010                    impositor.db
```

## Instalación

### Backend
```bash
cd backend
pip install -r requirements.txt
python main.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Endpoints principales

| Endpoint | Descripción |
|----------|-------------|
| `GET /health` | Health check |
| `GET /schemes/` | Listar esquemas CIP4 |
| `POST /imposition/schemes/auto` | Fase 1: Selección óptima de esquemas |
| `POST /imposition/from-schemes` | Fase 2: Cálculo de costes y tiempos |
| `POST /imposition/auto` | Fase 1 + 2 combinado |
| `POST /pdf/upload` | Subir PDF fuente |
| `POST /pdf/generate` | Generar pliegos de imposición |
| `GET /docs` | Documentación OpenAPI |

## Motor de Optimización

- **Greedy**: Selección descendente (rápido)
- **Programación Dinámica**: Minimiza el desperdicio de páginas vacías (óptimo)

## Esquemas CIP4 incluidos

- F2-1 (2 páginas)
- F4-1 (4 páginas)
- F8-7 (8 páginas)
- F16-7 (16 páginas)
- Variantes WorkAndTurn, Perfecting y FlatWork
