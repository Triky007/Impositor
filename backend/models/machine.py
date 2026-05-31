"""
Modelos Pydantic para máquinas offset.
"""
from pydantic import BaseModel, Field
from typing import Optional


class MachineCreate(BaseModel):
    id: str
    name: str
    type: str = Field(default="Offset")
    print_units: int = Field(default=4)
    max_sheet_width: Optional[float] = None
    max_sheet_height: Optional[float] = None
    min_sheet_width: Optional[float] = None
    min_sheet_height: Optional[float] = None
    sheets_per_hour: int = Field(default=10000)
    setup_time: int = Field(default=15)
    hourly_cost: float = Field(default=80.0)
    maculatura: int = Field(default=100)
    maculatura_avanzada: bool = Field(default=False)
    maculatura_base_minima: int = Field(default=5)
    maculatura_coef_planchas: int = Field(default=40)
    maculatura_coef_millar: int = Field(default=5)
    cfa_percentage: float = Field(default=0)


class MachineUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    print_units: Optional[int] = None
    max_sheet_width: Optional[float] = None
    max_sheet_height: Optional[float] = None
    min_sheet_width: Optional[float] = None
    min_sheet_height: Optional[float] = None
    sheets_per_hour: Optional[int] = None
    setup_time: Optional[int] = None
    hourly_cost: Optional[float] = None
    maculatura: Optional[int] = None
    maculatura_avanzada: Optional[bool] = None
    maculatura_base_minima: Optional[int] = None
    maculatura_coef_planchas: Optional[int] = None
    maculatura_coef_millar: Optional[int] = None
    cfa_percentage: Optional[float] = None


class MachineResponse(BaseModel):
    id: str
    name: str
    type: str = "Offset"
    print_units: int = 4
    max_sheet_width: Optional[float] = None
    max_sheet_height: Optional[float] = None
    min_sheet_width: Optional[float] = None
    min_sheet_height: Optional[float] = None
    sheets_per_hour: int = 10000
    setup_time: int = 15
    hourly_cost: float = 80.0
    maculatura: int = 100
    maculatura_avanzada: bool = False
    maculatura_base_minima: int = 5
    maculatura_coef_planchas: int = 40
    maculatura_coef_millar: int = 5
    cfa_percentage: float = 0
    created_at: str
    updated_at: str
