"""
Blend Schemas
Pydantic models for movie blending feature.
"""

from pydantic import BaseModel, Field

from app.schemas.movie import MovieSummary


class BlendRequest(BaseModel):
    """Request to blend two movies."""

    movie_a_id: int = Field(description="First movie ID")
    movie_b_id: int = Field(description="Second movie ID")
    top_n: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of blend results to return"
    )


class BlendedDNA(BaseModel):
    """The blended (midpoint) DNA profile."""

    pacing: float
    emotional_depth: float
    visual_style: float
    dialogue_density: float
    complexity: float
    tension: float
    humor: float
    action_intensity: float
    originality: float
    rewatchability: float
    soundtrack: float
    depth: float


class BlendResult(BaseModel):
    """Single blend match result."""

    movie: MovieSummary
    similarity_to_midpoint: float = Field(
        ge=0,
        le=1,
        description="Cosine similarity to the blended DNA midpoint"
    )
    distance_from_a: float = Field(
        ge=0,
        le=1,
        description="Cosine similarity to movie A"
    )
    distance_from_b: float = Field(
        ge=0,
        le=1,
        description="Cosine similarity to movie B"
    )


class BlendResponse(BaseModel):
    """Response for movie blend request."""

    movie_a: MovieSummary
    movie_a_dna: dict[str, float]

    movie_b: MovieSummary
    movie_b_dna: dict[str, float]

    blended_dna: BlendedDNA
    results: list[BlendResult]

    blend_description: str = Field(
        description="AI-generated description of what the blend represents"
    )
