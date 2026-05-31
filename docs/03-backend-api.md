# 03 — API REST del Backend

> Base URL: `http://localhost:3010`
> Documentación interactiva: `http://localhost:3010/docs` (Swagger UI)

---

## 1. Health Check

### `GET /health`

Comprueba el estado del servicio y cuenta los registros.

**Response `200`:**
```json
{
  "status": "ok",
  "service": "Impositor",
  "version": "1.0.0",
  "database": "SQLite",
  "counts": {
    "schemes": 11,
    "machines": 0,
    "papers": 0
  }
}
```

---

## 2. Esquemas (`/schemes`)

### `GET /schemes/`

Lista todos los esquemas de imposición.

**Response `200`:** `Array<SchemeResponse>`
```json
[
  {
    "id": "CIP4_F8_7",
    "name": "F8-7",
    "xmf": "F8-7",
    "rows": 2,
    "cols": 2,
    "pages_per_sheet": 8,
    "layout": "2×2",
    "page_layout": {
      "front": [[8, 1], [5, 4]],
      "back": [[6, 3], [7, 2]]
    },
    "page_rotations": null,
    "layout_rotated": false,
    "work_style": "SheetWork",
    "auto": true,
    "description": "Esquema CIP4 estándar: 8 páginas (4 por cara). 2 dobleces (vertical + horizontal).",
    "config": {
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
    },
    "created_at": "2026-05-31T10:00:00",
    "updated_at": "2026-05-31T10:00:00"
  }
]
```

---

### `GET /schemes/{scheme_id}`

Obtiene un esquema por ID.

**Path params:** `scheme_id` (string)

**Response `200`:** `SchemeResponse` (mismo formato que arriba)

**Response `404`:**
```json
{ "detail": "Esquema 'XXXX' no encontrado" }
```

---

### `POST /schemes/`

Crea un nuevo esquema.

**Request Body:**
```json
{
  "id": "CUSTOM_F12_1",
  "name": "F12-1 Custom",
  "xmf": "F12-1",
  "rows": 3,
  "cols": 2,
  "pages_per_sheet": 12,
  "page_layout": {
    "front": [[12, 1], [9, 4], [8, 5]],
    "back": [[10, 3], [11, 2], [6, 7]]
  },
  "page_rotations": null,
  "layout_rotated": false,
  "work_style": "SheetWork",
  "auto": true,
  "description": "Esquema personalizado de 12 páginas",
  "config": {
    "sangrado": 3,
    "pinzas": 10,
    "medianiles_verticales": [5],
    "medianiles_horizontales": [5, 5],
    "work_style": "SheetWork"
  }
}
```

| Campo | Tipo | Requerido | Descripción |
|-------|------|:---------:|-------------|
| `id` | string | ✅ | ID único (ej: `CIP4_F8_7`, `CUSTOM_XXX`) |
| `name` | string | ✅ | Nombre descriptivo, debe ser único |
| `xmf` | string | ❌ | Nombre para exportación XMF (default: name) |
| `rows` | int ≥1 | ✅ | Filas del layout |
| `cols` | int ≥1 | ✅ | Columnas del layout |
| `pages_per_sheet` | int | ❌ | Auto-calculado desde page_layout si se omite |
| `page_layout` | object | ✅ | `{"front": [[...]], "back": [[...]]}` — Números de página |
| `page_rotations` | object | ❌ | `{"front": [[0,180,...]], "back": [[...]]}` — Rotaciones en grados |
| `layout_rotated` | bool | ❌ | `false` (default). Si true, se intercambian ancho/alto de página |
| `work_style` | string | ❌ | `SheetWork` (default), `WorkAndTurn`, `Perfecting`, `FlatWork` |
| `auto` | bool | ❌ | `true` (default). Si el esquema está disponible para selección automática |
| `description` | string | ❌ | Texto descriptivo |
| `config` | object | ❌ | Configuración visual (sangrado, pinzas, medianiles, etc.) |

**Response `201`:** `SchemeResponse`

**Response `409`:**
```json
{ "detail": "Ya existe un esquema con ID 'CUSTOM_F12_1'" }
```

---

### `PUT /schemes/{scheme_id}`

Actualiza un esquema existente. Solo se envían los campos a modificar.

**Request Body:** (campos opcionales)
```json
{
  "name": "F8-7 Modificado",
  "auto": false
}
```

**Response `200`:** `SchemeResponse` actualizado

---

### `DELETE /schemes/{scheme_id}`

Elimina un esquema.

**Response `200`:**
```json
{ "message": "Esquema 'CUSTOM_F12_1' eliminado" }
```

---

### `POST /schemes/validate`

Valida si un esquema es compatible con unas dimensiones de pliego/página.

**Request Body:**
```json
{
  "scheme_id": "CIP4_F8_7",
  "ancho_pliego": 700,
  "alto_pliego": 1000,
  "ancho_pagina": 210,
  "alto_pagina": 297,
  "machine_type": "Offset"
}
```

**Response `200`:**
```json
{
  "scheme_id": "CIP4_F8_7",
  "es_valido": true,
  "aprovechamiento": 71.45,
  "validacion": {
    "valido": true,
    "advertencias": [],
    "errores": [],
    "ancho_disponible": 700,
    "alto_disponible": 980,
    "ancho_necesario": 426,
    "alto_necesario": 600,
    "holgura_ancho": 274,
    "holgura_alto": 380,
    "zona_pinzas_mm": 10,
    "margenes_laterales_mm": 10,
    "margenes_verticales_mm": 15
  }
}
```

---

### `POST /schemes/import`

Importa esquemas desde Imprenta (formato MongoDB normalizado).

**Request Body:** `Array<object>` con los esquemas a importar

**Response `200`:**
```json
{
  "message": "Importación completada: 5 insertados, 2 actualizados",
  "inserted": 5,
  "updated": 2
}
```

---

## 3. Imposición (`/imposition`)

### `POST /imposition/schemes/auto` — Fase 1

Calcula automáticamente la mejor combinación de esquemas CIP4 para cubrir todas las páginas del documento.

**Request Body:**
```json
{
  "num_paginas": 32,
  "copies": 1000,
  "ancho_pagina": 210,
  "alto_pagina": 297,
  "ancho_pliego": 700,
  "alto_pliego": 1000,
  "front_colors": 4,
  "back_colors": 4,
  "machine_type": "Offset",
  "binding_type": "gathering",
  "print_units": 4,
  "optimize": true
}
```

| Campo | Tipo | Requerido | Default | Descripción |
|-------|------|:---------:|---------|-------------|
| `num_paginas` | int | ✅ | — | Total de páginas del documento |
| `copies` | int | ❌ | `1` | Número de ejemplares |
| `ancho_pagina` | float | ✅ | — | Ancho de la página en mm |
| `alto_pagina` | float | ✅ | — | Alto de la página en mm |
| `ancho_pliego` | float | ✅ | — | Ancho del pliego en mm |
| `alto_pliego` | float | ✅ | — | Alto del pliego en mm |
| `front_colors` | int | ❌ | `4` | Colores anverso (0=sin tinta, 1-4) |
| `back_colors` | int | ❌ | `4` | Colores reverso (0=sin tinta → FlatWork) |
| `machine_type` | string | ❌ | `null` | `Offset` o `Digital` |
| `binding_type` | string | ❌ | `gathering` | `none`, `gathering`, `collecting` |
| `print_units` | int | ❌ | `null` | Cuerpos de impresión (≥8 → Perfecting) |
| `optimize` | bool | ❌ | `true` | `true`=DP (óptimo), `false`=Greedy (rápido) |

**Response `200`:**
```json
{
  "selected_schemes": [
    {
      "scheme_id": "CIP4_F16_7",
      "name": "F16-7",
      "rows": 2,
      "cols": 4,
      "pages_per_sheet": 16,
      "work_style": "SheetWork",
      "layout_rotated": false,
      "count": 2,
      "aprovechamiento": 71.28,
      "page_layout": {
        "front": [[16, 1, 4, 13], [9, 8, 5, 12]],
        "back": [[14, 3, 2, 15], [11, 6, 7, 10]]
      },
      "page_rotations": null
    }
  ],
  "total_schemes": 2,
  "total_pages": 32,
  "empty_pages": 0,
  "validated_schemes_count": 7,
  "selected_scheme_ids": ["CIP4_F16_7", "CIP4_F16_7"],
  "scheme_counts": { "CIP4_F16_7": 2 },
  "optimization_method": "dynamic_programming",
  "waste_pages": 0
}
```

| Campo respuesta | Tipo | Descripción |
|-----------------|------|-------------|
| `selected_schemes` | array | Esquemas seleccionados con detalle |
| `total_schemes` | int | Total de pliegos tipo (sum de counts) |
| `total_pages` | int | Páginas cubiertas en total |
| `empty_pages` | int | Páginas vacías (desperdicio) |
| `validated_schemes_count` | int | Esquemas que pasaron la validación |
| `optimization_method` | string | `greedy` o `dynamic_programming` |
| `waste_pages` | int | Igual a `empty_pages` |

---

### `POST /imposition/from-schemes` — Fase 2

Calcula costes, tiempos y detalles a partir de esquemas ya seleccionados (output de Fase 1).

**Request Body:**
```json
{
  "schemes": [
    { "scheme_id": "CIP4_F16_7", "count": 2 }
  ],
  "copies": 1000,
  "num_paginas": 32,
  "ancho_pagina": 210,
  "alto_pagina": 297,
  "ancho_pliego": 700,
  "alto_pliego": 1000,
  "front_colors": 4,
  "back_colors": 4,
  "machine_id": "sm102",
  "paper_id": "papel_70x100_90g",
  "custom_setup_time": null,
  "custom_sheets_per_hour": null,
  "custom_maculatura": null,
  "custom_hourly_cost": null
}
```

| Campo | Tipo | Requerido | Descripción |
|-------|------|:---------:|-------------|
| `schemes` | array | ✅ | `[{scheme_id, count}]` |
| `copies` | int | ✅ | Ejemplares |
| `num_paginas` | int | ✅ | Páginas del documento |
| `ancho/alto_pagina` | float | ✅ | Dimensiones de página (mm) |
| `ancho/alto_pliego` | float | ✅ | Dimensiones del pliego (mm) |
| `front/back_colors` | int | ❌ | Colores por cara (default: 4) |
| `machine_id` | string | ❌ | ID de máquina del catálogo |
| `paper_id` | string | ❌ | ID de papel del catálogo |
| `custom_*` | int/float | ❌ | Override de parámetros de máquina |

**Response `200`:**
```json
{
  "machine_id": "sm102",
  "machine_name": "Speedmaster 102",
  "machine_type": "Offset",
  "copies": 1000,
  "schemes_used": [
    {
      "scheme_id": "CIP4_F16_7",
      "scheme_name": "F16-7",
      "rows": 2,
      "cols": 4,
      "pages_per_sheet": 16,
      "num_sheets": 2,
      "total_pages": 32,
      "work_style": "SheetWork",
      "es_tira_retira": false,
      "plates_needed": 16,
      "needs_two_passes": false,
      "page_layout": { "front": [...], "back": [...] },
      "page_rotations": null,
      "layout_rotated": false,
      "config": { ... }
    }
  ],
  "total_sheets": 2,
  "total_physical_sheets": 2000,
  "total_plates": 16,
  "total_maculatura": 200,
  "total_paper": 2200,
  "paper_id": "papel_70x100_90g",
  "paper_name": "Estucado Mate 90g 70×100",
  "paper_cost_per_1000": 45.0,
  "paper_weight_kg": 126.0,
  "setup_time_minutes": 15.0,
  "printing_time_minutes": 13.2,
  "total_time_minutes": 43.2,
  "total_time_hours": 0.72,
  "cfa_cost": 0,
  "printing_cost": 57.6,
  "paper_cost": 99.0,
  "plates_cost": null,
  "maculatura_cost": 9.0,
  "total_cost": 156.6,
  "colors_front": 4,
  "colors_back": 4,
  "hourly_cost": 80,
  "sheets_per_hour": 10000,
  "num_paginas": 32,
  "is_workandturn": false,
  "plate_changes": 4,
  "pure_printing_time_minutes": 13.2,
  "esquemas_utilizados": [
    {
      "scheme_id": "CIP4_F16_7",
      "scheme_name": "F16-7",
      "rows": 2, "cols": 4,
      "pages_per_sheet": 16,
      "num_sheets": 2,
      "total_pages": 32,
      "work_style": "SheetWork"
    }
  ],
  "calculo_pliegos_info": {
    "version": "impositor",
    "total_pages_covered": 32,
    "empty_pages": 0
  }
}
```

---

### `POST /imposition/auto` — Fase 1 + Fase 2 combinado

Ejecuta Fase 1 (selección de esquemas) + Fase 2 (costes y tiempos) en una sola llamada.

**Request Body:**
```json
{
  "copies": 1000,
  "num_paginas": 48,
  "ancho_pagina": 148.5,
  "alto_pagina": 210,
  "machine_id": "sm102",
  "paper_id": "papel_52x70_115g",
  "colors_front": 4,
  "colors_back": 4,
  "binding_type": "gathering",
  "ancho_pliego": 520,
  "alto_pliego": 700,
  "optimize": true
}
```

**Response `200`:**
```json
{
  "phase1": { ... },
  "phase2": { ... }
}
```

Donde `phase1` tiene la estructura de `SchemesAutoResponse` y `phase2` la de `ImpositionFromSchemesResponse`.

---

## 4. Máquinas (`/machines`)

### `GET /machines/`
Lista todas las máquinas.

### `GET /machines/{machine_id}`
Obtiene una máquina por ID.

### `POST /machines/`

**Request Body:**
```json
{
  "id": "sm102",
  "name": "Speedmaster 102",
  "type": "Offset",
  "print_units": 4,
  "max_sheet_width": 720,
  "max_sheet_height": 1020,
  "min_sheet_width": 210,
  "min_sheet_height": 280,
  "sheets_per_hour": 13000,
  "setup_time": 15,
  "hourly_cost": 95.0,
  "maculatura": 150,
  "maculatura_avanzada": false,
  "maculatura_base_minima": 5,
  "maculatura_coef_planchas": 40,
  "maculatura_coef_millar": 5,
  "cfa_percentage": 0
}
```

| Campo | Tipo | Default | Descripción |
|-------|------|---------|-------------|
| `id` | string | — | ID único |
| `name` | string | — | Nombre descriptivo |
| `type` | string | `Offset` | `Offset` o `Digital` |
| `print_units` | int | `4` | Cuerpos de impresión |
| `max_sheet_width` | float | — | Ancho máx. pliego (mm) |
| `max_sheet_height` | float | — | Alto máx. pliego (mm) |
| `min_sheet_width` | float | — | Ancho mín. pliego (mm) |
| `min_sheet_height` | float | — | Alto mín. pliego (mm) |
| `sheets_per_hour` | int | `10000` | Velocidad de impresión |
| `setup_time` | int | `15` | Tiempo de arreglo (minutos) |
| `hourly_cost` | float | `80.0` | Coste por hora (€) |
| `maculatura` | int | `100` | Pliegos de maculatura por arranque |
| `maculatura_avanzada` | bool | `false` | Usar fórmula avanzada |
| `maculatura_base_minima` | int | `5` | Base mínima (avanzada) |
| `maculatura_coef_planchas` | int | `40` | Coef. planchas (avanzada) |
| `maculatura_coef_millar` | int | `5` | Coef. millar (avanzada) |
| `cfa_percentage` | float | `0` | % CFA sobre coste/hora |

### `PUT /machines/{machine_id}`
Actualiza máquina (campos opcionales).

### `DELETE /machines/{machine_id}`
Elimina máquina.

### `POST /machines/import`
Importa máquinas desde Imprenta.

---

## 5. Papeles (`/papers`)

### `GET /papers/`
Lista todos los papeles.

### `GET /papers/{paper_id}`
Obtiene un papel por ID.

### `POST /papers/`

**Request Body:**
```json
{
  "id": "papel_70x100_90g",
  "name": "Estucado Mate 90g 70×100",
  "width": 700,
  "height": 1000,
  "grammage": 90,
  "price_per_1000": 45.0
}
```

| Campo | Tipo | Default | Descripción |
|-------|------|---------|-------------|
| `id` | string | — | ID único |
| `name` | string | — | Nombre descriptivo |
| `width` | float | — | Ancho del pliego (mm) |
| `height` | float | — | Alto del pliego (mm) |
| `grammage` | int | `null` | Gramaje (g/m²) |
| `price_per_1000` | float | `0` | Precio por millar (€) |

### `PUT /papers/{paper_id}`
Actualiza papel.

### `DELETE /papers/{paper_id}`
Elimina papel.

### `POST /papers/import`
Importa papeles desde Imprenta (acepta formato MongoDB con campos `descriptive_name`, `dimension_width`, `dimension_height`, `weight`).

---

## 6. PDF (`/pdf`)

### `POST /pdf/upload`

Sube un PDF fuente para imposición. Enviar como `multipart/form-data` con campo `file`.

**Response `200`:**
```json
{
  "filename": "source_a1b2c3d4_catalogo.pdf",
  "original_name": "catalogo.pdf",
  "page_count": 32,
  "page_width_mm": 210.0,
  "page_height_mm": 297.0,
  "file_size": 4587231
}
```

---

### `POST /pdf/generate`

Genera PDFs de imposición con las páginas del PDF fuente posicionadas según el layout.

**Request Body:**
```json
{
  "source_filename": "source_a1b2c3d4_catalogo.pdf",
  "sheet_width_mm": 700,
  "sheet_height_mm": 1000,
  "page_width_mm": 210,
  "page_height_mm": 297,
  "front_layout": [8, 1, 5, 4],
  "back_layout": [6, 3, 7, 2],
  "rows": 2,
  "cols": 2,
  "layout_rotated": false,
  "config": {
    "sangrado": 3,
    "pinzas": 10,
    "medianiles_verticales": [5],
    "medianiles_horizontales": [5],
    "work_style": "SheetWork"
  }
}
```

| Campo | Tipo | Requerido | Descripción |
|-------|------|:---------:|-------------|
| `source_filename` | string | ✅ | Nombre del PDF subido (de `/pdf/upload`) |
| `sheet_width_mm` | float | ✅ | Ancho del pliego (mm) |
| `sheet_height_mm` | float | ✅ | Alto del pliego (mm) |
| `page_width_mm` | float | ✅ | Ancho de página (mm) |
| `page_height_mm` | float | ✅ | Alto de página (mm) |
| `front_layout` | int[] | ✅ | Números de página para el anverso |
| `back_layout` | int[] | ✅ | Números de página para el reverso |
| `rows` | int | ✅ | Filas |
| `cols` | int | ✅ | Columnas |
| `layout_rotated` | bool | ❌ | `false` (default) |
| `config` | object | ❌ | Configuración de imposición |

**Config object:**

| Campo | Tipo | Default | Descripción |
|-------|------|---------|-------------|
| `sangrado` | float | `3` | Sangrado en mm |
| `pinzas` | float/object | `10` | Zona de pinzas (mm) o `{"superior":10,"inferior":10,...}` |
| `medianiles_verticales` | float[] | `[]` | Medianiles verticales entre columnas (mm) |
| `medianiles_horizontales` | float[] | `[]` | Medianiles horizontales entre filas (mm) |
| `medianiles` | object | `{"horizontal":5,"vertical":5}` | Default si no se especifican individuales |
| `work_style` | string | `SheetWork` | `SheetWork`, `WorkAndTurn`, `Perfecting`, `FlatWork` |
| `mostrar_marcas_corte` | bool | `true` | Marcas de corte en el PDF |
| `mostrar_marcas_registro` | bool | `true` | Marcas de registro |
| `page_rotations` | object | `null` | `{"front":[[0,180],[0,180]],"back":[[...]]}` |

**Response `200`:**
```json
{
  "success": true,
  "files": [
    {
      "filename": "imposicion_front_catalogo_20260531_120000_a1b2c3d4.pdf",
      "url": "/pdf/download/imposicion_front_catalogo_20260531_120000_a1b2c3d4.pdf",
      "type": "front"
    },
    {
      "filename": "imposicion_back_catalogo_20260531_120000_a1b2c3d4.pdf",
      "url": "/pdf/download/imposicion_back_catalogo_20260531_120000_a1b2c3d4.pdf",
      "type": "back"
    }
  ]
}
```

> En `WorkAndTurn` se genera **un solo** archivo de tipo `combined`.

---

### `GET /pdf/download/{filename}`

Descarga un PDF de imposición generado. Retorna `application/pdf` inline.

---

### `GET /pdf/list`

Lista todos los PDFs generados.

**Response `200`:**
```json
[
  {
    "filename": "imposicion_front_catalogo_20260531_120000_a1b2c3d4.pdf",
    "url": "/pdf/download/imposicion_front_catalogo_20260531_120000_a1b2c3d4.pdf",
    "size": 2847192,
    "created": "2026-05-31T12:00:00"
  }
]
```

---

## Códigos de error comunes

| Código | Situación |
|:------:|-----------|
| `400` | Parámetros inválidos, esquemas incompatibles |
| `404` | Recurso no encontrado (esquema, máquina, papel, PDF) |
| `409` | Conflicto: ID o nombre ya existe |
| `500` | Error interno del servidor |

Formato de error:
```json
{ "detail": "Mensaje descriptivo del error" }
```
