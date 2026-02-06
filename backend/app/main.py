"""
CineMind FastAPI Application
Main entry point with CORS, lifespan, and router mounting.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import create_tables

# Import routers
from app.routers import (
    movies,
    dna,
    galaxy,
    mood,
    blend,
    directors,
    arcs,
    discover,
    data_pipeline,
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler for startup and shutdown."""
    # Startup
    print("🎬 CineMind starting up...")
    await create_tables()
    print("✅ Database tables created")

    if settings.use_mock_mode:
        print("⚠️  Running in MOCK MODE (no API keys configured)")
    else:
        print("✅ API keys configured")

    yield

    # Shutdown
    print("🎬 CineMind shutting down...")


# Create FastAPI application
app = FastAPI(
    title="CineMind API",
    description="AI-powered movie intelligence platform - Every movie has a DNA",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(movies.router, prefix="/api/movies", tags=["Movies"])
app.include_router(dna.router, prefix="/api/dna", tags=["DNA"])
app.include_router(galaxy.router, prefix="/api/galaxy", tags=["Galaxy"])
app.include_router(mood.router, prefix="/api/mood", tags=["Mood"])
app.include_router(blend.router, prefix="/api/blend", tags=["Blend"])
app.include_router(directors.router, prefix="/api/directors", tags=["Directors"])
app.include_router(arcs.router, prefix="/api/arcs", tags=["Arcs"])
app.include_router(discover.router, prefix="/api/discover", tags=["Discover"])
app.include_router(data_pipeline.router, prefix="/api/admin", tags=["Admin"])


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - API health check."""
    return {
        "name": "CineMind API",
        "version": "1.0.0",
        "status": "running",
        "tagline": "Every movie has a DNA. Discover yours.",
        "mock_mode": settings.use_mock_mode,
    }


@app.get("/health", tags=["Root"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "database": "connected",
        "tmdb_configured": settings.has_tmdb_key,
        "anthropic_configured": settings.has_anthropic_key,
    }
