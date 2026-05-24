"""SQLAlchemy ORM models for wardrobe storage."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base class for ORM models."""


class WardrobeItem(Base):
    """A single analyzed clothing item stored in the local wardrobe."""

    __tablename__ = "wardrobe_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    item_type: Mapped[str] = mapped_column(String(80), nullable=False)
    primary_color: Mapped[str] = mapped_column(String(80), nullable=False)
    style: Mapped[str] = mapped_column(String(80), nullable=False)
    occasion: Mapped[str] = mapped_column(String(80), nullable=False)
    season: Mapped[str] = mapped_column(String(80), nullable=False)
    image_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-friendly representation for CLI output."""
        return {
            "id": self.id,
            "item_type": self.item_type,
            "primary_color": self.primary_color,
            "style": self.style,
            "occasion": self.occasion,
            "season": self.season,
            "image_path": self.image_path,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
