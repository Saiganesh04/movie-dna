"""
DNA Engine
Core engine for generating movie DNA fingerprints.
"""

from typing import Optional

import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Movie, DNAProfile, Genre
from app.services.ai_engine import get_ai_engine
from app.utils.constants import (
    DNA_DIMENSIONS,
    GENRE_DNA_WEIGHTS,
    KEYWORD_DNA_WEIGHTS,
)


class DNAEngine:
    """
    DNA fingerprint generator using hybrid algorithmic + AI approach.

    Pipeline:
    1. Algorithmic base scores from TMDB metadata (60% weight)
    2. AI enhancement via Claude (40% weight)
    3. Normalization to 0-100 scale
    """

    DIMENSIONS = DNA_DIMENSIONS

    def __init__(self):
        self.ai_engine = get_ai_engine()

    async def generate_dna(
        self,
        movie: Movie,
        db: AsyncSession,
        use_ai: bool = True,
    ) -> DNAProfile:
        """
        Full DNA generation pipeline for a movie.

        Args:
            movie: Movie model instance
            db: Database session
            use_ai: Whether to use AI enhancement (can be disabled for faster processing)

        Returns:
            DNAProfile model instance (not yet added to session)
        """
        # Phase 1: Compute algorithmic base scores
        base_scores = self.compute_algorithmic_base(movie)

        # Phase 2: AI enhancement (optional)
        ai_tagline = None
        arc_data = None

        if use_ai and self.ai_engine.is_available:
            genres = [g.name for g in movie.genres] if movie.genres else []
            keywords = [k.keyword for k in movie.keywords] if movie.keywords else []

            ai_result = await self.ai_engine.analyze_movie_dna(
                title=movie.title,
                year=movie.year,
                overview=movie.overview or "",
                genres=genres,
                keywords=keywords,
                runtime=movie.runtime,
                current_scores=base_scores,
            )

            # Apply AI adjustments
            if "adjustments" in ai_result:
                for dim, adjustment in ai_result["adjustments"].items():
                    if dim in base_scores:
                        base_scores[dim] += adjustment

            ai_tagline = ai_result.get("tagline_analysis")
            arc_data = ai_result.get("emotional_arc")

        # Phase 3: Normalize scores
        final_scores = self.normalize_scores(base_scores)

        # Create DNA profile
        dna_profile = DNAProfile(
            movie_id=movie.id,
            pacing=final_scores["pacing"],
            emotional_depth=final_scores["emotional_depth"],
            visual_style=final_scores["visual_style"],
            dialogue_density=final_scores["dialogue_density"],
            complexity=final_scores["complexity"],
            tension=final_scores["tension"],
            humor=final_scores["humor"],
            action_intensity=final_scores["action_intensity"],
            originality=final_scores["originality"],
            rewatchability=final_scores["rewatchability"],
            soundtrack=final_scores["soundtrack"],
            depth=final_scores["depth"],
            ai_tagline=ai_tagline,
        )

        return dna_profile, arc_data

    def compute_algorithmic_base(self, movie: Movie) -> dict[str, float]:
        """
        Phase 1: Compute base DNA scores from TMDB metadata.

        Uses:
        - Genre weights
        - Keyword analysis
        - Runtime patterns
        - Vote patterns
        - Popularity signals
        """
        # Start with neutral scores
        scores = {dim: 50.0 for dim in self.DIMENSIONS}

        # Apply genre weights
        if movie.genres:
            for genre in movie.genres:
                genre_weights = GENRE_DNA_WEIGHTS.get(genre.name, {})
                for dim, weight in genre_weights.items():
                    if dim in scores:
                        scores[dim] += weight

        # Apply keyword weights
        if movie.keywords:
            for keyword_obj in movie.keywords:
                keyword_lower = keyword_obj.keyword.lower()
                for key, weights in KEYWORD_DNA_WEIGHTS.items():
                    if key in keyword_lower:
                        for dim, weight in weights.items():
                            if dim in scores:
                                scores[dim] += weight

        # Runtime adjustments
        if movie.runtime:
            if movie.runtime < 90:
                # Short films tend to be faster paced
                scores["pacing"] += 10
            elif movie.runtime > 150:
                # Long films often have more depth, complexity
                scores["depth"] += 10
                scores["complexity"] += 10
                scores["pacing"] -= 10

        # Vote-based adjustments
        if movie.vote_average and movie.vote_count:
            # High vote count + high rating = rewatchable
            if movie.vote_count > 5000 and movie.vote_average > 7.5:
                scores["rewatchability"] += 15
                scores["originality"] += 5

            # Cult film detection (high rating, lower vote count)
            if movie.vote_average > 7.5 and movie.vote_count < 1000:
                scores["originality"] += 15
                scores["depth"] += 10

        # Popularity-based adjustments
        if movie.popularity:
            if movie.popularity > 50:
                scores["rewatchability"] += 10

        # Budget indicators (if available)
        if movie.budget:
            if movie.budget > 100_000_000:
                scores["visual_style"] += 15
                scores["action_intensity"] += 10
            elif movie.budget < 10_000_000:
                scores["originality"] += 10
                scores["dialogue_density"] += 5

        return scores

    def normalize_scores(self, scores: dict[str, float]) -> dict[str, float]:
        """
        Phase 3: Normalize scores to 0-100 range.

        Clamps values and applies smoothing.
        """
        normalized = {}
        for dim, value in scores.items():
            # Clamp to 0-100
            clamped = max(0, min(100, value))
            # Round to 1 decimal
            normalized[dim] = round(clamped, 1)
        return normalized

    def get_dna_vector(self, dna_profile: DNAProfile) -> np.ndarray:
        """Convert DNA profile to numpy vector for math operations."""
        return np.array(dna_profile.to_vector(), dtype=np.float64)

    @staticmethod
    def dna_dict_to_vector(dna_dict: dict[str, float]) -> np.ndarray:
        """Convert DNA dictionary to numpy vector."""
        return np.array([dna_dict.get(dim, 50.0) for dim in DNA_DIMENSIONS], dtype=np.float64)

    @staticmethod
    def vector_to_dna_dict(vector: np.ndarray) -> dict[str, float]:
        """Convert numpy vector to DNA dictionary."""
        return {dim: float(vector[i]) for i, dim in enumerate(DNA_DIMENSIONS)}

    async def get_movie_dna(
        self,
        movie_id: int,
        db: AsyncSession,
    ) -> Optional[dict[str, float]]:
        """Get DNA profile for a movie as dictionary."""
        result = await db.execute(
            select(DNAProfile).where(DNAProfile.movie_id == movie_id)
        )
        profile = result.scalar_one_or_none()
        if profile:
            return profile.to_dict()
        return None

    async def get_movie_dna_vector(
        self,
        movie_id: int,
        db: AsyncSession,
    ) -> Optional[np.ndarray]:
        """Get DNA profile for a movie as numpy vector."""
        dna_dict = await self.get_movie_dna(movie_id, db)
        if dna_dict:
            return self.dna_dict_to_vector(dna_dict)
        return None

    def get_top_dimensions(
        self,
        dna: dict[str, float],
        n: int = 3,
    ) -> list[tuple[str, float]]:
        """Get the N highest-scoring dimensions."""
        sorted_dims = sorted(dna.items(), key=lambda x: x[1], reverse=True)
        return sorted_dims[:n]

    def get_dna_highlights(self, dna: dict[str, float]) -> str:
        """Get human-readable highlights of DNA profile."""
        top_dims = self.get_top_dimensions(dna, n=3)
        highlights = [f"{dim}: {score:.0f}" for dim, score in top_dims]
        return ", ".join(highlights)


# Singleton instance
_dna_engine: Optional[DNAEngine] = None


def get_dna_engine() -> DNAEngine:
    """Get singleton DNA engine instance."""
    global _dna_engine
    if _dna_engine is None:
        _dna_engine = DNAEngine()
    return _dna_engine
