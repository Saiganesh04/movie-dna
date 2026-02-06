"""
Pytest configuration and fixtures.
"""

import asyncio
import os
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

# Set test environment
os.environ["MOCK_MODE"] = "true"
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"

from app.database import Base
from app.models import Movie, Person, Genre, DNAProfile, EmotionalArc, GalaxyCoordinates


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture
async def sample_genre(db_session: AsyncSession) -> Genre:
    """Create a sample genre."""
    genre = Genre(tmdb_id=18, name="Drama")
    db_session.add(genre)
    await db_session.commit()
    await db_session.refresh(genre)
    return genre


@pytest_asyncio.fixture
async def sample_director(db_session: AsyncSession) -> Person:
    """Create a sample director."""
    director = Person(
        tmdb_id=525,
        name="Christopher Nolan",
        known_for_department="Directing",
    )
    db_session.add(director)
    await db_session.commit()
    await db_session.refresh(director)
    return director


@pytest_asyncio.fixture
async def sample_movie(
    db_session: AsyncSession,
    sample_genre: Genre,
    sample_director: Person,
) -> Movie:
    """Create a sample movie with genre and director."""
    from datetime import date

    movie = Movie(
        tmdb_id=27205,
        title="Inception",
        overview="A thief who enters the dreams of others...",
        release_date=date(2010, 7, 16),
        runtime=148,
        vote_average=8.4,
        vote_count=30000,
        popularity=50.0,
        poster_path="/poster.jpg",
        director_id=sample_director.id,
    )
    movie.genres.append(sample_genre)
    db_session.add(movie)
    await db_session.commit()
    await db_session.refresh(movie)
    return movie


@pytest_asyncio.fixture
async def sample_dna(db_session: AsyncSession, sample_movie: Movie) -> DNAProfile:
    """Create a sample DNA profile."""
    dna = DNAProfile(
        movie_id=sample_movie.id,
        pacing=75.0,
        emotional_depth=80.0,
        visual_style=90.0,
        dialogue_density=70.0,
        complexity=95.0,
        tension=85.0,
        humor=20.0,
        action_intensity=70.0,
        originality=90.0,
        rewatchability=85.0,
        soundtrack=88.0,
        depth=80.0,
        ai_tagline="A mind-bending journey through dreams",
    )
    db_session.add(dna)
    await db_session.commit()
    await db_session.refresh(dna)
    return dna


@pytest_asyncio.fixture
async def sample_arc(db_session: AsyncSession, sample_movie: Movie) -> EmotionalArc:
    """Create a sample emotional arc."""
    arc = EmotionalArc(
        movie_id=sample_movie.id,
        arc_data=[30, 40, 50, 55, 65, 70, 75, 80, 85, 95, 70, 50],
    )
    db_session.add(arc)
    await db_session.commit()
    await db_session.refresh(arc)
    return arc
