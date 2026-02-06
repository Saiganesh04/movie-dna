"""
Movie Schemas
Pydantic models for movie-related requests and responses.
"""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, computed_field


class GenreResponse(BaseModel):
    """Genre in response."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    tmdb_id: int
    name: str


class KeywordResponse(BaseModel):
    """Keyword in response."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    keyword: str


class PersonSummary(BaseModel):
    """Brief person info for movie responses."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    tmdb_id: int
    name: str
    profile_path: Optional[str] = None


class MovieBase(BaseModel):
    """Base movie fields."""
    title: str
    overview: Optional[str] = None
    release_date: Optional[date] = None
    runtime: Optional[int] = None
    vote_average: Optional[float] = None
    vote_count: Optional[int] = None
    popularity: Optional[float] = None
    poster_path: Optional[str] = None
    backdrop_path: Optional[str] = None
    tagline: Optional[str] = None
    original_language: Optional[str] = None


class MovieCreate(MovieBase):
    """Movie creation schema."""
    tmdb_id: int
    budget: Optional[int] = None
    revenue: Optional[int] = None
    status: Optional[str] = None
    original_title: Optional[str] = None


class MovieSummary(BaseModel):
    """Brief movie info for lists and search results."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    tmdb_id: int
    title: str
    release_date: Optional[date] = None
    vote_average: Optional[float] = None
    poster_path: Optional[str] = None
    primary_genre: Optional[str] = None

    @computed_field
    @property
    def year(self) -> Optional[int]:
        """Extract year from release date."""
        return self.release_date.year if self.release_date else None

    @computed_field
    @property
    def poster_url(self) -> Optional[str]:
        """Full poster URL."""
        if self.poster_path:
            return f"https://image.tmdb.org/t/p/w500{self.poster_path}"
        return None


class DNAProfileSummary(BaseModel):
    """Brief DNA profile for movie responses."""
    model_config = ConfigDict(from_attributes=True)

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
    ai_tagline: Optional[str] = None


class EmotionalArcSummary(BaseModel):
    """Brief emotional arc for movie responses."""
    model_config = ConfigDict(from_attributes=True)

    arc_data: list[int]


class MovieResponse(BaseModel):
    """Standard movie response."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    tmdb_id: int
    title: str
    original_title: Optional[str] = None
    overview: Optional[str] = None
    tagline: Optional[str] = None
    release_date: Optional[date] = None
    runtime: Optional[int] = None
    vote_average: Optional[float] = None
    vote_count: Optional[int] = None
    popularity: Optional[float] = None
    poster_path: Optional[str] = None
    backdrop_path: Optional[str] = None
    original_language: Optional[str] = None
    status: Optional[str] = None
    budget: Optional[int] = None
    revenue: Optional[int] = None

    genres: list[GenreResponse] = []
    director: Optional[PersonSummary] = None

    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def year(self) -> Optional[int]:
        """Extract year from release date."""
        return self.release_date.year if self.release_date else None

    @computed_field
    @property
    def decade(self) -> Optional[str]:
        """Get decade string."""
        if not self.year:
            return None
        decade_start = (self.year // 10) * 10
        return f"{decade_start}s"

    @computed_field
    @property
    def poster_url(self) -> Optional[str]:
        """Full poster URL."""
        if self.poster_path:
            return f"https://image.tmdb.org/t/p/w500{self.poster_path}"
        return None

    @computed_field
    @property
    def backdrop_url(self) -> Optional[str]:
        """Full backdrop URL."""
        if self.backdrop_path:
            return f"https://image.tmdb.org/t/p/original{self.backdrop_path}"
        return None


class MovieDetail(MovieResponse):
    """Full movie detail with DNA and arc."""

    keywords: list[KeywordResponse] = []
    dna_profile: Optional[DNAProfileSummary] = None
    emotional_arc: Optional[EmotionalArcSummary] = None


class MovieSearchResult(BaseModel):
    """Search result with match info."""

    movie: MovieSummary
    match_score: Optional[float] = None
    match_reason: Optional[str] = None


class SimilarMovie(BaseModel):
    """Similar movie with similarity score."""

    movie: MovieSummary
    similarity: float = Field(ge=0, le=1, description="Cosine similarity 0-1")
    shared_dimensions: list[str] = Field(
        default_factory=list,
        description="DNA dimensions where both movies score similarly"
    )
