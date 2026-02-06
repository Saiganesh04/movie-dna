"""
Mood Match Schemas
Pydantic models for mood-based movie matching.
"""

from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.movie import MovieSummary


class MoodProfile(BaseModel):
    """A mood profile with DNA weight preferences."""

    id: str
    label: str
    emoji: str
    description: str
    weights: dict[str, float]


class EnergyLevel(BaseModel):
    """Energy level definition."""

    id: str
    label: str
    description: str
    adjustments: dict[str, float]


class CompanyProfile(BaseModel):
    """Viewing company profile."""

    id: str
    label: str
    description: str
    adjustments: dict[str, float]


class MoodMatchRequest(BaseModel):
    """Request for mood-based movie matching."""

    mood: str = Field(
        description="Mood profile ID (e.g., 'mind_blown', 'ugly_cry', 'adrenaline')"
    )
    energy: str = Field(
        default="medium",
        description="Energy level: 'low', 'medium', or 'high'"
    )
    company: str = Field(
        default="alone",
        description="Who you're with: 'alone', 'date', 'friends', or 'family'"
    )
    top_n: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Number of results to return"
    )

    # Optional filters
    genre: Optional[str] = None
    decade: Optional[str] = None
    min_rating: Optional[float] = Field(default=None, ge=0, le=10)


class MoodResult(BaseModel):
    """Single mood match result."""

    movie: MovieSummary
    match_score: float = Field(
        ge=0,
        le=100,
        description="Match percentage 0-100"
    )
    match_explanation: str = Field(
        description="Human-readable explanation of why this movie matched"
    )
    top_matching_dimensions: list[str] = Field(
        default_factory=list,
        description="DNA dimensions that contributed most to the match"
    )


class MoodMatchResponse(BaseModel):
    """Response for mood match request."""

    mood: MoodProfile
    energy: EnergyLevel
    company: CompanyProfile
    results: list[MoodResult]
    total_considered: int = Field(
        description="Total number of movies considered"
    )


class MoodProfilesResponse(BaseModel):
    """List of all available mood profiles."""

    moods: list[MoodProfile]
    energy_levels: list[EnergyLevel]
    company_options: list[CompanyProfile]
