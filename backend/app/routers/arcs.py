"""
Arcs Router
Emotional arc endpoints.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Movie, EmotionalArc
from app.schemas.arc import EmotionalArcResponse, ArcComparison, ARC_LABELS
from app.services.arc_engine import get_arc_engine

router = APIRouter()
arc_engine = get_arc_engine()


@router.get("/{movie_id}", response_model=EmotionalArcResponse)
async def get_emotional_arc(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get emotional arc for a movie."""
    result = await db.execute(
        select(EmotionalArc).where(EmotionalArc.movie_id == movie_id)
    )
    arc = result.scalar_one_or_none()

    if not arc:
        raise HTTPException(status_code=404, detail="Emotional arc not found")

    return EmotionalArcResponse(
        id=arc.id,
        movie_id=arc.movie_id,
        arc_data=arc.arc_data,
        generated_at=arc.generated_at,
        peak_intensity=arc.peak_intensity,
        peak_position=arc.peak_position,
        average_intensity=arc.average_intensity,
        volatility=arc.volatility,
    )


@router.get("/{movie_id}/labeled")
async def get_labeled_arc(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get emotional arc with labeled points."""
    result = await db.execute(
        select(Movie, EmotionalArc)
        .join(EmotionalArc, EmotionalArc.movie_id == Movie.id)
        .where(Movie.id == movie_id)
    )
    row = result.first()

    if not row:
        raise HTTPException(status_code=404, detail="Movie or arc not found")

    movie, arc = row

    points = [
        {
            "position": i,
            "intensity": arc.arc_data[i] if i < len(arc.arc_data) else 50,
            "label": ARC_LABELS[i] if i < len(ARC_LABELS) else f"Point {i}",
        }
        for i in range(12)
    ]

    return {
        "movie_id": movie.id,
        "movie_title": movie.title,
        "points": points,
        "peak_intensity": arc.peak_intensity,
        "peak_position": arc.peak_position,
        "peak_label": ARC_LABELS[arc.peak_position] if arc.peak_position < len(ARC_LABELS) else "Unknown",
    }


@router.get("/compare")
async def compare_arcs(
    ids: str = Query(..., description="Comma-separated movie IDs"),
    db: AsyncSession = Depends(get_db),
):
    """Compare emotional arcs of multiple movies."""
    try:
        movie_ids = [int(id.strip()) for id in ids.split(",")]
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid movie IDs")

    if len(movie_ids) < 2:
        raise HTTPException(status_code=400, detail="At least 2 movies required for comparison")

    if len(movie_ids) > 5:
        raise HTTPException(status_code=400, detail="Maximum 5 movies can be compared")

    comparison = await arc_engine.compare_arcs(movie_ids, db)

    if not comparison["arcs"]:
        raise HTTPException(status_code=404, detail="No arcs found for provided movies")

    return comparison


@router.post("/{movie_id}/regenerate")
async def regenerate_arc(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Regenerate emotional arc for a movie."""
    result = await db.execute(
        select(Movie).where(Movie.id == movie_id)
    )
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    arc_data = await arc_engine.generate_arc(movie, db)
    await arc_engine.save_arc(movie_id, arc_data, db)
    await db.commit()

    return {"status": "regenerated", "movie_id": movie_id, "arc_data": arc_data}
