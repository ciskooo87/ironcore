"""
IronCore - Aplicação FastAPI Principal
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from config.settings import settings
from database.repositories import init_db

# Importar os routers diretamente dos módulos
from api.routes.projects import router as projects_router
from api.routes.uploads import router as uploads_router
from api.routes.processing import router as processing_router
from api.routes.ai_analysis import router as ai_router
from api.routes.pipeline import router as pipeline_router

# Configurar logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(settings.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager para startup e shutdown"""
    # Startup
    logger.info("Starting IronCore API...")

    # Inicializar banco de dados
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

    # Criar diretórios necessários
    for directory in [settings.DATA_DIR, settings.RAW_DATA_DIR,
                      settings.PROCESSED_DATA_DIR, settings.RESULTS_DIR,
                      settings.LOGS_DIR, settings.MODELS_DIR]:
        directory.mkdir(parents=True, exist_ok=True)

    logger.info("IronCore API started successfully")

    yield

    # Shutdown
    logger.info("Shutting down IronCore API...")


# Criar aplicação
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Sistema inteligente de análise de dados e gestão de projetos com IA",
    lifespan=lifespan
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especifique os domínios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handler global de exceções"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "message": str(exc) if settings.DEBUG else "An error occurred"
        }
    )


# Rotas
@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "environment": settings.ENVIRONMENT,
        "features": [
            "Data Ingestion",
            "Data Processing",
            "Fact Extraction",
            "Quality Validation",
            "AI Analysis (coming soon)",
        ]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION
    }


# Incluir routers
app.include_router(projects_router, prefix="/api/v1")
app.include_router(uploads_router, prefix="/api/v1")
app.include_router(processing_router, prefix="/api/v1")
app.include_router(ai_router, prefix="/api/v1")
app.include_router(pipeline_router, prefix="/api/v1")


# Entry point
def main():
    """Entry point para execução via console"""
    import uvicorn

    uvicorn.run(
        "api.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
        log_level=settings.LOG_LEVEL.lower()
    )


if __name__ == "__main__":
    main()
