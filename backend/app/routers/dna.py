"""
DNA Router
DNA fingerprint endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Movie, DNAProfile
from app.schemas.dna import DNAProfileResponse, DNAComparison
from app.services.dna_engine import get_dna_engine
from app.services.similarity_engine import get_similarity_engine
from app.utils.constants import DNA_DIMENSIONS

router = APIRouter()
dna_engine = get_dna_engine()
similarity_engine = get_similarity_engine()


@router.get("/{movie_id}", response_model=DNAProfileResponse)
async def get_movie_dna(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get DNA profile for a movie."""
    result = await db.execute(
        select(DNAProfile).where(DNAProfile.movie_id == movie_id)
    )
    dna = result.scalar_one_or_none()

    if not dna:
        raise HTTPException(status_code=404, detail="DNA profile not found")

    return dna


@router.get("/{movie_id}/vector")
async def get_movie_dna_vector(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get DNA profile as a vector (list of values)."""
    result = await db.execute(
        select(DNAProfile).where(DNAProfile.movie_id == movie_id)
    )
    dna = result.scalar_one_or_none()

    if not dna:
        raise HTTPException(status_code=404, detail="DNA profile not found")

    return {
        "movie_id": movie_id,
        "dimensions": DNA_DIMENSIONS,
        "values": dna.to_vector(),
    }


@router.get("/{movie_a_id}/compare/{movie_b_id}", response_model=DNAComparison)
async def compare_dna(
    movie_a_id: int,
    movie_b_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Compare DNA profiles of two movies."""
    # Get both movies with DNA
    result_a = await db.execute(
        select(Movie)
        .options(selectinload(Movie.dna_profile))
        .where(Movie.id == movie_a_id)
    )
    movie_a = result_a.scalar_one_or_none()

    result_b = await db.execute(
        select(Movie)
        .options(selectinload(Movie.dna_profile))
        .where(Movie.id == movie_b_id)
    )
    movie_b = result_b.scalar_one_or_none()

    if not movie_a or not movie_b:
        raise HTTPException(status_code=404, detail="One or both movies not found")

    if not movie_a.dna_profile or not movie_b.dna_profile:
        raise HTTPException(status_code=404, detail="DNA profile missing for one or both movies")

    dna_a = movie_a.dna_profile.to_dict()
    dna_b = movie_b.dna_profile.to_dict()

    # Compute similarity
    vec_a = dna_engine.dna_dict_to_vector(dna_a)
    vec_b = dna_engine.dna_dict_to_vector(dna_b)
    similarity = similarity_engine.cosine_similarity(vec_a, vec_b)

    # Compute differences
    differences = {dim: round(dna_a[dim] - dna_b[dim], 1) for dim in DNA_DIMENSIONS}

    # Find most similar and different
    sorted_by_diff = sorted(differences.items(), key=lambda x: abs(x[1]))
    most_similar = [d[0] for d in sorted_by_diff[:3]]
    most_different = [d[0] for d in sorted_by_diff[-3:]][::-1]

    return DNAComparison(
        movie_a_id=movie_a_id,
        movie_a_title=movie_a.title,
        movie_a_dna=dna_a,
        movie_b_id=movie_b_id,
        movie_b_title=movie_b.title,
        movie_b_dna=dna_b,
        similarity=round(similarity, 3),
        dimension_differences=differences,
        most_similar_dimensions=most_similar,
        most_different_dimensions=most_different,
    )


@router.post("/{movie_id}/regenerate")
async def regenerate_dna(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Regenerate DNA profile for a movie."""
    result = await db.execute(
        select(Movie)
        .options(selectinload(Movie.genres), selectinload(Movie.keywords))
        .where(Movie.id == movie_id)
    )
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    # Delete existing DNA
    await db.execute(
        select(DNAProfile).where(DNAProfile.movie_id == movie_id)
    )

    # Generate new DNA
    dna_profile, arc_data = await dna_engine.generate_dna(movie, db, use_ai=True)
    db.add(dna_profile)
    await db.commit()

    return {"status": "regenerated", "movie_id": movie_id}
