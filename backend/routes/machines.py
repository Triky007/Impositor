"""
Rutas CRUD para máquinas.
"""
import json
from datetime import datetime
from fastapi import APIRouter, HTTPException
from typing import List

from models.machine import MachineCreate, MachineUpdate, MachineResponse
from config.database import get_connection, row_to_dict

router = APIRouter(prefix="/machines", tags=["machines"])


@router.get("/", response_model=List[MachineResponse])
async def get_all_machines():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM machines ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return [row_to_dict(r) for r in rows]


@router.get("/{machine_id}", response_model=MachineResponse)
async def get_machine(machine_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM machines WHERE id = ?", (machine_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail=f"Máquina '{machine_id}' no encontrada")
    return row_to_dict(row)


@router.post("/", response_model=MachineResponse, status_code=201)
async def create_machine(data: MachineCreate):
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()

    cursor.execute("SELECT id FROM machines WHERE id = ?", (data.id,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=409, detail=f"Ya existe máquina con ID '{data.id}'")

    cursor.execute("""
        INSERT INTO machines (id, name, type, print_units, max_sheet_width, max_sheet_height,
            min_sheet_width, min_sheet_height, sheets_per_hour, setup_time, hourly_cost,
            maculatura, maculatura_avanzada, maculatura_base_minima, maculatura_coef_planchas,
            maculatura_coef_millar, cfa_percentage, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data.id, data.name, data.type, data.print_units,
        data.max_sheet_width, data.max_sheet_height,
        data.min_sheet_width, data.min_sheet_height,
        data.sheets_per_hour, data.setup_time, data.hourly_cost,
        data.maculatura, int(data.maculatura_avanzada),
        data.maculatura_base_minima, data.maculatura_coef_planchas,
        data.maculatura_coef_millar, data.cfa_percentage,
        now, now
    ))
    conn.commit()
    conn.close()
    return (await get_machine(data.id))


@router.put("/{machine_id}", response_model=MachineResponse)
async def update_machine(machine_id: str, data: MachineUpdate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM machines WHERE id = ?", (machine_id,))
    existing = cursor.fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Máquina '{machine_id}' no encontrada")

    existing_dict = row_to_dict(existing)
    update_data = data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        existing_dict[key] = value

    existing_dict['updated_at'] = datetime.now().isoformat()

    cursor.execute("""
        UPDATE machines SET name=?, type=?, print_units=?, max_sheet_width=?, max_sheet_height=?,
            min_sheet_width=?, min_sheet_height=?, sheets_per_hour=?, setup_time=?, hourly_cost=?,
            maculatura=?, maculatura_avanzada=?, maculatura_base_minima=?, maculatura_coef_planchas=?,
            maculatura_coef_millar=?, cfa_percentage=?, updated_at=?
        WHERE id=?
    """, (
        existing_dict['name'], existing_dict['type'], existing_dict['print_units'],
        existing_dict.get('max_sheet_width'), existing_dict.get('max_sheet_height'),
        existing_dict.get('min_sheet_width'), existing_dict.get('min_sheet_height'),
        existing_dict['sheets_per_hour'], existing_dict['setup_time'], existing_dict['hourly_cost'],
        existing_dict['maculatura'], int(existing_dict.get('maculatura_avanzada', False)),
        existing_dict.get('maculatura_base_minima', 5), existing_dict.get('maculatura_coef_planchas', 40),
        existing_dict.get('maculatura_coef_millar', 5), existing_dict.get('cfa_percentage', 0),
        existing_dict['updated_at'], machine_id
    ))
    conn.commit()
    conn.close()
    return (await get_machine(machine_id))


@router.delete("/{machine_id}")
async def delete_machine(machine_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM machines WHERE id = ?", (machine_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Máquina '{machine_id}' no encontrada")
    return {"message": f"Máquina '{machine_id}' eliminada"}


@router.post("/import")
async def import_machines(machines: list):
    """Importa máquinas desde Imprenta (formato MongoDB)."""
    inserted = 0
    for m in machines:
        machine_id = m.get('id') or m.get('_id')
        if not machine_id:
            continue
        try:
            m['id'] = machine_id
            await create_machine(MachineCreate(**m))
            inserted += 1
        except HTTPException:
            pass  # Ya existe
    return {"inserted": inserted}
