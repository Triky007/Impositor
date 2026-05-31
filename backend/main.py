"""
Impositor — API de Imposición Offset Standalone
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from config.database import init_database
from services.scheme_service import seed_cip4_schemes
from utils.logger import log_info

# Crear la aplicación FastAPI
app = FastAPI(
    title="Impositor API",
    description="Servicio standalone de cálculo de imposiciones óptimas para impresión offset",
    version="1.0.0"
)

# Configuración de CORS
origins = [
    "http://localhost:4010",     # Frontend Impositor dev
    "http://127.0.0.1:4010",
    "http://localhost:5173",     # Vite default
    "http://127.0.0.1:5173",
    "http://localhost:3005",     # Backend Imprenta (para llamadas B2B)
    "http://127.0.0.1:3005",
    "*"                          # Permitir todo en desarrollo
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)

# Importar routers
from routes.schemes import router as schemes_router
from routes.machines import router as machines_router
from routes.papers import router as papers_router
from routes.imposition import router as imposition_router
from routes.pdf_imposition import router as pdf_router
from routes.health import router as health_router

# Ruta raíz
@app.get("/")
def root():
    return {
        "service": "Impositor",
        "description": "API de imposición offset standalone",
        "version": "1.0.0",
        "docs": "/docs"
    }

# Incluir routers
app.include_router(health_router)
app.include_router(schemes_router)
app.include_router(machines_router)
app.include_router(papers_router)
app.include_router(imposition_router)
app.include_router(pdf_router)

# Inicialización
@app.on_event("startup")
async def startup():
    log_info("🚀 Impositor — Iniciando servicio...")
    init_database()
    seed_cip4_schemes()
    log_info("✅ Impositor listo")


if __name__ == "__main__":
    import uvicorn
    print("🚀 Iniciando Impositor en http://localhost:3010")
    print("📖 Documentación: http://localhost:3010/docs")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=3010,
        log_level="info",
        access_log=False
    )
