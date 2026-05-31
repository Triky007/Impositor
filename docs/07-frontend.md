# 07 — Frontend

## Stack

| Tecnología | Versión | Uso |
|------------|---------|-----|
| React | 19 | UI framework |
| Vite | 8 | Bundler + dev server |
| MUI (Material UI) | 6 | Componentes UI |
| React Router DOM | 7 | Routing |
| Emotion | 11 | CSS-in-JS (requerido por MUI) |

## Configuración

### Puerto
El frontend corre en el puerto **4010** (configurado en `vite.config.js`).

### Backend URL
Definido en `src/config.js`. Se puede sobreescribir con la variable de entorno `VITE_API_URL`:
```
VITE_API_URL=http://localhost:3010
```

---

## Tema Visual

El tema se define en `App.jsx` con `createTheme()` de MUI:

| Propiedad | Valor |
|-----------|-------|
| Modo | Dark |
| Color primario | `#6366f1` (Indigo 500) |
| Color secundario | `#06b6d4` (Cyan 500) |
| Fondo | `#0a0e1a` → `#1a1f35` |
| Texto primario | `#f1f5f9` |
| Fuente | Inter (Google Fonts) |
| Border radius | 12px |
| Botones | Gradiente `#6366f1 → #06b6d4` |

### CSS Global (`index.css`)

Estilos premium con variables CSS:
- Glassmorphism (`backdrop-filter: blur`)
- Gradientes suaves
- Micro-animaciones (`fadeIn`, `pulse-glow`)
- Scrollbar custom
- Responsive (sidebar colapsable a 70px en móvil)

---

## Routing

| Ruta | Componente | Descripción |
|------|------------|-------------|
| `/` | (redirect) | Redirige a `/calculator` |
| `/calculator` | `ImpositionCalculator` | Calculadora de imposición |
| `/schemes` | `SchemesCatalog` | Catálogo de esquemas CIP4 |
| `/pdf` | `PdfImposition` | Upload PDF y generar pliegos |
| `/machines` | `MachinesCatalog` | CRUD de máquinas |
| `/papers` | `PapersCatalog` | CRUD de papeles |

---

## Componentes

### `App.jsx`
Componente raíz. Contiene:
- `ThemeProvider` con dark theme MUI
- `BrowserRouter` con rutas
- `Sidebar` con navegación con secciones ("Imposición", "Catálogos")

---

### `ImpositionCalculator.jsx`
**Pantalla principal.** Formulario de especificaciones + resultados.

**Funcionalidad:**
- Formulario con: nº páginas, ejemplares, dimensiones página/pliego, colores, encuadernación
- Toggle de método: **Óptimo (DP)** / **Rápido (Greedy)**
- Sección avanzada: selección de máquina/papel del catálogo
- Resultados: estadísticas (pliegos, páginas cubiertas, vacías, método)
- Lista de esquemas seleccionados (clickeables para preview)
- **SheetPreview** del esquema seleccionado
- Desglose de costes y tiempos (Fase 2)

**Estado:**
```
numPaginas, copies, anchoPagina, altoPagina, anchoPliego, altoPliego
frontColors, backColors, bindingType, optimize
selectedMachine, selectedPaper
phase1Result, phase2Result, selectedSchemePreview
```

**API llamada:** `POST /imposition/auto`

---

### `SheetPreview.jsx`
**Componente de visualización** del pliego con páginas posicionadas.

**Props:**

| Prop | Tipo | Default | Descripción |
|------|------|---------|-------------|
| `anchoPliego` | float | — | Ancho pliego (mm) |
| `altoPliego` | float | — | Alto pliego (mm) |
| `anchoPagina` | float | — | Ancho página (mm) |
| `altoPagina` | float | — | Alto página (mm) |
| `paginasAncho` | int | — | Columnas |
| `paginasAlto` | int | — | Filas |
| `sangrado` | float | 3 | Sangrado (mm) |
| `pinzas` | float | 10 | Zona de pinzas (mm) |
| `esTiraRetira` | bool | false | Mostrar front+back lado a lado |
| `sheetType` | string | 'Flat' | Work style |
| `pageLayout` | object | null | `{front:[[...]], back:[[...]]}` |
| `esquemaNombre` | string | '' | Nombre del esquema |
| `medianil` | float | 5 | Medianil entre páginas (mm) |

**Renderizado:**
1. Calcula escala para caber en 460×360px
2. Zona de pinzas (barra roja abajo)
3. Medianiles (barras dashed violetas)
4. Páginas con números, coloreadas según posición
5. Labels FRONT/BACK para WorkAndTurn
6. Barra de info: dimensiones + aprovechamiento %
7. Toggle Anverso/Reverso para SheetWork

**Colores de página:** `#dbeafe, #d1fae5, #fef9c3, #fce7f3, #ede9fe, #e0f2fe` (ciclo de 6)

---

### `SchemesCatalog.jsx`
Catálogo visual de esquemas con grid de tarjetas.

**Funcionalidad:**
- Grid responsive de tarjetas con chips (pág/pliego, layout, work_style)
- Botón de vista previa → abre Dialog con SheetPreview
- Botón de eliminar (solo para esquemas no-CIP4)
- Contador total de esquemas

---

### `MachinesCatalog.jsx`
CRUD de máquinas en formato tabla.

**Funcionalidad:**
- Tabla con: nombre, tipo, cuerpos, pliego máx., velocidad, €/h, maculatura
- Botón "Nueva Máquina" → Dialog con formulario
- Editar/Eliminar por fila
- Importación desde Imprenta (endpoint `/machines/import`)

---

### `PapersCatalog.jsx`
CRUD de papeles en formato tabla.

**Funcionalidad:**
- Tabla con: nombre, dimensiones, gramaje, precio/1000
- Botón "Nuevo Papel" → Dialog con formulario
- Editar/Eliminar por fila

---

### `PdfImposition.jsx`
Upload de PDF + generación de pliegos de imposición.

**Funcionalidad:**
- Zona de drag & drop para subir PDF (acepta solo `.pdf`)
- Muestra info del PDF subido: nombre, nº páginas, dimensiones
- Botón "Generar Pliegos PDF"
- Lista de archivos generados con botón de descarga

**Flujo:**
```
1. Upload → POST /pdf/upload → {filename, page_count, page_width, page_height}
2. Generate → POST /pdf/generate → {files: [{filename, url, type}]}
3. Download → GET /pdf/download/{filename} → binary PDF
```

---

## Servicios

Todos los servicios usan el cliente genérico `api.js`.

### `api.js`
Clase `ApiClient` con métodos estáticos:
- `get(endpoint)` — GET JSON
- `post(endpoint, data)` — POST JSON
- `put(endpoint, data)` — PUT JSON
- `delete(endpoint)` — DELETE
- `uploadFile(endpoint, file)` — POST multipart/form-data

Gestión de errores: lee `detail` del JSON de error FastAPI.

### Servicios específicos

| Servicio | Endpoint base | Métodos |
|----------|---------------|---------|
| `schemeService` | `/schemes/` | getAll, getById, create, update, delete, validate, import |
| `machineService` | `/machines/` | getAll, getById, create, update, delete, import |
| `paperService` | `/papers/` | getAll, getById, create, update, delete, import |
| `impositionService` | `/imposition/` | autoSchemes, fromSchemes, auto |
| `pdfService` | `/pdf/` | upload, generate, list, getDownloadUrl |

---

## Hook: `useShowComponentNames`

Implementado según las reglas del proyecto. Lee `localStorage.showComponentNames` y muestra el nombre del componente entre corchetes cuando está activo.

**Activar en consola del navegador:**
```javascript
localStorage.setItem('showComponentNames', 'true');
location.reload();
```

Se usa en todos los componentes que renderizan modales/dialogs:
- `ImpositionCalculator`
- `SchemesCatalog`
- `MachinesCatalog`
- `PapersCatalog`
- `PdfImposition`
