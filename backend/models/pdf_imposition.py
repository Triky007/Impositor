"""
Modelos Pydantic para imposición de PDFs.
Portado desde Imprenta.
"""
from pydantic import BaseModel
from typing import List, Dict, Optional, Union


class ImpositionConfig(BaseModel):
    model_config = {"extra": "allow"}

    sangrado: float = 3
    pinzas: Union[Dict[str, float], float] = {
        "superior": 10, "inferior": 10,
        "izquierda": 10, "derecha": 10
    }
    medianiles_verticales: List[float] = []
    medianiles_horizontales: List[float] = []
    medianiles: Dict[str, float] = {"horizontal": 5, "vertical": 5}
    mostrar_marcas_corte: bool = True
    mostrar_marcas_registro: bool = True
    mostrar_cropbox: bool = False
    mostrar_bleedbox: bool = False
    desplazar_paginas: bool = False
    adaptar_a_pagina: bool = False
    work_style: str = "SheetWork"
    page_rotations: Optional[Dict[str, List[List[int]]]] = None

    mostrar_sangrado: Optional[bool] = None
    mostrar_pinzas: Optional[bool] = None
    mostrar_medianiles: Optional[bool] = None
    tira_control: Optional[float] = None
    mostrar_tira_control: Optional[bool] = None


class ImpositionRequest(BaseModel):
    source_filename: Optional[str] = None
    source_filenames: Optional[List[str]] = None
    sheet_width_mm: float
    sheet_height_mm: float
    page_width_mm: float
    page_height_mm: float
    front_layout: List[int]
    back_layout: List[int]
    rows: int
    cols: int
    layout_rotated: bool = False
    config: Optional[ImpositionConfig] = ImpositionConfig()
