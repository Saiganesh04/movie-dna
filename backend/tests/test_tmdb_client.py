"""
Tests for TMDB Client.
"""

import pytest

from app.services.tmdb_client import MockTMDBClient, get_tmdb_client


class TestMockTMDBClient:
    """Test mock TMDB client."""

    @pytest.fixture
    def client(self):
        return MockTMDBClient()

    @pytest.mark.asyncio
    async def test_get_movie_details(self, client):
        """Test getting movie details."""
        details = await client.get_movie_details(550)

        assert "id" in details
        assert "title" in details
        assert "overview" in details
        assert "genres" in details

    @pytest.mark.asyncio
    async def test_get_movie_credits(self, client):
        """Test getting movie credits."""
        credits = await client.get_movie_credits(550)

        assert "cast" in credits
        assert "crew" in credits

        # Should have a director in crew
        directors = [c for c in credits["crew"] if c.get("job") == "Director"]
        assert len(directors) >= 1

    @pytest.mark.asyncio
    async def test_get_movie_keywords(self, client):
        """Test getting movie keywords."""
        keywords = await client.get_movie_keywords(550)

        assert isinstance(keywords, list)
        for kw in keywords:
            assert "id" in kw
            assert "name" in kw

    @pytest.mark.asyncio
    async def test_search_movies(self, client):
        """Test movie search."""
        result = await client.search_movies("Fight Club")

        assert "results" in result
        assert "page" in result
        assert "total_pages" in result

    @pytest.mark.asyncio
    async def test_get_popular_movies(self, client):
        """Test getting popular movies."""
        result = await client.get_popular_movies(page=1)

        assert "results" in result
        assert len(result["results"]) > 0

    @pytest.mark.asyncio
    async def test_get_top_rated_movies(self, client):
        """Test getting top-rated movies."""
        result = await client.get_top_rated_movies(page=1)

        assert "results" in result
        assert len(result["results"]) > 0

    @pytest.mark.asyncio
    async def test_get_movie_genres(self, client):
        """Test getting genre list."""
        genres = await client.get_movie_genres()

        assert isinstance(genres, list)
        assert len(genres) > 0
        for genre in genres:
            assert "id" in genre
            assert "name" in genre

    @pytest.mark.asyncio
    async def test_get_full_movie_data(self, client):
        """Test getting full movie data (combined endpoints)."""
        data = await client.get_full_movie_data(550)

        assert "id" in data
        assert "title" in data
        assert "director" in data
        assert "keywords" in data

    def test_get_poster_url(self, client):
        """Test poster URL construction."""
        url = client.get_poster_url("/poster.jpg")

        assert url == "https://image.tmdb.org/t/p/w500/poster.jpg"

    def test_get_poster_url_none(self, client):
        """Test poster URL with None path."""
        url = client.get_poster_url(None)

        assert url is None

    def test_get_backdrop_url(self, client):
        """Test backdrop URL construction."""
        url = client.get_backdrop_url("/backdrop.jpg")

        assert url == "https://image.tmdb.org/t/p/original/backdrop.jpg"


def test_get_tmdb_client_mock_mode():
    """Test that mock mode returns MockTMDBClient."""
    import os
    os.environ["MOCK_MODE"] = "true"

    client = get_tmdb_client()

    assert isinstance(client, MockTMDBClient)
