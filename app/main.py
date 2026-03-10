"""
FastAPI application initialization
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

from app.config import API_TITLE, API_VERSION, API_DESCRIPTION, LOG_LEVEL
from app.api.routes import router as rest_router
from app.api.websocket_routes import router as ws_router
from app.core.models_loader import models_manager
from app.database import init_db

# Configure logging
logging.basicConfig(
    level=LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan context manager.
    Handles startup and shutdown events.
    """
    # Startup event
    logger.info("Starting ALPR FastAPI application...")
    
    # Initialize database
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
    
    # Load models
    if not models_manager.load_models():
        logger.error("Failed to load models!")
    else:
        logger.info("Models loaded successfully!")
    
    yield
    
    # Shutdown event
    logger.info("Shutting down ALPR FastAPI application...")
    models_manager.unload_models()


# Create FastAPI app
app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(rest_router)
app.include_router(ws_router)


@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API information"""
    return {
        "title": API_TITLE,
        "version": API_VERSION,
        "description": API_DESCRIPTION,
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "endpoints": {
            "health": "/health",
            "image_detection": "/api/v1/detect/image",
            "video_upload": "/api/v1/detect/video",
            "job_status": "/api/v1/jobs/{job_id}",
            "results": "/api/v1/results/{job_id}",
            "websocket_stream": "/ws/stream",
            "websocket_video": "/ws/video-stream"
        }
    }


def custom_openapi():
    """Custom OpenAPI schema"""
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=API_TITLE,
        version=API_VERSION,
        description=API_DESCRIPTION,
        routes=app.routes,
    )
    
    openapi_schema["info"]["x-logo"] = {
        "url": "https://fastapi.tiangolo.com/img/logo-margin/logo-teal.png"
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

logger.info("FastAPI ALPR application initialized")
