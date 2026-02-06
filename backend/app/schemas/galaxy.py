"""
Galaxy Schemas
Pydantic models for galaxy visualization.
"""

from typing import Optional

from pydantic import BaseModel, Field


class GalaxyFilters(BaseModel):
    """Filters for galaxy data."""

    genre: Optional[str] = None
    genres: Optional[list[str]] = None
    decade: Optional[str] = None
    decades: Optional[list[str]] = None
    rating_min: Optional[float] = Field(default=None, ge=0, le=10)
    rating_max: Optional[float] = Field(default=None, ge=0, le=10)
    search: Optional[str] = None


class GalaxyPoint(BaseModel):
    """Single point (movie) in the galaxy."""

    id: int
    tmdb_id: int
    title: str
    x: float = Field(description="t-SNE x coordinate (0-1000)")
    y: float = Field(description="t-SNE y coordinate (0-1000)")
    genre: Optional[str] = Field(description="Primary genre for coloring")
    genres: list[str] = Field(default_factory=list)
    rating: Optional[float] = None
    year: Optional[int] = None
    poster_path: Optional[str] = None
    node_size: float = Field(
        default=6,
        description="Node size based on rating (4 + (rating - 5) * 2)"
    )

    @property
    def poster_url(self) -> Optional[str]:
        """Full poster URL."""
        if self.poster_path:
            return f"https://image.tmdb.org/t/p/w200{self.poster_path}"
        return None


class GalaxyEdge(BaseModel):
    """Edge (connection) between two movies."""

    source: int = Field(description="Source movie ID")
    target: int = Field(description="Target movie ID")
    similarity: float = Field(
        ge=0,
        le=1,
        description="Cosine similarity between movies"
    )


class GalaxyData(BaseModel):
    """Full galaxy visualization data."""

    nodes: list[GalaxyPoint]
    edges: list[GalaxyEdge]

    # Metadata
    total_movies: int
    filtered_movies: int
    edge_threshold: float = Field(
        default=0.92,
        description="Minimum similarity for edge creation"
    )

    # Available filter options
    available_genres: list[str] = []
    available_decades: list[str] = []
    rating_range: tuple[float, float] = (0.0, 10.0)


class GalaxyStats(BaseModel):
    """Statistics about the galaxy."""

    total_movies: int
    total_edges: int
    avg_connections_per_movie: float
    genre_distribution: dict[str, int]
    decade_distribution: dict[str, int]
    rating_distribution: dict[str, int]
