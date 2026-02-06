"""
Director Engine
Director DNA aggregation and comparison.
"""

from typing import Optional

import numpy as np
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Movie, Person, DNAProfile
from app.services.dna_engine import get_dna_engine, DNAEngine
from app.services.similarity_engine import get_similarity_engine
from app.services.ai_engine import get_ai_engine
from app.utils.constants import DNA_DIMENSIONS, DNA_DIMENSION_INFO


class DirectorEngine:
    """
    Engine for director DNA analysis and comparison.

    Features:
    - Aggregate DNA from director's filmography
    - Identify signature dimensions
    - Compare directors
    """

    def __init__(self):
        self.dna_engine = get_dna_engine()
        self.similarity_engine = get_similarity_engine()
        self.ai_engine = get_ai_engine()

    async def get_director_dna(
        self,
        director_id: int,
        db: AsyncSession,
    ) -> Optional[dict]:
        """
        Compute aggregated DNA profile for a director.

        Returns average DNA across all their films with DNA profiles.
        """
        # Get director's movies with DNA
        result = await db.execute(
            select(Movie)
            .options(selectinload(Movie.dna_profile), selectinload(Movie.genres))
            .where(Movie.director_id == director_id)
            .where(Movie.dna_profile != None)
        )
        movies = list(result.scalars().all())

        if not movies:
            return None

        # Aggregate DNA
        dna_sum = {dim: 0.0 for dim in DNA_DIMENSIONS}
        count = 0

        for movie in movies:
            if movie.dna_profile:
                dna_dict = movie.dna_profile.to_dict()
                for dim in DNA_DIMENSIONS:
                    dna_sum[dim] += dna_dict.get(dim, 50.0)
                count += 1

        if count == 0:
            return None

        # Average
        avg_dna = {dim: round(value / count, 1) for dim, value in dna_sum.items()}

        # Find signature dimensions (top 3)
        sorted_dims = sorted(avg_dna.items(), key=lambda x: abs(x[1] - 50), reverse=True)
        signature = [dim for dim, _ in sorted_dims[:3]]

        # Compute stats
        ratings = [m.vote_average for m in movies if m.vote_average]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0

        # Get top genres
        genre_counts: dict[str, int] = {}
        for movie in movies:
            for genre in movie.genres:
                genre_counts[genre.name] = genre_counts.get(genre.name, 0) + 1
        top_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)[:3]

        return {
            "dna": avg_dna,
            "film_count": count,
            "signature_dimensions": signature,
            "avg_rating": round(avg_rating, 1),
            "top_genres": [g[0] for g in top_genres],
            "filmography": movies,
        }

    async def compare_directors(
        self,
        director_a_id: int,
        director_b_id: int,
        db: AsyncSession,
    ) -> Optional[dict]:
        """
        Compare two directors' DNA profiles.

        Returns detailed comparison with similarities and differences.
        """
        # Get both directors' DNA
        director_a_data = await self.get_director_dna(director_a_id, db)
        director_b_data = await self.get_director_dna(director_b_id, db)

        if not director_a_data or not director_b_data:
            return None

        dna_a = director_a_data["dna"]
        dna_b = director_b_data["dna"]

        # Compute vectors for similarity
        vec_a = DNAEngine.dna_dict_to_vector(dna_a)
        vec_b = DNAEngine.dna_dict_to_vector(dna_b)

        # Overall similarity
        similarity = self.similarity_engine.cosine_similarity(vec_a, vec_b) * 100

        # Per-dimension comparison
        dimension_comparison = {}
        differences = []
        for dim in DNA_DIMENSIONS:
            val_a = dna_a[dim]
            val_b = dna_b[dim]
            diff = val_a - val_b
            dimension_comparison[dim] = {
                "a": val_a,
                "b": val_b,
                "diff": round(diff, 1),
            }
            differences.append((dim, abs(diff)))

        # Sort to find most similar and different
        differences.sort(key=lambda x: x[1])
        most_similar = [d[0] for d in differences[:3]]
        most_different = [d[0] for d in differences[-3:]][::-1]

        # Get director info
        result_a = await db.execute(select(Person).where(Person.id == director_a_id))
        result_b = await db.execute(select(Person).where(Person.id == director_b_id))
        director_a = result_a.scalar_one_or_none()
        director_b = result_b.scalar_one_or_none()

        # Generate AI comparison (if available)
        comparison_insight = None
        if self.ai_engine.is_available and director_a and director_b:
            films_a = ", ".join([m.title for m in director_a_data["filmography"][:5]])
            films_b = ", ".join([m.title for m in director_b_data["filmography"][:5]])
            dna_str_a = ", ".join([f"{d}: {dna_a[d]:.0f}" for d in director_a_data["signature_dimensions"]])
            dna_str_b = ", ".join([f"{d}: {dna_b[d]:.0f}" for d in director_b_data["signature_dimensions"]])
            sims = ", ".join(most_similar)
            diffs = ", ".join(most_different)

            comparison_insight = await self.ai_engine.generate_director_comparison(
                director_a_name=director_a.name,
                director_a_films=films_a,
                director_a_dna=dna_str_a,
                director_b_name=director_b.name,
                director_b_films=films_b,
                director_b_dna=dna_str_b,
                similarities=sims,
                differences=diffs,
                similarity_percent=similarity,
            )

        return {
            "director_a": director_a,
            "director_a_dna": director_a_data,
            "director_b": director_b,
            "director_b_dna": director_b_data,
            "style_similarity": round(similarity, 1),
            "dimension_comparison": dimension_comparison,
            "most_similar_traits": most_similar,
            "most_different_traits": most_different,
            "comparison_insight": comparison_insight,
        }

    async def list_directors(
        self,
        db: AsyncSession,
        min_films: int = 3,
    ) -> list[dict]:
        """
        List all directors with at least min_films in the database.
        """
        # Get directors with film counts
        result = await db.execute(
            select(
                Person,
                func.count(Movie.id).label("film_count"),
                func.avg(Movie.vote_average).label("avg_rating"),
            )
            .join(Movie, Movie.director_id == Person.id)
            .where(Person.known_for_department == "Directing")
            .group_by(Person.id)
            .having(func.count(Movie.id) >= min_films)
            .order_by(func.count(Movie.id).desc())
        )

        directors = []
        for row in result:
            director = row[0]
            directors.append({
                "id": director.id,
                "tmdb_id": director.tmdb_id,
                "name": director.name,
                "profile_path": director.profile_path,
                "film_count": row[1],
                "avg_rating": round(row[2] or 0, 1),
            })

        return directors

    def get_director_signature(
        self,
        dna: dict[str, float],
    ) -> list[str]:
        """Get top 3 DNA dimensions that define director's style."""
        # Find dimensions that deviate most from neutral (50)
        deviations = [(dim, abs(value - 50)) for dim, value in dna.items()]
        deviations.sort(key=lambda x: x[1], reverse=True)
        return [d[0] for d in deviations[:3]]


# Singleton instance
_director_engine: Optional[DirectorEngine] = None


def get_director_engine() -> DirectorEngine:
    """Get singleton director engine instance."""
    global _director_engine
    if _director_engine is None:
        _director_engine = DirectorEngine()
    return _director_engine
