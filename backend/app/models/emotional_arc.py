"""
Emotional Arc Model
Stores the emotional intensity curve for a movie (12 data points from start to end).
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.movie import Movie


class EmotionalArc(Base):
    """
    Emotional Arc - 12 intensity values representing the emotional journey.

    The arc represents emotional intensity from opening to climax to resolution,
    divided into 12 segments (roughly corresponding to screenplay structure):
    - Points 1-3: Setup / Act 1
    - Points 4-6: Rising action / Early Act 2
    - Points 7-9: Midpoint & escalation / Late Act 2
    - Points 10-11: Climax / Act 3
    - Point 12: Resolution
    """

    __tablename__ = "emotional_arcs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    movie_id: Mapped[int] = mapped_column(
        ForeignKey("movies.id", ondelete="CASCADE"), unique=True, index=True
    )

    # Arc data: array of 12 intensity values (0-100)
    arc_data: Mapped[list[int]] = mapped_column(JSON, default=list)

    # Generation metadata
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    movie: Mapped["Movie"] = relationship("Movie", back_populates="emotional_arc")

    @property
    def peak_intensity(self) -> int:
        """Get the maximum intensity value in the arc."""
        return max(self.arc_data) if self.arc_data else 0

    @property
    def peak_position(self) -> int:
        """Get the position (0-11) of the peak intensity."""
        if not self.arc_data:
            return 0
        return self.arc_data.index(max(self.arc_data))

    @property
    def average_intensity(self) -> float:
        """Calculate average emotional intensity."""
        if not self.arc_data:
            return 0.0
        return sum(self.arc_data) / len(self.arc_data)

    @property
    def volatility(self) -> float:
        """
        Calculate emotional volatility (standard deviation).
        Higher values indicate more emotional ups and downs.
        """
        if not self.arc_data or len(self.arc_data) < 2:
            return 0.0
        avg = self.average_intensity
        variance = sum((x - avg) ** 2 for x in self.arc_data) / len(self.arc_data)
        return variance ** 0.5

    def __repr__(self) -> str:
        return f"<EmotionalArc(movie_id={self.movie_id}, peak={self.peak_intensity})>"
