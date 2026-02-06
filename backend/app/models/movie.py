"""
Movie Model
Core model representing a movie with all TMDB metadata.
"""

from datetime import date, datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import BigInteger, Date, DateTime, Float, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.genre import movie_genres

if TYPE_CHECKING:
    from app.models.dna_profile import DNAProfile
    from app.models.emotional_arc import EmotionalArc
    from app.models.galaxy_coordinates import GalaxyCoordinates
    from app.models.genre import Genre
    from app.models.person import Person


class Movie(Base):
    """Movie model with all TMDB metadata."""

    __tablename__ = "movies"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tmdb_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255))
    original_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    overview: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tagline: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Release info
    release_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    runtime: Mapped[Optional[int]] = mapped_column(nullable=True)
    status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    original_language: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

    # Ratings & popularity
    vote_average: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    vote_count: Mapped[Optional[int]] = mapped_column(nullable=True)
    popularity: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Financials
    budget: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    revenue: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)

    # Media paths
    poster_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    backdrop_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Foreign keys
    director_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("persons.id"), nullable=True
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    director: Mapped[Optional["Person"]] = relationship(
        "Person", back_populates="directed_movies"
    )
    genres: Mapped[list["Genre"]] = relationship(
        "Genre", secondary=movie_genres, back_populates="movies"
    )
    keywords: Mapped[list["MovieKeyword"]] = relationship(
        "MovieKeyword", back_populates="movie", cascade="all, delete-orphan"
    )
    dna_profile: Mapped[Optional["DNAProfile"]] = relationship(
        "DNAProfile", back_populates="movie", uselist=False, cascade="all, delete-orphan"
    )
    emotional_arc: Mapped[Optional["EmotionalArc"]] = relationship(
        "EmotionalArc", back_populates="movie", uselist=False, cascade="all, delete-orphan"
    )
    galaxy_coordinates: Mapped[Optional["GalaxyCoordinates"]] = relationship(
        "GalaxyCoordinates", back_populates="movie", uselist=False, cascade="all, delete-orphan"
    )

    @property
    def year(self) -> Optional[int]:
        """Extract year from release date."""
        return self.release_date.year if self.release_date else None

    @property
    def decade(self) -> Optional[str]:
        """Get decade string (e.g., '1990s')."""
        if not self.year:
            return None
        decade_start = (self.year // 10) * 10
        return f"{decade_start}s"

    @property
    def primary_genre(self) -> Optional[str]:
        """Get the primary (first) genre name."""
        return self.genres[0].name if self.genres else None

    def __repr__(self) -> str:
        return f"<Movie(id={self.id}, title='{self.title}', year={self.year})>"


class MovieKeyword(Base):
    """Keywords associated with a movie."""

    __tablename__ = "movie_keywords"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    movie_id: Mapped[int] = mapped_column(
        ForeignKey("movies.id", ondelete="CASCADE"), index=True
    )
    keyword: Mapped[str] = mapped_column(String(100))
    tmdb_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)

    # Relationships
    movie: Mapped["Movie"] = relationship("Movie", back_populates="keywords")

    def __repr__(self) -> str:
        return f"<MovieKeyword(movie_id={self.movie_id}, keyword='{self.keyword}')>"
