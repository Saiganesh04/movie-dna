"""
Discover Router
Smart discovery and browsing endpoints.
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Movie, Genre
from app.schemas.movie import MovieSummary
from app.schemas.search import PaginatedResponse
from app.utils.constants import AVAILABLE_DECADES

router = APIRouter()


@router.get("/trending")
async def get_trending(
    limit: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Get trending movies (by popularity)."""
    result = await db.execute(
        select(Movie)
        .options(selectinload(Movie.genres))
        .order_by(Movie.popularity.desc())
        .limit(limit)
    )
    movies = result.scalars().all()

    return [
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


@router.get("/top-rated")
async def get_top_rated(
    limit: int = Query(20, ge=1, le=50),
    min_votes: int = Query(100, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """Get top-rated movies."""
    result = await db.execute(
        select(Movie)
        .options(selectinload(Movie.genres))
        .where(Movie.vote_count >= min_votes)
        .order_by(Movie.vote_average.desc())
        .limit(limit)
    )
    movies = result.scalars().all()

    return [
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


@router.get("/by-genre/{genre}")
async def get_by_genre(
    genre: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get movies by genre."""
    query = (
        select(Movie)
        .options(selectinload(Movie.genres))
        .join(Movie.genres)
        .where(Genre.name.ilike(f"%{genre}%"))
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


@router.get("/by-decade/{decade}")
async def get_by_decade(
    decade: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get movies by decade (e.g., '1990s')."""
    try:
        decade_start = int(decade.replace("s", ""))
    except ValueError:
        return {"error": f"Invalid decade format: {decade}"}

    query = (
        select(Movie)
        .options(selectinload(Movie.genres))
        .where(
            func.extract("year", Movie.release_date) >= decade_start,
            func.extract("year", Movie.release_date) < decade_start + 10,
        )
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


@router.get("/filters")
async def get_available_filters(
    db: AsyncSession = Depends(get_db),
):
    """Get available filter options."""
    # Get genres
    result = await db.execute(select(Genre.name).distinct())
    genres = [row[0] for row in result.all()]

    # Get rating range
    min_rating = await db.scalar(select(func.min(Movie.vote_average)))
    max_rating = await db.scalar(select(func.max(Movie.vote_average)))

    return {
        "genres": sorted(genres),
        "decades": AVAILABLE_DECADES,
        "rating_range": {
            "min": round(min_rating or 0, 1),
            "max": round(max_rating or 10, 1),
        },
    }


@router.get("/random")
async def get_random_movies(
    count: int = Query(5, ge=1, le=20),
    genre: Optional[str] = None,
    min_rating: Optional[float] = Query(None, ge=0, le=10),
    db: AsyncSession = Depends(get_db),
):
    """Get random movies matching criteria."""
    query = (
        select(Movie)
        .options(selectinload(Movie.genres))
        .order_by(func.random())
    )

    if genre:
        query = query.join(Movie.genres).where(Genre.name.ilike(f"%{genre}%"))

    if min_rating:
        query = query.where(Movie.vote_average >= min_rating)

    query = query.limit(count)
    result = await db.execute(query)
    movies = result.scalars().all()

    return [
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
