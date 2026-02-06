"""
TMDB API Client
Async client for The Movie Database API.
"""

import asyncio
from typing import Any, Optional

import httpx

from app.config import get_settings

settings = get_settings()


class TMDBClient:
    """Async client for TMDB API with rate limiting."""

    BASE_URL = "https://api.themoviedb.org/3"
    IMAGE_BASE_URL = "https://image.tmdb.org/t/p"

    def __init__(self):
        self.api_key = settings.tmdb_api_key
        self._client: Optional[httpx.AsyncClient] = None
        self._request_count = 0
        self._last_reset = asyncio.get_event_loop().time() if asyncio.get_event_loop().is_running() else 0

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self._client

    async def close(self):
        """Close the HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    async def _rate_limit(self):
        """Implement rate limiting (40 requests per 10 seconds)."""
        current_time = asyncio.get_event_loop().time()

        # Reset counter every 10 seconds
        if current_time - self._last_reset >= 10:
            self._request_count = 0
            self._last_reset = current_time

        # If we've hit the limit, wait
        if self._request_count >= settings.tmdb_batch_size:
            wait_time = 10 - (current_time - self._last_reset)
            if wait_time > 0:
                await asyncio.sleep(wait_time)
            self._request_count = 0
            self._last_reset = asyncio.get_event_loop().time()

        self._request_count += 1

    async def _request(self, endpoint: str, params: Optional[dict] = None) -> dict:
        """Make a rate-limited API request."""
        if not self.api_key:
            raise ValueError("TMDB API key not configured")

        await self._rate_limit()

        client = await self._get_client()
        url = f"{self.BASE_URL}{endpoint}"
        request_params = {"api_key": self.api_key}
        if params:
            request_params.update(params)

        response = await client.get(url, params=request_params)
        response.raise_for_status()
        return response.json()

    # Movie endpoints
    async def search_movies(self, query: str, page: int = 1) -> dict:
        """Search movies by title."""
        return await self._request("/search/movie", {
            "query": query,
            "page": page,
            "include_adult": "false",
        })

    async def get_movie_details(self, tmdb_id: int) -> dict:
        """Get detailed movie information."""
        return await self._request(f"/movie/{tmdb_id}")

    async def get_movie_credits(self, tmdb_id: int) -> dict:
        """Get movie cast and crew."""
        return await self._request(f"/movie/{tmdb_id}/credits")

    async def get_movie_keywords(self, tmdb_id: int) -> list[dict]:
        """Get movie keywords."""
        result = await self._request(f"/movie/{tmdb_id}/keywords")
        return result.get("keywords", [])

    async def get_popular_movies(self, page: int = 1) -> dict:
        """Get popular movies."""
        return await self._request("/movie/popular", {"page": page})

    async def get_top_rated_movies(self, page: int = 1) -> dict:
        """Get top rated movies."""
        return await self._request("/movie/top_rated", {"page": page})

    async def discover_movies(
        self,
        page: int = 1,
        sort_by: str = "popularity.desc",
        year: Optional[int] = None,
        with_genres: Optional[str] = None,
        vote_average_gte: Optional[float] = None,
        vote_count_gte: Optional[int] = None,
    ) -> dict:
        """Discover movies with filters."""
        params = {
            "page": page,
            "sort_by": sort_by,
            "include_adult": "false",
        }
        if year:
            params["primary_release_year"] = year
        if with_genres:
            params["with_genres"] = with_genres
        if vote_average_gte:
            params["vote_average.gte"] = vote_average_gte
        if vote_count_gte:
            params["vote_count.gte"] = vote_count_gte

        return await self._request("/discover/movie", params)

    # Person endpoints
    async def get_person_details(self, person_id: int) -> dict:
        """Get person details."""
        return await self._request(f"/person/{person_id}")

    async def get_person_movie_credits(self, person_id: int) -> dict:
        """Get person's movie credits."""
        return await self._request(f"/person/{person_id}/movie_credits")

    # Genre endpoints
    async def get_movie_genres(self) -> list[dict]:
        """Get list of all movie genres."""
        result = await self._request("/genre/movie/list")
        return result.get("genres", [])

    # Full movie data (combines multiple endpoints)
    async def get_full_movie_data(self, tmdb_id: int) -> dict:
        """Get complete movie data including credits and keywords."""
        # Fetch all data concurrently
        details, credits, keywords = await asyncio.gather(
            self.get_movie_details(tmdb_id),
            self.get_movie_credits(tmdb_id),
            self.get_movie_keywords(tmdb_id),
        )

        # Extract director from credits
        director = None
        for crew_member in credits.get("crew", []):
            if crew_member.get("job") == "Director":
                director = crew_member
                break

        return {
            **details,
            "director": director,
            "cast": credits.get("cast", [])[:10],  # Top 10 cast
            "keywords": keywords,
        }

    # Image URL helpers
    def get_poster_url(self, path: Optional[str], size: str = "w500") -> Optional[str]:
        """Construct full poster URL."""
        if not path:
            return None
        return f"{self.IMAGE_BASE_URL}/{size}{path}"

    def get_backdrop_url(self, path: Optional[str], size: str = "original") -> Optional[str]:
        """Construct full backdrop URL."""
        if not path:
            return None
        return f"{self.IMAGE_BASE_URL}/{size}{path}"

    def get_profile_url(self, path: Optional[str], size: str = "w185") -> Optional[str]:
        """Construct full profile image URL."""
        if not path:
            return None
        return f"{self.IMAGE_BASE_URL}/{size}{path}"


# Mock client for development without API key
class MockTMDBClient(TMDBClient):
    """Mock TMDB client for development."""

    async def _request(self, endpoint: str, params: Optional[dict] = None) -> dict:
        """Return mock data instead of making API calls."""
        # Return appropriate mock data based on endpoint
        if "/search/movie" in endpoint:
            return self._mock_search_results()
        elif "/movie/" in endpoint and "/credits" in endpoint:
            return self._mock_credits()
        elif "/movie/" in endpoint and "/keywords" in endpoint:
            return {"keywords": self._mock_keywords()}
        elif "/movie/popular" in endpoint or "/movie/top_rated" in endpoint:
            return self._mock_movie_list()
        elif "/movie/" in endpoint:
            return self._mock_movie_details()
        elif "/person/" in endpoint:
            return self._mock_person()
        elif "/genre/" in endpoint:
            return {"genres": self._mock_genres()}
        return {}

    def _mock_movie_details(self) -> dict:
        return {
            "id": 550,
            "title": "Fight Club",
            "original_title": "Fight Club",
            "overview": "A ticking-Loss clerk and a soap salesman form an underground fight club...",
            "release_date": "1999-10-15",
            "runtime": 139,
            "vote_average": 8.4,
            "vote_count": 25000,
            "popularity": 50.5,
            "poster_path": "/pB8BM7pdSp6B6Ih7QZ4DrQ3PmJK.jpg",
            "backdrop_path": "/hZkgoQYus5vegHoetLkCJzb17zJ.jpg",
            "budget": 63000000,
            "revenue": 100853753,
            "tagline": "Mischief. Mayhem. Soap.",
            "original_language": "en",
            "status": "Released",
            "genres": [
                {"id": 18, "name": "Drama"},
                {"id": 53, "name": "Thriller"},
            ],
        }

    def _mock_credits(self) -> dict:
        return {
            "cast": [
                {"id": 819, "name": "Edward Norton", "character": "The Narrator"},
                {"id": 287, "name": "Brad Pitt", "character": "Tyler Durden"},
            ],
            "crew": [
                {"id": 7467, "name": "David Fincher", "job": "Director"},
            ],
        }

    def _mock_keywords(self) -> list[dict]:
        return [
            {"id": 825, "name": "support group"},
            {"id": 851, "name": "dual identity"},
            {"id": 1541, "name": "nihilism"},
        ]

    def _mock_search_results(self) -> dict:
        return {
            "results": [self._mock_movie_details()],
            "page": 1,
            "total_pages": 1,
            "total_results": 1,
        }

    def _mock_movie_list(self) -> dict:
        return {
            "results": [self._mock_movie_details() for _ in range(20)],
            "page": 1,
            "total_pages": 100,
            "total_results": 2000,
        }

    def _mock_person(self) -> dict:
        return {
            "id": 7467,
            "name": "David Fincher",
            "biography": "David Andrew Leo Fincher is an American film director...",
            "birthday": "1962-08-28",
            "place_of_birth": "Denver, Colorado, USA",
            "profile_path": "/tpEczFclQZeKAiCeKZZ0adRvtfz.jpg",
            "known_for_department": "Directing",
        }

    def _mock_genres(self) -> list[dict]:
        return [
            {"id": 28, "name": "Action"},
            {"id": 12, "name": "Adventure"},
            {"id": 16, "name": "Animation"},
            {"id": 35, "name": "Comedy"},
            {"id": 80, "name": "Crime"},
            {"id": 99, "name": "Documentary"},
            {"id": 18, "name": "Drama"},
            {"id": 10751, "name": "Family"},
            {"id": 14, "name": "Fantasy"},
            {"id": 36, "name": "History"},
            {"id": 27, "name": "Horror"},
            {"id": 10402, "name": "Music"},
            {"id": 9648, "name": "Mystery"},
            {"id": 10749, "name": "Romance"},
            {"id": 878, "name": "Science Fiction"},
            {"id": 53, "name": "Thriller"},
            {"id": 10752, "name": "War"},
            {"id": 37, "name": "Western"},
        ]


def get_tmdb_client() -> TMDBClient:
    """Get appropriate TMDB client based on configuration."""
    if settings.use_mock_mode or not settings.has_tmdb_key:
        return MockTMDBClient()
    return TMDBClient()
