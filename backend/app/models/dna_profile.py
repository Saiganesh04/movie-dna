"""
DNA Profile Model
12-dimension fingerprint for each movie.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.movie import Movie


class DNAProfile(Base):
    """
    Movie DNA Profile - 12 dimensions scored 0-100.

    Dimensions:
    1. Pacing - How fast the movie moves
    2. Emotional Depth - How deeply it hits emotionally
    3. Visual Style - Cinematography & visual quality
    4. Dialogue Density - How dialogue-driven the film is
    5. Complexity - Plot intricacy & layers
    6. Tension - Suspense & stress level
    7. Humor - Comedy content
    8. Action Intensity - Physical action & spectacle
    9. Originality - How unique/fresh it feels
    10. Rewatchability - How well it holds up on rewatch
    11. Soundtrack - Music quality/importance
    12. Depth - Philosophical/thematic weight
    """

    __tablename__ = "dna_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    movie_id: Mapped[int] = mapped_column(
        ForeignKey("movies.id", ondelete="CASCADE"), unique=True, index=True
    )

    # The 12 DNA Dimensions (0-100 scale)
    pacing: Mapped[float] = mapped_column(Float, default=50.0)
    emotional_depth: Mapped[float] = mapped_column(Float, default=50.0)
    visual_style: Mapped[float] = mapped_column(Float, default=50.0)
    dialogue_density: Mapped[float] = mapped_column(Float, default=50.0)
    complexity: Mapped[float] = mapped_column(Float, default=50.0)
    tension: Mapped[float] = mapped_column(Float, default=50.0)
    humor: Mapped[float] = mapped_column(Float, default=50.0)
    action_intensity: Mapped[float] = mapped_column(Float, default=50.0)
    originality: Mapped[float] = mapped_column(Float, default=50.0)
    rewatchability: Mapped[float] = mapped_column(Float, default=50.0)
    soundtrack: Mapped[float] = mapped_column(Float, default=50.0)
    depth: Mapped[float] = mapped_column(Float, default=50.0)

    # AI-generated tagline analysis
    ai_tagline: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Generation metadata
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    algorithm_version: Mapped[Optional[str]] = mapped_column(default="1.0")

    # Relationships
    movie: Mapped["Movie"] = relationship("Movie", back_populates="dna_profile")

    def to_dict(self) -> dict[str, float]:
        """Return DNA as a dictionary."""
        return {
            "pacing": self.pacing,
            "emotional_depth": self.emotional_depth,
            "visual_style": self.visual_style,
            "dialogue_density": self.dialogue_density,
            "complexity": self.complexity,
            "tension": self.tension,
            "humor": self.humor,
            "action_intensity": self.action_intensity,
            "originality": self.originality,
            "rewatchability": self.rewatchability,
            "soundtrack": self.soundtrack,
            "depth": self.depth,
        }

    def to_vector(self) -> list[float]:
        """Return DNA as a list (vector) for math operations."""
        return [
            self.pacing,
            self.emotional_depth,
            self.visual_style,
            self.dialogue_density,
            self.complexity,
            self.tension,
            self.humor,
            self.action_intensity,
            self.originality,
            self.rewatchability,
            self.soundtrack,
            self.depth,
        ]

    @classmethod
    def from_dict(cls, movie_id: int, data: dict[str, float]) -> "DNAProfile":
        """Create DNAProfile from dictionary."""
        return cls(
            movie_id=movie_id,
            pacing=data.get("pacing", 50.0),
            emotional_depth=data.get("emotional_depth", 50.0),
            visual_style=data.get("visual_style", 50.0),
            dialogue_density=data.get("dialogue_density", 50.0),
            complexity=data.get("complexity", 50.0),
            tension=data.get("tension", 50.0),
            humor=data.get("humor", 50.0),
            action_intensity=data.get("action_intensity", 50.0),
            originality=data.get("originality", 50.0),
            rewatchability=data.get("rewatchability", 50.0),
            soundtrack=data.get("soundtrack", 50.0),
            depth=data.get("depth", 50.0),
            ai_tagline=data.get("ai_tagline"),
        )

    def __repr__(self) -> str:
        return f"<DNAProfile(movie_id={self.movie_id})>"
