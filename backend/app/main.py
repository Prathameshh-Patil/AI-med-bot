"""
FastAPI application factory and configuration.
Main entry point for the healthcare chatbot backend.
"""
import time
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request, status
import asyncio
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.logging import logger
from app.db.session import init_db
from app.routers import auth_router, chat_router, ai_router, history_router
from app.routers.vision import router as vision_router
from app.routers.voice import router as voice_router
from app.routers.tts import router as tts_router
from app.services.cache_service import cache_service
from app.services.rag_service import rag_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifecycle: startup and shutdown events.
    Initializes all services including RAG model and FAISS index.
    """
    # Startup
    logger.info("Starting Healthcare ChatBot API...")
    try:
        # Initialize database
        init_db()
        logger.info("Database initialized successfully")
        
        # Initialize cache
        if cache_service.is_available():
            logger.info("Redis cache is available")
        else:
            logger.warning("Redis cache is not available - caching disabled")

        # Initialize RAG service in background so startup is fast
        logger.info("Scheduling RAG service initialization (background)")

        async def _init_rag():
            try:
                await rag_service.initialize()
                logger.info("RAG service initialized successfully (background)")
            except Exception as e:
                logger.error(f"RAG service background initialization failed: {str(e)}", exc_info=True)

        # schedule background task and don't await it here
        try:
            task = asyncio.create_task(_init_rag())
            # keep a reference so it doesn't get garbage collected
            setattr(app.state, "rag_init_task", task)
        except Exception:
            logger.exception("Failed to schedule RAG init task")
        
        logger.info("Healthcare ChatBot API started successfully")
    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Healthcare ChatBot API...")



def create_app() -> FastAPI:
    """
    Create and configure FastAPI application.
    
    Returns:
        Configured FastAPI application instance
    """
    settings = get_settings()
    
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Production-grade FastAPI backend for healthcare chatbot",
        lifespan=lifespan,
    )
    
    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Request timing middleware (must be last to be first in execution)
    @app.middleware("http")
    async def request_timing_middleware(request: Request, call_next):
        """
        Middleware to log request timing and monitoring metrics.
        Measures request processing time and logs structured data.
        """
        start_time = time.time()
        
        try:
            # Process request
            response = await call_next(request)
            
            # Calculate metrics
            process_time = time.time() - start_time
            process_time_ms = round(process_time * 1000, 2)
            
            # Add timing header
            response.headers["X-Process-Time"] = str(process_time_ms)
            
            # Log request metrics
            logger.info(
                f"Request completed",
                extra={
                    "request_id": request.url.path,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "process_time_ms": process_time_ms,
                    "client_ip": request.client.host if request.client else "unknown",
                },
            )
            
            return response
        except Exception as e:
            # Calculate error timing
            process_time = time.time() - start_time
            process_time_ms = round(process_time * 1000, 2)
            
            logger.error(
                f"Request failed: {str(e)}",
                extra={
                    "request_id": request.url.path,
                    "method": request.method,
                    "path": request.url.path,
                    "process_time_ms": process_time_ms,
                    "client_ip": request.client.host if request.client else "unknown",
                },
                exc_info=True,
            )
            raise
    
    # Global exception handlers
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        """
        Handle all unhandled exceptions with structured logging.
        Ensures consistent error responses and comprehensive monitoring.
        """
        logger.error(
            f"Unhandled exception: {str(exc)}",
            extra={
                "request_id": request.url.path,
                "method": request.method,
                "path": request.url.path,
                "client_ip": request.client.host if request.client else "unknown",
                "exception_type": type(exc).__name__,
            },
            exc_info=True,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "Internal server error",
                "type": "server_error",
                "error_id": request.url.path,
            },
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """Handle validation errors with structured logging."""
        logger.warning(
            f"Validation error on {request.method} {request.url.path}",
            extra={
                "request_id": request.url.path,
                "method": request.method,
                "path": request.url.path,
                "client_ip": request.client.host if request.client else "unknown",
                "validation_errors": len(exc.errors()),
            },
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "detail": exc.errors(),
                "type": "validation_error",
            },
        )
    
    # Health check endpoint
    @app.get("/health")
    async def health_check() -> dict[str, Any]:
        """
        Comprehensive health check endpoint.
        Returns health status and component availability for monitoring.
        
        Returns:
            Health status with component details and app metadata
        """
        cache_ok = cache_service.is_available()
        rag_status = rag_service._status

        return {
            "status": "healthy",
            "app_name": settings.APP_NAME,
            "app_version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
            "components": {
                "database": "available",
                "cache": "available" if cache_ok else "unavailable",
                "rag": rag_status,
            },
            "timestamp": time.time(),
        }
    
    # Liveness check endpoint
    @app.get("/health/live")
    async def liveness() -> dict[str, Any]:
        """
        Simple liveness check for Kubernetes/orchestration.
        Indicates if the process is running.
        
        Returns:
            Liveness status
        """
        logger.debug("Liveness check")
        return {
            "status": "alive",
            "timestamp": time.time(),
        }
    
    # Readiness check endpoint
    @app.get("/health/ready")
    async def readiness() -> dict[str, Any]:
        """
        Readiness check including dependencies.
        Indicates if the service is ready to handle requests.
        
        Returns:
            Readiness status with component checks
        """
        logger.debug("Readiness check")
        cache_ok = cache_service.is_available()
        rag_status = rag_service._status
        is_ready = (rag_status == "ready" and cache_ok)

        return {
            "status": "ready" if is_ready else "not_ready",
            "dependencies": {
                "rag_initialized": rag_status,
                "cache_available": cache_ok,
            },
            "timestamp": time.time(),
        }
    
    # Include routers
    app.include_router(auth_router)
    app.include_router(chat_router)
    app.include_router(ai_router)
    app.include_router(history_router)
    app.include_router(vision_router)
    app.include_router(voice_router)
    app.include_router(tts_router)
    
    # Root endpoint
    @app.get("/")
    async def root() -> dict[str, str]:
        """Root endpoint with API information."""
        return {
            "message": f"Welcome to {settings.APP_NAME}",
            "version": settings.APP_VERSION,
            "docs": "/docs",
            "openapi_schema": "/openapi.json",
        }
    
    logger.info("FastAPI application configured successfully")
    return app


# Create application instance
app = create_app()

if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
