"""
Tests for DNA Engine.
"""

import pytest
import numpy as np

from app.services.dna_engine import DNAEngine, get_dna_engine
from app.utils.constants import DNA_DIMENSIONS


class TestDNAEngine:
    """Test DNA generation pipeline."""

    def test_dimensions_defined(self):
        """Test that all 12 dimensions are defined."""
        assert len(DNA_DIMENSIONS) == 12
        assert "pacing" in DNA_DIMENSIONS
        assert "emotional_depth" in DNA_DIMENSIONS
        assert "visual_style" in DNA_DIMENSIONS
        assert "complexity" in DNA_DIMENSIONS
        assert "depth" in DNA_DIMENSIONS

    def test_algorithmic_base_scores(self, sample_movie):
        """Test algorithmic base score computation."""
        engine = get_dna_engine()
        scores = engine.compute_algorithmic_base(sample_movie)

        # Should have all dimensions
        assert len(scores) == 12
        for dim in DNA_DIMENSIONS:
            assert dim in scores

        # Scores should be reasonable
        for dim, score in scores.items():
            assert 0 <= score <= 150  # Before normalization

    def test_normalize_scores(self):
        """Test score normalization."""
        engine = get_dna_engine()

        # Test clamping
        scores = {
            "pacing": 120,  # Should clamp to 100
            "humor": -10,   # Should clamp to 0
            "depth": 75,    # Should stay
        }
        normalized = engine.normalize_scores(scores)

        assert normalized["pacing"] == 100
        assert normalized["humor"] == 0
        assert normalized["depth"] == 75

    def test_dna_dict_to_vector(self):
        """Test DNA dictionary to vector conversion."""
        engine = get_dna_engine()

        dna_dict = {dim: float(i * 10) for i, dim in enumerate(DNA_DIMENSIONS)}
        vector = engine.dna_dict_to_vector(dna_dict)

        assert isinstance(vector, np.ndarray)
        assert len(vector) == 12
        assert vector[0] == 0.0
        assert vector[11] == 110.0

    def test_vector_to_dna_dict(self):
        """Test vector to DNA dictionary conversion."""
        vector = np.array([float(i * 10) for i in range(12)])
        dna_dict = DNAEngine.vector_to_dna_dict(vector)

        assert isinstance(dna_dict, dict)
        assert len(dna_dict) == 12
        assert dna_dict["pacing"] == 0.0

    def test_get_top_dimensions(self):
        """Test getting top dimensions."""
        engine = get_dna_engine()

        dna = {
            "pacing": 90,
            "emotional_depth": 80,
            "visual_style": 95,
            "dialogue_density": 30,
            "complexity": 85,
            "tension": 40,
            "humor": 20,
            "action_intensity": 50,
            "originality": 88,
            "rewatchability": 70,
            "soundtrack": 60,
            "depth": 75,
        }

        top = engine.get_top_dimensions(dna, n=3)

        assert len(top) == 3
        assert top[0][0] == "visual_style"  # 95
        assert top[1][0] == "pacing"        # 90
        assert top[2][0] == "originality"   # 88

    def test_get_dna_highlights(self):
        """Test DNA highlights generation."""
        engine = get_dna_engine()

        dna = {
            "pacing": 90,
            "emotional_depth": 80,
            "visual_style": 95,
            "dialogue_density": 30,
            "complexity": 85,
            "tension": 40,
            "humor": 20,
            "action_intensity": 50,
            "originality": 88,
            "rewatchability": 70,
            "soundtrack": 60,
            "depth": 75,
        }

        highlights = engine.get_dna_highlights(dna)

        assert isinstance(highlights, str)
        assert "visual_style" in highlights
        assert "95" in highlights


@pytest.mark.asyncio
async def test_generate_dna(db_session, sample_movie):
    """Test full DNA generation pipeline."""
    engine = get_dna_engine()

    # Generate DNA (mock mode, no AI)
    dna_profile, arc_data = await engine.generate_dna(
        sample_movie, db_session, use_ai=False
    )

    assert dna_profile is not None
    assert dna_profile.movie_id == sample_movie.id

    # Check all dimensions are set
    dna_dict = dna_profile.to_dict()
    for dim in DNA_DIMENSIONS:
        assert dim in dna_dict
        assert 0 <= dna_dict[dim] <= 100
