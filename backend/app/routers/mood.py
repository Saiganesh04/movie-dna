"""
Mood Router
Mood matching endpoints.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.mood import (
    MoodMatchRequest,
    MoodMatchResponse,
    MoodResult,
    MoodProfile,
    MoodProfilesResponse,
)
from app.schemas.movie import MovieSummary
from app.services.mood_engine import get_mood_engine
from app.utils.constants import MOOD_PROFILES, ENERGY_LEVELS, COMPANY_PROFILES

router = APIRouter()
mood_engine = get_mood_engine()


@router.post("/match", response_model=MoodMatchResponse)
async def match_mood(
    request: MoodMatchRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Match movies to user's mood.

    Combines mood profile, energy level, and company context
    to find the best movie matches.
    """
    if request.mood not in MOOD_PROFILES:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown mood: {request.mood}. Available: {list(MOOD_PROFILES.keys())}"
        )

    if request.energy not in ENERGY_LEVELS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown energy level: {request.energy}. Available: {list(ENERGY_LEVELS.keys())}"
        )

    if request.company not in COMPANY_PROFILES:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown company: {request.company}. Available: {list(COMPANY_PROFILES.keys())}"
        )

    # Get matches
    matches = await mood_engine.match(
        mood=request.mood,
        energy=request.energy,
        company=request.company,
        db=db,
        top_n=request.top_n,
        genre_filter=request.genre,
        decade_filter=request.decade,
        min_rating=request.min_rating,
    )

    # Build response
    mood_profile = MOOD_PROFILES[request.mood]
    energy_profile = ENERGY_LEVELS[request.energy]
    company_profile = COMPANY_PROFILES[request.company]

    results = [
        MoodResult(
            movie=MovieSummary(
                id=m["movie"].id,
                tmdb_id=m["movie"].tmdb_id,
                title=m["movie"].title,
                release_date=m["movie"].release_date,
                vote_average=m["movie"].vote_average,
                poster_path=m["movie"].poster_path,
                primary_genre=m["movie"].genres[0].name if m["movie"].genres else None,
            ),
            match_score=m["match_score"],
            match_explanation=m["match_explanation"],
            top_matching_dimensions=m["top_matching_dimensions"],
        )
        for m in matches
    ]

    return MoodMatchResponse(
        mood=MoodProfile(
            id=request.mood,
            label=mood_profile["label"],
            emoji=mood_profile["emoji"],
            description=mood_profile["description"],
            weights=mood_profile["weights"],
        ),
        energy={
            "id": request.energy,
            "label": energy_profile["label"],
            "description": energy_profile["description"],
            "adjustments": energy_profile["adjustments"],
        },
        company={
            "id": request.company,
            "label": company_profile["label"],
            "description": company_profile["description"],
            "adjustments": company_profile["adjustments"],
        },
        results=results,
        total_considered=len(matches),  # Could be improved to show actual total
    )


@router.get("/profiles", response_model=MoodProfilesResponse)
async def get_mood_profiles():
    """Get all available mood profiles."""
    moods = [
        MoodProfile(
            id=mood_id,
            label=profile["label"],
            emoji=profile["emoji"],
            description=profile["description"],
            weights=profile["weights"],
        )
        for mood_id, profile in MOOD_PROFILES.items()
    ]

    energy_levels = [
        {
            "id": energy_id,
            "label": profile["label"],
            "description": profile["description"],
            "adjustments": profile["adjustments"],
        }
        for energy_id, profile in ENERGY_LEVELS.items()
    ]

    company_options = [
        {
            "id": company_id,
            "label": profile["label"],
            "description": profile["description"],
            "adjustments": profile["adjustments"],
        }
        for company_id, profile in COMPANY_PROFILES.items()
    ]

    return MoodProfilesResponse(
        moods=moods,
        energy_levels=energy_levels,
        company_options=company_options,
    )
