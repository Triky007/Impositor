# 02 — Estructura del Proyecto

## Árbol completo

```
Impositor/
├── docs/                              # 📖 Documentación técnica
│   ├── README.md                      # Índice de documentos
│   ├── 01-arquitectura.md
│   ├── 02-estructura-proyecto.md      # (este archivo)
│   ├── 03-backend-api.md
│   ├── 04-motor-imposicion.md
│   ├── 05-esquemas-cip4.md
│   ├── 06-base-datos.md
│   ├── 07-frontend.md
│   └── 08-pdf-engine.md
│
├── backend/                           # 🐍 Servidor FastAPI
│   ├── main.py                        # Punto de entrada de la aplicación
│   ├── requirements.txt               # Dependencias Python
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   └── database.py                # Conexión SQLite, init tablas, row_to_dict()
│   │
│   ├── models/                        # Modelos Pydantic (validación de datos)
│   │   ├── __init__.py
│   │   ├── scheme.py                  # SchemeCreate, SchemeUpdate, SchemeResponse, SchemeValidateRequest
│   │   ├── machine.py                 # MachineCreate, MachineUpdate, MachineResponse
│   │   ├── paper.py                   # PaperCreate, PaperUpdate, PaperResponse
│   │   ├── imposition.py              # SchemesAutoRequest/Response, ImpositionFromSchemesRequest/Response, ImpositionAutoRequest
│   │   └── pdf_imposition.py          # ImpositionConfig, ImpositionRequest
│   │
│   ├── routes/                        # Endpoints de la API REST
│   │   ├── __init__.py
│   │   ├── schemes.py                 # /schemes/* — CRUD + validate + import
│   │   ├── machines.py                # /machines/* — CRUD + import
│   │   ├── papers.py                  # /papers/* — CRUD + import
│   │   ├── imposition.py              # /imposition/* — Motor de cálculo (Fase 1, Fase 2, Auto)
│   │   ├── pdf_imposition.py          # /pdf/* — Upload, generate, download
│   │   └── health.py                  # /health — Health check
│   │
│   ├── services/                      # Lógica de negocio
│   │   ├── __init__.py
│   │   ├── scheme_service.py          # CRUD SQLite para esquemas + seed CIP4 + import
│   │   └── imposition_engine.py       # Motor de imposición: validación, Greedy, DP, costes
│   │
│   ├── utils/                         # Utilidades
│   │   ├── __init__.py
│   │   ├── paper_waste.py             # Validación márgenes, cálculo de desperdicio
│   │   └── logger.py                  # Logger simplificado (log_info, log_error, log_warning)
│   │
│   ├── data/                          # Datos persistidos
│   │   ├── impositor.db               # Base de datos SQLite (auto-generado)
│   │   └── impositions/               # PDFs de imposición generados (auto-generado)
│   │
│   └── uploads/                       # PDFs fuente subidos temporalmente
│
├── frontend/                          # ⚛️ Cliente React + Vite + MUI
│   ├── package.json                   # Dependencias Node.js
│   ├── vite.config.js                 # Configuración Vite (puerto 4010)
│   ├── index.html                     # HTML de entrada con SEO
│   │
│   └── src/
│       ├── main.jsx                   # Punto de entrada React
│       ├── App.jsx                    # Router, Sidebar, ThemeProvider (dark theme)
│       ├── App.css                    # (vacío, estilos en index.css)
│       ├── index.css                  # CSS premium: glassmorphism, variables, animaciones
│       ├── config.js                  # URL del backend (VITE_API_URL)
│       │
│       ├── hooks/
│       │   └── useShowComponentNames.js   # Hook para debug de nombres de componentes
│       │
│       ├── components/                # Componentes React
│       │   ├── ImpositionCalculator.jsx   # Pantalla principal de cálculo de imposición
│       │   ├── SheetPreview.jsx           # Visualización gráfica del pliego
│       │   ├── SchemesCatalog.jsx          # Catálogo de esquemas CIP4 con vista previa
│       │   ├── MachinesCatalog.jsx         # CRUD de máquinas offset
│       │   ├── PapersCatalog.jsx           # CRUD de papeles
│       │   └── PdfImposition.jsx           # Upload PDF + generar pliegos
│       │
│       └── services/                  # Servicios de comunicación con el backend
│           ├── api.js                     # Cliente HTTP genérico (get, post, put, delete, uploadFile)
│           ├── schemeService.js            # API de esquemas
│           ├── machineService.js           # API de máquinas
│           ├── paperService.js             # API de papeles
│           ├── impositionService.js        # API de imposición (autoSchemes, fromSchemes, auto)
│           └── pdfService.js              # API de PDF (upload, generate, download)
│
├── docker-compose.yml                 # Docker Compose (backend + frontend)
└── README.md                          # README general del proyecto
```

## Descripción por directorio

### `backend/config/`
Configuración de infraestructura. Contiene la inicialización de SQLite, creación de tablas, y utilidades de conversión de filas a diccionarios con parseo automático de campos JSON.

### `backend/models/`
Modelos Pydantic que definen la estructura de datos para validación de entrada/salida en la API. Cada archivo se corresponde con un dominio: esquemas, máquinas, papeles, imposición y PDF.

### `backend/routes/`
Endpoints FastAPI agrupados por recurso. Cada router se registra en `main.py` con su prefijo de URL.

### `backend/services/`
Lógica de negocio separada de las rutas. `scheme_service.py` gestiona la persistencia y `imposition_engine.py` contiene todo el cálculo de imposición.

### `backend/utils/`
Utilidades transversales: cálculo de desperdicio de papel y logging.

### `frontend/src/components/`
Componentes React funcionales. Cada uno corresponde a una pantalla o widget reutilizable. Todos los componentes que usan modales implementan el hook `useShowComponentNames`.

### `frontend/src/services/`
Capa de abstracción HTTP. Cada servicio expone métodos que mapean directamente a los endpoints del backend.
