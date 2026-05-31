"""
Rutas CRUD para esquemas de imposición.
"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

from models.scheme import SchemeCreate, SchemeUpdate, SchemeResponse, SchemeValidateRequest
from services.scheme_service import (
    list_schemes, get_scheme, create_scheme, update_scheme,
    delete_scheme, scheme_name_exists, import_schemes_from_imprenta
)
from services.imposition_engine import validate_scheme_for_dimensions

router = APIRouter(prefix="/schemes", tags=["schemes"])


@router.get("/", response_model=List[SchemeResponse])
async def get_all_schemes():
    """Lista todos los esquemas de imposición."""
    return list_schemes()


@router.get("/{scheme_id}", response_model=SchemeResponse)
async def get_scheme_by_id(scheme_id: str):
    """Obtiene un esquema por ID."""
    scheme = get_scheme(scheme_id)
    if not scheme:
        raise HTTPException(status_code=404, detail=f"Esquema '{scheme_id}' no encontrado")
    return scheme


@router.post("/", response_model=SchemeResponse, status_code=201)
async def create_new_scheme(data: SchemeCreate):
    """Crea un nuevo esquema."""
    if get_scheme(data.id):
        raise HTTPException(status_code=409, detail=f"Ya existe un esquema con ID '{data.id}'")
    if scheme_name_exists(data.name):
        raise HTTPException(status_code=409, detail=f"Ya existe un esquema con nombre '{data.name}'")

    scheme = create_scheme(data.model_dump())
    return scheme


@router.put("/{scheme_id}", response_model=SchemeResponse)
async def update_existing_scheme(scheme_id: str, data: SchemeUpdate):
    """Actualiza un esquema existente."""
    update_data = data.model_dump(exclude_unset=True)
    if 'name' in update_data and scheme_name_exists(update_data['name'], exclude_id=scheme_id):
        raise HTTPException(status_code=409, detail=f"Ya existe un esquema con nombre '{update_data['name']}'")

    scheme = update_scheme(scheme_id, update_data)
    if not scheme:
        raise HTTPException(status_code=404, detail=f"Esquema '{scheme_id}' no encontrado")
    return scheme


@router.delete("/{scheme_id}")
async def delete_existing_scheme(scheme_id: str):
    """Elimina un esquema."""
    if not delete_scheme(scheme_id):
        raise HTTPException(status_code=404, detail=f"Esquema '{scheme_id}' no encontrado")
    return {"message": f"Esquema '{scheme_id}' eliminado"}


@router.post("/validate")
async def validate_scheme(data: SchemeValidateRequest):
    """Valida un esquema contra dimensiones de pliego/página."""
    scheme = get_scheme(data.scheme_id)
    if not scheme:
        raise HTTPException(status_code=404, detail=f"Esquema '{data.scheme_id}' no encontrado")

    es_valido, validacion, aprovechamiento = validate_scheme_for_dimensions(
        scheme=scheme,
        ancho_pliego=data.ancho_pliego,
        alto_pliego=data.alto_pliego,
        ancho_pagina=data.ancho_pagina,
        alto_pagina=data.alto_pagina,
        machine_type=data.machine_type
    )

    return {
        "scheme_id": data.scheme_id,
        "es_valido": es_valido,
        "aprovechamiento": round(aprovechamiento, 2),
        "validacion": validacion
    }


@router.post("/import")
async def import_from_imprenta(schemes: List[Dict[str, Any]]):
    """Importa esquemas desde Imprenta."""
    result = import_schemes_from_imprenta(schemes)
    return {
        "message": f"Importación completada: {result['inserted']} insertados, {result['updated']} actualizados",
        **result
    }
