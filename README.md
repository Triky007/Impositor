# Impositor

**API de Imposición Offset Standalone** — Servicio de cálculo de imposiciones óptimas para impresión offset.

## Descripción

Impositor es un sistema standalone que calcula imposiciones óptimas para impresión offset, incluyendo:

- 📐 **Gestión de esquemas CIP4** — Cálculo automático y manual de disposiciones de página
- 🖨️ **Gestión de máquinas** — Configuración de máquinas offset con sus capacidades
- 📄 **Gestión de papeles** — Catálogo de formatos y gramajes de papel
- 🔧 **Motor de imposición** — Cálculo automático de la imposición óptima
- 📑 **Generación de PDFs** — Creación de PDFs impuestos con marcas de corte

## Arquitectura

```
Impositor/
├── backend/           # FastAPI (Python)
│   ├── config/        # Configuración de BD (SQLite)
│   ├── models/        # Modelos Pydantic
│   ├── routes/        # Endpoints de la API
│   ├── services/      # Lógica de negocio
│   ├── utils/         # Utilidades (logger, paper waste)
│   ├── data/          # Base de datos SQLite (generada)
│   ├── uploads/       # PDFs subidos (runtime)
│   └── main.py        # Punto de entrada
└── frontend/          # Vite + TypeScript + MUI
    ├── src/
    │   ├── hooks/     # Custom hooks
    │   ├── services/  # API client
    │   └── assets/    # Recursos estáticos
    └── index.html
```

## Requisitos

- **Python** 3.10+
- **Node.js** 18+

## Instalación

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

## Ejecución

### Backend (puerto 3010)

```bash
cd backend
python main.py
```

La API estará disponible en `http://localhost:3010` con documentación Swagger en `/docs`.

### Frontend (puerto 4010)

```bash
cd frontend
npm run dev
```

## API Endpoints

| Módulo        | Ruta Base         | Descripción                      |
|---------------|-------------------|----------------------------------|
| Health        | `/health`         | Estado del servicio              |
| Esquemas      | `/schemes`        | CRUD de esquemas de imposición   |
| Máquinas      | `/machines`       | CRUD de máquinas offset          |
| Papeles       | `/papers`         | CRUD de papeles                  |
| Imposición    | `/imposition`     | Cálculo de imposiciones          |
| PDF           | `/pdf`            | Generación de PDFs impuestos     |

## Tecnologías

**Backend:**
- FastAPI 0.104
- SQLite (WAL mode)
- pikepdf / PyPDF2
- Pydantic v2

**Frontend:**
- Vite 8
- TypeScript
- MUI (Material UI) 9
- React Router 7

## Licencia

Uso privado.
