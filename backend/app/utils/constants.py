"""
CineMind Constants
DNA dimensions, genre mappings, mood profiles, and other constants.
"""

# The 12 DNA Dimensions
DNA_DIMENSIONS = [
    "pacing",
    "emotional_depth",
    "visual_style",
    "dialogue_density",
    "complexity",
    "tension",
    "humor",
    "action_intensity",
    "originality",
    "rewatchability",
    "soundtrack",
    "depth",
]

# Detailed info about each dimension
DNA_DIMENSION_INFO = {
    "pacing": {
        "label": "Pacing",
        "description": "How fast the movie moves",
        "low_label": "Slow burn",
        "high_label": "Rapid fire",
    },
    "emotional_depth": {
        "label": "Emotional Depth",
        "description": "How deeply it hits emotionally",
        "low_label": "Light touch",
        "high_label": "Gut-wrenching",
    },
    "visual_style": {
        "label": "Visual Style",
        "description": "Cinematography & visual quality",
        "low_label": "Functional",
        "high_label": "Stunning",
    },
    "dialogue_density": {
        "label": "Dialogue",
        "description": "How dialogue-driven the film is",
        "low_label": "Visual storytelling",
        "high_label": "Talk-heavy",
    },
    "complexity": {
        "label": "Complexity",
        "description": "Plot intricacy & layers",
        "low_label": "Straightforward",
        "high_label": "Mind-bending",
    },
    "tension": {
        "label": "Tension",
        "description": "Suspense & stress level",
        "low_label": "Relaxed",
        "high_label": "Edge of seat",
    },
    "humor": {
        "label": "Humor",
        "description": "Comedy content",
        "low_label": "Serious",
        "high_label": "Hilarious",
    },
    "action_intensity": {
        "label": "Action",
        "description": "Physical action & spectacle",
        "low_label": "Quiet",
        "high_label": "Non-stop",
    },
    "originality": {
        "label": "Originality",
        "description": "How unique/fresh it feels",
        "low_label": "Familiar",
        "high_label": "Groundbreaking",
    },
    "rewatchability": {
        "label": "Rewatchability",
        "description": "How well it holds up on rewatch",
        "low_label": "One-time",
        "high_label": "Endlessly rewatchable",
    },
    "soundtrack": {
        "label": "Soundtrack",
        "description": "Music quality/importance",
        "low_label": "Background",
        "high_label": "Iconic",
    },
    "depth": {
        "label": "Thematic Depth",
        "description": "Philosophical/thematic weight",
        "low_label": "Entertainment",
        "high_label": "Profound",
    },
}

# Genre-to-DNA weight mapping
# Each genre contributes these base weights to DNA dimensions
GENRE_DNA_WEIGHTS: dict[str, dict[str, float]] = {
    "Action": {
        "pacing": 20,
        "action_intensity": 30,
        "tension": 15,
        "humor": -5,
    },
    "Adventure": {
        "pacing": 15,
        "action_intensity": 15,
        "visual_style": 10,
        "rewatchability": 10,
    },
    "Animation": {
        "visual_style": 25,
        "humor": 10,
        "rewatchability": 15,
    },
    "Comedy": {
        "humor": 35,
        "dialogue_density": 15,
        "pacing": 10,
        "tension": -10,
    },
    "Crime": {
        "tension": 20,
        "complexity": 15,
        "dialogue_density": 10,
        "depth": 10,
    },
    "Documentary": {
        "depth": 25,
        "complexity": 10,
        "emotional_depth": 10,
    },
    "Drama": {
        "emotional_depth": 25,
        "dialogue_density": 15,
        "depth": 20,
    },
    "Family": {
        "humor": 10,
        "rewatchability": 15,
        "emotional_depth": 10,
    },
    "Fantasy": {
        "visual_style": 20,
        "originality": 15,
        "action_intensity": 10,
    },
    "History": {
        "depth": 20,
        "complexity": 10,
        "emotional_depth": 10,
    },
    "Horror": {
        "tension": 30,
        "pacing": 10,
        "humor": -10,
        "visual_style": 10,
    },
    "Music": {
        "soundtrack": 35,
        "emotional_depth": 15,
    },
    "Mystery": {
        "complexity": 25,
        "tension": 20,
        "dialogue_density": 10,
    },
    "Romance": {
        "emotional_depth": 25,
        "dialogue_density": 15,
        "soundtrack": 10,
    },
    "Science Fiction": {
        "complexity": 20,
        "visual_style": 15,
        "originality": 20,
        "depth": 10,
    },
    "TV Movie": {
        "pacing": 5,
    },
    "Thriller": {
        "tension": 30,
        "pacing": 20,
        "complexity": 15,
    },
    "War": {
        "tension": 20,
        "emotional_depth": 20,
        "action_intensity": 15,
        "depth": 15,
    },
    "Western": {
        "action_intensity": 15,
        "visual_style": 10,
        "pacing": 10,
    },
}

# Mood profiles for mood matching engine
MOOD_PROFILES: dict[str, dict] = {
    "mind_blown": {
        "weights": {
            "complexity": 3.0,
            "originality": 2.5,
            "depth": 2.0,
            "visual_style": 1.5,
        },
        "label": "Mind-Blown",
        "emoji": "🤯",
        "description": "I want my brain to melt",
    },
    "ugly_cry": {
        "weights": {
            "emotional_depth": 3.0,
            "depth": 2.0,
            "soundtrack": 1.5,
            "dialogue_density": 1.0,
        },
        "label": "Ugly Cry",
        "emoji": "😭",
        "description": "I need a good cry",
    },
    "adrenaline": {
        "weights": {
            "action_intensity": 3.0,
            "pacing": 2.5,
            "tension": 2.0,
            "visual_style": 1.0,
        },
        "label": "Adrenaline Rush",
        "emoji": "⚡",
        "description": "Get my heart pumping",
    },
    "belly_laugh": {
        "weights": {
            "humor": 3.0,
            "dialogue_density": 2.0,
            "rewatchability": 1.5,
            "pacing": 1.0,
        },
        "label": "Belly Laugh",
        "emoji": "😂",
        "description": "Make me laugh until it hurts",
    },
    "existential": {
        "weights": {
            "depth": 3.0,
            "complexity": 2.5,
            "originality": 2.0,
            "emotional_depth": 1.5,
        },
        "label": "Existential",
        "emoji": "🌌",
        "description": "Question my entire existence",
    },
    "edge_of_seat": {
        "weights": {
            "tension": 3.0,
            "pacing": 2.0,
            "complexity": 1.5,
            "action_intensity": 1.0,
        },
        "label": "Edge of Seat",
        "emoji": "😰",
        "description": "I want to be stressed (in a good way)",
    },
    "visual_feast": {
        "weights": {
            "visual_style": 3.0,
            "soundtrack": 2.5,
            "originality": 2.0,
            "emotional_depth": 1.0,
        },
        "label": "Visual Feast",
        "emoji": "🎨",
        "description": "Show me something beautiful",
    },
    "great_dialogue": {
        "weights": {
            "dialogue_density": 3.0,
            "humor": 1.5,
            "depth": 1.5,
            "complexity": 1.0,
        },
        "label": "Great Dialogue",
        "emoji": "💬",
        "description": "Sharp writing and great conversations",
    },
    "cozy_comfort": {
        "weights": {
            "rewatchability": 3.0,
            "humor": 2.0,
            "emotional_depth": 1.5,
            "soundtrack": 1.0,
        },
        "label": "Cozy Comfort",
        "emoji": "🧸",
        "description": "Something warm and familiar",
    },
    "dark_intense": {
        "weights": {
            "tension": 2.5,
            "depth": 2.5,
            "emotional_depth": 2.0,
            "complexity": 1.5,
            "humor": -2.0,
        },
        "label": "Dark & Intense",
        "emoji": "🖤",
        "description": "Take me somewhere dark",
    },
}

# Energy level adjustments
ENERGY_LEVELS: dict[str, dict] = {
    "low": {
        "adjustments": {
            "pacing": -1.5,
            "action_intensity": -1.5,
            "tension": -1.0,
        },
        "label": "Low Energy",
        "description": "Slow, calm movies for winding down",
    },
    "medium": {
        "adjustments": {},
        "label": "Medium Energy",
        "description": "Balanced pace, no strong preference",
    },
    "high": {
        "adjustments": {
            "pacing": 1.5,
            "action_intensity": 1.0,
            "tension": 0.5,
        },
        "label": "High Energy",
        "description": "Fast, intense, keep me engaged",
    },
}

# Company profile adjustments
COMPANY_PROFILES: dict[str, dict] = {
    "alone": {
        "adjustments": {
            "depth": 1.0,
            "complexity": 1.0,
        },
        "label": "Solo",
        "description": "Just me, open to challenging films",
    },
    "date": {
        "adjustments": {
            "emotional_depth": 1.5,
            "humor": 1.0,
            "tension": -0.5,
        },
        "label": "Date Night",
        "description": "Something romantic or fun",
    },
    "friends": {
        "adjustments": {
            "humor": 1.5,
            "action_intensity": 1.0,
            "rewatchability": 1.0,
        },
        "label": "Friends",
        "description": "Group-friendly crowd-pleasers",
    },
    "family": {
        "adjustments": {
            "humor": 1.5,
            "action_intensity": 0.5,
            "tension": -1.5,
            "depth": -1.0,
        },
        "label": "Family",
        "description": "Safe, fun for all ages",
    },
}

# Genre colors for visualization
GENRE_COLORS: dict[str, str] = {
    "Action": "#ef4444",
    "Adventure": "#f97316",
    "Animation": "#84cc16",
    "Comedy": "#eab308",
    "Crime": "#6b7280",
    "Documentary": "#06b6d4",
    "Drama": "#6366f1",
    "Family": "#f472b6",
    "Fantasy": "#a855f7",
    "History": "#92400e",
    "Horror": "#991b1b",
    "Music": "#ec4899",
    "Mystery": "#7c3aed",
    "Romance": "#e11d48",
    "Science Fiction": "#2dd4bf",
    "Thriller": "#dc2626",
    "War": "#78716c",
    "Western": "#d97706",
}

# Keyword-to-DNA mappings (boost certain dimensions based on keywords)
KEYWORD_DNA_WEIGHTS: dict[str, dict[str, float]] = {
    # Emotional keywords
    "tragic": {"emotional_depth": 10, "depth": 5},
    "heartfelt": {"emotional_depth": 10},
    "tearjerker": {"emotional_depth": 15},
    "uplifting": {"emotional_depth": 8, "rewatchability": 5},
    "bittersweet": {"emotional_depth": 10, "depth": 5},

    # Visual keywords
    "visually stunning": {"visual_style": 15},
    "cinematography": {"visual_style": 10},
    "beautiful": {"visual_style": 8},
    "epic": {"visual_style": 10, "action_intensity": 5},

    # Complexity keywords
    "twist": {"complexity": 15, "tension": 5},
    "nonlinear": {"complexity": 15, "originality": 10},
    "mind-bending": {"complexity": 20, "originality": 10},
    "puzzle": {"complexity": 15},
    "layers": {"complexity": 10, "depth": 10},

    # Tension keywords
    "suspense": {"tension": 15},
    "thriller": {"tension": 10, "pacing": 5},
    "edge of seat": {"tension": 15, "pacing": 5},
    "intense": {"tension": 10, "action_intensity": 5},

    # Humor keywords
    "funny": {"humor": 10},
    "satire": {"humor": 10, "depth": 5},
    "witty": {"humor": 10, "dialogue_density": 5},
    "dark comedy": {"humor": 10, "depth": 5},
    "slapstick": {"humor": 10, "pacing": 5},

    # Action keywords
    "explosion": {"action_intensity": 10},
    "chase": {"action_intensity": 10, "pacing": 5},
    "fight": {"action_intensity": 10},
    "battle": {"action_intensity": 15, "visual_style": 5},
    "martial arts": {"action_intensity": 15},

    # Originality keywords
    "groundbreaking": {"originality": 15},
    "unique": {"originality": 10},
    "experimental": {"originality": 15, "visual_style": 5},
    "innovative": {"originality": 10},
    "cult": {"originality": 10, "rewatchability": 10},

    # Soundtrack keywords
    "soundtrack": {"soundtrack": 15},
    "score": {"soundtrack": 10},
    "musical": {"soundtrack": 20},
    "music": {"soundtrack": 10},

    # Depth keywords
    "philosophical": {"depth": 15, "complexity": 5},
    "existential": {"depth": 15},
    "thought-provoking": {"depth": 10},
    "social commentary": {"depth": 10},
    "allegory": {"depth": 10, "complexity": 5},

    # Dialogue keywords
    "dialogue": {"dialogue_density": 10},
    "screenplay": {"dialogue_density": 5},
    "monologue": {"dialogue_density": 10},
    "conversation": {"dialogue_density": 10},
}

# TMDB genre ID to name mapping
TMDB_GENRE_MAP: dict[int, str] = {
    28: "Action",
    12: "Adventure",
    16: "Animation",
    35: "Comedy",
    80: "Crime",
    99: "Documentary",
    18: "Drama",
    10751: "Family",
    14: "Fantasy",
    36: "History",
    27: "Horror",
    10402: "Music",
    9648: "Mystery",
    10749: "Romance",
    878: "Science Fiction",
    10770: "TV Movie",
    53: "Thriller",
    10752: "War",
    37: "Western",
}

# Available decades for filtering
AVAILABLE_DECADES = [
    "1950s",
    "1960s",
    "1970s",
    "1980s",
    "1990s",
    "2000s",
    "2010s",
    "2020s",
]
