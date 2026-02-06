"""
Similarity Engine
Cosine similarity, nearest neighbors, and movie blending.
"""

from typing import Optional

import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Movie, DNAProfile
from app.services.dna_engine import DNAEngine, get_dna_engine
from app.utils.constants import DNA_DIMENSIONS


class SimilarityEngine:
    """
    Engine for computing movie similarities based on DNA profiles.

    Provides:
    - Cosine similarity between movies
    - Find similar movies
    - Movie blending (midpoint DNA)
    - Precomputed similarity matrix
    """

    def __init__(self):
        self.dna_engine = get_dna_engine()
        self._similarity_matrix: Optional[np.ndarray] = None
        self._movie_ids: Optional[list[int]] = None

    def cosine_similarity(
        self,
        dna_a: np.ndarray,
        dna_b: np.ndarray,
    ) -> float:
        """
        Compute cosine similarity between two DNA vectors.

        Returns:
            Similarity score between 0.0 and 1.0
        """
        # Normalize vectors
        norm_a = np.linalg.norm(dna_a)
        norm_b = np.linalg.norm(dna_b)

        if norm_a == 0 or norm_b == 0:
            return 0.0

        return float(np.dot(dna_a, dna_b) / (norm_a * norm_b))

    async def find_similar(
        self,
        movie_id: int,
        db: AsyncSession,
        top_n: int = 10,
        exclude_ids: Optional[list[int]] = None,
    ) -> list[dict]:
        """
        Find the N most similar movies by DNA cosine similarity.

        Returns:
            List of {movie_id, similarity, shared_dimensions}
        """
        # Get target movie's DNA
        target_dna = await self.dna_engine.get_movie_dna_vector(movie_id, db)
        if target_dna is None:
            return []

        # Get all movies with DNA profiles
        result = await db.execute(
            select(Movie)
            .options(selectinload(Movie.dna_profile), selectinload(Movie.genres))
            .where(Movie.dna_profile != None)
        )
        movies = result.scalars().all()

        # Compute similarities
        similarities = []
        exclude_set = set(exclude_ids or [])
        exclude_set.add(movie_id)

        for movie in movies:
            if movie.id in exclude_set:
                continue

            if movie.dna_profile:
                movie_dna = self.dna_engine.get_dna_vector(movie.dna_profile)
                similarity = self.cosine_similarity(target_dna, movie_dna)

                # Find shared high-scoring dimensions
                shared = self._find_shared_dimensions(target_dna, movie_dna)

                similarities.append({
                    "movie_id": movie.id,
                    "movie": movie,
                    "similarity": similarity,
                    "shared_dimensions": shared,
                })

        # Sort by similarity and return top N
        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        return similarities[:top_n]

    def _find_shared_dimensions(
        self,
        dna_a: np.ndarray,
        dna_b: np.ndarray,
        threshold: float = 10.0,
    ) -> list[str]:
        """Find dimensions where both movies score similarly (within threshold)."""
        shared = []
        for i, dim in enumerate(DNA_DIMENSIONS):
            if abs(dna_a[i] - dna_b[i]) <= threshold:
                # Both score similarly on this dimension
                if dna_a[i] >= 60 or dna_b[i] >= 60:
                    # At least one is notably high
                    shared.append(dim)
        return shared[:3]  # Return top 3

    async def blend_movies(
        self,
        movie_a_id: int,
        movie_b_id: int,
        db: AsyncSession,
        top_n: int = 5,
    ) -> dict:
        """
        Blend two movies by finding movies closest to their DNA midpoint.

        Returns:
            {
                "movie_a_dna": dict,
                "movie_b_dna": dict,
                "blended_dna": dict,
                "results": [{movie, similarity_to_midpoint, ...}]
            }
        """
        # Get both movies' DNA
        dna_a = await self.dna_engine.get_movie_dna_vector(movie_a_id, db)
        dna_b = await self.dna_engine.get_movie_dna_vector(movie_b_id, db)

        if dna_a is None or dna_b is None:
            raise ValueError("One or both movies don't have DNA profiles")

        # Compute midpoint
        midpoint_dna = (dna_a + dna_b) / 2

        # Get all movies with DNA profiles
        result = await db.execute(
            select(Movie)
            .options(selectinload(Movie.dna_profile), selectinload(Movie.genres))
            .where(Movie.dna_profile != None)
        )
        movies = result.scalars().all()

        # Find movies closest to midpoint (excluding input movies)
        results = []
        for movie in movies:
            if movie.id in (movie_a_id, movie_b_id):
                continue

            if movie.dna_profile:
                movie_dna = self.dna_engine.get_dna_vector(movie.dna_profile)
                sim_to_midpoint = self.cosine_similarity(midpoint_dna, movie_dna)
                sim_to_a = self.cosine_similarity(dna_a, movie_dna)
                sim_to_b = self.cosine_similarity(dna_b, movie_dna)

                results.append({
                    "movie": movie,
                    "similarity_to_midpoint": sim_to_midpoint,
                    "distance_from_a": sim_to_a,
                    "distance_from_b": sim_to_b,
                })

        # Sort by similarity to midpoint
        results.sort(key=lambda x: x["similarity_to_midpoint"], reverse=True)

        return {
            "movie_a_dna": DNAEngine.vector_to_dna_dict(dna_a),
            "movie_b_dna": DNAEngine.vector_to_dna_dict(dna_b),
            "blended_dna": DNAEngine.vector_to_dna_dict(midpoint_dna),
            "results": results[:top_n],
        }

    async def compute_similarity_matrix(
        self,
        db: AsyncSession,
    ) -> tuple[np.ndarray, list[int]]:
        """
        Compute NxN similarity matrix for all movies.

        Returns:
            (matrix, movie_ids) where matrix[i][j] is similarity between movies i and j
        """
        # Get all movies with DNA
        result = await db.execute(
            select(Movie)
            .options(selectinload(Movie.dna_profile))
            .where(Movie.dna_profile != None)
        )
        movies = result.scalars().all()

        n = len(movies)
        if n == 0:
            return np.array([]), []

        # Build DNA matrix
        movie_ids = [m.id for m in movies]
        dna_matrix = np.zeros((n, len(DNA_DIMENSIONS)))

        for i, movie in enumerate(movies):
            if movie.dna_profile:
                dna_matrix[i] = self.dna_engine.get_dna_vector(movie.dna_profile)

        # Normalize rows
        norms = np.linalg.norm(dna_matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1  # Avoid division by zero
        normalized = dna_matrix / norms

        # Compute similarity matrix (dot product of normalized vectors)
        similarity_matrix = np.dot(normalized, normalized.T)

        # Cache results
        self._similarity_matrix = similarity_matrix
        self._movie_ids = movie_ids

        return similarity_matrix, movie_ids

    async def get_similarity_matrix(
        self,
        db: AsyncSession,
    ) -> tuple[np.ndarray, list[int]]:
        """Get cached similarity matrix or compute it."""
        if self._similarity_matrix is None:
            return await self.compute_similarity_matrix(db)
        return self._similarity_matrix, self._movie_ids

    def get_similarity_between(
        self,
        movie_a_id: int,
        movie_b_id: int,
    ) -> Optional[float]:
        """Get similarity between two movies from cached matrix."""
        if self._similarity_matrix is None or self._movie_ids is None:
            return None

        try:
            idx_a = self._movie_ids.index(movie_a_id)
            idx_b = self._movie_ids.index(movie_b_id)
            return float(self._similarity_matrix[idx_a][idx_b])
        except (ValueError, IndexError):
            return None

    async def get_high_similarity_pairs(
        self,
        db: AsyncSession,
        threshold: float = 0.92,
    ) -> list[tuple[int, int, float]]:
        """
        Get all movie pairs with similarity above threshold.
        Used for galaxy edge generation.

        Returns:
            List of (movie_a_id, movie_b_id, similarity)
        """
        matrix, movie_ids = await self.get_similarity_matrix(db)

        if len(movie_ids) == 0:
            return []

        pairs = []
        n = len(movie_ids)

        for i in range(n):
            for j in range(i + 1, n):  # Upper triangle only
                sim = matrix[i][j]
                if sim >= threshold:
                    pairs.append((movie_ids[i], movie_ids[j], float(sim)))

        return pairs


# Singleton instance
_similarity_engine: Optional[SimilarityEngine] = None


def get_similarity_engine() -> SimilarityEngine:
    """Get singleton similarity engine instance."""
    global _similarity_engine
    if _similarity_engine is None:
        _similarity_engine = SimilarityEngine()
    return _similarity_engine
