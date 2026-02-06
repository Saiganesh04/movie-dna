"""
AI Engine
Azure OpenAI wrapper for movie analysis.
"""

import asyncio
import json
import re
from typing import Any, Optional

from app.config import get_settings
from app.utils.prompts import (
    DNA_SYSTEM_PROMPT,
    DNA_ANALYSIS_PROMPT,
    ARC_ANALYSIS_PROMPT,
    BLEND_DESCRIPTION_PROMPT,
    DIRECTOR_COMPARISON_PROMPT,
    MOCK_DNA_RESPONSE,
    MOCK_ARC_RESPONSE,
    MOCK_BLEND_DESCRIPTION,
    MOCK_DIRECTOR_COMPARISON,
)

settings = get_settings()


class AIEngine:
    """Azure OpenAI wrapper for all AI-powered analysis."""

    def __init__(self):
        self._client = None
        self._initialize_client()

    def _initialize_client(self):
        """Initialize Azure OpenAI client if credentials are available."""
        if settings.has_azure_openai_key:
            try:
                from openai import AzureOpenAI
                self._client = AzureOpenAI(
                    api_key=settings.azure_openai_api_key,
                    api_version=settings.azure_openai_api_version,
                    azure_endpoint=settings.azure_openai_endpoint,
                )
            except ImportError:
                print("Warning: openai package not installed")
                self._client = None

    @property
    def is_available(self) -> bool:
        """Check if AI engine is available."""
        return self._client is not None and not settings.use_mock_mode

    async def _call_openai(
        self,
        prompt: str,
        system: str = DNA_SYSTEM_PROMPT,
        max_tokens: int = 1000,
    ) -> str:
        """Make a call to Azure OpenAI API."""
        if not self.is_available:
            raise RuntimeError("AI Engine not available")

        # Run in thread pool since openai client is sync
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self._client.chat.completions.create(
                model=settings.azure_openai_deployment_name,
                max_tokens=max_tokens,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
            )
        )

        return response.choices[0].message.content

    def _extract_json(self, text: str) -> dict:
        """Extract JSON from OpenAI's response."""
        # Try to find JSON in the response
        json_match = re.search(r'\{[\s\S]*\}', text)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        # Try to find JSON array
        array_match = re.search(r'\[[\s\S]*\]', text)
        if array_match:
            try:
                return json.loads(array_match.group())
            except json.JSONDecodeError:
                pass

        raise ValueError(f"Could not extract JSON from response: {text[:200]}")

    async def analyze_movie_dna(
        self,
        title: str,
        year: Optional[int],
        overview: str,
        genres: list[str],
        keywords: list[str],
        runtime: Optional[int],
        current_scores: dict[str, float],
    ) -> dict:
        """
        Analyze a movie and return DNA adjustments + emotional arc.

        Returns:
            {
                "adjustments": {dimension: float, ...},
                "emotional_arc": [int, ...] (12 values),
                "tagline_analysis": str
            }
        """
        if not self.is_available:
            # Return mock response with slight randomization
            import random
            mock = MOCK_DNA_RESPONSE.copy()
            mock["adjustments"] = {k: random.randint(-5, 5) for k in mock["adjustments"]}
            mock["emotional_arc"] = [
                max(0, min(100, v + random.randint(-10, 10)))
                for v in MOCK_ARC_RESPONSE
            ]
            return mock

        # Format current scores for prompt
        scores_str = "\n".join(f"  {k}: {v:.1f}" for k, v in current_scores.items())

        prompt = DNA_ANALYSIS_PROMPT.format(
            title=title,
            year=year or "Unknown",
            overview=overview or "No overview available",
            genres=", ".join(genres) if genres else "Unknown",
            keywords=", ".join(keywords) if keywords else "None",
            runtime=runtime or "Unknown",
            current_scores=scores_str,
        )

        try:
            response = await self._call_openai(prompt)
            return self._extract_json(response)
        except Exception as e:
            print(f"AI analysis failed for {title}: {e}")
            return MOCK_DNA_RESPONSE

    async def generate_emotional_arc(
        self,
        title: str,
        year: Optional[int],
        overview: str,
        genres: list[str],
    ) -> list[int]:
        """
        Generate emotional arc for a movie.

        Returns:
            List of 12 intensity values (0-100)
        """
        if not self.is_available:
            import random
            return [
                max(0, min(100, v + random.randint(-10, 10)))
                for v in MOCK_ARC_RESPONSE
            ]

        prompt = ARC_ANALYSIS_PROMPT.format(
            title=title,
            year=year or "Unknown",
            overview=overview or "No overview available",
            genres=", ".join(genres) if genres else "Unknown",
        )

        try:
            response = await self._call_openai(prompt, max_tokens=200)
            arc = self._extract_json(response)
            if isinstance(arc, list) and len(arc) == 12:
                return [max(0, min(100, int(v))) for v in arc]
        except Exception as e:
            print(f"Arc generation failed for {title}: {e}")

        return MOCK_ARC_RESPONSE

    async def generate_blend_description(
        self,
        movie_a_title: str,
        movie_a_highlights: str,
        movie_b_title: str,
        movie_b_highlights: str,
        blended_highlights: str,
        blend_results: str,
    ) -> str:
        """Generate description for a movie blend."""
        if not self.is_available:
            return MOCK_BLEND_DESCRIPTION

        prompt = BLEND_DESCRIPTION_PROMPT.format(
            movie_a_title=movie_a_title,
            movie_a_highlights=movie_a_highlights,
            movie_b_title=movie_b_title,
            movie_b_highlights=movie_b_highlights,
            blended_highlights=blended_highlights,
            blend_results=blend_results,
        )

        try:
            return await self._call_openai(prompt, max_tokens=150)
        except Exception as e:
            print(f"Blend description generation failed: {e}")
            return MOCK_BLEND_DESCRIPTION

    async def generate_director_comparison(
        self,
        director_a_name: str,
        director_a_films: str,
        director_a_dna: str,
        director_b_name: str,
        director_b_films: str,
        director_b_dna: str,
        similarities: str,
        differences: str,
        similarity_percent: float,
    ) -> str:
        """Generate narrative comparison of two directors."""
        if not self.is_available:
            return MOCK_DIRECTOR_COMPARISON

        prompt = DIRECTOR_COMPARISON_PROMPT.format(
            director_a_name=director_a_name,
            director_a_films=director_a_films,
            director_a_dna=director_a_dna,
            director_b_name=director_b_name,
            director_b_films=director_b_films,
            director_b_dna=director_b_dna,
            similarities=similarities,
            differences=differences,
            similarity_percent=f"{similarity_percent:.0f}",
        )

        try:
            return await self._call_openai(prompt, max_tokens=300)
        except Exception as e:
            print(f"Director comparison generation failed: {e}")
            return MOCK_DIRECTOR_COMPARISON


# Singleton instance
_ai_engine: Optional[AIEngine] = None


def get_ai_engine() -> AIEngine:
    """Get singleton AI engine instance."""
    global _ai_engine
    if _ai_engine is None:
        _ai_engine = AIEngine()
    return _ai_engine
