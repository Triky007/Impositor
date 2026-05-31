# 04 — Motor de Imposición

## Visión general

El motor de imposición es el **componente más crítico** de Impositor. Se encuentra en `backend/services/imposition_engine.py` y se encarga de:

1. **Validar** qué esquemas CIP4 son compatibles con las dimensiones dadas
2. **Seleccionar** la combinación óptima de esquemas para cubrir todas las páginas
3. **Calcular** costes y tiempos de producción

## Pipeline de cálculo

```
Entrada (dimensiones, nº páginas)
         │
         ▼
┌─────────────────────┐
│  1. GET_VALIDATED    │  Obtiene todos los esquemas del catálogo
│     SCHEMES          │  y los valida contra las dimensiones
└──────────┬──────────┘
           │ esquemas válidos
           ▼
┌─────────────────────┐
│  2. FILTRAR POR     │  Filtra según:
│     WORK_STYLE      │  - back_colors=0 → solo FlatWork
│                     │  - print_units≥8 → solo Perfecting
│                     │  - otros → excluir Perfecting + FlatWork
└──────────┬──────────┘
           │ esquemas filtrados
           ▼
┌─────────────────────┐
│  3. ORDENAR         │  Ordena por pages_per_sheet desc,
│                     │  luego por aprovechamiento desc
└──────────┬──────────┘
           │
     ┌─────┴─────┐
     │           │
     ▼           ▼
┌─────────┐ ┌─────────┐
│ GREEDY  │ │   DP    │  Según flag optimize=true/false
│ O(n×p)  │ │O(n×p×d) │
└────┬────┘ └────┬────┘
     │           │
     └─────┬─────┘
           │
           ▼
┌─────────────────────┐
│  4. RESULTADO       │  selected_schemes, total_pages,
│                     │  empty_pages, method
└─────────────────────┘
```

## 1. Validación de esquemas

Función: `validate_scheme_for_dimensions()`

Para cada esquema del catálogo, verifica que las páginas (con sangrado) **no excedan** el pliego ni **invadan** las zonas de pinzas o barra de color.

### Reglas de validación

| Regla | Comprobación |
|-------|-------------|
| **Ancho** | `(ancho_pagina + sangrado×2) × cols ≤ ancho_pliego` |
| **Alto total** | `(alto_pagina + sangrado×2) × rows ≤ alto_pliego` |
| **Pinzas + barra** | `(alto_pagina + sangrado×2) × rows ≤ alto_pliego - pinzas - barra_color` |

- `sangrado` = 3mm por defecto
- `pinzas` = 10mm para Offset, 0mm para Digital
- `barra_color` = 10mm (fija)

### Aprovechamiento

```
aprovechamiento = (area_pagina × paginas_por_cara / area_pliego) × 100

Para WorkAndTurn:
aprovechamiento = (area_pagina × paginas_por_cara × 2 / area_pliego) × 100
```

Si `layout_rotated = true`, se intercambian ancho y alto de la página antes de validar.

---

## 2. Selección Greedy

Función: `_select_greedy()`

**Algoritmo idéntico al de Imprenta.** Selección descendente:

```
esquemas_ordenados = sorted(esquemas, key=pages_per_sheet, reverse=True)
paginas_restantes = num_paginas

while paginas_restantes > 0:
    for esquema in esquemas_ordenados:
        if esquema.pages_per_sheet <= paginas_restantes:
            seleccionar(esquema)
            paginas_restantes -= esquema.pages_per_sheet
            break
    else:
        seleccionar(esquema_mas_pequeño)
        paginas_restantes -= esquema_mas_pequeño.pages_per_sheet
```

### Características
- **Complejidad**: O(n × p/min_pps) donde n = nº esquemas, p = páginas
- **Ventaja**: Muy rápido
- **Desventaja**: No garantiza mínimo desperdicio

### Ejemplo
Para 20 páginas con esquemas [16, 8, 4, 2]:
- Greedy: 16 + 4 = 20 ✅ (0 desperdicio, 2 pliegos)
- Pero para 22: 16 + 8 = 24 (2 desperdicio) — DP puede encontrar 16 + 4 + 2 = 22 (0 desperdicio)

---

## 3. Programación Dinámica (DP)

Función: `_select_dynamic_programming()`

**Algoritmo nuevo en Impositor.** Usa el paradigma de "cambio de monedas" (coin change):

### Modelado del problema

```
Monedas (denominations) = valores únicos de pages_per_sheet → [2, 4, 8, 16]
Target = num_paginas
Objetivo = encontrar la combinación que cubre ≥ target con mínimo exceso
```

### Algoritmo

```python
# 1. Construir tabla DP
max_target = num_paginas + max(denominations)
dp[0] = 0  # 0 pliegos para 0 páginas
dp[i] = INF  # inicialmente imposible

for target in 1..max_target:
    for denom in denominations:
        if dp[target - denom] + 1 < dp[target]:
            dp[target] = dp[target - denom] + 1
            dp_parent[target] = (target - denom, denom)

# 2. Buscar mejor solución
for target in num_paginas..max_target:
    score = (target - num_paginas, dp[target])  # (desperdicio, nº pliegos)
    if score < best_score:
        best = target

# 3. Reconstruir la combinación desde dp_parent
```

### Características
- **Complejidad**: O(max_target × |denominations|)
- **Ventaja**: Minimiza desperdicio de forma **óptima**
- **Desventaja**: Más lento (pero aún O(ms) para documentos típicos)
- **Fallback**: Si DP no encuentra solución, usa Greedy automáticamente

### Criterio de optimización

Se minimiza la tupla `(desperdicio, nº_pliegos)` en orden lexicográfico:
1. Primero minimiza páginas vacías (waste)
2. A igualdad de waste, minimiza el número total de pliegos

---

## 4. Filtrado por Work Style

El motor filtra los esquemas según la configuración de la máquina:

| Condición | Esquemas permitidos |
|-----------|---------------------|
| `back_colors = 0` | Solo `FlatWork` |
| `print_units ≥ 8` y `back_colors > 0` | Solo `Perfecting` |
| `print_units < 8` y `back_colors > 0` | `SheetWork` + `WorkAndTurn` (excluye Perfecting y FlatWork) |

---

## 5. Cálculo de costes y tiempos

Función: `calculate_costs_from_schemes()`

### Pliegos físicos

```
Para SheetWork/Perfecting:
  physical_sheets = num_sheets × copies

Para WorkAndTurn:
  physical_sheets = ceil(num_sheets × copies / 2)  # 2 ejemplares por pliego
```

### Planchas

```
Para WorkAndTurn:
  plates = front_colors × num_sheets  # Solo anverso (retira reutiliza)

Para SheetWork/Perfecting:
  plates = (front_colors + back_colors) × num_sheets
```

### Maculatura

**Simple:**
```
total_maculatura = total_sheets × maculatura_por_arranque
```

**Avanzada** (si `maculatura_avanzada = true`):
```
total_maculatura = base_minima + (coef_planchas × total_planchas) + (coef_millar × ceil(physical_sheets / 1000))
```

### Tiempos

```
# ¿Necesita dos pasadas?
two_passes = back_colors > 0 AND (front_colors + back_colors > print_units)

effective_sheets = physical_sheets × (2 if two_passes else 1)
total_to_print = effective_sheets + maculatura

pure_printing_time = total_to_print / sheets_per_hour  (en horas)

plate_changes = ceil(total_plates / print_units)
plate_change_time = setup_time × 0.5 × plate_changes

total_time = setup_time + plate_change_time + pure_printing_time
```

### Costes

```
cfa_cost = hourly_cost × cfa_percentage / 100
printing_cost = hourly_cost × total_time_hours
paper_cost = (price_per_1000 / 1000) × total_paper
maculatura_cost = (price_per_1000 / 1000) × total_maculatura

total_cost = cfa_cost + printing_cost + paper_cost
```

### Peso del papel

```
sheet_area_m2 = (ancho_pliego/1000) × (alto_pliego/1000)
sheet_weight_kg = grammage × sheet_area_m2 / 1000
total_weight = sheet_weight_kg × physical_sheets
```
