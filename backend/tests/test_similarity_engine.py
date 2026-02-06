"""
Tests for Similarity Engine.
"""

import pytest
import numpy as np

from app.services.similarity_engine import SimilarityEngine, get_similarity_engine


class TestSimilarityEngine:
    """Test similarity computations."""

    def test_cosine_similarity_identical(self):
        """Test cosine similarity of identical vectors."""
        engine = get_similarity_engine()

        vec = np.array([50, 60, 70, 80, 90, 100, 50, 60, 70, 80, 90, 100], dtype=np.float64)
        similarity = engine.cosine_similarity(vec, vec)

        assert abs(similarity - 1.0) < 0.001

    def test_cosine_similarity_different(self):
        """Test cosine similarity of different vectors."""
        engine = get_similarity_engine()

        vec_a = np.array([100, 0, 100, 0, 100, 0, 100, 0, 100, 0, 100, 0], dtype=np.float64)
        vec_b = np.array([0, 100, 0, 100, 0, 100, 0, 100, 0, 100, 0, 100], dtype=np.float64)

        similarity = engine.cosine_similarity(vec_a, vec_b)

        # These vectors should be orthogonal (0 similarity)
        assert abs(similarity) < 0.001

    def test_cosine_similarity_similar(self):
        """Test cosine similarity of similar vectors."""
        engine = get_similarity_engine()

        vec_a = np.array([80, 70, 60, 50, 40, 30, 80, 70, 60, 50, 40, 30], dtype=np.float64)
        vec_b = np.array([75, 65, 55, 45, 35, 25, 75, 65, 55, 45, 35, 25], dtype=np.float64)

        similarity = engine.cosine_similarity(vec_a, vec_b)

        # Should be very similar
        assert similarity > 0.99

    def test_cosine_similarity_zero_vector(self):
        """Test cosine similarity with zero vector."""
        engine = get_similarity_engine()

        vec_a = np.array([50, 60, 70, 80, 90, 100, 50, 60, 70, 80, 90, 100], dtype=np.float64)
        vec_zero = np.zeros(12, dtype=np.float64)

        similarity = engine.cosine_similarity(vec_a, vec_zero)

        assert similarity == 0.0

    def test_find_shared_dimensions(self):
        """Test finding shared high-scoring dimensions."""
        engine = get_similarity_engine()

        vec_a = np.array([90, 85, 30, 40, 80, 50, 20, 30, 75, 60, 40, 85], dtype=np.float64)
        vec_b = np.array([88, 82, 35, 45, 78, 55, 25, 35, 72, 58, 45, 82], dtype=np.float64)

        shared = engine._find_shared_dimensions(vec_a, vec_b, threshold=10)

        # pacing (90, 88), emotional_depth (85, 82), complexity (80, 78)
        # should all be within threshold and one is high
        assert len(shared) <= 3


@pytest.mark.asyncio
async def test_find_similar_movies(db_session, sample_movie, sample_dna):
    """Test finding similar movies."""
    from datetime import date
    from app.models import Movie, DNAProfile

    engine = get_similarity_engine()

    # Create another movie with similar DNA
    movie2 = Movie(
        tmdb_id=12345,
        title="Similar Movie",
        release_date=date(2015, 1, 1),
        vote_average=8.0,
    )
    db_session.add(movie2)
    await db_session.flush()

    dna2 = DNAProfile(
        movie_id=movie2.id,
        pacing=70.0,
        emotional_depth=75.0,
        visual_style=85.0,
        dialogue_density=65.0,
        complexity=90.0,
        tension=80.0,
        humor=25.0,
        action_intensity=65.0,
        originality=85.0,
        rewatchability=80.0,
        soundtrack=82.0,
        depth=75.0,
    )
    db_session.add(dna2)
    await db_session.commit()

    # Find similar to sample_movie
    similar = await engine.find_similar(sample_movie.id, db_session, top_n=5)

    assert len(similar) >= 1
    assert similar[0]["movie"].id == movie2.id
    assert 0 <= similar[0]["similarity"] <= 1


@pytest.mark.asyncio
async def test_blend_movies(db_session, sample_movie, sample_dna):
    """Test movie blending."""
    from datetime import date
    from app.models import Movie, DNAProfile

    engine = get_similarity_engine()

    # Create another movie
    movie2 = Movie(
        tmdb_id=54321,
        title="Other Movie",
        release_date=date(2012, 1, 1),
        vote_average=7.5,
    )
    db_session.add(movie2)
    await db_session.flush()

    # Different DNA profile
    dna2 = DNAProfile(
        movie_id=movie2.id,
        pacing=40.0,
        emotional_depth=90.0,
        visual_style=60.0,
        dialogue_density=85.0,
        complexity=50.0,
        tension=30.0,
        humor=70.0,
        action_intensity=20.0,
        originality=60.0,
        rewatchability=75.0,
        soundtrack=50.0,
        depth=85.0,
    )
    db_session.add(dna2)
    await db_session.commit()

    # Blend
    result = await engine.blend_movies(sample_movie.id, movie2.id, db_session, top_n=5)

    assert "movie_a_dna" in result
    assert "movie_b_dna" in result
    assert "blended_dna" in result

    # Blended should be midpoint
    blended = result["blended_dna"]
    assert abs(blended["pacing"] - 57.5) < 0.1  # (75 + 40) / 2
