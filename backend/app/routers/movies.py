"""
Movies Router
CRUD and search endpoints for movies.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Movie, Genre
from app.schemas.movie import (
    MovieResponse,
    MovieDetail,
    MovieSummary,
    SimilarMovie,
)
from app.schemas.search import PaginatedResponse, FilterParams, SortField, SortOrder
from app.services.similarity_engine import get_similarity_engine

router = APIRouter()
similarity_engine = get_similarity_engine()


@router.get("", response_model=PaginatedResponse[MovieSummary])
async def list_movies(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    genre: Optional[str] = None,
    decade: Optional[str] = None,
    rating_min: Optional[float] = Query(None, ge=0, le=10),
    rating_max: Optional[float] = Query(None, ge=0, le=10),
    sort_by: SortField = SortField.POPULARITY,
    sort_order: SortOrder = SortOrder.DESC,
    db: AsyncSession = Depends(get_db),
):
    """List movies with pagination and filters."""
    # Base query
    query = select(Movie).options(selectinload(Movie.genres))

    # Apply filters
    if genre:
        query = query.join(Movie.genres).where(Genre.name.ilike(f"%{genre}%"))
    if rating_min:
        query = query.where(Movie.vote_average >= rating_min)
    if rating_max:
        query = query.where(Movie.vote_average <= rating_max)
    if decade:
        # Parse decade like "1990s" -> year range 1990-1999
        try:
            decade_start = int(decade.replace("s", ""))
            query = query.where(
                func.extract("year", Movie.release_date) >= decade_start,
                func.extract("year", Movie.release_date) < decade_start + 10,
            )
        except ValueError:
            pass

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    # Apply sorting
    sort_column = getattr(Movie, sort_by.value, Movie.popularity)
    if sort_order == SortOrder.DESC:
        query = query.order_by(sort_column.desc().nullslast())
    else:
        query = query.order_by(sort_column.asc().nullsfirst())

    # Pagination
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    movies = result.scalars().all()

    # Convert to response
    items = [
        MovieSummary(
            id=m.id,
            tmdb_id=m.tmdb_id,
            title=m.title,
            release_date=m.release_date,
            vote_average=m.vote_average,
            poster_path=m.poster_path,
            primary_genre=m.genres[0].name if m.genres else None,
        )
        for m in movies
    ]

    return PaginatedResponse.create(items, total, page, page_size)


@router.get("/search")
async def search_movies(
    q: str = Query(..., min_length=1, max_length=100),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Search movies by title."""
    query = (
        select(Movie)
        .options(selectinload(Movie.genres))
        .where(Movie.title.ilike(f"%{q}%"))
        .order_by(Movie.popularity.desc())
    )

    # Count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    movies = result.scalars().all()

    items = [
        MovieSummary(
            id=m.id,
            tmdb_id=m.tmdb_id,
            title=m.title,
            release_date=m.release_date,
            vote_average=m.vote_average,
            poster_path=m.poster_path,
            primary_genre=m.genres[0].name if m.genres else None,
        )
        for m in movies
    ]

    return PaginatedResponse.create(items, total, page, page_size)


@router.get("/suggestions")
async def get_suggestions(
    q: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    """Get autocomplete suggestions for movie search."""
    query = (
        select(Movie)
        .where(Movie.title.ilike(f"%{q}%"))
        .order_by(Movie.popularity.desc())
        .limit(limit)
    )
    result = await db.execute(query)
    movies = result.scalars().all()

    return [
        {
            "id": m.id,
            "title": m.title,
            "year": m.year,
            "poster_url": f"https://image.tmdb.org/t/p/w92{m.poster_path}" if m.poster_path else None,
            "type": "movie",
        }
        for m in movies
    ]


@router.get("/{movie_id}", response_model=MovieDetail)
async def get_movie(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get full movie detail including DNA and arc."""
    result = await db.execute(
        select(Movie)
        .options(
            selectinload(Movie.genres),
            selectinload(Movie.director),
            selectinload(Movie.keywords),
            selectinload(Movie.dna_profile),
            selectinload(Movie.emotional_arc),
        )
        .where(Movie.id == movie_id)
    )
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    return movie


@router.get("/{movie_id}/similar", response_model=list[SimilarMovie])
async def get_similar_movies(
    movie_id: int,
    top_n: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Get movies similar to this one by DNA."""
    # Verify movie exists
    result = await db.execute(
        select(Movie).where(Movie.id == movie_id)
    )
    movie = result.scalar_one_or_none()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    # Find similar
    similar = await similarity_engine.find_similar(movie_id, db, top_n=top_n)

    return [
        SimilarMovie(
            movie=MovieSummary(
                id=s["movie"].id,
                tmdb_id=s["movie"].tmdb_id,
                title=s["movie"].title,
                release_date=s["movie"].release_date,
                vote_average=s["movie"].vote_average,
                poster_path=s["movie"].poster_path,
                primary_genre=s["movie"].genres[0].name if s["movie"].genres else None,
            ),
            similarity=round(s["similarity"], 3),
            shared_dimensions=s["shared_dimensions"],
        )
        for s in similar
    ]
