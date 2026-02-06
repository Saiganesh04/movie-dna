"""
Director Schemas
Pydantic models for director-related endpoints.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.movie import MovieSummary


class DirectorBase(BaseModel):
    """Base director fields."""

    name: str
    profile_path: Optional[str] = None
    biography: Optional[str] = None
    birthday: Optional[str] = None
    place_of_birth: Optional[str] = None


class DirectorSummary(BaseModel):
    """Brief director info for lists."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    tmdb_id: int
    name: str
    profile_path: Optional[str] = None
    film_count: int = 0
    avg_rating: float = 0.0

    @property
    def profile_url(self) -> Optional[str]:
        """Full profile image URL."""
        if self.profile_path:
            return f"https://image.tmdb.org/t/p/w185{self.profile_path}"
        return None


class DirectorDNA(BaseModel):
    """Aggregated DNA profile for a director."""

    # DNA dimensions (averaged across filmography)
    pacing: float = Field(ge=0, le=100)
    emotional_depth: float = Field(ge=0, le=100)
    visual_style: float = Field(ge=0, le=100)
    dialogue_density: float = Field(ge=0, le=100)
    complexity: float = Field(ge=0, le=100)
    tension: float = Field(ge=0, le=100)
    humor: float = Field(ge=0, le=100)
    action_intensity: float = Field(ge=0, le=100)
    originality: float = Field(ge=0, le=100)
    rewatchability: float = Field(ge=0, le=100)
    soundtrack: float = Field(ge=0, le=100)
    depth: float = Field(ge=0, le=100)

    # Metadata
    film_count: int
    signature_dimensions: list[str] = Field(
        description="Top 3 dimensions that define this director's style"
    )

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


class DirectorResponse(BaseModel):
    """Full director response with DNA and filmography."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    tmdb_id: int
    name: str
    profile_path: Optional[str] = None
    biography: Optional[str] = None
    birthday: Optional[str] = None
    place_of_birth: Optional[str] = None

    dna: Optional[DirectorDNA] = None
    filmography: list[MovieSummary] = []

    # Stats
    total_films: int = 0
    avg_rating: float = 0.0
    top_genres: list[str] = []

    created_at: Optional[datetime] = None


class DirectorComparison(BaseModel):
    """Head-to-head director comparison."""

    director_a: DirectorSummary
    director_a_dna: DirectorDNA

    director_b: DirectorSummary
    director_b_dna: DirectorDNA

    # Comparison metrics
    style_similarity: float = Field(
        ge=0,
        le=100,
        description="Overall style similarity percentage"
    )
    dimension_comparison: dict[str, dict[str, float]] = Field(
        description="Per-dimension scores: {dimension: {'a': score, 'b': score, 'diff': diff}}"
    )
    most_similar_traits: list[str] = Field(
        description="Dimensions where directors are most similar"
    )
    most_different_traits: list[str] = Field(
        description="Dimensions where directors differ most"
    )

    # AI-generated insight
    comparison_insight: Optional[str] = Field(
        default=None,
        description="AI-generated comparison narrative"
    )
