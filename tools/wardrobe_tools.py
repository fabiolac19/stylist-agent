"""CRUD helpers for wardrobe items.

These functions form a thin tool layer over the ORM. Agents, services, and CLI
code can use them without duplicating database query details.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import WardrobeItem


def create_wardrobe_item(
    session: Session,
    *,
    item_type: str,
    primary_color: str,
    style: str,
    occasion: str,
    season: str,
    image_path: str | None = None,
) -> WardrobeItem:
    item = WardrobeItem(
        item_type=item_type,
        primary_color=primary_color,
        style=style,
        occasion=occasion,
        season=season,
        image_path=image_path,
    )
    session.add(item)
    session.flush()
    session.refresh(item)
    return item


def list_wardrobe_items(session: Session) -> list[WardrobeItem]:
    statement = select(WardrobeItem).order_by(WardrobeItem.created_at.desc())
    return list(session.scalars(statement).all())


def get_wardrobe_item(session: Session, item_id: int) -> WardrobeItem | None:
    return session.get(WardrobeItem, item_id)


def delete_wardrobe_item(session: Session, item_id: int) -> bool:
    item = get_wardrobe_item(session, item_id)
    if item is None:
        return False
    session.delete(item)
    return True


def update_wardrobe_item(
    session: Session,
    item_id: int,
    **updates: str | None,
) -> WardrobeItem | None:
    item = get_wardrobe_item(session, item_id)
    if item is None:
        return None

    allowed_fields = {"item_type", "primary_color", "style", "occasion", "season", "image_path"}
    for field, value in updates.items():
        if field in allowed_fields and value is not None:
            setattr(item, field, value)

    session.flush()
    session.refresh(item)
    return item
