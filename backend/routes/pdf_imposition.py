"""
Rutas para imposición de PDFs.
Upload PDF, generar pliegos, descargar.
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse
from typing import Optional, Dict, Any
import os
import uuid
from datetime import datetime
from pathlib import Path

from models.pdf_imposition import ImpositionRequest, ImpositionConfig
from utils.logger import log_info, log_error

router = APIRouter(prefix="/pdf", tags=["pdf"])

# Directorios
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
IMPOSITION_DIR = os.path.join(BASE_DIR, "data", "impositions")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(IMPOSITION_DIR, exist_ok=True)


@router.post("/upload")
async def upload_source_pdf(file: UploadFile = File(...)):
    """Sube un PDF fuente para imposición."""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Solo se permiten archivos PDF")

        unique_id = uuid.uuid4().hex[:8]
        safe_name = f"source_{unique_id}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, safe_name)

        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Leer información del PDF
        page_count = 0
        page_width = 0
        page_height = 0

        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(file_path)
            page_count = len(reader.pages)
            if page_count > 0:
                first_page = reader.pages[0]
                box = first_page.mediabox
                # Convertir de puntos a mm (1 punto = 0.352778 mm)
                page_width = round(float(box.width) * 0.352778, 2)
                page_height = round(float(box.height) * 0.352778, 2)
        except Exception as e:
            log_error(f"Error leyendo info del PDF: {str(e)}")

        log_info(f"📄 PDF subido: {safe_name} ({page_count} páginas, {page_width}x{page_height}mm)")

        return {
            "filename": safe_name,
            "original_name": file.filename,
            "page_count": page_count,
            "page_width_mm": page_width,
            "page_height_mm": page_height,
            "file_size": len(content)
        }
    except HTTPException:
        raise
    except Exception as e:
        log_error(f"Error subiendo PDF: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error subiendo PDF: {str(e)}")


@router.post("/generate")
async def generate_imposition(request: ImpositionRequest):
    """Genera PDFs de imposición con las páginas del PDF fuente."""
    try:
        source_filename = request.source_filename
        if not source_filename:
            if request.source_filenames:
                source_filename = request.source_filenames[0]
            else:
                raise HTTPException(status_code=400, detail="Falta source_filename")

        source_path = os.path.join(UPLOAD_DIR, source_filename)
        if not os.path.exists(source_path):
            raise HTTPException(status_code=404, detail=f"PDF fuente no encontrado: {source_filename}")

        # Generar imposición
        from pikepdf import Pdf, Rectangle

        MM_TO_PT = 2.83465

        src_pdf = Pdf.open(source_path)
        total_src_pages = len(src_pdf.pages)

        config = request.config or ImpositionConfig()
        work_style = config.work_style

        sheet_w_pt = request.sheet_width_mm * MM_TO_PT
        sheet_h_pt = request.sheet_height_mm * MM_TO_PT
        page_w_pt = request.page_width_mm * MM_TO_PT
        page_h_pt = request.page_height_mm * MM_TO_PT

        sangrado_pt = config.sangrado * MM_TO_PT

        # Calcular pinzas
        if isinstance(config.pinzas, dict):
            pinza_inf_pt = config.pinzas.get('inferior', 10) * MM_TO_PT
            pinza_sup_pt = config.pinzas.get('superior', 10) * MM_TO_PT
        else:
            pinza_inf_pt = float(config.pinzas) * MM_TO_PT
            pinza_sup_pt = 0

        rows = request.rows
        cols = request.cols

        # Medianiles
        medianiles_v = config.medianiles_verticales or [config.medianiles.get('vertical', 5)] * max(0, cols - 1)
        medianiles_h = config.medianiles_horizontales or [config.medianiles.get('horizontal', 5)] * max(0, rows - 1)

        medianiles_v_pt = [m * MM_TO_PT for m in medianiles_v]
        medianiles_h_pt = [m * MM_TO_PT for m in medianiles_h]

        # Calcular posiciones de celdas
        total_pages_w = cols * page_w_pt
        total_gaps_w = sum(medianiles_v_pt[:cols - 1]) if cols > 1 else 0
        total_pages_h = rows * page_h_pt
        total_gaps_h = sum(medianiles_h_pt[:rows - 1]) if rows > 1 else 0

        content_w = total_pages_w + total_gaps_w
        content_h = total_pages_h + total_gaps_h

        # Centrar contenido en el pliego
        start_x = (sheet_w_pt - content_w) / 2
        start_y = pinza_inf_pt + (sheet_h_pt - pinza_inf_pt - pinza_sup_pt - content_h) / 2

        # Posiciones X
        col_positions = []
        x = start_x
        for c in range(cols):
            col_positions.append(x)
            x += page_w_pt
            if c < cols - 1 and c < len(medianiles_v_pt):
                x += medianiles_v_pt[c]

        # Posiciones Y (desde abajo)
        row_positions = []
        y = start_y + content_h - page_h_pt
        for r in range(rows):
            row_positions.append(y)
            y -= page_h_pt
            if r < rows - 1 and r < len(medianiles_h_pt):
                y -= medianiles_h_pt[r]

        def place_pages(dst_pdf, layout, is_back=False):
            dst_page = dst_pdf.add_blank_page(page_size=(sheet_w_pt, sheet_h_pt))
            idx = 0
            for r in range(rows):
                for c in range(cols):
                    if idx >= len(layout):
                        break
                    page_num = layout[idx]
                    idx += 1

                    if page_num < 1 or page_num > total_src_pages:
                        continue

                    src_page = src_pdf.pages[page_num - 1]
                    fx = col_positions[c]
                    fy = row_positions[r]

                    dst_page.add_overlay(
                        src_page,
                        Rectangle(fx, fy, fx + page_w_pt, fy + page_h_pt)
                    )
            return dst_page

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = uuid.uuid4().hex[:8]
        base_name = os.path.splitext(source_filename)[0].replace("source_", "")

        result = {"success": True, "files": []}

        if work_style == "WorkAndTurn":
            # Un solo PDF con front y back
            out_pdf = Pdf.new()
            place_pages(out_pdf, request.front_layout)
            place_pages(out_pdf, request.back_layout, is_back=True)

            out_filename = f"imposicion_{base_name}_{timestamp}_{unique_id}.pdf"
            out_path = os.path.join(IMPOSITION_DIR, out_filename)
            out_pdf.save(out_path)
            out_pdf.close()

            result["files"].append({
                "filename": out_filename,
                "url": f"/pdf/download/{out_filename}",
                "type": "combined"
            })
        else:
            # Front
            front_pdf = Pdf.new()
            place_pages(front_pdf, request.front_layout)
            front_filename = f"imposicion_front_{base_name}_{timestamp}_{unique_id}.pdf"
            front_path = os.path.join(IMPOSITION_DIR, front_filename)
            front_pdf.save(front_path)
            front_pdf.close()
            result["files"].append({
                "filename": front_filename,
                "url": f"/pdf/download/{front_filename}",
                "type": "front"
            })

            # Back
            if request.back_layout:
                back_pdf = Pdf.new()
                place_pages(back_pdf, request.back_layout, is_back=True)
                back_filename = f"imposicion_back_{base_name}_{timestamp}_{unique_id}.pdf"
                back_path = os.path.join(IMPOSITION_DIR, back_filename)
                back_pdf.save(back_path)
                back_pdf.close()
                result["files"].append({
                    "filename": back_filename,
                    "url": f"/pdf/download/{back_filename}",
                    "type": "back"
                })

        src_pdf.close()
        log_info(f"✅ Imposición PDF generada: {len(result['files'])} archivos")
        return result

    except HTTPException:
        raise
    except Exception as e:
        log_error(f"Error generando imposición PDF: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generando imposición: {str(e)}")


@router.get("/download/{filename}")
async def download_pdf(filename: str):
    """Descarga un PDF de imposición generado."""
    file_path = os.path.join(IMPOSITION_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"PDF no encontrado: {filename}")

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='application/pdf',
        headers={"Content-Disposition": f"inline; filename={filename}"}
    )


@router.get("/list")
async def list_pdfs():
    """Lista PDFs generados."""
    pdfs = []
    if os.path.exists(IMPOSITION_DIR):
        for f in os.listdir(IMPOSITION_DIR):
            if f.endswith('.pdf'):
                path = os.path.join(IMPOSITION_DIR, f)
                pdfs.append({
                    "filename": f,
                    "url": f"/pdf/download/{f}",
                    "size": os.path.getsize(path),
                    "created": datetime.fromtimestamp(os.path.getctime(path)).isoformat()
                })
    pdfs.sort(key=lambda x: x['created'], reverse=True)
    return pdfs
