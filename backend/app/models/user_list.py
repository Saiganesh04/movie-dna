"""
User List Model
User-created movie lists and favorites.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.movie import Movie


class UserList(Base):
    """User-created movie list."""

    __tablename__ = "user_lists"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_favorite: Mapped[bool] = mapped_column(default=False)

    # Session-based identifier (no auth required)
    session_id: Mapped[str] = mapped_column(String(255), index=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    items: Mapped[list["UserListItem"]] = relationship(
        "UserListItem", back_populates="list", cascade="all, delete-orphan"
    )

    @property
    def movie_count(self) -> int:
        """Get number of movies in the list."""
        return len(self.items)

    def __repr__(self) -> str:
        return f"<UserList(id={self.id}, name='{self.name}')>"


class UserListItem(Base):
    """Movie item in a user list."""

    __tablename__ = "user_list_items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    list_id: Mapped[int] = mapped_column(
        ForeignKey("user_lists.id", ondelete="CASCADE"), index=True
    )
    movie_id: Mapped[int] = mapped_column(
        ForeignKey("movies.id", ondelete="CASCADE"), index=True
    )
    position: Mapped[int] = mapped_column(default=0)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Timestamps
    added_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    list: Mapped["UserList"] = relationship("UserList", back_populates="items")

    def __repr__(self) -> str:
        return f"<UserListItem(list_id={self.list_id}, movie_id={self.movie_id})>"
