"""
Modelos Pydantic para papeles.
"""
from pydantic import BaseModel, Field
from typing import Optional


class PaperCreate(BaseModel):
    id: str
    name: str
    width: float = Field(..., description="Ancho del pliego en mm")
    height: float = Field(..., description="Alto del pliego en mm")
    grammage: Optional[int] = Field(default=None, description="Gramaje en g/m²")
    price_per_1000: float = Field(default=0, description="Precio por 1000 pliegos en €")


class PaperUpdate(BaseModel):
    name: Optional[str] = None
    width: Optional[float] = None
    height: Optional[float] = None
    grammage: Optional[int] = None
    price_per_1000: Optional[float] = None


class PaperResponse(BaseModel):
    id: str
    name: str
    width: float
    height: float
    grammage: Optional[int] = None
    price_per_1000: float = 0
    created_at: str
    updated_at: str
