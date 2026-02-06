"""
Mood Engine
Mood-to-movie matching algorithm.
"""

from typing import Optional

import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Movie, DNAProfile
from app.services.dna_engine import get_dna_engine, DNAEngine
from app.utils.constants import (
    DNA_DIMENSIONS,
    MOOD_PROFILES,
    ENERGY_LEVELS,
    COMPANY_PROFILES,
    DNA_DIMENSION_INFO,
)


class MoodEngine:
    """
    Engine for matching movies to user moods.

    Uses weighted DNA scoring based on:
    - Mood profile preferences
    - Energy level adjustments
    - Company profile adjustments
    """

    def __init__(self):
        self.dna_engine = get_dna_engine()

    async def match(
        self,
        mood: str,
        energy: str = "medium",
        company: str = "alone",
        db: AsyncSession = None,
        top_n: int = 10,
        genre_filter: Optional[str] = None,
        decade_filter: Optional[str] = None,
        min_rating: Optional[float] = None,
    ) -> list[dict]:
        """
        Match movies to user's mood.

        Args:
            mood: Mood profile ID (e.g., 'mind_blown', 'ugly_cry')
            energy: Energy level ('low', 'medium', 'high')
            company: Who you're with ('alone', 'date', 'friends', 'family')
            db: Database session
            top_n: Number of results to return
            genre_filter: Optional genre filter
            decade_filter: Optional decade filter (e.g., '1990s')
            min_rating: Minimum rating filter

        Returns:
            List of {movie, match_score, match_explanation, top_matching_dimensions}
        """
        if mood not in MOOD_PROFILES:
            raise ValueError(f"Unknown mood: {mood}")

        # Build combined weight profile
        weights = self._build_weight_profile(mood, energy, company)

        # Get all movies with DNA
        query = (
            select(Movie)
            .options(selectinload(Movie.dna_profile), selectinload(Movie.genres))
            .where(Movie.dna_profile != None)
        )

        # Apply filters
        if min_rating:
            query = query.where(Movie.vote_average >= min_rating)

        result = await db.execute(query)
        movies = result.scalars().all()

        # Filter by genre and decade in Python (for flexibility)
        if genre_filter:
            movies = [
                m for m in movies
                if any(g.name.lower() == genre_filter.lower() for g in m.genres)
            ]
        if decade_filter:
            movies = [m for m in movies if m.decade == decade_filter]

        # Score each movie
        scored_movies = []
        for movie in movies:
            if not movie.dna_profile:
                continue

            score, top_dims = self._score_movie(movie.dna_profile, weights)

            scored_movies.append({
                "movie": movie,
                "match_score": score,
                "top_matching_dimensions": top_dims,
                "match_explanation": self._explain_match(movie, mood, top_dims),
            })

        # Sort by score and return top N
        scored_movies.sort(key=lambda x: x["match_score"], reverse=True)
        return scored_movies[:top_n]

    def _build_weight_profile(
        self,
        mood: str,
        energy: str,
        company: str,
    ) -> dict[str, float]:
        """
        Build combined weight profile from mood, energy, and company.
        """
        weights = {dim: 1.0 for dim in DNA_DIMENSIONS}

        # Apply mood weights
        mood_profile = MOOD_PROFILES.get(mood, {})
        for dim, weight in mood_profile.get("weights", {}).items():
            if dim in weights:
                weights[dim] = weight

        # Apply energy adjustments
        energy_profile = ENERGY_LEVELS.get(energy, {})
        for dim, adjustment in energy_profile.get("adjustments", {}).items():
            if dim in weights:
                weights[dim] += adjustment

        # Apply company adjustments
        company_profile = COMPANY_PROFILES.get(company, {})
        for dim, adjustment in company_profile.get("adjustments", {}).items():
            if dim in weights:
                weights[dim] += adjustment

        return weights

    def _score_movie(
        self,
        dna: DNAProfile,
        weights: dict[str, float],
    ) -> tuple[float, list[str]]:
        """
        Score a movie based on weighted DNA.

        Returns:
            (score, top_matching_dimensions)
        """
        dna_dict = dna.to_dict()

        # Compute weighted sum
        total_score = 0.0
        total_weight = 0.0
        dim_contributions = []

        for dim, weight in weights.items():
            if dim in dna_dict:
                contribution = weight * dna_dict[dim]
                total_score += contribution
                total_weight += abs(weight)
                dim_contributions.append((dim, contribution))

        # Normalize to 0-100 scale
        if total_weight > 0:
            # Max possible score would be if all dimensions were 100
            max_score = total_weight * 100
            normalized_score = (total_score / max_score) * 100
        else:
            normalized_score = 50.0

        # Find top contributing dimensions
        dim_contributions.sort(key=lambda x: x[1], reverse=True)
        top_dims = [d[0] for d in dim_contributions[:3]]

        return round(normalized_score, 1), top_dims

    def _explain_match(
        self,
        movie: Movie,
        mood: str,
        top_dims: list[str],
    ) -> str:
        """Generate human-readable match explanation."""
        mood_profile = MOOD_PROFILES.get(mood, {})
        mood_label = mood_profile.get("label", mood)

        if not top_dims:
            return f"Good overall match for {mood_label}"

        # Get dimension labels
        dim_labels = []
        for dim in top_dims[:2]:
            info = DNA_DIMENSION_INFO.get(dim, {})
            label = info.get("label", dim.replace("_", " ").title())
            dim_labels.append(label.lower())

        if len(dim_labels) == 1:
            return f"Strong {dim_labels[0]} makes this perfect for {mood_label}"
        else:
            return f"Excels in {dim_labels[0]} and {dim_labels[1]}, ideal for {mood_label}"

    def get_mood_profiles(self) -> list[dict]:
        """Get all available mood profiles."""
        return [
            {
                "id": mood_id,
                "label": profile["label"],
                "emoji": profile["emoji"],
                "description": profile["description"],
                "weights": profile["weights"],
            }
            for mood_id, profile in MOOD_PROFILES.items()
        ]

    def get_energy_levels(self) -> list[dict]:
        """Get all energy level options."""
        return [
            {
                "id": energy_id,
                "label": profile["label"],
                "description": profile["description"],
                "adjustments": profile["adjustments"],
            }
            for energy_id, profile in ENERGY_LEVELS.items()
        ]

    def get_company_options(self) -> list[dict]:
        """Get all company profile options."""
        return [
            {
                "id": company_id,
                "label": profile["label"],
                "description": profile["description"],
                "adjustments": profile["adjustments"],
            }
            for company_id, profile in COMPANY_PROFILES.items()
        ]


# Singleton instance
_mood_engine: Optional[MoodEngine] = None


def get_mood_engine() -> MoodEngine:
    """Get singleton mood engine instance."""
    global _mood_engine
    if _mood_engine is None:
        _mood_engine = MoodEngine()
    return _mood_engine
