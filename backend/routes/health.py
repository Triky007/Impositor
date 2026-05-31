"""
Health check y info del servicio.
"""
from fastapi import APIRouter
from config.database import get_connection

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    """Health check del servicio."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as cnt FROM schemes")
        schemes_count = cursor.fetchone()["cnt"]
        cursor.execute("SELECT COUNT(*) as cnt FROM machines")
        machines_count = cursor.fetchone()["cnt"]
        cursor.execute("SELECT COUNT(*) as cnt FROM papers")
        papers_count = cursor.fetchone()["cnt"]
        conn.close()

        return {
            "status": "ok",
            "service": "Impositor",
            "version": "1.0.0",
            "database": "SQLite",
            "counts": {
                "schemes": schemes_count,
                "machines": machines_count,
                "papers": papers_count
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "service": "Impositor",
            "error": str(e)
        }
