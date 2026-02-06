"""
Galaxy Router
Galaxy visualization data endpoint.
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.galaxy import GalaxyData, GalaxyFilters
from app.services.galaxy_engine import get_galaxy_engine

router = APIRouter()
galaxy_engine = get_galaxy_engine()


@router.get("", response_model=GalaxyData)
async def get_galaxy(
    genre: Optional[str] = None,
    genres: Optional[str] = Query(None, description="Comma-separated genre names"),
    decade: Optional[str] = None,
    decades: Optional[str] = Query(None, description="Comma-separated decades"),
    rating_min: Optional[float] = Query(None, ge=0, le=10),
    rating_max: Optional[float] = Query(None, ge=0, le=10),
    search: Optional[str] = None,
    edge_threshold: float = Query(0.92, ge=0.5, le=1.0),
    db: AsyncSession = Depends(get_db),
):
    """
    Get galaxy visualization data.

    Returns nodes (movie points) and edges (high-similarity connections).
    """
    # Parse comma-separated values
    genres_list = genres.split(",") if genres else None
    decades_list = decades.split(",") if decades else None

    data = await galaxy_engine.get_galaxy_data(
        db=db,
        genre=genre,
        genres=genres_list,
        decade=decade,
        decades=decades_list,
        rating_min=rating_min,
        rating_max=rating_max,
        search=search,
        edge_threshold=edge_threshold,
    )

    return data


@router.get("/stats")
async def get_galaxy_stats(
    db: AsyncSession = Depends(get_db),
):
    """Get statistics about the galaxy."""
    data = await galaxy_engine.get_galaxy_data(db=db)

    # Compute stats
    genre_distribution = {}
    decade_distribution = {}
    rating_distribution = {str(i): 0 for i in range(11)}

    for node in data["nodes"]:
        # Genre
        if node["genre"]:
            genre_distribution[node["genre"]] = genre_distribution.get(node["genre"], 0) + 1

        # Decade
        if node["year"]:
            decade = f"{(node['year'] // 10) * 10}s"
            decade_distribution[decade] = decade_distribution.get(decade, 0) + 1

        # Rating
        if node["rating"]:
            rating_bucket = str(int(node["rating"]))
            rating_distribution[rating_bucket] = rating_distribution.get(rating_bucket, 0) + 1

    # Compute average connections
    total_connections = len(data["edges"]) * 2  # Each edge connects 2 movies
    avg_connections = total_connections / len(data["nodes"]) if data["nodes"] else 0

    return {
        "total_movies": data["total_movies"],
        "total_edges": len(data["edges"]),
        "avg_connections_per_movie": round(avg_connections, 2),
        "genre_distribution": genre_distribution,
        "decade_distribution": decade_distribution,
        "rating_distribution": rating_distribution,
    }
