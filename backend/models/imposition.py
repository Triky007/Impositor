"""
Modelos Pydantic para el sistema de imposición.
Incluye esquemas CIP4 estándar y motor de optimización.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


# =============================================================================
# FASE 1: Cálculo de Esquemas
# =============================================================================

class SchemesAutoRequest(BaseModel):
    """Request para calcular automáticamente la mejor combinación de esquemas."""
    num_paginas: int = Field(..., description="Número total de páginas del documento")
    copies: int = Field(default=1, description="Número de ejemplares")
    ancho_pagina: float = Field(..., description="Ancho de la página en mm")
    alto_pagina: float = Field(..., description="Alto de la página en mm")
    ancho_pliego: float = Field(..., description="Ancho del pliego en mm")
    alto_pliego: float = Field(..., description="Alto del pliego en mm")
    front_colors: int = Field(default=4, description="Colores en el anverso (0-4)")
    back_colors: int = Field(default=4, description="Colores en el reverso (0-4)")
    machine_type: Optional[str] = Field(default=None, description="Tipo de máquina: Offset, Digital")
    binding_type: str = Field(default="gathering", description="none, gathering, collecting")
    print_units: Optional[int] = Field(default=None, description="Nº cuerpos de impresión")
    optimize: bool = Field(default=True, description="Usar optimización DP en lugar de greedy")


class SchemeSelectedDetail(BaseModel):
    """Detalle de un esquema seleccionado."""
    scheme_id: str
    name: str
    rows: int
    cols: int
    pages_per_sheet: int
    work_style: str = "SheetWork"
    layout_rotated: bool = False
    count: int = 1
    aprovechamiento: float = 0.0
    page_layout: Optional[Dict[str, List[List[Any]]]] = None
    page_rotations: Optional[Dict[str, List[List[int]]]] = None


class SchemesAutoResponse(BaseModel):
    """Response del cálculo automático de esquemas."""
    selected_schemes: List[SchemeSelectedDetail]
    total_schemes: int
    total_pages: int
    empty_pages: int = 0
    validated_schemes_count: int = 0
    selected_scheme_ids: List[str] = []
    scheme_counts: Dict[str, int] = {}
    optimization_method: str = "greedy"  # "greedy" o "dynamic_programming"
    waste_pages: int = 0  # Páginas vacías (desperdicio)


# =============================================================================
# FASE 2: Cálculo de Costes y Tiempos
# =============================================================================

class SchemeForCostCalculation(BaseModel):
    """Esquema con información para el cálculo de costes."""
    scheme_id: str
    count: int = 1


class ImpositionFromSchemesRequest(BaseModel):
    """Request para calcular costes y tiempos a partir de esquemas ya seleccionados."""
    schemes: List[SchemeForCostCalculation]
    copies: int
    num_paginas: int
    ancho_pagina: float
    alto_pagina: float
    ancho_pliego: float
    alto_pliego: float
    front_colors: int = 4
    back_colors: int = 4
    machine_id: Optional[str] = None
    paper_id: Optional[str] = None
    # Parámetros manuales (override máquina)
    custom_setup_time: Optional[int] = None
    custom_sheets_per_hour: Optional[int] = None
    custom_maculatura: Optional[int] = None
    custom_hourly_cost: Optional[float] = None


class SchemeUsedDetailV3(BaseModel):
    """Detalle de un esquema usado en el cálculo de costes."""
    scheme_id: str
    scheme_name: str
    rows: int
    cols: int
    pages_per_sheet: int
    num_sheets: int
    total_pages: int
    work_style: str = "SheetWork"
    es_tira_retira: bool = False
    plates_needed: int = 0
    needs_two_passes: bool = False
    page_layout: Optional[Dict[str, List[List[Any]]]] = None
    page_rotations: Optional[Dict[str, List[List[int]]]] = None
    layout_rotated: bool = False
    config: Optional[Dict[str, Any]] = None


class ImpositionFromSchemesResponse(BaseModel):
    """Response del cálculo de costes y tiempos."""
    machine_id: Optional[str] = None
    machine_name: Optional[str] = None
    machine_type: str = "Offset"
    copies: int

    schemes_used: List[SchemeUsedDetailV3]

    total_sheets: int
    total_physical_sheets: int
    total_plates: int
    total_maculatura: int
    total_paper: int

    paper_id: Optional[str] = None
    paper_name: Optional[str] = None
    paper_cost_per_1000: Optional[float] = None
    paper_weight_kg: Optional[float] = None

    setup_time_minutes: float = 0
    printing_time_minutes: float = 0
    total_time_minutes: float = 0
    total_time_hours: float = 0

    cfa_cost: float = 0
    printing_cost: float = 0
    paper_cost: Optional[float] = None
    plates_cost: Optional[float] = None
    maculatura_cost: Optional[float] = None
    total_cost: float = 0

    colors_front: int = 4
    colors_back: int = 4
    hourly_cost: float = 0
    sheets_per_hour: int = 0
    num_paginas: int = 0
    is_workandturn: bool = False

    plate_changes: int = 0
    pure_printing_time_minutes: float = 0

    esquemas_utilizados: Optional[List[Dict[str, Any]]] = None
    calculo_pliegos_info: Optional[Dict[str, Any]] = None


# =============================================================================
# ENDPOINT COMBINADO
# =============================================================================

class ImpositionAutoRequest(BaseModel):
    """Request para Fase 1 + Fase 2 automáticamente."""
    copies: int
    num_paginas: int
    ancho_pagina: float
    alto_pagina: float
    machine_id: Optional[str] = None
    paper_id: Optional[str] = None
    colors_front: int = 4
    colors_back: int = 4
    binding_type: str = "gathering"
    ancho_pliego: Optional[float] = None
    alto_pliego: Optional[float] = None
    custom_setup_time: Optional[int] = None
    custom_sheets_per_hour: Optional[int] = None
    custom_maculatura: Optional[int] = None
    custom_hourly_cost: Optional[float] = None
    optimize: bool = True
