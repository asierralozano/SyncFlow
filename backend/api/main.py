"""
FastAPI main application.

This module creates and configures the FastAPI application instance,
including middleware, routers, and event handlers.
"""

from contextlib import asynccontextmanager
from typing import Dict

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.config import settings, validate_config
from backend.api.routers import health, flow, syncsketch, quick_actions


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.

    Runs on startup and shutdown to manage application lifecycle.
    """
    # Startup: Validate configuration
    validate_config()
    yield
    # Shutdown: cleanup if needed
    pass


# Create FastAPI application instance
app = FastAPI(
    title="SyncFlow API",
    description="API for managing SyncSketch project synchronization and workflow automation",
    version="1.0.0",
    lifespan=lifespan,
)


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Custom error handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle validation errors with custom response format.

    Args:
        request: The incoming request
        exc: The validation error exception

    Returns:
        JSONResponse with error details
    """
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": exc.errors(),
            "body": exc.body,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle general exceptions with custom response format.

    Args:
        request: The incoming request
        exc: The exception

    Returns:
        JSONResponse with error details
    """
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "error": str(exc),
        },
    )


# Root endpoint
@app.get("/", response_model=Dict[str, str])
async def root() -> Dict[str, str]:
    """
    Root endpoint that returns application information.

    Returns:
        Dictionary with app name, version, and description
    """
    return {
        "name": "SyncFlow API",
        "version": "1.0.0",
        "description": "API for managing SyncSketch project synchronization and workflow automation",
        "status": "running",
    }


# Include routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(flow.router, prefix="/api", tags=["flow"])
app.include_router(syncsketch.router, prefix="/api", tags=["syncsketch"])
app.include_router(quick_actions.router, prefix="/api", tags=["quick-actions"])
