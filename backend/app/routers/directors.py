"""
Directors Router
Director comparison endpoints.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Person, Movie
from app.schemas.director import (
    DirectorResponse,
    DirectorSummary,
    DirectorDNA,
    DirectorComparison,
)
from app.schemas.movie import MovieSummary
from app.services.director_engine import get_director_engine

router = APIRouter()
director_engine = get_director_engine()


@router.get("")
async def list_directors(
    min_films: int = Query(3, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    """List all directors with at least min_films in the database."""
    directors = await director_engine.list_directors(db, min_films=min_films)
    return directors


@router.get("/search")
async def search_directors(
    q: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Search directors by name."""
    result = await db.execute(
        select(Person)
        .where(Person.known_for_department == "Directing")
        .where(Person.name.ilike(f"%{q}%"))
        .limit(limit)
    )
    directors = result.scalars().all()

    return [
        {
            "id": d.id,
            "tmdb_id": d.tmdb_id,
            "name": d.name,
            "profile_path": d.profile_path,
        }
        for d in directors
    ]


@router.get("/{director_id}", response_model=DirectorResponse)
async def get_director(
    director_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get director profile with aggregated DNA."""
    # Get director
    result = await db.execute(
        select(Person).where(Person.id == director_id)
    )
    director = result.scalar_one_or_none()

    if not director:
        raise HTTPException(status_code=404, detail="Director not found")

    # Get director DNA
    dna_data = await director_engine.get_director_dna(director_id, db)

    dna = None
    filmography = []

    if dna_data:
        dna = DirectorDNA(
            **dna_data["dna"],
            film_count=dna_data["film_count"],
            signature_dimensions=dna_data["signature_dimensions"],
        )
        filmography = [
            MovieSummary(
                id=m.id,
                tmdb_id=m.tmdb_id,
                title=m.title,
                release_date=m.release_date,
                vote_average=m.vote_average,
                poster_path=m.poster_path,
                primary_genre=m.genres[0].name if m.genres else None,
            )
            for m in dna_data["filmography"]
        ]

    return DirectorResponse(
        id=director.id,
        tmdb_id=director.tmdb_id,
        name=director.name,
        profile_path=director.profile_path,
        biography=director.biography,
        birthday=director.birthday,
        place_of_birth=director.place_of_birth,
        dna=dna,
        filmography=filmography,
        total_films=dna_data["film_count"] if dna_data else 0,
        avg_rating=dna_data["avg_rating"] if dna_data else 0,
        top_genres=dna_data["top_genres"] if dna_data else [],
        created_at=director.created_at,
    )


@router.get("/{director_a_id}/compare/{director_b_id}", response_model=DirectorComparison)
async def compare_directors(
    director_a_id: int,
    director_b_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Compare two directors' DNA profiles."""
    comparison = await director_engine.compare_directors(
        director_a_id, director_b_id, db
    )

    if not comparison:
        raise HTTPException(
            status_code=404,
            detail="One or both directors not found or have insufficient filmography"
        )

    director_a = comparison["director_a"]
    director_b = comparison["director_b"]
    dna_a = comparison["director_a_dna"]
    dna_b = comparison["director_b_dna"]

    return DirectorComparison(
        director_a=DirectorSummary(
            id=director_a.id,
            tmdb_id=director_a.tmdb_id,
            name=director_a.name,
            profile_path=director_a.profile_path,
            film_count=dna_a["film_count"],
            avg_rating=dna_a["avg_rating"],
        ),
        director_a_dna=DirectorDNA(
            **dna_a["dna"],
            film_count=dna_a["film_count"],
            signature_dimensions=dna_a["signature_dimensions"],
        ),
        director_b=DirectorSummary(
            id=director_b.id,
            tmdb_id=director_b.tmdb_id,
            name=director_b.name,
            profile_path=director_b.profile_path,
            film_count=dna_b["film_count"],
            avg_rating=dna_b["avg_rating"],
        ),
        director_b_dna=DirectorDNA(
            **dna_b["dna"],
            film_count=dna_b["film_count"],
            signature_dimensions=dna_b["signature_dimensions"],
        ),
        style_similarity=comparison["style_similarity"],
        dimension_comparison=comparison["dimension_comparison"],
        most_similar_traits=comparison["most_similar_traits"],
        most_different_traits=comparison["most_different_traits"],
        comparison_insight=comparison["comparison_insight"],
    )
