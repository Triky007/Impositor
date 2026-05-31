# 06 — Base de Datos SQLite

## Archivo

```
backend/data/impositor.db
```

Se crea automáticamente al arrancar el backend si no existe. Las tablas se crean con `CREATE TABLE IF NOT EXISTS`.

**Pragmas activos:**
- `journal_mode=WAL` — Write-Ahead Logging para mejor concurrencia
- `foreign_keys=ON` — Integridad referencial activa

---

## Diagrama ER

```
┌──────────────┐     ┌──────────────────┐     ┌──────────────┐
│   machines   │     │ imposition_jobs  │     │    papers    │
├──────────────┤     ├──────────────────┤     ├──────────────┤
│ id       PK  │◄────│ machine_id   FK  │     │ id       PK  │
│ name         │     │ paper_id     FK  │────►│ name         │
│ type         │     │ id           PK  │     │ width        │
│ print_units  │     │ name             │     │ height       │
│ max_sheet_w  │     │ num_pages        │     │ grammage     │
│ max_sheet_h  │     │ copies           │     │ price_per_1k │
│ min_sheet_w  │     │ page_width       │     │ created_at   │
│ min_sheet_h  │     │ page_height      │     │ updated_at   │
│ sheets/hour  │     │ sheet_width      │     └──────────────┘
│ setup_time   │     │ sheet_height     │
│ hourly_cost  │     │ front_colors     │     ┌──────────────┐
│ maculatura   │     │ back_colors      │     │   schemes    │
│ mac_avanzada │     │ binding_type     │     ├──────────────┤
│ mac_base_min │     │ result_json      │     │ id       PK  │
│ mac_coef_pl  │     │ source_pdf_path  │     │ name     UQ  │
│ mac_coef_mil │     │ created_at       │     │ xmf          │
│ cfa_%        │     └────────┬─────────┘     │ rows         │
│ created_at   │              │               │ cols         │
│ updated_at   │              │               │ pages_per_sh │
└──────────────┘     ┌────────┴─────────┐     │ layout       │
                     │ generated_pdfs   │     │ page_layout  │
                     ├──────────────────┤     │ page_rotatio │
                     │ id           PK  │     │ layout_rotat │
                     │ job_id       FK  │     │ work_style   │
                     │ filename         │     │ auto         │
                     │ file_path        │     │ description  │
                     │ side             │     │ config       │
                     │ work_style       │     │ created_at   │
                     │ created_at       │     │ updated_at   │
                     └──────────────────┘     └──────────────┘
```

---

## Tabla: `schemes`

Almacena los esquemas de imposición (CIP4 estándar y personalizados).

| Columna | Tipo SQLite | Constraints | Descripción |
|---------|-------------|-------------|-------------|
| `id` | TEXT | PK | ID único (ej: `CIP4_F8_7`) |
| `name` | TEXT | NOT NULL, UNIQUE | Nombre descriptivo |
| `xmf` | TEXT | — | Nombre para exportar a XMF |
| `rows` | INTEGER | NOT NULL | Filas del layout |
| `cols` | INTEGER | NOT NULL | Columnas del layout |
| `pages_per_sheet` | INTEGER | NOT NULL | Páginas por pliego (ambas caras) |
| `layout` | TEXT | — | Layout legible (ej: `2×2`) |
| `page_layout` | TEXT | NOT NULL | **JSON**: `{"front":[[...]],"back":[[...]]}` |
| `page_rotations` | TEXT | — | **JSON**: `{"front":[[0,180,...]],"back":[[...]]}` o `null` |
| `layout_rotated` | INTEGER | DEFAULT 0 | Boolean (0/1): intercambiar ancho/alto de página |
| `work_style` | TEXT | DEFAULT 'SheetWork' | `SheetWork`, `WorkAndTurn`, `Perfecting`, `FlatWork` |
| `auto` | INTEGER | DEFAULT 1 | Boolean (0/1): disponible para cálculo automático |
| `description` | TEXT | DEFAULT '' | Texto descriptivo |
| `config` | TEXT | NOT NULL | **JSON**: configuración visual completa |
| `created_at` | TEXT | NOT NULL | ISO 8601 datetime |
| `updated_at` | TEXT | NOT NULL | ISO 8601 datetime |

### Campos JSON en `page_layout`

```json
{
  "front": [[8, 1], [5, 4]],
  "back": [[6, 3], [7, 2]]
}
```

Cada array interno representa una fila. Los valores son números de página (1-indexed).

### Campos JSON en `config`

```json
{
  "sangrado": 3,
  "mostrar_sangrado": true,
  "pinzas": 10,
  "mostrar_pinzas": true,
  "desplazar_paginas": false,
  "medianiles_verticales": [5],
  "medianiles_horizontales": [5],
  "mostrar_medianiles": true,
  "tira_control": 10,
  "mostrar_tira_control": true,
  "work_style": "SheetWork"
}
```

---

## Tabla: `machines`

Almacena máquinas de impresión offset/digital.

| Columna | Tipo SQLite | Default | Descripción |
|---------|-------------|---------|-------------|
| `id` | TEXT | PK | ID único |
| `name` | TEXT | NOT NULL | Nombre de la máquina |
| `type` | TEXT | `Offset` | `Offset` o `Digital` |
| `print_units` | INTEGER | `4` | Cuerpos de impresión |
| `max_sheet_width` | REAL | — | Ancho máximo del pliego (mm) |
| `max_sheet_height` | REAL | — | Alto máximo del pliego (mm) |
| `min_sheet_width` | REAL | — | Ancho mínimo del pliego (mm) |
| `min_sheet_height` | REAL | — | Alto mínimo del pliego (mm) |
| `sheets_per_hour` | INTEGER | `10000` | Pliegos/hora |
| `setup_time` | INTEGER | `15` | Tiempo de arreglo (minutos) |
| `hourly_cost` | REAL | `80.0` | Coste por hora (€) |
| `maculatura` | INTEGER | `100` | Pliegos de maculatura por arranque |
| `maculatura_avanzada` | INTEGER | `0` | Boolean: usar fórmula avanzada |
| `maculatura_base_minima` | INTEGER | `5` | Base mínima (fórmula avanzada) |
| `maculatura_coef_planchas` | INTEGER | `40` | Coeficiente por plancha |
| `maculatura_coef_millar` | INTEGER | `5` | Coeficiente por millar |
| `cfa_percentage` | REAL | `0` | % CFA sobre coste/hora |
| `created_at` | TEXT | NOT NULL | ISO 8601 |
| `updated_at` | TEXT | NOT NULL | ISO 8601 |

---

## Tabla: `papers`

Almacena formatos de papel.

| Columna | Tipo SQLite | Default | Descripción |
|---------|-------------|---------|-------------|
| `id` | TEXT | PK | ID único |
| `name` | TEXT | NOT NULL | Nombre del papel |
| `width` | REAL | NOT NULL | Ancho del pliego (mm) |
| `height` | REAL | NOT NULL | Alto del pliego (mm) |
| `grammage` | INTEGER | — | Gramaje (g/m²) |
| `price_per_1000` | REAL | `0` | Precio por 1000 pliegos (€) |
| `created_at` | TEXT | NOT NULL | ISO 8601 |
| `updated_at` | TEXT | NOT NULL | ISO 8601 |

---

## Tabla: `imposition_jobs`

Historial de trabajos de imposición calculados.

| Columna | Tipo SQLite | Default | Descripción |
|---------|-------------|---------|-------------|
| `id` | TEXT | PK | UUID |
| `name` | TEXT | — | Nombre del trabajo |
| `created_at` | TEXT | NOT NULL | ISO 8601 |
| `num_pages` | INTEGER | NOT NULL | Páginas del documento |
| `copies` | INTEGER | `1` | Ejemplares |
| `page_width` | REAL | NOT NULL | Ancho página (mm) |
| `page_height` | REAL | NOT NULL | Alto página (mm) |
| `sheet_width` | REAL | NOT NULL | Ancho pliego (mm) |
| `sheet_height` | REAL | NOT NULL | Alto pliego (mm) |
| `front_colors` | INTEGER | `4` | Colores anverso |
| `back_colors` | INTEGER | `4` | Colores reverso |
| `binding_type` | TEXT | `gathering` | Tipo encuadernación |
| `machine_id` | TEXT | FK → machines | Máquina seleccionada |
| `paper_id` | TEXT | FK → papers | Papel seleccionado |
| `result_json` | TEXT | — | JSON con el resultado completo del cálculo |
| `source_pdf_path` | TEXT | — | Ruta al PDF fuente si se subió |

---

## Tabla: `generated_pdfs`

PDFs de imposición generados.

| Columna | Tipo SQLite | Constraints | Descripción |
|---------|-------------|-------------|-------------|
| `id` | TEXT | PK | UUID |
| `job_id` | TEXT | FK → imposition_jobs | Trabajo asociado |
| `filename` | TEXT | NOT NULL | Nombre del archivo |
| `file_path` | TEXT | NOT NULL | Ruta absoluta en el servidor |
| `side` | TEXT | — | `front`, `back`, `combined` |
| `work_style` | TEXT | — | Work style usado |
| `created_at` | TEXT | NOT NULL | ISO 8601 |

---

## Conversión de datos

La función `row_to_dict()` en `config/database.py` convierte las filas de SQLite:

1. **Parsea JSON** automáticamente en los campos `page_layout`, `page_rotations`, `config`
2. **Convierte INTEGER a boolean** en los campos `layout_rotated`, `auto`, `maculatura_avanzada`

Esto permite que el código trabaje con diccionarios Python nativos en lugar de strings JSON.
