"""
CineMind Prompt Templates
All Claude AI prompt templates for movie analysis.
"""

# System prompt for DNA analysis
DNA_SYSTEM_PROMPT = """You are CineMind, an expert movie analyst AI. You analyze films across 12 precise dimensions to create a unique DNA fingerprint for each movie.

Your analysis should be insightful, accurate, and based on the movie's actual content, themes, and style. You understand cinema deeply - from pacing and visual style to thematic depth and emotional resonance.

Always return valid JSON. Be precise with your numerical adjustments."""

# DNA Analysis prompt template
DNA_ANALYSIS_PROMPT = """Analyze this movie and provide DNA dimension adjustments.

**Movie:** {title} ({year})
**Overview:** {overview}
**Genres:** {genres}
**Keywords:** {keywords}
**Runtime:** {runtime} minutes
**Current algorithmic scores (0-100):**
{current_scores}

Based on your knowledge of this film, provide adjustments to refine these scores.
Adjustments should be between -20 and +20, added to the existing scores.
Only adjust dimensions where the algorithmic scores seem off.

Return ONLY valid JSON in this exact format:
{{
  "adjustments": {{
    "pacing": 0,
    "emotional_depth": 0,
    "visual_style": 0,
    "dialogue_density": 0,
    "complexity": 0,
    "tension": 0,
    "humor": 0,
    "action_intensity": 0,
    "originality": 0,
    "rewatchability": 0,
    "soundtrack": 0,
    "depth": 0
  }},
  "emotional_arc": [40, 45, 50, 55, 60, 70, 75, 80, 85, 95, 70, 50],
  "tagline_analysis": "One sentence about what makes this movie's DNA unique"
}}

The emotional_arc should be exactly 12 integers (0-100) representing emotional intensity from opening to resolution. Consider the movie's structure - setup, rising action, climax, resolution.

Be concise but insightful in the tagline_analysis."""

# Emotional arc generation prompt
ARC_ANALYSIS_PROMPT = """Analyze the emotional journey of this movie.

**Movie:** {title} ({year})
**Overview:** {overview}
**Genres:** {genres}

Generate an emotional arc: 12 intensity values (0-100) representing the emotional journey from start to finish.

Structure reference:
- Points 1-3: Opening & Setup (Act 1)
- Points 4-6: Rising Action (Early Act 2)
- Points 7-9: Midpoint & Escalation (Late Act 2)
- Points 10-11: Climax (Act 3)
- Point 12: Resolution

Return ONLY a JSON array of exactly 12 integers:
[opening, setup, inciting_incident, rising_action, first_pinch, midpoint, second_pinch, escalation, crisis, climax, falling_action, resolution]

Example for an action movie: [30, 35, 50, 55, 65, 75, 70, 80, 85, 95, 60, 40]
Example for a slow drama: [20, 25, 30, 40, 45, 55, 60, 70, 75, 85, 70, 55]"""

# Blend description prompt
BLEND_DESCRIPTION_PROMPT = """You're helping describe the "blend" between two movies.

**Movie A:** {movie_a_title}
DNA highlights: {movie_a_highlights}

**Movie B:** {movie_b_title}
DNA highlights: {movie_b_highlights}

**Blended DNA (midpoint):** {blended_highlights}

**Movies found at this midpoint:** {blend_results}

Write a single compelling sentence describing what kind of movie lives at the intersection of these two films. Be creative and insightful, capturing the essence of the blend.

Return ONLY the description sentence, no quotes or extra formatting."""

# Director comparison prompt
DIRECTOR_COMPARISON_PROMPT = """Compare these two directors' filmmaking styles.

**Director A:** {director_a_name}
Filmography: {director_a_films}
DNA signature: {director_a_dna}

**Director B:** {director_b_name}
Filmography: {director_b_films}
DNA signature: {director_b_dna}

**Key similarities:** {similarities}
**Key differences:** {differences}
**Style similarity:** {similarity_percent}%

Write 2-3 sentences comparing their directorial styles. Focus on what makes each unique and how they compare. Be specific about their filmmaking approaches.

Return ONLY the comparison text, no quotes or extra formatting."""

# Mock responses for development without API keys
MOCK_DNA_RESPONSE = {
    "adjustments": {
        "pacing": 0,
        "emotional_depth": 0,
        "visual_style": 0,
        "dialogue_density": 0,
        "complexity": 0,
        "tension": 0,
        "humor": 0,
        "action_intensity": 0,
        "originality": 0,
        "rewatchability": 0,
        "soundtrack": 0,
        "depth": 0,
    },
    "emotional_arc": [35, 40, 50, 55, 60, 70, 75, 80, 85, 90, 65, 45],
    "tagline_analysis": "A film that balances entertainment with substance.",
}

MOCK_ARC_RESPONSE = [35, 40, 50, 55, 60, 70, 75, 80, 85, 90, 65, 45]

MOCK_BLEND_DESCRIPTION = "A unique cinematic experience that bridges two distinct storytelling approaches."

MOCK_DIRECTOR_COMPARISON = "Both directors share a commitment to visual storytelling, though their approaches to narrative pacing differ significantly."
