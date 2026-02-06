"""
Blend Router
Movie blending endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Movie
from app.schemas.blend import BlendRequest, BlendResponse, BlendResult, BlendedDNA
from app.schemas.movie import MovieSummary
from app.services.similarity_engine import get_similarity_engine
from app.services.ai_engine import get_ai_engine
from app.services.dna_engine import get_dna_engine

router = APIRouter()
similarity_engine = get_similarity_engine()
ai_engine = get_ai_engine()
dna_engine = get_dna_engine()


@router.post("", response_model=BlendResponse)
async def blend_movies(
    request: BlendRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Blend two movies to find what lives between them.

    Computes the midpoint DNA and finds movies closest to that midpoint.
    """
    # Get both movies
    result_a = await db.execute(
        select(Movie)
        .options(selectinload(Movie.genres), selectinload(Movie.dna_profile))
        .where(Movie.id == request.movie_a_id)
    )
    movie_a = result_a.scalar_one_or_none()

    result_b = await db.execute(
        select(Movie)
        .options(selectinload(Movie.genres), selectinload(Movie.dna_profile))
        .where(Movie.id == request.movie_b_id)
    )
    movie_b = result_b.scalar_one_or_none()

    if not movie_a or not movie_b:
        raise HTTPException(status_code=404, detail="One or both movies not found")

    if not movie_a.dna_profile or not movie_b.dna_profile:
        raise HTTPException(status_code=400, detail="DNA profile missing for one or both movies")

    # Compute blend
    blend_data = await similarity_engine.blend_movies(
        request.movie_a_id,
        request.movie_b_id,
        db,
        top_n=request.top_n,
    )

    # Generate AI description (if available)
    dna_a_highlights = dna_engine.get_dna_highlights(blend_data["movie_a_dna"])
    dna_b_highlights = dna_engine.get_dna_highlights(blend_data["movie_b_dna"])
    blended_highlights = dna_engine.get_dna_highlights(blend_data["blended_dna"])
    result_titles = ", ".join([r["movie"].title for r in blend_data["results"][:3]])

    blend_description = await ai_engine.generate_blend_description(
        movie_a_title=movie_a.title,
        movie_a_highlights=dna_a_highlights,
        movie_b_title=movie_b.title,
        movie_b_highlights=dna_b_highlights,
        blended_highlights=blended_highlights,
        blend_results=result_titles,
    )

    # Build response
    results = [
        BlendResult(
            movie=MovieSummary(
                id=r["movie"].id,
                tmdb_id=r["movie"].tmdb_id,
                title=r["movie"].title,
                release_date=r["movie"].release_date,
                vote_average=r["movie"].vote_average,
                poster_path=r["movie"].poster_path,
                primary_genre=r["movie"].genres[0].name if r["movie"].genres else None,
            ),
            similarity_to_midpoint=round(r["similarity_to_midpoint"], 3),
            distance_from_a=round(r["distance_from_a"], 3),
            distance_from_b=round(r["distance_from_b"], 3),
        )
        for r in blend_data["results"]
    ]

    return BlendResponse(
        movie_a=MovieSummary(
            id=movie_a.id,
            tmdb_id=movie_a.tmdb_id,
            title=movie_a.title,
            release_date=movie_a.release_date,
            vote_average=movie_a.vote_average,
            poster_path=movie_a.poster_path,
            primary_genre=movie_a.genres[0].name if movie_a.genres else None,
        ),
        movie_a_dna=blend_data["movie_a_dna"],
        movie_b=MovieSummary(
            id=movie_b.id,
            tmdb_id=movie_b.tmdb_id,
            title=movie_b.title,
            release_date=movie_b.release_date,
            vote_average=movie_b.vote_average,
            poster_path=movie_b.poster_path,
            primary_genre=movie_b.genres[0].name if movie_b.genres else None,
        ),
        movie_b_dna=blend_data["movie_b_dna"],
        blended_dna=BlendedDNA(**blend_data["blended_dna"]),
        results=results,
        blend_description=blend_description,
    )
