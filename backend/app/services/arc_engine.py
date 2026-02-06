"""
Arc Engine
Emotional arc generation for movies.
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Movie, EmotionalArc
from app.services.ai_engine import get_ai_engine


class ArcEngine:
    """
    Engine for generating and managing emotional arcs.

    Emotional arcs are 12-point intensity curves representing
    the emotional journey from opening to resolution.
    """

    def __init__(self):
        self.ai_engine = get_ai_engine()

    async def generate_arc(
        self,
        movie: Movie,
        db: AsyncSession,
    ) -> list[int]:
        """
        Generate emotional arc for a movie using AI.

        Args:
            movie: Movie model instance
            db: Database session

        Returns:
            List of 12 intensity values (0-100)
        """
        genres = [g.name for g in movie.genres] if movie.genres else []

        arc_data = await self.ai_engine.generate_emotional_arc(
            title=movie.title,
            year=movie.year,
            overview=movie.overview or "",
            genres=genres,
        )

        return arc_data

    async def save_arc(
        self,
        movie_id: int,
        arc_data: list[int],
        db: AsyncSession,
    ) -> EmotionalArc:
        """Save emotional arc to database."""
        # Check if exists
        result = await db.execute(
            select(EmotionalArc).where(EmotionalArc.movie_id == movie_id)
        )
        existing = result.scalar_one_or_none()

        if existing:
            existing.arc_data = arc_data
            return existing
        else:
            arc = EmotionalArc(movie_id=movie_id, arc_data=arc_data)
            db.add(arc)
            return arc

    async def get_arc(
        self,
        movie_id: int,
        db: AsyncSession,
    ) -> Optional[EmotionalArc]:
        """Get emotional arc for a movie."""
        result = await db.execute(
            select(EmotionalArc).where(EmotionalArc.movie_id == movie_id)
        )
        return result.scalar_one_or_none()

    async def compare_arcs(
        self,
        movie_ids: list[int],
        db: AsyncSession,
    ) -> dict:
        """
        Compare emotional arcs of multiple movies.

        Returns comparison data including:
        - Individual arcs with labels
        - Peak alignment analysis
        - Average intensity comparison
        """
        arcs = []
        arc_labels = [
            "Opening",
            "Setup",
            "Inciting Incident",
            "Rising Action",
            "First Pinch",
            "Midpoint",
            "Second Pinch",
            "Escalation",
            "Crisis",
            "Climax",
            "Falling Action",
            "Resolution",
        ]

        for movie_id in movie_ids:
            result = await db.execute(
                select(Movie, EmotionalArc)
                .join(EmotionalArc, EmotionalArc.movie_id == Movie.id)
                .where(Movie.id == movie_id)
            )
            row = result.first()

            if row:
                movie, arc = row
                points = [
                    {
                        "position": i,
                        "intensity": arc.arc_data[i] if i < len(arc.arc_data) else 50,
                        "label": arc_labels[i] if i < len(arc_labels) else f"Point {i}",
                    }
                    for i in range(12)
                ]
                arcs.append({
                    "movie_id": movie.id,
                    "movie_title": movie.title,
                    "points": points,
                    "peak_intensity": max(arc.arc_data) if arc.arc_data else 0,
                    "peak_position": arc.arc_data.index(max(arc.arc_data)) if arc.arc_data else 0,
                    "average_intensity": sum(arc.arc_data) / len(arc.arc_data) if arc.arc_data else 0,
                })

        # Analyze peak alignment
        peak_positions = [a["peak_position"] for a in arcs]
        peak_aligned = len(set(peak_positions)) == 1 if peak_positions else False

        # If not exact alignment, check if within 2 positions
        if not peak_aligned and peak_positions:
            max_diff = max(peak_positions) - min(peak_positions)
            peak_aligned = max_diff <= 2

        return {
            "arcs": arcs,
            "peak_alignment": peak_aligned,
            "intensity_comparison": {
                a["movie_title"]: round(a["average_intensity"], 1)
                for a in arcs
            },
        }

    async def batch_generate_arcs(
        self,
        movie_ids: list[int],
        db: AsyncSession,
        batch_size: int = 5,
        delay: float = 2.0,
    ) -> int:
        """
        Generate arcs for multiple movies with rate limiting.

        Returns number of arcs generated.
        """
        import asyncio

        generated = 0

        for i in range(0, len(movie_ids), batch_size):
            batch = movie_ids[i:i + batch_size]

            for movie_id in batch:
                result = await db.execute(
                    select(Movie).where(Movie.id == movie_id)
                )
                movie = result.scalar_one_or_none()

                if movie:
                    arc_data = await self.generate_arc(movie, db)
                    await self.save_arc(movie_id, arc_data, db)
                    generated += 1

            await db.commit()

            # Rate limiting delay between batches
            if i + batch_size < len(movie_ids):
                await asyncio.sleep(delay)

        return generated


# Singleton instance
_arc_engine: Optional[ArcEngine] = None


def get_arc_engine() -> ArcEngine:
    """Get singleton arc engine instance."""
    global _arc_engine
    if _arc_engine is None:
        _arc_engine = ArcEngine()
    return _arc_engine
