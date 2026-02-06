"""
CineMind Pydantic Schemas
Request and response models for all API endpoints.
"""

from app.schemas.movie import (
    MovieBase,
    MovieCreate,
    MovieResponse,
    MovieSummary,
    MovieDetail,
    MovieSearchResult,
)
from app.schemas.dna import (
    DNAProfileBase,
    DNAProfileResponse,
    DNAComparison,
    DNADimension,
)
from app.schemas.search import (
    SearchQuery,
    FilterParams,
    PaginatedResponse,
    SortOrder,
)
from app.schemas.mood import (
    MoodMatchRequest,
    MoodMatchResponse,
    MoodProfile,
    MoodResult,
)
from app.schemas.blend import (
    BlendRequest,
    BlendResponse,
    BlendResult,
)
from app.schemas.director import (
    DirectorBase,
    DirectorResponse,
    DirectorDNA,
    DirectorComparison,
    DirectorSummary,
)
from app.schemas.galaxy import (
    GalaxyPoint,
    GalaxyEdge,
    GalaxyData,
    GalaxyFilters,
)
from app.schemas.arc import (
    EmotionalArcResponse,
    ArcComparison,
)

__all__ = [
    # Movie
    "MovieBase",
    "MovieCreate",
    "MovieResponse",
    "MovieSummary",
    "MovieDetail",
    "MovieSearchResult",
    # DNA
    "DNAProfileBase",
    "DNAProfileResponse",
    "DNAComparison",
    "DNADimension",
    # Search
    "SearchQuery",
    "FilterParams",
    "PaginatedResponse",
    "SortOrder",
    # Mood
    "MoodMatchRequest",
    "MoodMatchResponse",
    "MoodProfile",
    "MoodResult",
    # Blend
    "BlendRequest",
    "BlendResponse",
    "BlendResult",
    # Director
    "DirectorBase",
    "DirectorResponse",
    "DirectorDNA",
    "DirectorComparison",
    "DirectorSummary",
    # Galaxy
    "GalaxyPoint",
    "GalaxyEdge",
    "GalaxyData",
    "GalaxyFilters",
    # Arc
    "EmotionalArcResponse",
    "ArcComparison",
]
