"""
Tests for Mood Engine.
"""

import pytest

from app.services.mood_engine import MoodEngine, get_mood_engine
from app.utils.constants import MOOD_PROFILES, ENERGY_LEVELS, COMPANY_PROFILES


class TestMoodEngine:
    """Test mood matching."""

    def test_mood_profiles_defined(self):
        """Test that mood profiles are properly defined."""
        assert len(MOOD_PROFILES) >= 10

        for mood_id, profile in MOOD_PROFILES.items():
            assert "label" in profile
            assert "emoji" in profile
            assert "description" in profile
            assert "weights" in profile
            assert len(profile["weights"]) > 0

    def test_energy_levels_defined(self):
        """Test that energy levels are defined."""
        assert "low" in ENERGY_LEVELS
        assert "medium" in ENERGY_LEVELS
        assert "high" in ENERGY_LEVELS

    def test_company_profiles_defined(self):
        """Test that company profiles are defined."""
        assert "alone" in COMPANY_PROFILES
        assert "date" in COMPANY_PROFILES
        assert "friends" in COMPANY_PROFILES
        assert "family" in COMPANY_PROFILES

    def test_build_weight_profile(self):
        """Test weight profile building."""
        engine = get_mood_engine()

        weights = engine._build_weight_profile("mind_blown", "high", "alone")

        # Should have all dimensions
        assert len(weights) == 12

        # Mind-blown should have high complexity weight
        assert weights["complexity"] > 1

        # High energy should boost pacing
        assert weights["pacing"] > 1

    def test_build_weight_profile_negative_adjustment(self):
        """Test weight profiles with negative adjustments."""
        engine = get_mood_engine()

        # Dark & intense has negative humor
        weights = engine._build_weight_profile("dark_intense", "low", "alone")

        # Humor should be reduced
        assert weights["humor"] < 1

    def test_get_mood_profiles(self):
        """Test getting all mood profiles."""
        engine = get_mood_engine()

        profiles = engine.get_mood_profiles()

        assert len(profiles) >= 10
        for profile in profiles:
            assert "id" in profile
            assert "label" in profile
            assert "emoji" in profile
            assert "weights" in profile


@pytest.mark.asyncio
async def test_mood_match(db_session, sample_movie, sample_dna):
    """Test mood matching."""
    engine = get_mood_engine()

    # Match movies to "mind_blown" mood (Inception should match well)
    matches = await engine.match(
        mood="mind_blown",
        energy="medium",
        company="alone",
        db=db_session,
        top_n=10,
    )

    assert len(matches) >= 1

    # Sample movie has high complexity and originality
    match = matches[0]
    assert match["movie"].id == sample_movie.id
    assert 0 <= match["match_score"] <= 100
    assert "match_explanation" in match


@pytest.mark.asyncio
async def test_mood_match_with_filters(db_session, sample_movie, sample_dna, sample_genre):
    """Test mood matching with filters."""
    engine = get_mood_engine()

    # Match with genre filter
    matches = await engine.match(
        mood="mind_blown",
        energy="medium",
        company="alone",
        db=db_session,
        top_n=10,
        genre_filter="Drama",
    )

    assert len(matches) >= 1

    # Match with decade filter
    matches = await engine.match(
        mood="mind_blown",
        energy="medium",
        company="alone",
        db=db_session,
        top_n=10,
        decade_filter="2010s",
    )

    assert len(matches) >= 1
