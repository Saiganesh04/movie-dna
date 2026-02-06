"""
Data Pipeline
Orchestrates TMDB data fetching, DNA generation, and galaxy computation.
"""

import asyncio
from datetime import date
from typing import Optional, Callable

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import get_settings
from app.database import get_db_context
from app.models import Movie, Person, Genre, MovieKeyword, DNAProfile, EmotionalArc, GalaxyCoordinates
from app.services.tmdb_client import get_tmdb_client, TMDBClient
from app.services.dna_engine import get_dna_engine
from app.services.arc_engine import get_arc_engine
from app.services.galaxy_engine import get_galaxy_engine

settings = get_settings()


class DataPipeline:
    """
    Orchestrates the full data pipeline:
    1. Fetch movies from TMDB
    2. Store in database
    3. Generate DNA profiles
    4. Generate emotional arcs
    5. Compute galaxy coordinates
    """

    def __init__(self):
        self.tmdb_client = get_tmdb_client()
        self.dna_engine = get_dna_engine()
        self.arc_engine = get_arc_engine()
        self.galaxy_engine = get_galaxy_engine()

    async def seed_initial_data(
        self,
        db: AsyncSession,
        num_pages: int = 25,
        progress_callback: Optional[Callable[[str, int, int], None]] = None,
    ) -> dict:
        """
        Seed database with initial movie data.

        Args:
            db: Database session
            num_pages: Number of pages to fetch (20 movies per page)
            progress_callback: Optional callback(stage, current, total)

        Returns:
            Statistics about seeded data
        """
        stats = {
            "movies_fetched": 0,
            "movies_stored": 0,
            "dna_generated": 0,
            "arcs_generated": 0,
            "genres_stored": 0,
            "directors_stored": 0,
        }

        def report(stage: str, current: int, total: int):
            if progress_callback:
                progress_callback(stage, current, total)
            print(f"[{stage}] {current}/{total}")

        # Step 1: Fetch and store genres
        report("genres", 0, 1)
        genres = await self.tmdb_client.get_movie_genres()
        for genre_data in genres:
            await self._store_genre(db, genre_data)
            stats["genres_stored"] += 1
        await db.commit()
        report("genres", 1, 1)

        # Step 2: Fetch movies from TMDB (top-rated + popular)
        all_tmdb_ids = set()
        report("fetching", 0, num_pages * 2)

        # Fetch top-rated
        for page in range(1, num_pages + 1):
            try:
                result = await self.tmdb_client.get_top_rated_movies(page)
                for movie in result.get("results", []):
                    all_tmdb_ids.add(movie["id"])
                report("fetching", page, num_pages * 2)
            except Exception as e:
                print(f"Error fetching top-rated page {page}: {e}")

        # Fetch popular
        for page in range(1, num_pages + 1):
            try:
                result = await self.tmdb_client.get_popular_movies(page)
                for movie in result.get("results", []):
                    all_tmdb_ids.add(movie["id"])
                report("fetching", num_pages + page, num_pages * 2)
            except Exception as e:
                print(f"Error fetching popular page {page}: {e}")

        stats["movies_fetched"] = len(all_tmdb_ids)

        # Step 3: Fetch full details and store each movie
        tmdb_ids_list = list(all_tmdb_ids)
        total_movies = len(tmdb_ids_list)

        for i, tmdb_id in enumerate(tmdb_ids_list):
            try:
                movie = await self._fetch_and_store_movie(db, tmdb_id)
                if movie:
                    stats["movies_stored"] += 1
                report("storing", i + 1, total_movies)
            except Exception as e:
                print(f"Error storing movie {tmdb_id}: {e}")

            # Commit in batches
            if (i + 1) % 20 == 0:
                await db.commit()

        await db.commit()

        # Step 4: Generate DNA profiles
        movies_without_dna = await db.execute(
            select(Movie)
            .options(selectinload(Movie.genres), selectinload(Movie.keywords))
            .where(~Movie.id.in_(select(DNAProfile.movie_id)))
        )
        movies_to_process = list(movies_without_dna.scalars().all())
        total_dna = len(movies_to_process)

        for i, movie in enumerate(movies_to_process):
            try:
                dna_profile, arc_data = await self.dna_engine.generate_dna(movie, db, use_ai=True)
                db.add(dna_profile)

                if arc_data:
                    arc = EmotionalArc(movie_id=movie.id, arc_data=arc_data)
                    db.add(arc)
                    stats["arcs_generated"] += 1

                stats["dna_generated"] += 1
                report("dna", i + 1, total_dna)
            except Exception as e:
                print(f"Error generating DNA for {movie.title}: {e}")

            # Rate limiting and commits
            if (i + 1) % settings.ai_batch_size == 0:
                await db.commit()
                await asyncio.sleep(settings.ai_batch_delay)

        await db.commit()

        # Step 5: Compute galaxy coordinates
        report("galaxy", 0, 1)
        await self.galaxy_engine.refresh_galaxy(db)
        report("galaxy", 1, 1)

        return stats

    async def _fetch_and_store_movie(
        self,
        db: AsyncSession,
        tmdb_id: int,
    ) -> Optional[Movie]:
        """Fetch full movie data from TMDB and store in database."""
        # Check if already exists
        result = await db.execute(
            select(Movie).where(Movie.tmdb_id == tmdb_id)
        )
        existing = result.scalar_one_or_none()
        if existing:
            return existing

        # Fetch full data
        try:
            data = await self.tmdb_client.get_full_movie_data(tmdb_id)
        except Exception as e:
            print(f"Failed to fetch movie {tmdb_id}: {e}")
            return None

        # Store director if present
        director = None
        if data.get("director"):
            director = await self._store_person(db, data["director"])
            stats_key = "directors_stored"

        # Parse release date
        release_date = None
        if data.get("release_date"):
            try:
                release_date = date.fromisoformat(data["release_date"])
            except ValueError:
                pass

        # Create movie
        movie = Movie(
            tmdb_id=data["id"],
            title=data.get("title", "Unknown"),
            original_title=data.get("original_title"),
            overview=data.get("overview"),
            tagline=data.get("tagline"),
            release_date=release_date,
            runtime=data.get("runtime"),
            vote_average=data.get("vote_average"),
            vote_count=data.get("vote_count"),
            popularity=data.get("popularity"),
            poster_path=data.get("poster_path"),
            backdrop_path=data.get("backdrop_path"),
            budget=data.get("budget"),
            revenue=data.get("revenue"),
            original_language=data.get("original_language"),
            status=data.get("status"),
            director_id=director.id if director else None,
        )
        db.add(movie)
        await db.flush()  # Get movie ID

        # Link genres
        for genre_data in data.get("genres", []):
            result = await db.execute(
                select(Genre).where(Genre.tmdb_id == genre_data["id"])
            )
            genre = result.scalar_one_or_none()
            if genre:
                movie.genres.append(genre)

        # Store keywords
        for kw in data.get("keywords", []):
            keyword = MovieKeyword(
                movie_id=movie.id,
                keyword=kw.get("name", ""),
                tmdb_id=kw.get("id"),
            )
            db.add(keyword)

        return movie

    async def _store_genre(self, db: AsyncSession, data: dict) -> Genre:
        """Store or get genre."""
        result = await db.execute(
            select(Genre).where(Genre.tmdb_id == data["id"])
        )
        existing = result.scalar_one_or_none()
        if existing:
            return existing

        genre = Genre(
            tmdb_id=data["id"],
            name=data["name"],
        )
        db.add(genre)
        return genre

    async def _store_person(self, db: AsyncSession, data: dict) -> Person:
        """Store or get person (director/actor)."""
        result = await db.execute(
            select(Person).where(Person.tmdb_id == data["id"])
        )
        existing = result.scalar_one_or_none()
        if existing:
            return existing

        person = Person(
            tmdb_id=data["id"],
            name=data.get("name", "Unknown"),
            profile_path=data.get("profile_path"),
            known_for_department=data.get("known_for_department", "Directing"),
        )
        db.add(person)
        await db.flush()
        return person

    async def add_single_movie(
        self,
        db: AsyncSession,
        tmdb_id: int,
    ) -> Optional[Movie]:
        """
        Add a single movie by TMDB ID.

        Fetches data, generates DNA, updates galaxy.
        """
        # Ensure genres are loaded
        genres = await self.tmdb_client.get_movie_genres()
        for genre_data in genres:
            await self._store_genre(db, genre_data)

        # Fetch and store movie
        movie = await self._fetch_and_store_movie(db, tmdb_id)
        if not movie:
            return None

        await db.commit()

        # Reload with relationships
        await db.refresh(movie, ["genres", "keywords"])

        # Generate DNA
        dna_profile, arc_data = await self.dna_engine.generate_dna(movie, db, use_ai=True)
        db.add(dna_profile)

        if arc_data:
            arc = EmotionalArc(movie_id=movie.id, arc_data=arc_data)
            db.add(arc)

        await db.commit()

        # Refresh galaxy
        await self.galaxy_engine.refresh_galaxy(db)

        return movie

    async def refresh_galaxy(self, db: AsyncSession) -> int:
        """Recompute galaxy coordinates."""
        return await self.galaxy_engine.refresh_galaxy(db)

    async def get_stats(self, db: AsyncSession) -> dict:
        """Get database statistics."""
        movie_count = await db.scalar(select(func.count(Movie.id)))
        dna_count = await db.scalar(select(func.count(DNAProfile.id)))
        arc_count = await db.scalar(select(func.count(EmotionalArc.id)))
        director_count = await db.scalar(
            select(func.count(func.distinct(Movie.director_id)))
            .where(Movie.director_id != None)
        )
        genre_count = await db.scalar(select(func.count(Genre.id)))

        return {
            "movies": movie_count or 0,
            "dna_profiles": dna_count or 0,
            "emotional_arcs": arc_count or 0,
            "directors": director_count or 0,
            "genres": genre_count or 0,
            "mock_mode": settings.use_mock_mode,
        }


# Singleton instance
_data_pipeline: Optional[DataPipeline] = None


def get_data_pipeline() -> DataPipeline:
    """Get singleton data pipeline instance."""
    global _data_pipeline
    if _data_pipeline is None:
        _data_pipeline = DataPipeline()
    return _data_pipeline
