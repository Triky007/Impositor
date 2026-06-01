"""
Rutas para el cálculo de imposición.
"""
from fastapi import APIRouter, HTTPException
from typing import Optional

from models.imposition import (
    SchemesAutoRequest, SchemesAutoResponse,
    ImpositionFromSchemesRequest, ImpositionFromSchemesResponse,
    ImpositionAutoRequest
)
from services.imposition_engine import calculate_schemes, calculate_costs_from_schemes
from config.database import get_connection, row_to_dict
from utils.logger import log_info, log_error

router = APIRouter(prefix="/imposition", tags=["imposition"])


def _get_machine_by_id(machine_id: str) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM machines WHERE id = ?", (machine_id,))
    row = cursor.fetchone()
    conn.close()
    return row_to_dict(row) if row else None


def _get_paper_by_id(paper_id: str) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM papers WHERE id = ?", (paper_id,))
    row = cursor.fetchone()
    conn.close()
    return row_to_dict(row) if row else None


@router.post("/schemes/auto", response_model=SchemesAutoResponse)
async def auto_select_schemes(request: SchemesAutoRequest):
    """
    Fase 1: Calcula automáticamente la mejor combinación de esquemas.

    Utiliza programación dinámica (optimize=True) o greedy (optimize=False)
    para seleccionar la combinación de esquemas CIP4 que minimiza el desperdicio.
    """
    try:
        result = calculate_schemes(
            num_paginas=request.num_paginas,
            copies=request.copies,
            ancho_pagina=request.ancho_pagina,
            alto_pagina=request.alto_pagina,
            ancho_pliego=request.ancho_pliego,
            alto_pliego=request.alto_pliego,
            front_colors=request.front_colors,
            back_colors=request.back_colors,
            machine_type=request.machine_type,
            binding_type=request.binding_type,
            print_units=request.print_units,
            optimize=request.optimize
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        log_error(f"Error en auto_select_schemes: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")


@router.post("/from-schemes", response_model=ImpositionFromSchemesResponse)
async def calculate_from_schemes(request: ImpositionFromSchemesRequest):
    """
    Fase 2: Calcula costes y tiempos a partir de esquemas ya seleccionados.
    """
    try:
        machine = None
        paper = None

        if request.machine_id:
            machine = _get_machine_by_id(request.machine_id)
            if not machine:
                raise HTTPException(status_code=404, detail=f"Máquina '{request.machine_id}' no encontrada")

        if request.paper_id:
            paper = _get_paper_by_id(request.paper_id)
            if not paper:
                raise HTTPException(status_code=404, detail=f"Papel '{request.paper_id}' no encontrado")

        schemes = [{"scheme_id": s.scheme_id, "count": s.count} for s in request.schemes]

        result = calculate_costs_from_schemes(
            schemes=schemes,
            copies=request.copies,
            num_paginas=request.num_paginas,
            ancho_pagina=request.ancho_pagina,
            alto_pagina=request.alto_pagina,
            ancho_pliego=request.ancho_pliego,
            alto_pliego=request.alto_pliego,
            front_colors=request.front_colors,
            back_colors=request.back_colors,
            machine=machine,
            paper=paper,
            custom_setup_time=request.custom_setup_time,
            custom_sheets_per_hour=request.custom_sheets_per_hour,
            custom_maculatura=request.custom_maculatura,
            custom_hourly_cost=request.custom_hourly_cost
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        log_error(f"Error en calculate_from_schemes: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")


@router.post("/auto")
async def auto_imposition(request: ImpositionAutoRequest):
    """
    Combinado: Fase 1 + Fase 2 automáticamente.
    Calcula esquemas óptimos y costes/tiempos en una sola petición.
    """
    try:
        machine = None
        paper = None

        if request.machine_id:
            machine = _get_machine_by_id(request.machine_id)
            if not machine:
                raise HTTPException(status_code=404, detail=f"Máquina '{request.machine_id}' no encontrada")

        if request.paper_id:
            paper = _get_paper_by_id(request.paper_id)
            if not paper:
                raise HTTPException(status_code=404, detail=f"Papel '{request.paper_id}' no encontrado")

        # Obtener dimensiones del pliego
        ancho_pliego = request.ancho_pliego
        alto_pliego = request.alto_pliego

        if not ancho_pliego or not alto_pliego:
            if paper:
                ancho_pliego = paper.get('width')
                alto_pliego = paper.get('height')
            else:
                raise HTTPException(
                    status_code=400,
                    detail="Debe indicar ancho_pliego y alto_pliego, o seleccionar un papel"
                )

        # Fase 1: seleccionar esquemas
        phase1_result = calculate_schemes(
            num_paginas=request.num_paginas,
            copies=request.copies,
            ancho_pagina=request.ancho_pagina,
            alto_pagina=request.alto_pagina,
            ancho_pliego=ancho_pliego,
            alto_pliego=alto_pliego,
            front_colors=request.colors_front,
            back_colors=request.colors_back,
            machine_type=machine.get('type') if machine else None,
            print_units=machine.get('print_units') if machine else None,
            optimize=request.optimize
        )

        if not phase1_result.get('selected_schemes'):
            raise HTTPException(status_code=400, detail="No se encontraron esquemas compatibles")

        # Preparar esquemas para Fase 2
        schemes_for_cost = [
            {"scheme_id": s['scheme_id'], "count": s['count']}
            for s in phase1_result['selected_schemes']
        ]

        # Cache de datos de esquemas dinámicos (para DYN_* que no están en DB)
        scheme_data_cache = {}
        for s in phase1_result['selected_schemes']:
            scheme_data_cache[s['scheme_id']] = {
                'id': s['scheme_id'],
                'name': s['name'],
                'rows': s['rows'],
                'cols': s['cols'],
                'pages_per_sheet': s['pages_per_sheet'],
                'work_style': s.get('work_style', 'SheetWork'),
                'layout_rotated': s.get('layout_rotated', False),
                'page_layout': s.get('page_layout'),
                'page_rotations': s.get('page_rotations'),
                'config': s.get('config', {'work_style': s.get('work_style', 'SheetWork')}),
                'copies_on_sheet': s.get('copies_on_sheet', 1),
            }

        # Fase 2: costes y tiempos
        phase2_result = calculate_costs_from_schemes(
            schemes=schemes_for_cost,
            copies=request.copies,
            num_paginas=request.num_paginas,
            ancho_pagina=request.ancho_pagina,
            alto_pagina=request.alto_pagina,
            ancho_pliego=ancho_pliego,
            alto_pliego=alto_pliego,
            front_colors=request.colors_front,
            back_colors=request.colors_back,
            machine=machine,
            paper=paper,
            custom_setup_time=request.custom_setup_time,
            custom_sheets_per_hour=request.custom_sheets_per_hour,
            custom_maculatura=request.custom_maculatura,
            custom_hourly_cost=request.custom_hourly_cost,
            scheme_data_cache=scheme_data_cache
        )

        return {
            "phase1": phase1_result,
            "phase2": phase2_result
        }

    except HTTPException:
        raise
    except Exception as e:
        log_error(f"Error en auto_imposition: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")
