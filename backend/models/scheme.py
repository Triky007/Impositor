"""
Modelos Pydantic para esquemas de imposición.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class SchemeCreate(BaseModel):
    """Request para crear un esquema."""
    id: str = Field(..., description="ID único del esquema (ej: 'CIP4_F8_7')")
    name: str = Field(..., description="Nombre descriptivo (ej: 'F8-7 SheetWork')")
    xmf: Optional[str] = Field(default=None, description="Nombre para exportar a XMF")
    rows: int = Field(..., ge=1, description="Número de filas")
    cols: int = Field(..., ge=1, description="Número de columnas")
    pages_per_sheet: Optional[int] = Field(default=None, description="Páginas por pliego (auto si None)")
    page_layout: Dict[str, List[List[Any]]] = Field(..., description="Layout: {'front': [[...]], 'back': [[...]]}")
    page_rotations: Optional[Dict[str, List[List[int]]]] = Field(default=None)
    layout_rotated: bool = Field(default=False)
    work_style: str = Field(default="SheetWork", description="SheetWork, WorkAndTurn, Perfecting, FlatWork")
    auto: bool = Field(default=True, description="Disponible para cálculo automático")
    description: str = Field(default="")
    config: Optional[Dict[str, Any]] = Field(default=None, description="Configuración visual")


class SchemeUpdate(BaseModel):
    """Request para actualizar un esquema."""
    name: Optional[str] = None
    xmf: Optional[str] = None
    rows: Optional[int] = None
    cols: Optional[int] = None
    pages_per_sheet: Optional[int] = None
    page_layout: Optional[Dict[str, List[List[Any]]]] = None
    page_rotations: Optional[Dict[str, List[List[int]]]] = None
    layout_rotated: Optional[bool] = None
    work_style: Optional[str] = None
    auto: Optional[bool] = None
    description: Optional[str] = None
    config: Optional[Dict[str, Any]] = None


class SchemeResponse(BaseModel):
    """Respuesta de un esquema."""
    id: str
    name: str
    xmf: Optional[str] = None
    rows: int
    cols: int
    pages_per_sheet: int
    layout: Optional[str] = None
    page_layout: Dict[str, Any]
    page_rotations: Optional[Dict[str, Any]] = None
    layout_rotated: bool = False
    work_style: str = "SheetWork"
    auto: bool = True
    description: str = ""
    config: Optional[Dict[str, Any]] = None
    created_at: str
    updated_at: str


class SchemeValidateRequest(BaseModel):
    """Request para validar un esquema contra dimensiones."""
    scheme_id: str
    ancho_pliego: float
    alto_pliego: float
    ancho_pagina: float
    alto_pagina: float
    machine_type: Optional[str] = None
