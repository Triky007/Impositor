"""
Servicio de esquemas de imposición con SQLite.
Incluye esquemas CIP4 estándar y funcionalidad de importación.
"""
import json
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any

from config.database import get_connection, row_to_dict
from utils.logger import log_info, log_error


# =============================================================================
# Esquemas CIP4 estándar para seed
# =============================================================================

CIP4_STANDARD_SCHEMES = [
    {
        "id": "CIP4_F2_1",
        "name": "F2-1",
        "xmf": "F2-1",
        "rows": 1,
        "cols": 1,
        "pages_per_sheet": 2,
        "page_layout": {"front": [[1]], "back": [[2]]},
        "page_rotations": {"front": [[0]], "back": [[0]]},
        "layout_rotated": False,
        "work_style": "SheetWork",
        "auto": True,
        "description": "Esquema CIP4 estándar: 2 páginas (1 por cara). Formato díptico simple.",
        "config": {
            "sangrado": 3, "mostrar_sangrado": True,
            "pinzas": 10, "mostrar_pinzas": True,
            "desplazar_paginas": False,
            "medianiles_verticales": [], "medianiles_horizontales": [],
            "mostrar_medianiles": True,
            "tira_control": 10, "mostrar_tira_control": True,
            "work_style": "SheetWork",
            "folds": [],
            "spine": None
        }
    },
    {
        "id": "CIP4_F4_1",
        "name": "F4-1",
        "xmf": "F4-1",
        "rows": 1,
        "cols": 2,
        "pages_per_sheet": 4,
        "page_layout": {"front": [[4, 1]], "back": [[2, 3]]},
        "page_rotations": {"front": [[180, 0]], "back": [[0, 180]]},
        "layout_rotated": False,
        "work_style": "SheetWork",
        "auto": True,
        "description": "Esquema CIP4 estándar: 4 páginas (2 por cara). 1 doblez vertical.",
        "config": {
            "sangrado": 3, "mostrar_sangrado": True,
            "pinzas": 10, "mostrar_pinzas": True,
            "desplazar_paginas": False,
            "medianiles_verticales": [5], "medianiles_horizontales": [],
            "mostrar_medianiles": True,
            "tira_control": 10, "mostrar_tira_control": True,
            "work_style": "SheetWork",
            "folds": [
                {"orientation": "vertical", "index": 0, "is_spine": True}
            ],
            "spine": {"orientation": "vertical", "fold_index": 0}
        }
    },
    {
        "id": "CIP4_F8_7",
        "name": "F8-7",
        "xmf": "F8-7",
        "rows": 2,
        "cols": 2,
        "pages_per_sheet": 8,
        "page_layout": {
            "front": [[8, 1], [5, 4]],
            "back": [[6, 3], [7, 2]]
        },
        "page_rotations": {
            "front": [[180, 0], [0, 180]],
            "back": [[0, 180], [180, 0]]
        },
        "layout_rotated": False,
        "work_style": "SheetWork",
        "auto": True,
        "description": "Esquema CIP4 estándar: 8 páginas (4 por cara). 2 dobleces (vertical + horizontal).",
        "config": {
            "sangrado": 3, "mostrar_sangrado": True,
            "pinzas": 10, "mostrar_pinzas": True,
            "desplazar_paginas": False,
            "medianiles_verticales": [5], "medianiles_horizontales": [5],
            "mostrar_medianiles": True,
            "tira_control": 10, "mostrar_tira_control": True,
            "work_style": "SheetWork",
            "folds": [
                {"orientation": "vertical", "index": 0, "is_spine": True},
                {"orientation": "horizontal", "index": 0, "is_spine": False}
            ],
            "spine": {"orientation": "vertical", "fold_index": 0}
        }
    },
    {
        "id": "CIP4_F16_7",
        "name": "F16-7",
        "xmf": "F16-7",
        "rows": 2,
        "cols": 4,
        "pages_per_sheet": 16,
        "page_layout": {
            "front": [[16, 1, 4, 13], [9, 8, 5, 12]],
            "back": [[14, 3, 2, 15], [11, 6, 7, 10]]
        },
        "page_rotations": {
            "front": [[180, 0, 180, 0], [0, 180, 0, 180]],
            "back": [[0, 180, 0, 180], [180, 0, 180, 0]]
        },
        "layout_rotated": False,
        "work_style": "SheetWork",
        "auto": True,
        "description": "Esquema CIP4 estándar: 16 páginas (8 por cara). 3 dobleces.",
        "config": {
            "sangrado": 3, "mostrar_sangrado": True,
            "pinzas": 10, "mostrar_pinzas": True,
            "desplazar_paginas": False,
            "medianiles_verticales": [5, 10, 5], "medianiles_horizontales": [5],
            "mostrar_medianiles": True,
            "tira_control": 10, "mostrar_tira_control": True,
            "work_style": "SheetWork",
            "folds": [
                {"orientation": "vertical", "index": 0, "is_spine": True},
                {"orientation": "vertical", "index": 1, "is_spine": False},
                {"orientation": "vertical", "index": 2, "is_spine": True},
                {"orientation": "horizontal", "index": 0, "is_spine": False}
            ],
            "spine": {"orientation": "vertical", "fold_indices": [0, 2]}
        }
    },
    # WorkAndTurn variants
    {
        "id": "CIP4_F4_1_WT",
        "name": "F4-1 Tira/Retira",
        "xmf": "F4-1",
        "rows": 1,
        "cols": 2,
        "pages_per_sheet": 4,
        "page_layout": {"front": [[4, 1]], "back": [[2, 3]]},
        "page_rotations": {"front": [[180, 0]], "back": [[0, 180]]},
        "layout_rotated": False,
        "work_style": "WorkAndTurn",
        "auto": True,
        "description": "F4-1 en modalidad Tira y Retira. Imprime ambas caras con una sola plancha.",
        "config": {
            "sangrado": 3, "mostrar_sangrado": True,
            "pinzas": 10, "mostrar_pinzas": True,
            "desplazar_paginas": False,
            "medianiles_verticales": [5], "medianiles_horizontales": [],
            "mostrar_medianiles": True,
            "tira_control": 10, "mostrar_tira_control": True,
            "work_style": "WorkAndTurn",
            "folds": [
                {"orientation": "vertical", "index": 0, "is_spine": True}
            ],
            "spine": {"orientation": "vertical", "fold_index": 0}
        }
    },
    {
        "id": "CIP4_F8_7_WT",
        "name": "F8-7 Tira/Retira",
        "xmf": "F8-7",
        "rows": 2,
        "cols": 2,
        "pages_per_sheet": 8,
        "page_layout": {
            "front": [[8, 1], [5, 4]],
            "back": [[6, 3], [7, 2]]
        },
        "page_rotations": {
            "front": [[180, 0], [0, 180]],
            "back": [[0, 180], [180, 0]]
        },
        "layout_rotated": False,
        "work_style": "WorkAndTurn",
        "auto": True,
        "description": "F8-7 en modalidad Tira y Retira.",
        "config": {
            "sangrado": 3, "mostrar_sangrado": True,
            "pinzas": 10, "mostrar_pinzas": True,
            "desplazar_paginas": False,
            "medianiles_verticales": [5], "medianiles_horizontales": [5],
            "mostrar_medianiles": True,
            "tira_control": 10, "mostrar_tira_control": True,
            "work_style": "WorkAndTurn",
            "folds": [
                {"orientation": "vertical", "index": 0, "is_spine": True},
                {"orientation": "horizontal", "index": 0, "is_spine": False}
            ],
            "spine": {"orientation": "vertical", "fold_index": 0}
        }
    },
    # Perfecting variants
    {
        "id": "CIP4_F8_7_PERF",
        "name": "F8-7 Perfecting",
        "xmf": "F8-7",
        "rows": 2,
        "cols": 2,
        "pages_per_sheet": 8,
        "page_layout": {
            "front": [[8, 1], [5, 4]],
            "back": [[6, 3], [7, 2]]
        },
        "page_rotations": {
            "front": [[180, 0], [0, 180]],
            "back": [[0, 180], [180, 0]]
        },
        "layout_rotated": False,
        "work_style": "Perfecting",
        "auto": True,
        "description": "F8-7 en modalidad Retiración (máquinas 8+ cuerpos).",
        "config": {
            "sangrado": 3, "mostrar_sangrado": True,
            "pinzas": 10, "mostrar_pinzas": True,
            "desplazar_paginas": False,
            "medianiles_verticales": [5], "medianiles_horizontales": [5],
            "mostrar_medianiles": True,
            "tira_control": 10, "mostrar_tira_control": True,
            "work_style": "Perfecting",
            "folds": [
                {"orientation": "vertical", "index": 0, "is_spine": True},
                {"orientation": "horizontal", "index": 0, "is_spine": False}
            ],
            "spine": {"orientation": "vertical", "fold_index": 0}
        }
    },
    {
        "id": "CIP4_F16_7_PERF",
        "name": "F16-7 Perfecting",
        "xmf": "F16-7",
        "rows": 2,
        "cols": 4,
        "pages_per_sheet": 16,
        "page_layout": {
            "front": [[16, 1, 4, 13], [9, 8, 5, 12]],
            "back": [[14, 3, 2, 15], [11, 6, 7, 10]]
        },
        "page_rotations": {
            "front": [[180, 0, 180, 0], [0, 180, 0, 180]],
            "back": [[0, 180, 0, 180], [180, 0, 180, 0]]
        },
        "layout_rotated": False,
        "work_style": "Perfecting",
        "auto": True,
        "description": "F16-7 en modalidad Retiración (máquinas 8+ cuerpos).",
        "config": {
            "sangrado": 3, "mostrar_sangrado": True,
            "pinzas": 10, "mostrar_pinzas": True,
            "desplazar_paginas": False,
            "medianiles_verticales": [5, 10, 5], "medianiles_horizontales": [5],
            "mostrar_medianiles": True,
            "tira_control": 10, "mostrar_tira_control": True,
            "work_style": "Perfecting",
            "folds": [
                {"orientation": "vertical", "index": 0, "is_spine": True},
                {"orientation": "vertical", "index": 1, "is_spine": False},
                {"orientation": "vertical", "index": 2, "is_spine": True},
                {"orientation": "horizontal", "index": 0, "is_spine": False}
            ],
            "spine": {"orientation": "vertical", "fold_indices": [0, 2]}
        }
    },
    # FlatWork (una cara)
    {
        "id": "CIP4_1UP_FLAT",
        "name": "1-UP FlatWork",
        "xmf": "1-UP",
        "rows": 1,
        "cols": 1,
        "pages_per_sheet": 1,
        "page_layout": {"front": [[1]]},
        "page_rotations": None,
        "layout_rotated": False,
        "work_style": "FlatWork",
        "auto": True,
        "description": "1 página por pliego, una sola cara.",
        "config": {
            "sangrado": 3, "mostrar_sangrado": True,
            "pinzas": 10, "mostrar_pinzas": True,
            "desplazar_paginas": False,
            "medianiles_verticales": [], "medianiles_horizontales": [],
            "mostrar_medianiles": True,
            "tira_control": 10, "mostrar_tira_control": True,
            "work_style": "FlatWork"
        }
    },
    {
        "id": "CIP4_2UP_FLAT",
        "name": "2-UP FlatWork",
        "xmf": "2-UP",
        "rows": 1,
        "cols": 2,
        "pages_per_sheet": 2,
        "page_layout": {"front": [[1, 2]]},
        "page_rotations": None,
        "layout_rotated": False,
        "work_style": "FlatWork",
        "auto": True,
        "description": "2 páginas por pliego, una sola cara. Para posters, flyers 1 cara.",
        "config": {
            "sangrado": 3, "mostrar_sangrado": True,
            "pinzas": 10, "mostrar_pinzas": True,
            "desplazar_paginas": False,
            "medianiles_verticales": [5], "medianiles_horizontales": [],
            "mostrar_medianiles": True,
            "tira_control": 10, "mostrar_tira_control": True,
            "work_style": "FlatWork"
        }
    },
    {
        "id": "CIP4_4UP_FLAT",
        "name": "4-UP FlatWork",
        "xmf": "4-UP",
        "rows": 2,
        "cols": 2,
        "pages_per_sheet": 4,
        "page_layout": {"front": [[1, 2], [3, 4]]},
        "page_rotations": None,
        "layout_rotated": False,
        "work_style": "FlatWork",
        "auto": True,
        "description": "4 páginas por pliego, una sola cara.",
        "config": {
            "sangrado": 3, "mostrar_sangrado": True,
            "pinzas": 10, "mostrar_pinzas": True,
            "desplazar_paginas": False,
            "medianiles_verticales": [5], "medianiles_horizontales": [5],
            "mostrar_medianiles": True,
            "tira_control": 10, "mostrar_tira_control": True,
            "work_style": "FlatWork"
        }
    },
]


def _calculate_pages_per_sheet_from_layout(page_layout: Dict[str, list]) -> int:
    """Calcula pages_per_sheet desde el page_layout (número máximo de página)."""
    max_page = 0
    for side in ("front", "back"):
        for row in page_layout.get(side, []):
            for value in row:
                if isinstance(value, int) and value > max_page:
                    max_page = value
    return max_page


def seed_cip4_schemes():
    """Inserta o actualiza los esquemas CIP4 estándar."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    inserted = 0
    updated = 0

    for scheme in CIP4_STANDARD_SCHEMES:
        cursor.execute("SELECT id FROM schemes WHERE id = ?", (scheme["id"],))
        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO schemes (id, name, xmf, rows, cols, pages_per_sheet, layout,
                    page_layout, page_rotations, layout_rotated, work_style, auto,
                    description, config, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                scheme["id"], scheme["name"], scheme.get("xmf", scheme["name"]),
                scheme["rows"], scheme["cols"], scheme["pages_per_sheet"],
                f"{scheme['cols']}×{scheme['rows']}",
                json.dumps(scheme["page_layout"]),
                json.dumps(scheme["page_rotations"]) if scheme.get("page_rotations") else None,
                int(scheme.get("layout_rotated", False)),
                scheme.get("work_style", "SheetWork"),
                int(scheme.get("auto", True)),
                scheme.get("description", ""),
                json.dumps(scheme["config"]),
                now, now
            ))
            inserted += 1
        else:
            # Actualizar config, page_layout y page_rotations
            cursor.execute("""
                UPDATE schemes SET config = ?, page_layout = ?, page_rotations = ?, updated_at = ? WHERE id = ?
            """, (
                json.dumps(scheme["config"]),
                json.dumps(scheme["page_layout"]),
                json.dumps(scheme["page_rotations"]) if scheme.get("page_rotations") else None,
                now,
                scheme["id"]
            ))
            updated += 1

    conn.commit()
    conn.close()
    if inserted > 0:
        log_info(f"🌱 {inserted} esquemas CIP4 insertados")
    if updated > 0:
        log_info(f"🔄 {updated} esquemas CIP4 actualizados")


# =============================================================================
# CRUD Operations
# =============================================================================

def list_schemes() -> List[dict]:
    """Lista todos los esquemas."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM schemes ORDER BY pages_per_sheet, name")
    rows = cursor.fetchall()
    conn.close()
    return [row_to_dict(r) for r in rows]


def get_scheme(scheme_id: str) -> Optional[dict]:
    """Obtiene un esquema por ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM schemes WHERE id = ?", (scheme_id,))
    row = cursor.fetchone()
    conn.close()
    return row_to_dict(row) if row else None


def create_scheme(data: dict) -> dict:
    """Crea un nuevo esquema."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()

    # Default config
    default_config = {
        'sangrado': 3, 'mostrar_sangrado': True,
        'pinzas': 10, 'mostrar_pinzas': True,
        'desplazar_paginas': False,
        'medianiles_verticales': [], 'medianiles_horizontales': [],
        'mostrar_medianiles': True,
        'tira_control': 10, 'mostrar_tira_control': True,
        'work_style': data.get('work_style', 'SheetWork')
    }
    config = {**default_config, **(data.get('config') or {})}

    # Calcular pages_per_sheet
    page_layout = data['page_layout']
    pages_per_sheet = data.get('pages_per_sheet')
    if not pages_per_sheet:
        auto_pps = _calculate_pages_per_sheet_from_layout(page_layout)
        if auto_pps > 0:
            pages_per_sheet = auto_pps
        else:
            work_style = config.get('work_style', 'SheetWork')
            if work_style == 'FlatWork':
                pages_per_sheet = data['rows'] * data['cols']
            else:
                pages_per_sheet = data['rows'] * data['cols'] * 2

    cursor.execute("""
        INSERT INTO schemes (id, name, xmf, rows, cols, pages_per_sheet, layout,
            page_layout, page_rotations, layout_rotated, work_style, auto,
            description, config, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data['id'], data['name'], data.get('xmf', data['name']),
        data['rows'], data['cols'], pages_per_sheet,
        f"{data['cols']}×{data['rows']}",
        json.dumps(page_layout),
        json.dumps(data.get('page_rotations')) if data.get('page_rotations') else None,
        int(data.get('layout_rotated', False)),
        data.get('work_style', 'SheetWork'),
        int(data.get('auto', True)),
        data.get('description', ''),
        json.dumps(config),
        now, now
    ))

    conn.commit()
    conn.close()
    return get_scheme(data['id'])


def update_scheme(scheme_id: str, data: dict) -> Optional[dict]:
    """Actualiza un esquema existente."""
    existing = get_scheme(scheme_id)
    if not existing:
        return None

    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()

    name = data.get('name', existing['name'])
    xmf = data.get('xmf', existing.get('xmf', name))
    rows = data.get('rows', existing['rows'])
    cols = data.get('cols', existing['cols'])
    page_layout = data.get('page_layout', existing['page_layout'])
    page_rotations = data.get('page_rotations', existing.get('page_rotations'))
    layout_rotated = data.get('layout_rotated', existing.get('layout_rotated', False))
    work_style = data.get('work_style', existing.get('work_style', 'SheetWork'))
    auto = data.get('auto', existing.get('auto', True))
    description = data.get('description', existing.get('description', ''))

    old_config = existing.get('config') or {}
    if data.get('config'):
        config = {**old_config, **data['config']}
    else:
        config = old_config

    pages_per_sheet = data.get('pages_per_sheet')
    if not pages_per_sheet:
        auto_pps = _calculate_pages_per_sheet_from_layout(page_layout)
        pages_per_sheet = auto_pps if auto_pps > 0 else existing['pages_per_sheet']

    cursor.execute("""
        UPDATE schemes SET name=?, xmf=?, rows=?, cols=?, pages_per_sheet=?, layout=?,
            page_layout=?, page_rotations=?, layout_rotated=?, work_style=?, auto=?,
            description=?, config=?, updated_at=?
        WHERE id=?
    """, (
        name, xmf, rows, cols, pages_per_sheet,
        f"{cols}×{rows}",
        json.dumps(page_layout),
        json.dumps(page_rotations) if page_rotations else None,
        int(layout_rotated), work_style, int(auto),
        description, json.dumps(config), now,
        scheme_id
    ))

    conn.commit()
    conn.close()
    return get_scheme(scheme_id)


def delete_scheme(scheme_id: str) -> bool:
    """Elimina un esquema."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM schemes WHERE id = ?", (scheme_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


def scheme_name_exists(name: str, exclude_id: Optional[str] = None) -> bool:
    """Verifica si ya existe un esquema con el nombre dado."""
    conn = get_connection()
    cursor = conn.cursor()
    if exclude_id:
        cursor.execute("SELECT id FROM schemes WHERE LOWER(name) = LOWER(?) AND id != ?", (name, exclude_id))
    else:
        cursor.execute("SELECT id FROM schemes WHERE LOWER(name) = LOWER(?)", (name,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists


def import_schemes_from_imprenta(schemes_data: List[dict]) -> Dict[str, int]:
    """Importa esquemas desde Imprenta (formato MongoDB normalizado)."""
    inserted = 0
    updated = 0

    for scheme in schemes_data:
        scheme_id = scheme.get('id') or scheme.get('_id')
        if not scheme_id:
            continue

        existing = get_scheme(scheme_id)
        if existing:
            update_scheme(scheme_id, scheme)
            updated += 1
        else:
            scheme['id'] = scheme_id
            create_scheme(scheme)
            inserted += 1

    return {"inserted": inserted, "updated": updated}
