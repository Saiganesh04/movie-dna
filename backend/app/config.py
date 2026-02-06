"""
CineMind Configuration
Loads settings from environment variables with sensible defaults.
"""

from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Azure OpenAI Configuration
    azure_openai_api_key: Optional[str] = None
    azure_openai_endpoint: Optional[str] = None
    azure_openai_deployment_name: str = "gpt-4"
    azure_openai_api_version: str = "2024-02-15-preview"

    # TMDB API Key
    tmdb_api_key: Optional[str] = None

    # Database
    database_url: str = "sqlite+aiosqlite:///./cinemind.db"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True

    # AI Processing (rate limiting)
    ai_batch_size: int = 5
    ai_batch_delay: float = 2.0

    # TMDB Processing (rate limiting)
    tmdb_batch_size: int = 35
    tmdb_batch_delay: float = 10.0

    # Data Pipeline
    default_seed_pages: int = 25

    # Mock Mode (for development without API keys)
    mock_mode: bool = False

    # TMDB Configuration
    tmdb_base_url: str = "https://api.themoviedb.org/3"
    tmdb_image_base_url: str = "https://image.tmdb.org/t/p"

    @property
    def has_azure_openai_key(self) -> bool:
        """Check if Azure OpenAI credentials are configured."""
        return bool(self.azure_openai_api_key and self.azure_openai_endpoint)

    @property
    def has_tmdb_key(self) -> bool:
        """Check if TMDB API key is configured."""
        return bool(self.tmdb_api_key)

    @property
    def use_mock_mode(self) -> bool:
        """Determine if mock mode should be used."""
        return self.mock_mode or not (self.has_azure_openai_key and self.has_tmdb_key)


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
