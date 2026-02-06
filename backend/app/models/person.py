"""
Person Model
Represents directors, actors, and other film crew members.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import BigInteger, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.movie import Movie


class Person(Base):
    """Director/Actor model."""

    __tablename__ = "persons"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tmdb_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    profile_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    known_for_department: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    biography: Mapped[Optional[str]] = mapped_column(nullable=True)
    birthday: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    place_of_birth: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    directed_movies: Mapped[list["Movie"]] = relationship(
        "Movie", back_populates="director"
    )

    def __repr__(self) -> str:
        return f"<Person(id={self.id}, name='{self.name}')>"
