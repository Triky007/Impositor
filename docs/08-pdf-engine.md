# 08 — Motor de Generación de PDFs

## Visión general

El motor de PDF toma un **PDF fuente** (arte final) y genera **pliegos de imposición** posicionando las páginas según el layout del esquema seleccionado.

Archivo: `backend/routes/pdf_imposition.py`

## Dependencias

| Librería | Uso |
|----------|-----|
| **pikepdf** | Crear PDFs de imposición, posicionar páginas con `add_overlay()` |
| **PyPDF2** | Leer metadatos del PDF fuente (nº páginas, mediabox/dimensiones) |

## Directorios de almacenamiento

```
backend/
├── uploads/              # PDFs fuente subidos
│   └── source_a1b2c3d4_archivo.pdf
│
└── data/
    └── impositions/      # PDFs de imposición generados
        ├── imposicion_front_archivo_20260531_120000_a1b2c3d4.pdf
        └── imposicion_back_archivo_20260531_120000_a1b2c3d4.pdf
```

## Flujo de trabajo

```
1. UPLOAD
   Cliente → POST /pdf/upload (multipart) → Guardar en uploads/
   → PyPDF2.PdfReader: extraer page_count, mediabox (→ mm)
   → Retornar: filename, page_count, page_width_mm, page_height_mm

2. GENERATE
   Cliente → POST /pdf/generate (JSON) → Abrir PDF con pikepdf
   → Calcular posiciones de cada celda en el pliego
   → Crear PDF(s) en blanco del tamaño del pliego
   → Posicionar páginas con add_overlay(src_page, Rectangle)
   → Guardar en data/impositions/

3. DOWNLOAD
   Cliente → GET /pdf/download/{filename} → FileResponse (inline)
```

## Cálculo de posiciones

### Conversión de unidades
```
1 mm = 2.83465 puntos PDF (1/72 pulgada)
MM_TO_PT = 2.83465
```

### Algoritmo de posicionamiento

```python
# 1. Convertir todo a puntos
sheet_w_pt = sheet_width_mm × MM_TO_PT
sheet_h_pt = sheet_height_mm × MM_TO_PT
page_w_pt  = page_width_mm × MM_TO_PT
page_h_pt  = page_height_mm × MM_TO_PT

# 2. Calcular medianiles
medianiles_v_pt = [m × MM_TO_PT for m in medianiles_verticales]
medianiles_h_pt = [m × MM_TO_PT for m in medianiles_horizontales]

# 3. Calcular área de contenido
content_w = cols × page_w_pt + sum(medianiles_v_pt[:cols-1])
content_h = rows × page_h_pt + sum(medianiles_h_pt[:rows-1])

# 4. Centrar en el pliego (respetando pinzas)
start_x = (sheet_w_pt - content_w) / 2
start_y = pinza_inf_pt + (sheet_h_pt - pinza_inf_pt - pinza_sup_pt - content_h) / 2

# 5. Calcular posición X de cada columna
col_positions = []
x = start_x
for c in range(cols):
    col_positions.append(x)
    x += page_w_pt
    if c < cols - 1:
        x += medianiles_v_pt[c]

# 6. Calcular posición Y de cada fila (desde arriba)
row_positions = []
y = start_y + content_h - page_h_pt
for r in range(rows):
    row_positions.append(y)
    y -= page_h_pt
    if r < rows - 1:
        y -= medianiles_h_pt[r]
```

### Posicionamiento de páginas en el PDF

```python
for r in range(rows):
    for c in range(cols):
        page_num = layout[idx]
        if page_num >= 1 and page_num <= total_pages:
            src_page = src_pdf.pages[page_num - 1]
            fx = col_positions[c]
            fy = row_positions[r]

            dst_page.add_overlay(
                src_page,
                Rectangle(fx, fy, fx + page_w_pt, fy + page_h_pt)
            )
```

## Generación según Work Style

### SheetWork (2 pasadas)
Se generan **2 PDFs** separados:
- `imposicion_front_*.pdf` — Con las páginas del `front_layout`
- `imposicion_back_*.pdf` — Con las páginas del `back_layout`

### WorkAndTurn (Tira y Retira)
Se genera **1 PDF** con 2 páginas:
- Página 1: Front layout
- Página 2: Back layout

### FlatWork (1 cara)
Se genera **1 PDF** solo con el `front_layout`.

## Nomenclatura de archivos generados

```
imposicion_[side]_[base_name]_[timestamp]_[unique_id].pdf

Donde:
  side      = front | back | (vacío para combined)
  base_name = nombre del PDF fuente sin prefijo "source_"
  timestamp = YYYYMMDD_HHMMSS
  unique_id = 8 caracteres hex aleatorios
```

Ejemplo:
```
imposicion_front_catalogo_20260531_143022_a1b2c3d4.pdf
```

## Pinzas en el PDF

Las pinzas se aplican en la zona **inferior** del pliego (zona de agarre de la máquina offset). El contenido se centra verticalmente entre la zona de pinzas y la zona de barra de color/tira de control.

```
┌──────────────────────────┐ ← Barra de color (pinza superior)
│                          │
│    ┌────┬────┐           │
│    │ p8 │ p1 │           │ ← Contenido centrado
│    ├────┼────┤           │
│    │ p5 │ p4 │           │
│    └────┴────┘           │
│                          │
├──────────────────────────┤ ← Zona de pinzas (pinza inferior)
│     PINZAS 10mm          │
└──────────────────────────┘
```

## Limitaciones actuales

1. No se aplican marcas de corte en el PDF generado (solo posicionamiento)
2. No se aplican rotaciones de página individuales
3. No se genera barra de color ni tiras de control
4. El sangrado no se "expande" — se confía en que el PDF fuente ya tiene bleed marks
5. No hay pre-visualización del PDF generado (se descarga directamente)

Estas limitaciones están planificadas para iteraciones futuras del motor.
