"""
Data Pipeline Router (Admin)
Admin endpoints for data seeding and management.
"""

from fastapi import APIRouter, Depends, BackgroundTasks, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.data_pipeline import get_data_pipeline

router = APIRouter()
data_pipeline = get_data_pipeline()


@router.get("/stats")
async def get_stats(
    db: AsyncSession = Depends(get_db),
):
    """Get database statistics."""
    return await data_pipeline.get_stats(db)


@router.post("/seed")
async def seed_database(
    background_tasks: BackgroundTasks,
    pages: int = Query(25, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """
    Trigger initial data seeding.

    This runs in the background and populates the database with:
    - Top-rated and popular movies from TMDB
    - DNA profiles for all movies
    - Emotional arcs
    - Galaxy coordinates
    """
    # Start seeding in background
    async def run_seed():
        from app.database import get_db_context
        async with get_db_context() as session:
            stats = await data_pipeline.seed_initial_data(session, num_pages=pages)
            print(f"Seeding completed: {stats}")

    background_tasks.add_task(run_seed)

    return {
        "status": "seeding_started",
        "pages": pages,
        "estimated_movies": pages * 20 * 2,  # ~20 movies per page, 2 sources
        "message": "Seeding started in background. Check /api/admin/stats for progress.",
    }


@router.post("/add-movie/{tmdb_id}")
async def add_movie(
    tmdb_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Add a single movie by TMDB ID."""
    movie = await data_pipeline.add_single_movie(db, tmdb_id)

    if not movie:
        return {"status": "error", "message": f"Failed to add movie with TMDB ID {tmdb_id}"}

    return {
        "status": "added",
        "movie_id": movie.id,
        "tmdb_id": movie.tmdb_id,
        "title": movie.title,
    }


@router.post("/refresh-galaxy")
async def refresh_galaxy(
    db: AsyncSession = Depends(get_db),
):
    """Recompute galaxy coordinates for all movies."""
    count = await data_pipeline.refresh_galaxy(db)

    return {
        "status": "refreshed",
        "movies_processed": count,
    }


@router.post("/refresh-similarity")
async def refresh_similarity(
    db: AsyncSession = Depends(get_db),
):
    """Recompute similarity matrix."""
    from app.services.similarity_engine import get_similarity_engine

    similarity_engine = get_similarity_engine()
    matrix, movie_ids = await similarity_engine.compute_similarity_matrix(db)

    return {
        "status": "refreshed",
        "movies_processed": len(movie_ids),
        "matrix_size": f"{len(movie_ids)}x{len(movie_ids)}",
    }


@router.delete("/clear")
async def clear_database(
    confirm: bool = Query(False),
    db: AsyncSession = Depends(get_db),
):
    """
    Clear all data from the database.

    Requires confirm=true to actually execute.
    """
    if not confirm:
        return {
            "status": "confirm_required",
            "message": "Add ?confirm=true to actually clear the database",
        }

    from app.database import drop_tables, create_tables

    await drop_tables()
    await create_tables()

    return {
        "status": "cleared",
        "message": "All data has been removed and tables recreated",
    }
