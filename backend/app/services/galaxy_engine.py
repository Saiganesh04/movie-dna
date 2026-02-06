"""
Galaxy Engine
t-SNE dimensionality reduction for 2D galaxy visualization.
"""

from typing import Optional

import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Movie, DNAProfile, GalaxyCoordinates
from app.services.dna_engine import get_dna_engine
from app.services.similarity_engine import get_similarity_engine
from app.utils.constants import DNA_DIMENSIONS


class GalaxyEngine:
    """
    Engine for generating 2D galaxy coordinates from 12D DNA space.

    Uses t-SNE for dimensionality reduction with fallback to PCA.
    """

    def __init__(self):
        self.dna_engine = get_dna_engine()
        self.similarity_engine = get_similarity_engine()

    async def compute_galaxy_coordinates(
        self,
        db: AsyncSession,
        movie_ids: Optional[list[int]] = None,
    ) -> list[dict]:
        """
        Compute 2D coordinates for all movies using t-SNE.

        Args:
            db: Database session
            movie_ids: Optional list of specific movie IDs to process

        Returns:
            List of {movie_id, x, y}
        """
        # Get movies with DNA
        query = (
            select(Movie)
            .options(selectinload(Movie.dna_profile), selectinload(Movie.genres))
            .where(Movie.dna_profile != None)
        )
        if movie_ids:
            query = query.where(Movie.id.in_(movie_ids))

        result = await db.execute(query)
        movies = list(result.scalars().all())

        if len(movies) < 2:
            # Not enough movies for t-SNE
            return [
                {"movie_id": m.id, "x": 500.0, "y": 500.0}
                for m in movies
            ]

        # Build DNA matrix
        movie_list = []
        dna_matrix = []

        for movie in movies:
            if movie.dna_profile:
                movie_list.append(movie)
                dna_matrix.append(movie.dna_profile.to_vector())

        if len(movie_list) < 2:
            return []

        X = np.array(dna_matrix)

        # Apply t-SNE
        try:
            from sklearn.manifold import TSNE

            # Choose perplexity based on number of samples
            n_samples = len(movie_list)
            perplexity = min(30, max(5, n_samples // 4))

            tsne = TSNE(
                n_components=2,
                perplexity=perplexity,
                n_iter=1000,
                random_state=42,
                init="pca",
            )
            coords_2d = tsne.fit_transform(X)

        except Exception as e:
            print(f"t-SNE failed, falling back to PCA: {e}")
            # Fallback to PCA
            from sklearn.decomposition import PCA

            pca = PCA(n_components=2)
            coords_2d = pca.fit_transform(X)

        # Normalize to 0-1000 range
        coords_2d = self._normalize_coordinates(coords_2d)

        # Build result
        results = []
        for i, movie in enumerate(movie_list):
            results.append({
                "movie_id": movie.id,
                "x": float(coords_2d[i, 0]),
                "y": float(coords_2d[i, 1]),
            })

        return results

    def _normalize_coordinates(
        self,
        coords: np.ndarray,
        target_min: float = 50,
        target_max: float = 950,
    ) -> np.ndarray:
        """Normalize coordinates to target range with padding."""
        # Get min/max for each dimension
        mins = coords.min(axis=0)
        maxs = coords.max(axis=0)
        ranges = maxs - mins

        # Avoid division by zero
        ranges[ranges == 0] = 1

        # Normalize to 0-1
        normalized = (coords - mins) / ranges

        # Scale to target range
        scaled = normalized * (target_max - target_min) + target_min

        return scaled

    async def save_galaxy_coordinates(
        self,
        db: AsyncSession,
        coordinates: list[dict],
    ) -> None:
        """Save computed coordinates to database."""
        for coord in coordinates:
            # Check if exists
            result = await db.execute(
                select(GalaxyCoordinates)
                .where(GalaxyCoordinates.movie_id == coord["movie_id"])
            )
            existing = result.scalar_one_or_none()

            if existing:
                existing.x = coord["x"]
                existing.y = coord["y"]
            else:
                galaxy_coord = GalaxyCoordinates(
                    movie_id=coord["movie_id"],
                    x=coord["x"],
                    y=coord["y"],
                )
                db.add(galaxy_coord)

        await db.commit()

    async def get_galaxy_data(
        self,
        db: AsyncSession,
        genre: Optional[str] = None,
        genres: Optional[list[str]] = None,
        decade: Optional[str] = None,
        decades: Optional[list[str]] = None,
        rating_min: Optional[float] = None,
        rating_max: Optional[float] = None,
        search: Optional[str] = None,
        edge_threshold: float = 0.92,
    ) -> dict:
        """
        Get full galaxy data with optional filters.

        Returns:
            {
                nodes: list of galaxy points,
                edges: list of high-similarity connections,
                total_movies: int,
                filtered_movies: int,
                available_genres: list,
                available_decades: list,
            }
        """
        # Get all movies with coordinates
        result = await db.execute(
            select(Movie)
            .options(
                selectinload(Movie.galaxy_coordinates),
                selectinload(Movie.dna_profile),
                selectinload(Movie.genres),
            )
            .where(Movie.galaxy_coordinates != None)
        )
        all_movies = list(result.scalars().all())

        # Build filter sets
        genre_set = set(genres or [])
        if genre:
            genre_set.add(genre)
        decade_set = set(decades or [])
        if decade:
            decade_set.add(decade)

        # Apply filters
        filtered_movies = []
        for movie in all_movies:
            # Genre filter
            if genre_set:
                movie_genres = {g.name for g in movie.genres}
                if not genre_set & movie_genres:
                    continue

            # Decade filter
            if decade_set and movie.decade not in decade_set:
                continue

            # Rating filter
            if rating_min and (movie.vote_average or 0) < rating_min:
                continue
            if rating_max and (movie.vote_average or 10) > rating_max:
                continue

            # Search filter
            if search and search.lower() not in movie.title.lower():
                continue

            filtered_movies.append(movie)

        # Build nodes
        nodes = []
        movie_ids_in_galaxy = set()

        for movie in filtered_movies:
            if movie.galaxy_coordinates:
                primary_genre = movie.genres[0].name if movie.genres else None

                # Compute node size based on rating
                rating = movie.vote_average or 5
                node_size = 4 + (rating - 5) * 2

                nodes.append({
                    "id": movie.id,
                    "tmdb_id": movie.tmdb_id,
                    "title": movie.title,
                    "x": movie.galaxy_coordinates.x,
                    "y": movie.galaxy_coordinates.y,
                    "genre": primary_genre,
                    "genres": [g.name for g in movie.genres],
                    "rating": movie.vote_average,
                    "year": movie.year,
                    "poster_path": movie.poster_path,
                    "node_size": node_size,
                })
                movie_ids_in_galaxy.add(movie.id)

        # Get edges (high similarity pairs)
        edges = []
        if len(movie_ids_in_galaxy) > 1:
            pairs = await self.similarity_engine.get_high_similarity_pairs(
                db, threshold=edge_threshold
            )
            for source, target, similarity in pairs:
                if source in movie_ids_in_galaxy and target in movie_ids_in_galaxy:
                    edges.append({
                        "source": source,
                        "target": target,
                        "similarity": similarity,
                    })

        # Collect available filter options
        available_genres = set()
        available_decades = set()
        rating_range = [10.0, 0.0]

        for movie in all_movies:
            for genre in movie.genres:
                available_genres.add(genre.name)
            if movie.decade:
                available_decades.add(movie.decade)
            if movie.vote_average:
                rating_range[0] = min(rating_range[0], movie.vote_average)
                rating_range[1] = max(rating_range[1], movie.vote_average)

        return {
            "nodes": nodes,
            "edges": edges,
            "total_movies": len(all_movies),
            "filtered_movies": len(filtered_movies),
            "edge_threshold": edge_threshold,
            "available_genres": sorted(available_genres),
            "available_decades": sorted(available_decades),
            "rating_range": tuple(rating_range),
        }

    async def refresh_galaxy(self, db: AsyncSession) -> int:
        """Recompute and save all galaxy coordinates."""
        coordinates = await self.compute_galaxy_coordinates(db)
        await self.save_galaxy_coordinates(db, coordinates)
        return len(coordinates)


# Singleton instance
_galaxy_engine: Optional[GalaxyEngine] = None


def get_galaxy_engine() -> GalaxyEngine:
    """Get singleton galaxy engine instance."""
    global _galaxy_engine
    if _galaxy_engine is None:
        _galaxy_engine = GalaxyEngine()
    return _galaxy_engine
