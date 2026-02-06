# CineMind

<div align="center">

```
   ██████╗██╗███╗   ██╗███████╗███╗   ███╗██╗███╗   ██╗██████╗
  ██╔════╝██║████╗  ██║██╔════╝████╗ ████║██║████╗  ██║██╔══██╗
  ██║     ██║██╔██╗ ██║█████╗  ██╔████╔██║██║██╔██╗ ██║██║  ██║
  ██║     ██║██║╚██╗██║██╔══╝  ██║╚██╔╝██║██║██║╚██╗██║██║  ██║
  ╚██████╗██║██║ ╚████║███████╗██║ ╚═╝ ██║██║██║ ╚████║██████╔╝
   ╚═════╝╚═╝╚═╝  ╚═══╝╚══════╝╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝╚═════╝
```

**AI-Powered Movie Intelligence Platform**

*Discover films through their unique DNA fingerprint*

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-61DAFB?style=flat&logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5+-3178C6?style=flat&logo=typescript&logoColor=white)](https://typescriptlang.org)
[![Azure OpenAI](https://img.shields.io/badge/Azure_OpenAI-GPT--4-0078D4?style=flat&logo=microsoft-azure&logoColor=white)](https://azure.microsoft.com/products/ai-services/openai-service)

[Live Demo](#) · [API Docs](#api-documentation) · [Features](#features) · [Architecture](#architecture)

</div>

---

## Overview

CineMind revolutionizes movie discovery by computing a unique **12-dimension DNA fingerprint** for every film. Using a hybrid approach of algorithmic analysis and AI enhancement, it captures the essence of movies beyond simple genres—enabling intelligent mood matching, movie blending, and director style analysis.

### Key Highlights

- **Galaxy Exploration**: Navigate a 2D map where movies cluster by similarity
- **Mood Matching**: Describe your mood, get perfect recommendations
- **Movie Blending**: Find films that exist between two favorites
- **Director DNA**: Compare filmmakers' unique visual and narrative styles
- **Emotional Arcs**: Visualize a film's emotional intensity journey

---

## Features

### DNA Fingerprinting System

Every movie is analyzed across 12 carefully designed dimensions:

| Dimension | Low | High | What it Measures |
|-----------|-----|------|------------------|
| **Pacing** | Meditative | Relentless | Scene cuts, dialogue tempo, action frequency |
| **Emotional Depth** | Surface-level | Profound | Character complexity, thematic weight |
| **Visual Style** | Functional | Striking | Cinematography, color grading, composition |
| **Dialogue Density** | Sparse | Rapid-fire | Words per minute, conversation balance |
| **Complexity** | Straightforward | Layered | Plot threads, timeline structure |
| **Tension** | Relaxed | Edge-of-seat | Suspense, stakes, uncertainty |
| **Humor** | Serious | Comedic | Jokes, wit, comedic timing |
| **Action Intensity** | Quiet | Explosive | Physical action, spectacle level |
| **Originality** | Familiar | Groundbreaking | Innovation, subversion of tropes |
| **Rewatchability** | One-and-done | Infinite replay | Easter eggs, enjoyment on repeat |
| **Soundtrack** | Background | Iconic | Musical impact, memorable themes |
| **Depth** | Light | Dense | Layers of meaning, philosophy |

### Galaxy Visualization

<div align="center">
<img src="docs/images/galaxy-preview.png" alt="Galaxy Visualization" width="600">
</div>

The Galaxy view uses **t-SNE dimensionality reduction** to project 12D DNA profiles into 2D space. Similar movies naturally cluster together, revealing hidden connections across genres and eras.

- **Interactive Canvas**: Pan, zoom, and explore 500+ movies
- **Genre Filtering**: Toggle genre visibility
- **Similarity Edges**: Lines connect highly similar films (>92%)
- **Click to Explore**: Select any node to see full details

### Mood Matching Engine

```
Your Mood + Energy Level + Company → Perfect Movie Recommendation
```

10 predefined mood profiles with weighted DNA preferences:

| Mood | Primary DNA Weights |
|------|---------------------|
| Mind-blown | Complexity +40, Originality +35, Depth +30 |
| Emotional Journey | Emotional Depth +40, Depth +25, Soundtrack +20 |
| Comfort Food | Rewatchability +35, Humor +25, Warmth +20 |
| Edge of Seat | Tension +40, Action Intensity +30, Pacing +25 |
| Visually Stunned | Visual Style +45, Soundtrack +30, Originality +20 |

### Movie Blending Lab

Pick two films and discover what lives at their **DNA midpoint**. The algorithm:

1. Computes average DNA vector between Movie A and Movie B
2. Calculates cosine similarity to all other movies
3. Returns films closest to the blend target

*Example: The Matrix + Before Sunrise = ?*

### Director DNA Analysis

Aggregate DNA profiles across a director's filmography to reveal their signature style. Compare filmmakers quantitatively:

- **Visual Style Leaders**: Wes Anderson, Denis Villeneuve, David Fincher
- **Dialogue Masters**: Aaron Sorkin, Quentin Tarantino, Richard Linklater
- **Tension Architects**: Christopher Nolan, Alfred Hitchcock, David Fincher

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                           FRONTEND                                   │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │  React 18 + TypeScript + Vite + Tailwind CSS                    │ │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐               │ │
│  │  │   D3.js     │ │   Framer    │ │   Zustand   │               │ │
│  │  │ (Radar/Arc/ │ │   Motion    │ │   (State)   │               │ │
│  │  │   Galaxy)   │ │ (Animation) │ │             │               │ │
│  │  └─────────────┘ └─────────────┘ └─────────────┘               │ │
│  └─────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                            BACKEND                                   │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │  FastAPI + SQLAlchemy (Async) + Pydantic                        │ │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐               │ │
│  │  │   DNA       │ │  Similarity │ │    Mood     │               │ │
│  │  │  Engine     │ │   Engine    │ │   Engine    │               │ │
│  │  └─────────────┘ └─────────────┘ └─────────────┘               │ │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐               │ │
│  │  │   Galaxy    │ │  Director   │ │    Arc      │               │ │
│  │  │  Engine     │ │   Engine    │ │   Engine    │               │ │
│  │  └─────────────┘ └─────────────┘ └─────────────┘               │ │
│  └─────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
         │                    │                    │
         ▼                    ▼                    ▼
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   SQLite    │      │  TMDB API   │      │ Azure OpenAI│
│  (Storage)  │      │  (Movies)   │      │ (Analysis)  │
└─────────────┘      └─────────────┘      └─────────────┘
```

### DNA Generation Pipeline

```
TMDB Data ──▶ Algorithmic Base (60%) ──▶ Azure OpenAI Enhancement (40%) ──▶ Normalize ──▶ Store
    │                  │                           │                          │
    │                  │                           │                          │
    ▼                  ▼                           ▼                          ▼
 Genres           Genre-DNA              "Analyze this film's            0-100 scale
 Keywords         mapping tables         pacing considering              percentile
 Runtime          Keyword scoring        its action sequences..."       adjustment
 Ratings
```

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Frontend** | React 18 | UI framework |
| | TypeScript | Type safety |
| | Vite | Build tool |
| | Tailwind CSS | Styling |
| | D3.js | Visualizations |
| | Framer Motion | Animations |
| | Zustand | State management |
| | TanStack Query | Data fetching |
| **Backend** | Python 3.11+ | Language |
| | FastAPI | API framework |
| | SQLAlchemy 2.0 | ORM (async) |
| | Pydantic | Validation |
| | SQLite + aiosqlite | Database |
| **AI/ML** | Azure OpenAI (GPT-4) | Movie analysis |
| | scikit-learn | t-SNE, clustering |
| **External** | TMDB API | Movie data |

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- npm or yarn
- Azure OpenAI Service access

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/cinemind.git
cd cinemind
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys:
# AZURE_OPENAI_API_KEY=your_azure_openai_key
# AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
# AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
# TMDB_API_KEY=your_tmdb_key

# Run database migrations (SQLite auto-creates)
python run.py
```

### 3. Seed the Database

```bash
# With real API keys
python scripts/seed_database.py

# Or in mock mode (for testing without API keys)
python scripts/seed_database.py --mock
```

### 4. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 5. Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## API Documentation

### Movies

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/movies` | GET | List movies with pagination & filters |
| `/api/movies/{id}` | GET | Get movie details with DNA |
| `/api/movies/search` | GET | Search movies by title |
| `/api/movies/{id}/similar` | GET | Get similar movies |

### DNA

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/dna/{movie_id}` | GET | Get DNA profile |
| `/api/dna/{movie_id}/arc` | GET | Get emotional arc |

### Mood Matching

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/mood/profiles` | GET | List mood profiles |
| `/api/mood/match` | POST | Get mood-matched movies |

### Blending

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/blend` | POST | Blend two movies |

### Galaxy

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/galaxy` | GET | Get all galaxy coordinates |

### Directors

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/directors` | GET | List directors |
| `/api/directors/{id}` | GET | Get director DNA profile |
| `/api/directors/compare` | POST | Compare directors |

### Example Request

```bash
# Get mood-matched movies
curl -X POST http://localhost:8000/api/mood/match \
  -H "Content-Type: application/json" \
  -d '{
    "mood": "mind-blown",
    "energy": "high",
    "company": "alone",
    "top_n": 10
  }'
```

### Example Response

```json
{
  "mood": {
    "id": "mind-blown",
    "label": "Mind-Blown",
    "emoji": "🤯"
  },
  "energy": {
    "id": "high",
    "label": "Let's go!"
  },
  "company": {
    "id": "alone",
    "label": "Just me"
  },
  "results": [
    {
      "movie": {
        "id": 1,
        "title": "Inception",
        "vote_average": 8.4,
        "poster_path": "/path.jpg"
      },
      "match_score": 94.2,
      "match_explanation": "Complex layered narrative with mind-bending visuals",
      "top_matching_dimensions": ["complexity", "originality", "visual_style"]
    }
  ]
}
```

---

## Project Structure

```
cinemind/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Environment configuration
│   │   ├── database.py          # SQLAlchemy setup
│   │   ├── models/              # Database models
│   │   │   ├── movie.py
│   │   │   ├── dna_profile.py
│   │   │   ├── person.py
│   │   │   └── ...
│   │   ├── schemas/             # Pydantic schemas
│   │   │   ├── movie.py
│   │   │   ├── dna.py
│   │   │   └── ...
│   │   ├── routers/             # API endpoints
│   │   │   ├── movies.py
│   │   │   ├── dna.py
│   │   │   ├── mood.py
│   │   │   └── ...
│   │   ├── services/            # Business logic
│   │   │   ├── dna_engine.py
│   │   │   ├── similarity_engine.py
│   │   │   ├── mood_engine.py
│   │   │   ├── galaxy_engine.py
│   │   │   └── ...
│   │   └── utils/               # Helpers & constants
│   │       ├── constants.py
│   │       └── prompts.py
│   ├── scripts/
│   │   └── seed_database.py     # Data seeding script
│   ├── tests/                   # Pytest tests
│   │   ├── conftest.py
│   │   ├── test_dna_engine.py
│   │   └── ...
│   ├── requirements.txt
│   └── run.py
│
├── frontend/
│   ├── src/
│   │   ├── api/                 # API client
│   │   ├── components/          # React components
│   │   │   ├── ui/              # Primitives
│   │   │   ├── dna/             # DNA visualizations
│   │   │   ├── galaxy/          # Galaxy components
│   │   │   └── movies/          # Movie components
│   │   ├── pages/               # Route pages
│   │   ├── stores/              # Zustand stores
│   │   ├── types/               # TypeScript types
│   │   └── utils/               # Helpers
│   ├── package.json
│   └── vite.config.ts
│
├── docker-compose.yml
└── README.md
```

---

## Development

### Running Tests

```bash
# Backend tests
cd backend
pytest tests/ -v

# With coverage
pytest tests/ --cov=app --cov-report=html
```

### Code Style

```bash
# Backend
ruff check app/
ruff format app/

# Frontend
npm run lint
npm run format
```

### Mock Mode

For development without API keys, both TMDB and AI services have mock modes:

```python
# backend/.env
MOCK_MODE=true  # Uses mock data for all external services
```

---

## Docker Deployment

```bash
# Build and run all services
docker-compose up --build

# Run in background
docker-compose up -d
```

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `AZURE_OPENAI_API_KEY` | Yes* | Azure OpenAI API key |
| `AZURE_OPENAI_ENDPOINT` | Yes* | Azure OpenAI endpoint URL |
| `AZURE_OPENAI_DEPLOYMENT_NAME` | Yes* | Deployed model name (e.g., gpt-4) |
| `AZURE_OPENAI_API_VERSION` | No | API version (default: `2024-02-15-preview`) |
| `TMDB_API_KEY` | Yes* | TMDB API key |
| `DATABASE_URL` | No | SQLite path (default: `sqlite+aiosqlite:///./cinemind.db`) |
| `MOCK_MODE` | No | Enable mock mode (default: `false`) |
| `DEBUG` | No | Enable debug logging (default: `false`) |

*Required for production; optional if using mock mode

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

## Acknowledgments

- **TMDB** for comprehensive movie data
- **Microsoft Azure** for Azure OpenAI Services
- **D3.js** community for visualization inspiration

---

## License

MIT License - see [LICENSE](LICENSE) for details.

---

<div align="center">

**Built with intelligence. Designed for discovery.**

*CineMind - See movies differently*

</div>
