"""
Emotional Arc Schemas
Pydantic models for emotional arc endpoints.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class EmotionalArcResponse(BaseModel):
    """Emotional arc response for a single movie."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    movie_id: int
    arc_data: list[int] = Field(
        min_length=12,
        max_length=12,
        description="12 intensity values (0-100) from start to end"
    )
    generated_at: datetime

    # Computed properties
    peak_intensity: int = Field(description="Maximum intensity value")
    peak_position: int = Field(description="Position (0-11) of peak")
    average_intensity: float = Field(description="Average emotional intensity")
    volatility: float = Field(description="Standard deviation of intensity")


class ArcPoint(BaseModel):
    """Single point in the arc with labels."""

    position: int = Field(ge=0, le=11)
    intensity: int = Field(ge=0, le=100)
    label: str = Field(description="Screenplay structure label")


class ArcWithLabels(BaseModel):
    """Emotional arc with labeled points."""

    movie_id: int
    movie_title: str
    points: list[ArcPoint]


class ArcComparison(BaseModel):
    """Compare emotional arcs of multiple movies."""

    arcs: list[ArcWithLabels]

    # Comparison metrics
    arc_similarity: Optional[dict[str, float]] = Field(
        default=None,
        description="Pairwise similarity between arcs"
    )
    peak_alignment: bool = Field(
        description="Whether movies have peaks at similar positions"
    )
    intensity_comparison: dict[str, float] = Field(
        description="Average intensity by movie"
    )


# Arc position labels (screenplay structure)
ARC_LABELS = [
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
