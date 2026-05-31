"""
Rutas CRUD para papeles.
"""
from datetime import datetime
from fastapi import APIRouter, HTTPException
from typing import List

from models.paper import PaperCreate, PaperUpdate, PaperResponse
from config.database import get_connection, row_to_dict

router = APIRouter(prefix="/papers", tags=["papers"])


@router.get("/", response_model=List[PaperResponse])
async def get_all_papers():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM papers ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return [row_to_dict(r) for r in rows]


@router.get("/{paper_id}", response_model=PaperResponse)
async def get_paper(paper_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM papers WHERE id = ?", (paper_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail=f"Papel '{paper_id}' no encontrado")
    return row_to_dict(row)


@router.post("/", response_model=PaperResponse, status_code=201)
async def create_paper(data: PaperCreate):
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()

    cursor.execute("SELECT id FROM papers WHERE id = ?", (data.id,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=409, detail=f"Ya existe papel con ID '{data.id}'")

    cursor.execute("""
        INSERT INTO papers (id, name, width, height, grammage, price_per_1000, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (data.id, data.name, data.width, data.height, data.grammage, data.price_per_1000, now, now))
    conn.commit()
    conn.close()
    return (await get_paper(data.id))


@router.put("/{paper_id}", response_model=PaperResponse)
async def update_paper(paper_id: str, data: PaperUpdate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM papers WHERE id = ?", (paper_id,))
    existing = cursor.fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Papel '{paper_id}' no encontrado")

    existing_dict = row_to_dict(existing)
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        existing_dict[key] = value
    existing_dict['updated_at'] = datetime.now().isoformat()

    cursor.execute("""
        UPDATE papers SET name=?, width=?, height=?, grammage=?, price_per_1000=?, updated_at=?
        WHERE id=?
    """, (
        existing_dict['name'], existing_dict['width'], existing_dict['height'],
        existing_dict.get('grammage'), existing_dict.get('price_per_1000', 0),
        existing_dict['updated_at'], paper_id
    ))
    conn.commit()
    conn.close()
    return (await get_paper(paper_id))


@router.delete("/{paper_id}")
async def delete_paper(paper_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM papers WHERE id = ?", (paper_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Papel '{paper_id}' no encontrado")
    return {"message": f"Papel '{paper_id}' eliminado"}


@router.post("/import")
async def import_papers(papers: list):
    """Importa papeles desde Imprenta (formato MongoDB)."""
    inserted = 0
    for p in papers:
        paper_id = p.get('id') or p.get('_id')
        if not paper_id:
            continue
        try:
            paper_data = PaperCreate(
                id=paper_id,
                name=p.get('descriptive_name') or p.get('name', f"Papel {paper_id}"),
                width=p.get('dimension_width', 0),
                height=p.get('dimension_height', 0),
                grammage=p.get('weight'),
                price_per_1000=p.get('price_per_1000', 0)
            )
            await create_paper(paper_data)
            inserted += 1
        except HTTPException:
            pass
    return {"inserted": inserted}
