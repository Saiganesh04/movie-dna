"""
Search and Filter Schemas
Pydantic models for search, filtering, and pagination.
"""

from enum import Enum
from typing import Generic, Optional, TypeVar

from pydantic import BaseModel, Field


class SortOrder(str, Enum):
    """Sort order options."""

    ASC = "asc"
    DESC = "desc"


class SortField(str, Enum):
    """Fields available for sorting."""

    TITLE = "title"
    RELEASE_DATE = "release_date"
    VOTE_AVERAGE = "vote_average"
    POPULARITY = "popularity"
    RUNTIME = "runtime"
    CREATED_AT = "created_at"


class SearchQuery(BaseModel):
    """Search query parameters."""

    q: str = Field(min_length=1, max_length=100, description="Search query string")
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class FilterParams(BaseModel):
    """Filter parameters for movie lists."""

    # Genre filter
    genre: Optional[str] = None
    genre_ids: Optional[list[int]] = None

    # Year/Decade filter
    year: Optional[int] = None
    decade: Optional[str] = None
    year_min: Optional[int] = None
    year_max: Optional[int] = None

    # Rating filter
    rating_min: Optional[float] = Field(default=None, ge=0, le=10)
    rating_max: Optional[float] = Field(default=None, ge=0, le=10)

    # Runtime filter
    runtime_min: Optional[int] = Field(default=None, ge=0)
    runtime_max: Optional[int] = Field(default=None, ge=0)

    # Language filter
    language: Optional[str] = None

    # Director filter
    director_id: Optional[int] = None

    # Has DNA filter
    has_dna: Optional[bool] = None

    # Sorting
    sort_by: SortField = SortField.POPULARITY
    sort_order: SortOrder = SortOrder.DESC

    # Pagination
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper."""

    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int

    @classmethod
    def create(
        cls,
        items: list[T],
        total: int,
        page: int,
        page_size: int,
    ) -> "PaginatedResponse[T]":
        """Create paginated response."""
        total_pages = (total + page_size - 1) // page_size if total > 0 else 0
        return cls(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )


class SearchSuggestion(BaseModel):
    """Autocomplete suggestion."""

    id: int
    title: str
    year: Optional[int] = None
    poster_url: Optional[str] = None
    type: str = "movie"  # Could be "movie", "director", etc.
