"""
DNA Profile Schemas
Pydantic models for DNA fingerprint requests and responses.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DNADimension(BaseModel):
    """Single DNA dimension with metadata."""

    name: str
    value: float = Field(ge=0, le=100)
    label: str
    description: str


class DNAProfileBase(BaseModel):
    """Base DNA profile fields."""

    pacing: float = Field(ge=0, le=100, default=50.0)
    emotional_depth: float = Field(ge=0, le=100, default=50.0)
    visual_style: float = Field(ge=0, le=100, default=50.0)
    dialogue_density: float = Field(ge=0, le=100, default=50.0)
    complexity: float = Field(ge=0, le=100, default=50.0)
    tension: float = Field(ge=0, le=100, default=50.0)
    humor: float = Field(ge=0, le=100, default=50.0)
    action_intensity: float = Field(ge=0, le=100, default=50.0)
    originality: float = Field(ge=0, le=100, default=50.0)
    rewatchability: float = Field(ge=0, le=100, default=50.0)
    soundtrack: float = Field(ge=0, le=100, default=50.0)
    depth: float = Field(ge=0, le=100, default=50.0)


class DNAProfileResponse(DNAProfileBase):
    """DNA profile response with metadata."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    movie_id: int
    ai_tagline: Optional[str] = None
    generated_at: datetime
    algorithm_version: Optional[str] = None

    def to_dict(self) -> dict[str, float]:
        """Return DNA as dictionary."""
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
        """Return DNA as vector."""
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


class DNAProfileWithDimensions(DNAProfileResponse):
    """DNA profile with detailed dimension info."""

    dimensions: list[DNADimension]


class DNAComparison(BaseModel):
    """Compare two movies' DNA profiles."""

    movie_a_id: int
    movie_a_title: str
    movie_a_dna: dict[str, float]

    movie_b_id: int
    movie_b_title: str
    movie_b_dna: dict[str, float]

    similarity: float = Field(ge=0, le=1, description="Overall cosine similarity")
    dimension_differences: dict[str, float] = Field(
        description="Per-dimension difference (A - B)"
    )
    most_similar_dimensions: list[str] = Field(
        description="Dimensions where scores are closest"
    )
    most_different_dimensions: list[str] = Field(
        description="Dimensions where scores differ most"
    )


class DNAAdjustments(BaseModel):
    """AI-generated DNA adjustments."""

    pacing: float = Field(ge=-20, le=20, default=0)
    emotional_depth: float = Field(ge=-20, le=20, default=0)
    visual_style: float = Field(ge=-20, le=20, default=0)
    dialogue_density: float = Field(ge=-20, le=20, default=0)
    complexity: float = Field(ge=-20, le=20, default=0)
    tension: float = Field(ge=-20, le=20, default=0)
    humor: float = Field(ge=-20, le=20, default=0)
    action_intensity: float = Field(ge=-20, le=20, default=0)
    originality: float = Field(ge=-20, le=20, default=0)
    rewatchability: float = Field(ge=-20, le=20, default=0)
    soundtrack: float = Field(ge=-20, le=20, default=0)
    depth: float = Field(ge=-20, le=20, default=0)


class AIAnalysisResult(BaseModel):
    """Full AI analysis result."""

    adjustments: DNAAdjustments
    emotional_arc: list[int] = Field(min_length=12, max_length=12)
    tagline_analysis: str
