# 05 — Esquemas CIP4 Estándar

## Qué es CIP4

CIP4 (International Cooperation for the Integration of Processes in Prepress, Press and Postpress) define nomenclaturas estándar para esquemas de plegado en la industria gráfica.

La notación **F{n}-{v}** indica:
- **F**: Folding (plegado)
- **n**: Número total de páginas del cuadernillo
- **v**: Variante de plegado

## Esquemas incluidos en Impositor

### Esquemas de plegado (SheetWork — 2 pasadas)

#### F2-1 — Díptico simple
- **Páginas/pliego**: 2 (1 por cara)
- **Layout**: 1×1
- **Dobleces**: 0

```
FRONT:         BACK:
┌─────┐        ┌─────┐
│  1  │        │  2  │
└─────┘        └─────┘
```

`page_layout: {"front": [[1]], "back": [[2]]}`

---

#### F4-1 — Cuadernillo de 4 páginas
- **Páginas/pliego**: 4 (2 por cara)
- **Layout**: 2×1
- **Dobleces**: 1 (vertical)

```
FRONT:            BACK:
┌─────┬─────┐    ┌─────┬─────┐
│  4  │  1  │    │  2  │  3  │
└─────┴─────┘    └─────┴─────┘
```

`page_layout: {"front": [[4, 1]], "back": [[2, 3]]}`

**Medianiles**: 1 vertical (5mm)

---

#### F8-7 — Cuadernillo de 8 páginas
- **Páginas/pliego**: 8 (4 por cara)
- **Layout**: 2×2
- **Dobleces**: 2 (vertical + horizontal)

```
FRONT:                BACK:
┌─────┬─────┐        ┌─────┬─────┐
│  8  │  1  │        │  6  │  3  │
├─────┼─────┤        ├─────┼─────┤
│  5  │  4  │        │  7  │  2  │
└─────┴─────┘        └─────┴─────┘
```

`page_layout: {"front": [[8, 1], [5, 4]], "back": [[6, 3], [7, 2]]}`

**Medianiles**: 1 vertical (5mm), 1 horizontal (5mm)

---

#### F16-7 — Cuadernillo de 16 páginas
- **Páginas/pliego**: 16 (8 por cara)
- **Layout**: 4×2
- **Dobleces**: 3

```
FRONT:                            BACK:
┌─────┬─────┬─────┬─────┐       ┌─────┬─────┬─────┬─────┐
│ 16  │  1  │  4  │ 13  │       │ 14  │  3  │  2  │ 15  │
├─────┼─────┼─────┼─────┤       ├─────┼─────┼─────┼─────┤
│  9  │  8  │  5  │ 12  │       │ 11  │  6  │  7  │ 10  │
└─────┴─────┴─────┴─────┘       └─────┴─────┴─────┴─────┘
```

`page_layout: {"front": [[16,1,4,13],[9,8,5,12]], "back": [[14,3,2,15],[11,6,7,10]]}`

**Medianiles**: 3 verticales (5, 10, 5 mm), 1 horizontal (5mm)

---

### Variantes WorkAndTurn (Tira y Retira)

Mismos layouts que los anteriores pero con `work_style: "WorkAndTurn"`. En este modo, el pliego se imprime por un lado, se gira sobre su eje horizontal y se imprime por el otro lado con la **misma plancha**. Ahorra planchas (solo front_colors).

| ID | Nombre | Pág/pliego |
|-----|--------|:----------:|
| `CIP4_F4_1_WT` | F4-1 Tira/Retira | 4 |
| `CIP4_F8_7_WT` | F8-7 Tira/Retira | 8 |

---

### Variantes Perfecting (Retiración)

Para máquinas con ≥8 cuerpos de impresión que imprimen ambas caras en una sola pasada.

| ID | Nombre | Pág/pliego |
|-----|--------|:----------:|
| `CIP4_F8_7_PERF` | F8-7 Perfecting | 8 |
| `CIP4_F16_7_PERF` | F16-7 Perfecting | 16 |

---

### Esquemas FlatWork (1 cara)

Para trabajos de una sola cara: posters, flyers, láminas.

| ID | Nombre | Pág/pliego | Layout |
|-----|--------|:----------:|--------|
| `CIP4_1UP_FLAT` | 1-UP FlatWork | 1 | 1×1 |
| `CIP4_2UP_FLAT` | 2-UP FlatWork | 2 | 2×1 |
| `CIP4_4UP_FLAT` | 4-UP FlatWork | 4 | 2×2 |

```
4-UP FLAT (front only):
┌─────┬─────┐
│  1  │  2  │
├─────┼─────┤
│  3  │  4  │
└─────┴─────┘
```

`page_layout: {"front": [[1, 2], [3, 4]]}`

---

## Resumen de todos los esquemas

| ID | Nombre | Pág | Layout | Work Style | Auto |
|----|--------|:---:|:------:|------------|:----:|
| `CIP4_F2_1` | F2-1 | 2 | 1×1 | SheetWork | ✅ |
| `CIP4_F4_1` | F4-1 | 4 | 2×1 | SheetWork | ✅ |
| `CIP4_F8_7` | F8-7 | 8 | 2×2 | SheetWork | ✅ |
| `CIP4_F16_7` | F16-7 | 16 | 4×2 | SheetWork | ✅ |
| `CIP4_F4_1_WT` | F4-1 Tira/Retira | 4 | 2×1 | WorkAndTurn | ✅ |
| `CIP4_F8_7_WT` | F8-7 Tira/Retira | 8 | 2×2 | WorkAndTurn | ✅ |
| `CIP4_F8_7_PERF` | F8-7 Perfecting | 8 | 2×2 | Perfecting | ✅ |
| `CIP4_F16_7_PERF` | F16-7 Perfecting | 16 | 4×2 | Perfecting | ✅ |
| `CIP4_1UP_FLAT` | 1-UP FlatWork | 1 | 1×1 | FlatWork | ✅ |
| `CIP4_2UP_FLAT` | 2-UP FlatWork | 2 | 2×1 | FlatWork | ✅ |
| `CIP4_4UP_FLAT` | 4-UP FlatWork | 4 | 2×2 | FlatWork | ✅ |

## Config por defecto de cada esquema

Todos los esquemas CIP4 se crean con esta configuración base:

```json
{
  "sangrado": 3,
  "mostrar_sangrado": true,
  "pinzas": 10,
  "mostrar_pinzas": true,
  "desplazar_paginas": false,
  "medianiles_verticales": [...],
  "medianiles_horizontales": [...],
  "mostrar_medianiles": true,
  "tira_control": 10,
  "mostrar_tira_control": true,
  "work_style": "..."
}
```

## Cómo añadir esquemas personalizados

```bash
curl -X POST http://localhost:3010/schemes/ \
  -H "Content-Type: application/json" \
  -d '{
    "id": "CUSTOM_F6_1",
    "name": "F6-1 Custom",
    "rows": 3,
    "cols": 1,
    "page_layout": {
      "front": [[6], [1], [4]],
      "back": [[5], [2], [3]]
    },
    "work_style": "SheetWork",
    "auto": true,
    "description": "Esquema personalizado de 6 páginas en columna"
  }'
```
